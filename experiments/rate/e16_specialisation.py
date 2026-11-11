"""Experiment 16: a persistent residual becomes a subcategory (claim C12, first half; essay §2; step 6).

Objects of the sensory layer now have kinds: each of 4 objects has 3, its latent plus an offset of its
own (`sub_spread` 0.5), so two kinds of one object are at about 0.8 from each other, above the novelty
threshold. Plain allocation therefore makes one group per object and can't tell its kinds apart.

With `allocation="specialise"` the input is matched against each group first. Only the best group
drifts, and once per presentation the residual against it counts toward a candidate residual that
points the same way. A candidate seen in 5 presentations becomes a group of its own, at the parent's
pattern plus the candidate's mean residual: a subcategory. A residual seen in nearly every presentation
the group matches (`bias_share` 0.8) is the group's own error, from a noisy first observation, and moves
the group instead.

Conditions:
  plain 0.7         the placeholder (experiments 01 to 15)
  plain 0.85        the placeholder with a novelty threshold fine enough to separate kinds directly
  specialise        residuals that persist become subcategories
  no persistence    the lesion: a residual becomes a subcategory the first time it is seen (with no bias
                    rule, which would otherwise take every residual seen once for the group's error)
  no bias rule      every persistent residual becomes a subcategory
and, as controls for spurious subcategories, the three on objects with no kinds.

One sense seeing all 64 dimensions, noise 0.3, the slow drift of experiment 12 (0.02 per presentation)
in every condition, 240 presentations of 100 steps of input and 100 without. Then 60 new observations
are tested without learning:

  groups   groups formed per object
  error    1 less the similarity of an observation to the group that matches it best
  kind     share of observations whose best group is closest to their own kind among the object's kinds
  object   share of observations whose best group is closest to their own object

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e16_specialisation.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import CognitiveSystem, Config, Stimulus, parallel_map
from proto.mesh import normalize
from proto.senses import SensoryWorld

SEEDS = range(20)
PRESENTATIONS = 240
ON, OFF = 100, 100
TESTS = 60
KEYS = ("groups", "error", "kind", "object")
NEVER = 2.0  # a bias share no candidate reaches: the bias rule is off
BASE = replace(Config(), senses=1, sense_dim=64, sense_noise=0.3, subcategories=3, pattern_lr=0.02 / ON)
CONDITIONS = {
    "plain 0.7": BASE,
    "plain 0.85": replace(BASE, novelty_threshold=0.85),
    "specialise": replace(BASE, allocation="specialise"),
    "no persistence": replace(BASE, allocation="specialise", persistent_after=1, bias_share=NEVER),
    "no bias rule": replace(BASE, allocation="specialise", bias_share=NEVER),
    "specialise, no kinds": replace(BASE, allocation="specialise", subcategories=0),
    "no persistence, no kinds": replace(BASE, allocation="specialise", persistent_after=1, bias_share=NEVER,
                                        subcategories=0),
    "no bias rule, no kinds": replace(BASE, allocation="specialise", bias_share=NEVER, subcategories=0),
}


def groups_of(system: CognitiveSystem) -> np.ndarray:
    mesh = system.mesh
    return np.array([normalize(mesh.patterns[units].mean(axis=0)) for units in mesh.groups])


def run(config: Config, seed: int) -> dict:
    system = CognitiveSystem(config, seed=seed)
    world = SensoryWorld(config, seed)
    for _ in range(PRESENTATIONS):
        system.run(ON, [Stimulus(world.sample().pattern)])
        system.run(OFF)
    patterns = groups_of(system)
    objects = world.objects
    out = {k: [] for k in KEYS if k != "groups"}
    for _ in range(TESTS):
        sample = world.sample()
        similarity = patterns @ sample.pattern
        best = patterns[int(similarity.argmax())]
        out["error"].append(1 - similarity.max())
        out["object"].append(int(np.argmax(objects.latents @ best)) == sample.object)
        if sample.kind is not None:
            out["kind"].append(int(np.argmax(objects.kinds[sample.object] @ best)) == sample.kind)
    result = {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
    result["groups"] = len(patterns) / config.objects
    return result


def summary(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows], dtype=float)
    values = values[~np.isnan(values)]
    if values.size < 2:
        return "-"
    return f"{values.mean():.3f} ± {values.std(ddof=1) / np.sqrt(values.size):.3f}"


def main() -> None:
    print(f"{len(SEEDS)} agents, {PRESENTATIONS} presentations; {BASE.objects} objects of {BASE.subcategories} kinds "
          f"(chance on kind: {1 / BASE.subcategories:.2f}).\n")
    print(f"  {'condition':<26}" + "".join(f"{k:>16}" for k in KEYS))
    for name, config in CONDITIONS.items():
        rows = parallel_map(partial(run, config), SEEDS)
        print(f"  {name:<26}" + "".join(f"{summary(rows, k):>16}" for k in KEYS), flush=True)


if __name__ == "__main__":
    main()
