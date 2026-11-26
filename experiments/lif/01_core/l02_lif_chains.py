"""Experiment L02: can a spiking core learn a chain by STDP alone, as experiment 04 does with its successor rule?

Six concepts, A to F. A B C D E is shown in order, each for 100 ms at 25 mV, then 400 ms of silence;
F is never shown. Links between assemblies start at zero and change only by spike-timing-dependent
plasticity, with nothing that knows about states, their order or a time window between them. Recall
is a 30 ms cue with learning off, and the sequence read is the order in which assemblies become the
most active one (above 20 Hz).

A. Learning: after how many trials does a cue on A unroll A B C D E?
B. Specificity: cues on C, E and the untrained F.
C. Controls: no STDP, a shuffled order on every trial, and links as fast as other excitation
   (20 ms instead of 100), which removes what carries a state into the next.

The weights were picked on seeds 0 to 3. These results use seeds 1000 to 1019. Functional markers
only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l02_lif_chains.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig, LIFCore, Stimulus

SEEDS = range(1000, 1020)
LETTERS = "ABCDEF"
CHAIN = (0, 1, 2, 3, 4)
CHECKPOINTS = (1, 2, 5, 10, 20)
STRENGTH = 25.0


def dominant(core: LIFCore, start: float, end: float, replica: int = 0) -> str:
    """The order in which assemblies become the most active one, above the active rate."""
    _, rates = core.rates(start, end, replica)
    order: list[int] = []
    for column in rates.T:
        if column.max() >= core.config.active_rate:
            k = int(column.argmax())
            if not order or order[-1] != k:
                order.append(k)
    return "".join(LETTERS[k] for k in order)


def overlap(core: LIFCore, start: float, end: float) -> float:
    """Share of the active time with two assemblies or more above the active rate."""
    _, rates = core.rates(start, end)
    active = (rates >= core.config.active_rate).sum(axis=0)
    return float((active >= 2).sum() / max(1, (active >= 1).sum()))


def cue(core: LIFCore, concept: int) -> tuple[str, float]:
    core.set_learning(False)
    core.run(500)
    start = core.t
    core.run(30, (Stimulus(concept, STRENGTH),))
    core.run(1500)
    core.set_learning(True)
    return dominant(core, start, core.t), overlap(core, start, core.t)


def train(core: LIFCore, order) -> None:
    for k in order:
        core.run(100, (Stimulus(int(k), STRENGTH),))
    core.run(400)


def learning_run(config: LIFConfig, shuffled: bool, seed: int) -> dict:
    """Train for 20 trials, cueing A at each checkpoint, then test the other cues."""
    core = LIFCore(replace(config, concepts=len(LETTERS)), seed)
    order_rng = np.random.default_rng(seed)
    result = {}
    for trial in range(1, CHECKPOINTS[-1] + 1):
        train(core, order_rng.permutation(CHAIN) if shuffled else CHAIN)
        if trial in CHECKPOINTS:
            result[trial] = cue(core, 0)
    result["links"] = (core.link_strength(0, 1), core.link_strength(1, 0), core.link_strength(0, 2),
                       core.link_strength(0, 5))
    for concept in (2, 4, 5):
        result[LETTERS[concept]] = cue(core, concept)
    return result


def main() -> None:
    config = LIFConfig()
    print(f"{len(SEEDS)} seeds per condition.\n")
    conditions = [
        ("intact", config, False),
        ("no STDP", replace(config, stdp_plus=0.0), False),
        ("shuffled order", config, True),
        ("fast links (20 ms)", replace(config, tau_link=config.tau_exc), False),
    ]
    results = {name: parallel_map(partial(learning_run, c, shuffled), SEEDS) for name, c, shuffled in conditions}

    print("A. Share of cues on A giving exactly A B C D E, by trials of training")
    print("  condition             " + "".join(f"{t:>7}" for t in CHECKPOINTS) + "   overlap at 20")
    for name, rows in results.items():
        shares = [np.mean([r[t][0] == "ABCDE" for r in rows]) for t in CHECKPOINTS]
        print(f"  {name:<21} " + "".join(f"{s:7.2f}" for s in shares)
              + f"   {np.mean([r[20][1] for r in rows]):13.2f}")

    print("\n  Mean link strength after 20 trials (mV, at most "
          f"{config.link_max}):  A>B  B>A  A>C  A>F")
    for name, rows in results.items():
        links = np.mean([r["links"] for r in rows], axis=0)
        print(f"  {name:<21} " + "  ".join(f"{v:.2f}" for v in links))

    print("\nB. What each cue gives after 20 trials (most common sequences, out of 20)")
    for name, rows in results.items():
        cells = []
        for key, label in ((20, "A"), ("C", "C"), ("E", "E"), ("F", "F")):
            common = Counter(r[key][0] or "-" for r in rows).most_common(3)
            cells.append(f"cue {label}: " + ", ".join(f"{s} {n}" for s, n in common))
        print(f"  {name}")
        for cell in cells:
            print(f"    {cell}")


if __name__ == "__main__":
    main()
