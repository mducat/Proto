"""Experiment 05: can a learned sequence branch, and can the branch be steered?

Paths A B D and A C D are trained in a given order. Then A is cued several times in
each system, with no learning. The output counts which path each cue produces.

A. Cause: did branching fail because a branch point split its drive in two?
B. Choice: which branch wins, by training ratio and by which path came last?
C. Noise: does more noise turn the choice into a real distribution?
D. Steering: can weights on the inhibitory synapses (§3) choose the branch? A weight
   above 1 suppresses a branch and a weight of 0 protects it. This is the hook that
   goal units (§4) would use. Nothing sets these weights by itself yet.
E. Limits: how does steering depend on successor gain?

Run from the project root:  python experiments/rate/e05_branching.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial

import numpy as np

from e04_chains import cue, make_system, show
from proto import parallel_map
from proto.rate import Config

SEEDS = range(20)
CUES_PER_SYSTEM = 10
A, B, C, D = 0, 1, 2, 3

# Training orders, as the middle step of each trial. All have 40 trials.
EQUAL_ENDS_C = [B, C] * 20
EQUAL_ENDS_B = [C, B] * 20
THREE_TO_ONE = [B, B, B, C] * 10
NINE_TO_ONE = ([B] * 9 + [C]) * 4


def cues_after_training(config: Config, order: list[int], weights: dict[int, float] | None, seed: int) -> list[str]:
    n = config.replication
    system, concepts = make_system(config, seed)
    for middle in order:
        show(system, concepts, [(A,), (middle,), (D,)])
    for concept, weight in (weights or {}).items():
        system.inhibition.set_weight(np.arange(concept * n, (concept + 1) * n), weight)
    return [cue(system, concepts, A) for _ in range(CUES_PER_SYSTEM)]


def run(config: Config, order: list[int], weights: dict[int, float] | None = None) -> dict:
    """Count the outcomes of all cues, and how many systems ever took both branches."""
    outcomes: Counter[str] = Counter()
    both = 0
    for results in parallel_map(partial(cues_after_training, config, order, weights), SEEDS):
        outcomes.update(results)
        both += "A B D" in results and "A C D" in results
    return {"outcomes": outcomes, "both": both}


def report(name: str, result: dict) -> None:
    total = sum(result["outcomes"].values())
    shares = ", ".join(f"'{k}' {v / total:.0%}" for k, v in result["outcomes"].most_common(3))
    print(f"  {name:<28} {shares}  (systems taking both: {result['both']}/{len(SEEDS)})")


def main() -> None:
    config = Config()
    print(f"{len(SEEDS)} systems, {CUES_PER_SYSTEM} cues each, 40 training trials\n")

    print("A. Cause: equal paths, cue on A")
    split = replace(config, relative_successors=False)
    report("relative drive", run(config, EQUAL_ENDS_C))
    report("split drive", run(split, EQUAL_ENDS_C))
    report("split drive, gain x2", run(replace(split, successor_gain=2 * config.successor_gain), EQUAL_ENDS_C))

    print("\nB. Choice")
    report("1:1, C trained last", run(config, EQUAL_ENDS_C))
    report("1:1, B trained last", run(config, EQUAL_ENDS_B))
    report("3:1 for B", run(config, THREE_TO_ONE))
    report("9:1 for B", run(config, NINE_TO_ONE))

    print("\nC. Noise")
    for noise in [0.05, 0.15]:
        noisy = replace(config, noise=noise)
        report(f"1:1, noise {noise}", run(noisy, EQUAL_ENDS_C))
        report(f"3:1, noise {noise}", run(noisy, THREE_TO_ONE))

    print("\nD. Steering, by inhibitory weight (default 1)")
    report("1:1, no weight (C wins)", run(config, EQUAL_ENDS_C))
    report("1:1, suppress C (1.5)", run(config, EQUAL_ENDS_C, {C: 1.5}))
    report("1:1, protect B (0)", run(config, EQUAL_ENDS_C, {B: 0.0}))
    report("1:1, suppress both (3)", run(config, EQUAL_ENDS_C, {B: 3.0, C: 3.0}))
    report("3:1, protect C", run(config, THREE_TO_ONE, {C: 0.0}))
    report("3:1, protect C, suppress B", run(config, THREE_TO_ONE, {B: 3.0, C: 0.0}))
    report("9:1, protect C", run(config, NINE_TO_ONE, {C: 0.0}))
    report("9:1, protect C, suppress B", run(config, NINE_TO_ONE, {B: 3.0, C: 0.0}))

    print("\nE. Limits, by successor gain: 3:1 with C protected, and 1:1 with no weight")
    for gain in [1.5, 2.0, 2.5, 3.0, 3.5]:
        tuned = replace(config, successor_gain=gain)
        report(f"gain {gain}, 3:1 protect C", run(tuned, THREE_TO_ONE, {C: 0.0}))
        report(f"gain {gain}, 1:1", run(tuned, EQUAL_ENDS_C))


if __name__ == "__main__":
    main()
