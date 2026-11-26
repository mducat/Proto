"""Experiment L03: can assemblies hold a state and still pass it on, with end cells carrying the links?

In L02 one population did both, and the inhibition needed to keep steps apart left a state only
about 20 ms after its input. Here each assembly has a core of 40 neurons that holds the state and 20
end cells. The core excites its end cells through a slow synapse and inhibits them through a fast
one, so they are silent while it fires and burst when it stops. Only end cells carry learned links,
by the same STDP as in L02.

A. Holding: after a 30 ms pulse, how long does the core stay active, and when do end cells fire?
   Controls: the L02 core, and end cells without the fast inhibition.
B. Chains: A B C D E shown in order, 100 ms each with 200 ms between them, then 400 ms of silence.
   Cue on A with learning off, by trials of training. Controls: no end cells (the same core with
   links leaving it, and the L02 core), end cells without the fast inhibition, and no STDP.
C. Specificity after 20 trials: cues on C, E and the untrained F.
D. Gaps: how long must the pause between steps be during training?

The weights were picked on seeds 0 to 3. These results use seeds 1000 to 1019. Functional markers
only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l03_lif_end_cells.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial

import numpy as np

from l02_lif_chains import dominant
from proto import parallel_map
from proto.lif import LIFConfig, LIFCore, Stimulus, end_cell_config

SEEDS = range(1000, 1020)
LETTERS = "ABCDEF"
CHAIN = (0, 1, 2, 3, 4)
CHECKPOINTS = (1, 2, 5, 10, 20)
STRENGTH = 25.0
GAP = 200


def holding_run(config: LIFConfig, seed: int) -> tuple[float, float, float]:
    """How long the core holds after a 30 ms pulse, and its end cells' rate during and just after."""
    core = LIFCore(replace(config, concepts=2), seed)
    core.run(100)
    core.run(30, (Stimulus(0, STRENGTH),))
    core.run(500)
    states = [s for s in core.states(100, core.t) if 0 in s.concepts]
    if not states:
        return 0.0, 0.0, 0.0
    offset = states[-1].offset
    if not config.per_end:
        return offset - 130, float("nan"), float("nan")
    during = core.end_rates(140, max(141.0, offset - 10))[0]
    after = core.end_rates(offset, offset + 60)[0]
    return offset - 130, float(during), float(after)


def cue(core: LIFCore, concept: int) -> str:
    core.set_learning(False)
    core.run(600)
    start = core.t
    core.run(30, (Stimulus(concept, STRENGTH),))
    core.run(2000)
    core.set_learning(True)
    return dominant(core, start, core.t)


def chain_run(config: LIFConfig, gap: float, seed: int) -> dict:
    core = LIFCore(replace(config, concepts=len(LETTERS)), seed)
    result = {}
    for trial in range(1, CHECKPOINTS[-1] + 1):
        for k in CHAIN:
            core.run(100, (Stimulus(k, STRENGTH),))
            core.run(gap)
        core.run(400)
        if trial in CHECKPOINTS:
            result[trial] = cue(core, 0)
    result["links"] = (core.link_strength(0, 1), core.link_strength(1, 0), core.link_strength(0, 2),
                       core.link_strength(4, 0))
    for concept in (2, 4, 5):
        result[LETTERS[concept]] = cue(core, concept)
    return result


def main() -> None:
    ends = end_cell_config()
    no_ends = replace(ends, per_end=0)
    leaky = replace(ends, end_fast_inhibits=False)
    print(f"{len(SEEDS)} seeds per condition.\n")

    print("A. Holding: after a 30 ms pulse at 25 mV")
    print("  condition                           held after (ms)   end cells during (Hz)   end cells after (Hz)")
    for name, c in [("end cells", ends), ("L02 core", LIFConfig()), ("end cells, no fast inhibition", leaky)]:
        rows = np.array(parallel_map(partial(holding_run, c), SEEDS))
        print(f"  {name:<34}  {rows[:, 0].mean():15.0f}   {np.nanmean(rows[:, 1]) if c.per_end else float('nan'):21.1f}   "
              f"{np.nanmean(rows[:, 2]) if c.per_end else float('nan'):20.1f}", flush=True)

    conditions = [
        ("end cells", ends),
        ("same core, no end cells", no_ends),
        ("L02 core, no end cells", LIFConfig()),
        ("end cells, no fast inhibition", leaky),
        ("no STDP", replace(ends, stdp_plus=0.0)),
    ]
    results = {name: parallel_map(partial(chain_run, c, GAP), SEEDS) for name, c in conditions}

    print(f"\nB. Share of cues on A giving exactly A B C D E, by trials ({GAP} ms between steps)")
    print("  condition                         " + "".join(f"{t:>7}" for t in CHECKPOINTS))
    for name, rows in results.items():
        shares = [np.mean([r[t] == "ABCDE" for r in rows]) for t in CHECKPOINTS]
        print(f"  {name:<33} " + "".join(f"{s:7.2f}" for s in shares), flush=True)
    print(f"\n  Mean link strength after 20 trials (mV):  A>B  B>A  A>C  E>A")
    for name, rows in results.items():
        links = np.mean([r["links"] for r in rows], axis=0)
        print(f"  {name:<33} " + "  ".join(f"{v:.2f}" for v in links))

    print("\nC. What each cue gives after 20 trials (most common sequences, out of 20)")
    for name in ("end cells", "end cells, no fast inhibition"):
        print(f"  {name}")
        for key, label in ((20, "A"), ("C", "C"), ("E", "E"), ("F", "F")):
            common = Counter(r[key] or "-" for r in results[name]).most_common(3)
            print(f"    cue {label}: " + ", ".join(f"{s[:12]} {n}" for s, n in common))

    print("\nD. End cells: share of exact A B C D E after 10 and 20 trials, by pause between steps in training")
    print("  pause (ms)    10      20")
    for gap in (0, 100, 150, 200, 300):
        rows = results["end cells"] if gap == GAP else parallel_map(partial(chain_run, ends, gap), SEEDS)
        print(f"  {gap:10d}  {np.mean([r[10] == 'ABCDE' for r in rows]):5.2f}   {np.mean([r[20] == 'ABCDE' for r in rows]):5.2f}",
              flush=True)


if __name__ == "__main__":
    main()
