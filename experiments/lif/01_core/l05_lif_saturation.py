"""Experiment L05: assemblies with saturating recurrence, which hold states at low rates.

In L03 and L04 a held state fires at 240 to 330 Hz, and only onset transients of 120 and 240 mV can
displace it. Making synapses conductance-based doesn't change that: in a LIF neuron the rate of a
held state is set by how strong recurrence is against the refractory period. Here each spike opens a
share of its neuron's free recurrent synapses, which close slowly, as NMDA synapses do (Wang 1999).
Recurrent input then tops out instead of growing with the rate.

End cells were tuned again for the lower rates (`saturating_config`), and they now adapt, so that each
bursts once when its state ends instead of again at the next input.

A. Rates and holding after a 30 ms cue, against the L04 core.
B. Takeover: B arrives just as A's input ends, or while A holds alone, with onset transients of
   several sizes. The L04 core needs 120 and 240 mV.
C. Chains: A B C D E, 100 ms each, with pauses of 0 to 200 ms, then 800 ms of silence; cue on A by
   trials. Controls at 50 ms: end cells that don't adapt, links up to 0.8 mV as in L03 and L04, no
   onset transient, and no STDP.
D. Specificity after 20 trials with 50 ms pauses: cues on C, E and the untrained F.

Agents are run as replicas of one network (`LIFCore(..., replicas=n)`), which is much faster than one
network each: 4 networks of 5 replicas make the 20 agents of a condition. A cue stops once every
replica has been silent for 300 ms. The parameters were picked on networks with seeds 0 and 1; these
results use networks with seeds 1000 to 1003. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l05_lif_saturation.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial

import numpy as np

from l02_lif_chains import dominant
from proto import parallel_map
from proto.lif import LIFConfig, LIFCore, Stimulus, interrupt_config, saturating_config

SEEDS = range(1000, 1004)
REPLICAS = 5
CHECKPOINTS = (1, 2, 5, 10, 20)

LETTERS = "ABCDEF"
CHAIN = (0, 1, 2, 3, 4)
STRENGTH = 25.0
REST = 800  # ms of silence after each trial
CUE_MAX = 2000  # ms a cue may run
QUIET = 300  # ms of silence in every replica that ends a cue


def silent(core: LIFCore, since: float) -> bool:
    return all(core.rates(since, core.t, r)[1].max(initial=0) < core.config.active_rate for r in range(core.replicas))


def cue(core: LIFCore, concept: int) -> list[str]:
    """Cue one concept with learning off, and read the order of states in each replica."""
    core.set_learning(False)
    core.run(600)
    start = core.t
    core.run(30, (Stimulus(concept, STRENGTH),))
    while core.t - start < CUE_MAX and not (core.t - start > QUIET + 30 and silent(core, core.t - QUIET)):
        core.run(100)
    core.set_learning(True)
    return [dominant(core, start, core.t, r) for r in range(core.replicas)]


def train(core: LIFCore, gap: float) -> None:
    for k in CHAIN:
        core.run(100, (Stimulus(k, STRENGTH),))
        if gap:
            core.run(gap)
    core.run(REST)


def chain_batch(config: LIFConfig, gap: float, checkpoints: tuple[int, ...], replicas: int, seed: int) -> list[dict]:
    """Train replicas on A B C D E; cue A at each checkpoint, then C, E and the untrained F."""
    core = LIFCore(replace(config, concepts=len(LETTERS)), seed, replicas)
    results = [{} for _ in range(replicas)]
    for trial in range(1, checkpoints[-1] + 1):
        train(core, gap)
        if trial in checkpoints:
            for r, sequence in enumerate(cue(core, 0)):
                results[r][trial] = sequence
    for r in range(replicas):
        results[r]["links"] = tuple(core.link_strength(a, b, r) for a, b in ((0, 1), (1, 0), (0, 2), (4, 0)))
    for concept in (2, 4, 5):
        for r, sequence in enumerate(cue(core, concept)):
            results[r][LETTERS[concept]] = sequence
    return results


def holding_batch(config: LIFConfig, replicas: int, seed: int) -> np.ndarray:
    """Per replica: rate while driven and while holding (Hz), how long it holds after a 30 ms pulse
    (ms), and its end cells' rate during and after the state (Hz)."""
    core = LIFCore(replace(config, concepts=2), seed, replicas)
    core.run(100)
    core.run(30, (Stimulus(0, STRENGTH),))
    core.run(800)
    rows = []
    for r in range(replicas):
        states = [s for s in core.states(100, core.t, r) if 0 in s.concepts]
        _, rates = core.rates(100, core.t, r)
        if not states:
            rows.append((rates[0][:6].mean(), 0, 0, np.nan, np.nan))
            continue
        offset = states[-1].offset
        held = rates[0][int(60 / config.rate_bin):int((offset - 120) / config.rate_bin)].mean()
        during = core.end_rates(140, max(141.0, offset - 10), r)[0] if config.per_end else np.nan
        after = core.end_rates(offset, offset + 60, r)[0] if config.per_end else np.nan
        rows.append((rates[0][:6].mean(), held, offset - 130, during, after))
    return np.array(rows, dtype=float)


def takeover_batch(config: LIFConfig, held: bool, replicas: int, seed: int) -> list[tuple[bool, float]]:
    """Per replica: whether B replaces A, and how many ms after B's onset its state starts (see L04)."""
    core = LIFCore(replace(config, concepts=3), seed, replicas)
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
    rows = []
    for r in range(replicas):
        states = core.states(onset - 20, core.t, r)
        taken = [s for s in states if s.concepts == (1,) and s.offset - s.onset > 80]
        if not taken or any(0 in s.concepts and s.offset > taken[0].onset + 10 for s in states):
            rows.append((False, np.nan))
        else:
            rows.append((True, taken[0].onset - onset))
    return rows


def pooled(function, *args) -> list:
    """Run a batch function on every network seed in parallel, and join the replicas' results."""
    batches = parallel_map(partial(function, *args, REPLICAS), SEEDS)
    return [row for batch in batches for row in batch]


def main() -> None:
    sat, old = saturating_config(), interrupt_config()
    print(f"{len(SEEDS) * REPLICAS} agents per condition ({len(SEEDS)} networks of {REPLICAS} replicas).\n")

    print("A. After a 30 ms cue (end cells: rate during the state and in the 60 ms after it)")
    print("  core                          first 30 ms (Hz)   holding (Hz)   held (ms)   ends during   ends after")
    for name, c in (("saturating", sat), ("L04 core", old), ("saturating, no onset transient",
                                                                  replace(sat, onset_inhibition=0.0, onset_excitation=0.0))):
        m = np.nanmean(np.vstack(pooled(holding_batch, c)), axis=0)
        print(f"  {name:<30} {m[0]:16.0f}   {m[1]:12.0f}   {m[2]:9.0f}   {m[3]:11.1f}   {m[4]:10.1f}", flush=True)

    print("\nB. B takes over from A (share, and delay in ms), and a 30 ms cue still holding (share)")
    print("  condition                              after A's input        while A holds")
    takeovers = [("saturating, onset 40/80 mV", sat)]
    takeovers += [(f"saturating, onset {i:g}/{e:g} mV", replace(sat, onset_inhibition=i, onset_excitation=e))
                  for i, e in ((20.0, 40.0), (10.0, 20.0), (0.0, 0.0))]
    takeovers += [("L04 core, onset 40/80 mV", replace(old, onset_inhibition=40.0, onset_excitation=80.0)),
                  ("L04 core, onset 120/240 mV", old)]
    for name, c in takeovers:
        cells = []
        for held in (False, True):
            rows = pooled(takeover_batch, c, held)
            share = np.mean([r[0] for r in rows])
            delay = np.nanmean([r[1] for r in rows]) if share else float("nan")
            cells.append(f"{share:5.2f} ({delay:3.0f} ms)")
        print(f"  {name:<36} {cells[0]:>17}   {cells[1]:>17}", flush=True)

    runs = [("saturating", sat, g) for g in (0, 25, 50, 100, 200)]
    runs += [("end cells don't adapt", replace(sat, end_adaptation=0.0), 50),
             ("links up to 0.8 mV", replace(sat, link_max=0.8), 50),
             ("no onset transient", replace(sat, onset_inhibition=0.0, onset_excitation=0.0), 50),
             ("no STDP", replace(sat, stdp_plus=0.0), 50)]
    print("\nC. Share of cues on A giving exactly A B C D E, by trials, and links after 20 trials (mV)")
    print("  condition                pause " + "".join(f"{t:>7}" for t in CHECKPOINTS) + "     A>B   B>A   A>C   E>A")
    results = {}
    for name, c, gap in runs:
        rows = results[name, gap] = pooled(chain_batch, c, gap, CHECKPOINTS)
        shares = [np.mean([r[t] == "ABCDE" for r in rows]) for t in CHECKPOINTS]
        links = np.mean([r["links"] for r in rows], axis=0)
        print(f"  {name:<23} {gap:5d} " + "".join(f"{s:7.2f}" for s in shares)
              + "   " + "  ".join(f"{v:.2f}" for v in links), flush=True)

    print("\nD. What each cue gives after 20 trials (most common sequences, out of 20)")
    for name, gap in (("saturating", 50), ("saturating", 0), ("end cells don't adapt", 50)):
        print(f"  {name}, {gap} ms pauses")
        for key, label in ((20, "A"), ("C", "C"), ("E", "E"), ("F", "F")):
            common = Counter(r[key] or "-" for r in results[name, gap]).most_common(3)
            print(f"    cue {label}: " + ", ".join(f"{s[:12]} {n}" for s, n in common))


if __name__ == "__main__":
    main()
