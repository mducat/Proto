"""Experiment 17: attention as inhibitory weights over regions, and partitioning (C14, C12; step 7).

Attention (`proto.attention`) holds one inhibitory weight per region of the input, one region per part
of the object in view, and moves by fixations of 300 steps. Three sources move the weights (§3): the
residual (unpredicted content), habit (what successor links predict next) and the vote of goals. C14
says each is needed: a source whose removal changes nothing counts against it. Each task is run intact
and with each source removed.

Objects come from the sensory layer: one sense seeing all 64 dimensions, noise 0.3, 4 objects of 3 parts.
A scene is an object's 3 parts, one per region, each a noisy observation.

  A. Residual. The mesh knows object 0, whole and by parts. After 5 fixations one region's content is
     replaced by something never seen. Share of the next 6 fixations on that region (chance 0.33).
  B. Habit. The mesh knows the parts. A scan in the order 0, 1, 2 is forced for 10 rounds, with learning,
     so that successor links form. Then, 12 times, attention starts with no history, is made to look at
     one region, and is let go: share of next fixations on the region that followed it in training (chance
     0.5: the region just looked at is tired, the other two are equal; a free scan after training would
     repeat the order by fatigue alone).
  C. Vote. A goal for one part. Share of 20 free fixations on its region (chance 0.33).
  The residual and habit act before each choice, on the scene as it is; A also reports whether the very
  first fixation after the change is on it.

  D. Partitioning (C12, second half). Objects share parts (a pool of 6 parts for 4 objects of 3). With
     `allocation="specialise"`, a view restricted to a region and matching a whole only loosely (0.5 to
     0.7) doesn't move that whole; the view is counted, and once seen in 5 fixations it becomes a part,
     recorded as part of the whole. A part already known is matched before anything is allocated, so a
     part shared by two objects should be learned once. 60 presentations, each a whole view for 300 steps
     then 3 free fixations. Then, for 60 new views of single parts:
       parts        parts of the pool with a group that matches them at 0.9 or more (of those seen)
       per part     groups at 0.9 or more per such part (1 is a part learned once)
       shared       the same, for parts shared by two objects or more
       error        1 less the similarity of a part view to the group that matches it best
     Conditions: intact; whole views only (no attention); no persistence; no reuse (a view matched only
     against its own whole's parts); and the placeholder allocation.

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e17_attention.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import CognitiveSystem, Config, Stimulus, parallel_map
from proto.attention import Attention
from proto.mesh import normalize
from proto.senses import SensoryWorld

SEEDS = range(20)
BASE = replace(Config(), senses=1, sense_dim=64, sense_noise=0.3, pattern_lr=0.02 / 300)
LESIONS = {
    "intact": {},
    "no residual": {"residual_attention": 0.0},
    "no habit": {"habit_attention": 0.0},
    "no vote": {"vote_attention": 0.0},
}


def scene(world: SensoryWorld, k: int) -> np.ndarray:
    return np.array([world.sample(k, 0, part=i).pattern for i in range(world.config.parts)])


def knowing(config: Config, seed: int, k: int = 0):
    """A system that knows object k whole and by parts, with nothing learned between them."""
    system = CognitiveSystem(config, seed=seed)
    world = SensoryWorld(config, seed)
    system.mesh.imprint(world.objects.latents[k])
    for i in range(config.parts):
        system.mesh.imprint(world.objects.view(k, i))
    return system, world


def residual_task(config: Config, seed: int) -> dict:
    system, world = knowing(config, seed)
    attention = Attention(config, config.parts, seed)
    regions = scene(world, 0)
    for _ in range(5):
        attention.fixate(system, regions, learn=False)
    changed = int(np.random.default_rng((seed, 17)).integers(config.parts))
    regions[changed] = normalize(np.random.default_rng((seed, 18)).normal(size=config.dim))
    looked = [attention.fixate(system, regions, learn=False) for _ in range(6)]
    return {"on change": float(np.mean([f == changed for f in looked])), "first": float(looked[0] == changed)}


def habit_task(config: Config, seed: int) -> dict:
    system, world = knowing(config, seed)
    attention = Attention(config, config.parts, seed)
    regions = scene(world, 0)
    for _ in range(10):
        for i in range(config.parts):
            attention.fixate(system, regions, focus=i)
    shifts = []
    for trial in range(12):  # from no history of attention, look at one region, then let attention go
        cue = trial % config.parts
        attention.reset()
        system.run(500, learn=False)  # let the last state end
        attention.fixate(system, regions, learn=False, focus=cue)
        shifts.append(attention.fixate(system, regions, learn=False) == (cue + 1) % config.parts)
    return {"in order": float(np.mean(shifts))}


def vote_task(config: Config, seed: int) -> dict:
    system, world = knowing(config, seed)
    goal = int(np.random.default_rng((seed, 19)).integers(config.parts))
    system.goals.add(world.objects.view(0, goal), 1.0)
    attention = Attention(config, config.parts, seed)
    regions = scene(world, 0)
    looked = [attention.fixate(system, regions, learn=False) for _ in range(20)]
    return {"on goal": float(np.mean([f == goal for f in looked]))}


PARTITION = replace(BASE, allocation="specialise", part_pool=6)
PARTITION_CONDITIONS = {
    "intact": (PARTITION, True),
    "whole views only": (PARTITION, False),
    "no persistence": (replace(PARTITION, persistent_after=1), True),
    "no reuse": (replace(PARTITION, reuse_parts=False), True),
    "placeholder": (replace(PARTITION, allocation="threshold"), True),
}


def partition_task(config: Config, attends: bool, seed: int) -> dict:
    system = CognitiveSystem(config, seed=seed)
    world = SensoryWorld(config, seed)
    attention = Attention(config, config.parts, seed)
    rng = np.random.default_rng((seed, 20))
    for _ in range(60):
        k = int(rng.integers(config.objects))
        system.mesh.presentation_over()
        system.run(300, [Stimulus(world.sample(k, 0).pattern)])
        if attends:
            regions = scene(world, k)
            for _ in range(config.parts):
                attention.fixate(system, regions)
        system.run(100)
    mesh = system.mesh
    groups = np.array([mesh.group_pattern(g) for g in range(len(mesh.groups))])
    objects = world.objects
    used = sorted({int(p) for m in objects.members for p in m})
    owners = {p: sum(p in m for m in objects.members) for p in used}
    close = {p: int(np.sum(groups @ objects.parts[p] >= 0.9)) for p in used}
    found = [p for p in used if close[p]]
    shared = [p for p in found if owners[p] > 1]
    errors = []
    for _ in range(60):
        k = int(rng.integers(config.objects))
        view = world.sample(k, 0, part=int(rng.integers(config.parts))).pattern
        errors.append(1 - float((groups @ view).max()))
    return {"parts": len(found) / len(used),
            "per part": float(np.mean([close[p] for p in found])) if found else np.nan,
            "shared": float(np.mean([close[p] for p in shared])) if shared else np.nan,
            "error": float(np.mean(errors))}


def task(probe, name: str, config: Config, seed: int) -> dict:
    return probe(config, seed)


def summary(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows], dtype=float)
    values = values[~np.isnan(values)]
    if values.size < 2:
        return "-"
    return f"{values.mean():.2f} ± {values.std(ddof=1) / np.sqrt(values.size):.2f}"


def main() -> None:
    print(f"{len(SEEDS)} seeds; one sense, noise {BASE.sense_noise}, objects of {BASE.parts} parts, "
          f"fixations of {BASE.fixation_steps} steps.\n")
    tasks = [("A. Residual: a region changes to something new", residual_task, ["on change", "first"]),
             ("B. Habit: a learned scan order", habit_task, ["in order"]),
             ("C. Vote: a goal for one part", vote_task, ["on goal"])]
    for title, probe, keys in tasks:
        print(title)
        print(f"  {'condition':<14}" + "".join(f"{k:>14}" for k in keys))
        for name, lesion in LESIONS.items():
            rows = parallel_map(partial(probe, replace(BASE, **lesion)), SEEDS)
            print(f"  {name:<14}" + "".join(f"{summary(rows, k):>14}" for k in keys), flush=True)
        print()
    keys = ["parts", "per part", "shared", "error"]
    print("D. Partitioning, objects sharing parts")
    print(f"  {'condition':<18}" + "".join(f"{k:>14}" for k in keys))
    for name, (config, attends) in PARTITION_CONDITIONS.items():
        rows = parallel_map(partial(partition_task, config, attends), SEEDS)
        print(f"  {name:<18}" + "".join(f"{summary(rows, k):>14}" for k in keys), flush=True)


if __name__ == "__main__":
    main()
