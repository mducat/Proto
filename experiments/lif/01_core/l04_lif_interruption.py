"""Experiment L04: can a new input displace a held state, so that chains are learned without long pauses?

In L03 a held state could not be replaced by a new input: the next step of a chain had to wait until
the state ended by itself, so training needed pauses of 200 ms between steps. In a world, inputs
don't wait. Here afferents answer the onset of an input more than its steady part: at onset they
excite the assembly they drive and, through interneurons of their own, inhibit every excitatory
neuron (feedforward inhibition). Nothing in the network knows which state is held; the onset
transient reaches every assembly alike, except the extra excitation of the one being driven.

A. Interruption: B arrives just as A's own input ends, or while A holds without input. Does B take
   over, and how fast? Does a 30 ms cue still ignite its assembly? Controls: no onset transient (the
   L03 core), feedforward inhibition only, onset excitation only.
B. Chains: A B C D E shown in order, 100 ms each, with pauses of 0 to 200 ms, then 800 ms of silence.
   Cue on A with learning off, by trials of training. Controls as in A.
C. Specificity after 20 trials with 50 ms pauses: cues on C, E and the untrained F.

The transients were picked on seeds 0 to 7. These results use seeds 1000 to 1019. Functional markers
only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l04_lif_interruption.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial

import numpy as np

from l03_lif_end_cells import cue
from proto import parallel_map
from proto.lif import LIFConfig, LIFCore, Stimulus, end_cell_config, interrupt_config

SEEDS = range(1000, 1020)
LETTERS = "ABCDEF"
CHAIN = (0, 1, 2, 3, 4)
CHECKPOINTS = (1, 2, 5, 10, 20)
STRENGTH = 25.0
REST = 800  # ms of silence after each trial, longer than a held state and its end-cell burst


def takeover(config: LIFConfig, held: bool, seed: int) -> tuple[bool, float]:
    """Whether B replaces A, and how many ms after B's onset its state starts.

    held: A was cued 30 ms and holds without input when B arrives 100 ms later. Otherwise A is driven
    for 100 ms and B follows at once.
    """
    core = LIFCore(replace(config, concepts=3), seed)
    core.set_learning(False)
    core.run(100)
    if held:
        core.run(30, (Stimulus(0, STRENGTH),))
        core.run(100)
    else:
        core.run(100, (Stimulus(0, STRENGTH),))
    onset = core.t
    core.run(100, (Stimulus(1, STRENGTH),))
    core.run(300)
    states = core.states(onset - 20, core.t)
    taken = [s for s in states if s.concepts == (1,) and s.offset - s.onset > 80]
    if not taken or any(0 in s.concepts and s.offset > taken[0].onset + 10 for s in states):
        return False, float("nan")
    return True, taken[0].onset - onset


def cue_holds(config: LIFConfig, seed: int) -> bool:
    """Whether a 30 ms cue ignites its assembly into a state that outlasts it by 100 ms."""
    core = LIFCore(replace(config, concepts=2), seed)
    core.run(100)
    core.run(30, (Stimulus(0, STRENGTH),))
    core.run(300)
    return any(s.concepts == (0,) and s.offset > 230 for s in core.states())


def chain_run(config: LIFConfig, gap: float, seed: int) -> dict:
    core = LIFCore(replace(config, concepts=len(LETTERS)), seed)
    result = {}
    for trial in range(1, CHECKPOINTS[-1] + 1):
        for k in CHAIN:
            core.run(100, (Stimulus(k, STRENGTH),))
            if gap:
                core.run(gap)
        core.run(REST)
        if trial in CHECKPOINTS:
            result[trial] = cue(core, 0)
    result["links"] = (core.link_strength(0, 1), core.link_strength(0, 2), core.link_strength(4, 0))
    for concept in (2, 4, 5):
        result[LETTERS[concept]] = cue(core, concept)
    return result


def main() -> None:
    full = interrupt_config()
    conditions = {
        "onset transient": full,
        "none (L03 core)": end_cell_config(),
        "feedforward inhibition only": replace(full, onset_excitation=0.0),
        "onset excitation only": replace(full, onset_inhibition=0.0),
    }
    print(f"{len(SEEDS)} seeds per condition.\n")

    print("A. B takes over from A (share), its delay in ms, and a 30 ms cue still igniting (share)")
    print("  condition                       B after A's input   delay   B while A holds   delay   cue ignites")
    for name, c in conditions.items():
        driven = parallel_map(partial(takeover, c, False), SEEDS)
        held = parallel_map(partial(takeover, c, True), SEEDS)
        ignites = parallel_map(partial(cue_holds, c), SEEDS)
        share = lambda rows: np.mean([r[0] for r in rows])
        delay = lambda rows: np.nanmean([r[1] for r in rows]) if any(r[0] for r in rows) else float("nan")
        print(f"  {name:<30}  {share(driven):17.2f}   {delay(driven):5.0f}   {share(held):15.2f}   "
              f"{delay(held):5.0f}   {np.mean(ignites):11.2f}", flush=True)

    runs = [("onset transient", g) for g in (0, 25, 50, 100, 200)]
    runs += [("none (L03 core)", g) for g in (50, 100, 200)]
    runs += [("feedforward inhibition only", 50), ("onset excitation only", 50)]
    print(f"\nB. Share of cues on A giving exactly A B C D E, by trials, and links after 20 trials (mV)")
    print("  condition                       pause " + "".join(f"{t:>7}" for t in CHECKPOINTS)
          + "     A>B   A>C   E>A")
    results = {}
    for name, gap in runs:
        rows = results[name, gap] = parallel_map(partial(chain_run, conditions[name], gap), SEEDS)
        shares = [np.mean([r[t] == "ABCDE" for r in rows]) for t in CHECKPOINTS]
        links = np.mean([r["links"] for r in rows], axis=0)
        print(f"  {name:<30} {gap:5d} " + "".join(f"{s:7.2f}" for s in shares)
              + "   " + "  ".join(f"{v:.2f}" for v in links), flush=True)

    print("\nC. What each cue gives after 20 trials with 50 ms pauses (most common sequences, out of 20)")
    rows = results["onset transient", 50]
    for key, label in ((20, "A"), ("C", "C"), ("E", "E"), ("F", "F")):
        common = Counter(r[key] or "-" for r in rows).most_common(3)
        print(f"  cue {label}: " + ", ".join(f"{s[:12]} {n}" for s, n in common))
    print("  with no pause:")
    rows = results["onset transient", 0]
    for key, label in ((20, "A"), ("C", "C")):
        common = Counter(r[key] or "-" for r in rows).most_common(3)
        print(f"  cue {label}: " + ", ".join(f"{s[:12]} {n}" for s, n in common))


if __name__ == "__main__":
    main()
