"""Experiment 12: allocation from a minimal sensory layer (essay §9.11, §9.5; roadmap step 2).

Until now an input named a concept. Here the mesh starts empty and sees only noisy observations of a few
latent objects (`proto.senses`), each through one of two senses that see different subspaces of the
latent space. The question is whether the units it forms are the objects that exist: one group of
replicas per object, or several (split by noise or by sense), or groups that mix objects.

Allocation is the placeholder rule (a novelty threshold, then drift of the matching units toward the
input). Its lesion is the drift (`pattern_lr` 0): units stay at the first observation that made them.
Drift is applied at every step of a presentation (0.02 a step), so a unit
ends a presentation close to the last observation; a slower drift (0.02 / 150 a step, about one such step
per presentation) lets it average over observations. A second control has no objects to find: every presentation is of a different object.

Each agent sees 80 presentations: an observation held for 150 steps at strength 1, then 150 steps
without input. Then 40 new observations are tested without learning.

  groups      groups of replicas formed, per object that exists
  covered     share of objects that are the best match of at least one group
  fit         a group's similarity to the latent of the object it matches best (a single sense sees at
              most 0.87 of it at `sense_dim` 48)
  recognised  share of new observations some unit matches above the novelty threshold (no allocation)
  correct     share of new observations whose best-matching group is of their object
  ignited     share of presentations during which a state held a group of the presented object

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e12_senses.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import CognitiveSystem, Config, Stimulus, parallel_map
from proto.senses import SensoryWorld

SEEDS = range(20)
PRESENTATIONS = 80
ON, OFF = 150, 150
STRENGTH = 1.0
TESTS = 40
SLOW = 0.02 / ON  # about one step of 0.02 per presentation, in place of one per step
KEYS = ("groups", "covered", "fit", "recognised", "correct", "ignited")


def group_patterns(system: CognitiveSystem) -> np.ndarray:
    """The mean pattern of each group of replicas (units allocated together)."""
    n = system.config.replication
    patterns = system.mesh.patterns
    return np.array([patterns[i:i + n].mean(axis=0) for i in range(0, len(patterns), n)])


def run(config: Config, seed: int, no_objects: bool = False) -> dict:
    if no_objects:
        config = replace(config, objects=PRESENTATIONS, part_pool=PRESENTATIONS * config.parts)
    system = CognitiveSystem(config, seed=seed)
    world = SensoryWorld(config, seed)
    shown = []
    for p in range(PRESENTATIONS):
        sample = world.sample(p if no_objects else None)
        start = system.t
        system.run(ON, [Stimulus(sample.pattern, STRENGTH)])
        system.run(OFF)
        shown.append((sample.object, start, system.t))

    groups = group_patterns(system)
    if groups.size == 0:
        return {k: np.nan for k in KEYS}
    latents = world.objects.latents
    similarity = groups @ latents.T / np.linalg.norm(groups, axis=1, keepdims=True)
    owner = similarity.argmax(axis=1)  # the object each group matches best

    tests = [world.sample() for _ in range(TESTS)]
    patterns = system.mesh.patterns
    recognised = [np.max(patterns @ t.pattern) >= config.novelty_threshold for t in tests]
    correct = [owner[np.argmax(groups @ t.pattern)] == t.object for t in tests]

    n = config.replication
    states = system.recorder.states
    ignited = [any(start <= s.onset < end and any(owner[u // n] == k for u in s.units) for s in states)
               for k, start, end in shown]
    present = len({k for k, _, _ in shown})
    return {"groups": len(groups) / present,
            "covered": len(set(owner) & {k for k, _, _ in shown}) / present,
            "fit": float(similarity.max(axis=1).mean()),
            "recognised": float(np.mean(recognised)),
            "correct": float(np.mean(correct)),
            "ignited": float(np.mean(ignited))}


def summary(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows], dtype=float)
    values = values[~np.isnan(values)]
    if values.size < 2:
        return "-"
    return f"{values.mean():.2f} ± {values.std(ddof=1) / np.sqrt(values.size):.2f}"


def table(title: str, conditions: dict) -> None:
    print(title)
    print(f"  {'condition':<26}" + "".join(f"{k:>14}" for k in KEYS))
    for name, (config, no_objects) in conditions.items():
        rows = parallel_map(partial(run, config, no_objects=no_objects), SEEDS)
        print(f"  {name:<26}" + "".join(f"{summary(rows, k):>14}" for k in KEYS), flush=True)
    print()


def main() -> None:
    base = Config()
    print(f"{len(SEEDS)} agents, {PRESENTATIONS} presentations of {ON} + {OFF} steps, "
          f"{base.objects} objects of {base.parts} parts, {base.senses} senses of {base.sense_dim} "
          f"dimensions of {base.dim}.\n")
    a = {}
    for noise in (0.0, 0.5, 1.0):
        a[f"noise {noise}"] = (replace(base, sense_noise=noise), False)
        a[f"noise {noise}, slow drift"] = (replace(base, sense_noise=noise, pattern_lr=SLOW), False)
        a[f"noise {noise}, no drift"] = (replace(base, sense_noise=noise, pattern_lr=0.0), False)
    a["noise 0.5, no objects"] = (base, True)
    table("A. Noise, with the drift, a slow drift and none (the lesion)", a)

    b = {"one sense, all 64 dims": (replace(base, senses=1, sense_dim=base.dim), False),
         "one sense, 48 dims": (replace(base, senses=1), False),
         "two senses, 48 dims": (base, False),
         "two senses, 32 dims": (replace(base, sense_dim=32), False)}
    table("B. Senses, at noise 0.5", b)

    c = {f"{k} objects": (replace(base, objects=k, part_pool=k * base.parts), False) for k in (2, 4, 8)}
    table("C. How many objects, at noise 0.5", c)


if __name__ == "__main__":
    main()
