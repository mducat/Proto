"""Experiment 03: does the system produce a stream of states with no input at all?

The essay describes a mesh that is "always buzzing" (§3) and a stream of settlements
(§5.1). Here six unrelated concepts are imprinted and nothing else is presented. Only
tonic arousal and noise vary. A real stream should visit different concepts rather
than repeat one, so the output reports how many concepts each run reaches and how
often one state follows another of the same concept.

Run from the project root:  python experiments/rate/e03_spontaneous.py
"""

import numpy as np

from dataclasses import replace
from functools import partial

from proto import parallel_map
from proto.rate import CognitiveSystem, Config

SEEDS = range(20)
STEPS = 4000
N_CONCEPTS = 6


def run(config: Config, seed: int) -> list[int]:
    """Return which concept each successive state held."""
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, N_CONCEPTS)))
    for concept in basis.T:
        system.mesh.imprint(concept)
    system.run(STEPS, learn=False)
    return [s.units[0] // config.replication for s in system.recorder.states if s.units]


def main() -> None:
    config = Config()
    print(f"{len(SEEDS)} seeds, {STEPS} steps, {N_CONCEPTS} concepts, no input\n")
    print("  arousal   noise   states   concepts visited   same concept repeated")
    for arousal in [0.0, 0.4, 0.6, 0.8, 1.0]:
        for noise in [0.05, 0.15, 0.3]:
            sequences = parallel_map(partial(run, replace(config, arousal=arousal, noise=noise)), SEEDS)
            pairs = [(a, b) for s in sequences for a, b in zip(s, s[1:])]
            repeated = np.mean([a == b for a, b in pairs]) if pairs else float("nan")
            print(f"  {arousal:7.1f}   {noise:5.2f}   {np.mean([len(s) for s in sequences]):6.1f}"
                  f"   {np.mean([len(set(s)) for s in sequences]):16.1f}   {repeated:21.2f}")

    example = run(replace(config, arousal=0.8), 0)
    print(f"\nExample sequence at arousal 0.8, noise 0.05: {''.join('ABCDEF'[c] for c in example)}")


if __name__ == "__main__":
    main()
