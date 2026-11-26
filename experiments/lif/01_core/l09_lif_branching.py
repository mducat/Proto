"""Experiment L09: branching between learned successors, on the competitive core (as experiment 05).

Paths A B D and A C D are trained for 40 trials, in a ratio (1:1, 3:1 or 9:1, with C's path last in
each block), 100 ms per step and 50 ms between steps, then 800 ms of silence. A is then cued 10 times
in each agent with learning off, 1.5 s apart, and the path read is the order in which assemblies
become the most active one.

A. Habit by frequency: share of cues taking B, and share of agents that took both paths, under L06's
   STDP (each pairing moves a link by 3% of its maximum) and an STDP six times slower (0.5%).
B. Steering by inhibitory weights (§3), under the slower STDP: suppressing an assembly (weight above 1)
   or protecting it (weight 0).
C. Chains A B C D E under the slower STDP, as in L06, with 50 and 200 ms pauses.

The slower rate was picked on one network of 8 replicas (seed 0); results use 4 networks (seeds 1000
to 1003) of 5 replicas. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l09_lif_branching.py
"""

from collections import Counter
from dataclasses import replace

import numpy as np

from l05_lif_saturation import REPLICAS, SEEDS, chain_batch, pooled
from proto.lif import LIFConfig, LIFCore, Stimulus, competitive_config

LETTERS = "ABCD"
SLOW = 0.005


def order(core: LIFCore, start: float, replica: int) -> str:
    _, rates = core.rates(start, core.t, replica)
    sequence: list[int] = []
    for column in rates.T:
        if column.max() >= core.config.active_rate:
            k = int(column.argmax())
            if not sequence or sequence[-1] != k:
                sequence.append(k)
    return "".join(LETTERS[k] for k in sequence)


def branch_batch(config: LIFConfig, ratio: int, weights: tuple, replicas: int, seed: int) -> list[dict]:
    core = LIFCore(replace(config, concepts=4), seed, replicas)
    block = [1] * ratio + [2]
    for middle in (block * 40)[:40]:
        for k in (0, middle, 3):
            core.run(100, (Stimulus(k, 25.0),))
            core.run(50)
        core.run(800)
    core.set_learning(False)
    for concept, weight in weights:
        core.set_inhibitory_weight(concept, weight)
    reads = [[] for _ in range(replicas)]
    for _ in range(10):
        core.run(1500)
        start = core.t
        core.run(30, (Stimulus(0, 25.0),))
        core.run(1200)
        for r in range(replicas):
            reads[r].append(order(core, start, r))
    return [{"reads": reads[r], "A>B": core.link_strength(0, 1, r), "A>C": core.link_strength(0, 2, r)}
            for r in range(replicas)]


def describe(rows: list[dict]) -> str:
    shares = [np.mean([s.startswith("AB") for s in r["reads"]]) for r in rows]
    mixed = np.mean([0 < s < 1 for s in shares])
    exact = np.mean([s in ("ABD", "ACD") for r in rows for s in r["reads"]])
    links = (np.mean([r["A>B"] for r in rows]), np.mean([r["A>C"] for r in rows]))
    common = Counter(s[:6] for r in rows for s in r["reads"]).most_common(3)
    return (f"{np.mean(shares):7.2f} {mixed:7.2f} {exact:7.2f}   {links[0]:.2f}  {links[1]:.2f}   "
            + ", ".join(f"{s} {n}" for s, n in common))


def main() -> None:
    fast, slow = competitive_config(), replace(competitive_config(), stdp_plus=SLOW)
    print(f"{len(SEEDS) * REPLICAS} agents per condition ({len(SEEDS)} networks of {REPLICAS} replicas), "
          "10 cues each.\n")
    header = "  takes B   mixed   clean    A>B   A>C    most common (out of 200 cues)"

    print("A. Habit by frequency (B's path is the frequent one)")
    print("  STDP          ratio " + header)
    for name, c in (("L06 (3%)", fast), ("slower (0.5%)", slow)):
        for ratio in (1, 3, 9):
            print(f"  {name:<13} {ratio:3d}:1 " + describe(pooled(branch_batch, c, ratio, ())), flush=True)

    print("\nB. Steering by inhibitory weights, slower STDP (B is assembly 1, C is 2)")
    print("  condition                     " + header)
    for name, ratio, weights in (("1:1, C suppressed (2.0)", 1, ((2, 2.0),)),
                                 ("1:1, B protected (0)", 1, ((1, 0.0),)),
                                 ("3:1, C protected (0)", 3, ((2, 0.0),)),
                                 ("9:1, C protected (0)", 9, ((2, 0.0),)),
                                 ("9:1, B suppressed (3.0)", 9, ((1, 3.0),))):
        print(f"  {name:<29} " + describe(pooled(branch_batch, slow, ratio, weights)), flush=True)

    print("\nC. Chains A B C D E under the slower STDP: share exact by trials")
    print("  pause       2      5     10     20")
    for gap in (50, 200):
        rows = pooled(chain_batch, slow, gap, (2, 5, 10, 20))
        print(f"  {gap:5d} " + "".join(f"{np.mean([r[t] == 'ABCDE' for r in rows]):7.2f}" for t in (2, 5, 10, 20)),
              flush=True)


if __name__ == "__main__":
    main()
