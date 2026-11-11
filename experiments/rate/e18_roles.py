"""Experiment 18: role binding, "A acts on B" as a source and a target (§9.7; roadmap step 8).

Six objects from the sensory layer (one sense seeing all 64 dimensions, noise 0.3, no shared parts) are
first learned alone. Then six facts, each "the source acts on the target", are each presented 10 times,
in shuffled order. The facts form one cycle: every object is the source of one fact and the target of
another, so an object must be told apart in its two roles. The world gives a fact in two formats
(`proto.roles`): place (both objects at once, the source on the left) and time (the source, a blank of
80 steps, then the target). Three worlds: place only, time only, and mixed (three facts of each).

Conditions:
  order             the roles are the order of states: a place scene is scanned from the left
                    (`scan_origin`); the fact is a successor link
  order, no origin  the lesion: attention starts a scan wherever its other sources take it
  areas             the roles are areas of input (`role_areas` = 2); the fact is a symmetric link between
                    the source's units in one area and the target's in the other
  one area          the control: the same without areas

Questions, each a cue shown for 100 steps (in the area of the role it holds in the question), then 1500
steps of free recall, without learning:
  forward    cue the source: is the target the first object that comes up (in the target's area)?
  backward   cue the target in its area: is the source the first object in the source's area? Only the
             areas design can be asked: without areas a cue says nothing about its role.
  reversed   cue the target as a source: does the source come up as its target? The system then holds
             "B acts on A" for "A acts on B". Chance is about 0.2.
  chain      after the forward answer, is the next object the target of the target's own fact? The
             target must then act in its other role.
  novel      forward, on the fact whose source was never seen alone in the source's place before the
             facts (it then has no units in the source's area).
Scan: share of place scenes whose first fixation is on the source. Means over 20 seeds with standard
errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e18_roles.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import Config, parallel_map
from proto.roles import SOURCE, TARGET, RoleLearner, RoleWorld, answer

SEEDS = range(20)
REPEATS = 10
VIEWS = 5  # observations of each object alone, per region, before the facts
GAP, CUE, FREE = 400, 100, 1500
BASE = replace(
    Config(), senses=1, sense_dim=64, sense_noise=0.3, pattern_lr=0.02 / 300, objects=6, part_pool=18,
    input_channels="two", plasticity="residual",
    # Under residual plasticity a successor link stops growing once the target is half predicted; at the
    # default rate that is too weak to recall it. And a state that ignites the content of the one before
    # (a re-ignition during one fixation) would otherwise succeed itself and pull attention back to it.
    successor_lr=0.15, successor_repeats=False,
)
CONDITIONS = {
    "order": (replace(BASE, scan_origin=1.0), "order"),
    "order, no origin": (BASE, "order"),
    "areas": (replace(BASE, role_areas=2), "areas"),
    "one area": (BASE, "areas"),
}
WORLDS = {"mixed": ("place", "time"), "place": ("place",), "time": ("time",)}
KEYS = ("forward", "backward", "reversed", "chain", "novel", "scan")


def run(condition: str, world_name: str, seed: int) -> dict:
    config, design = CONDITIONS[condition]
    world = RoleWorld(config, seed, WORLDS[world_name])
    learner = RoleLearner(config, world, seed, design)
    learner.learn_concepts(VIEWS)
    rng = np.random.default_rng((seed, 18))
    for _ in range(REPEATS):
        for i in rng.permutation(len(world.facts)):
            learner.present(world.facts[i], GAP)
    areas = config.role_areas > 1
    out = {k: [] for k in KEYS}
    for fact in world.facts:
        came = learner.ask(fact.source, SOURCE, CUE, FREE, GAP)
        forward = answer(came, world.area(TARGET)) == fact.target
        out["forward"].append(forward)
        out["chain"].append(answer(came, world.area(TARGET), 1) == world.after(fact.target))
        if fact.source == world.novel:
            out["novel"].append(forward)
        if areas:
            back = learner.ask(fact.target, TARGET, CUE, FREE, GAP)
            out["backward"].append(answer(back, world.area(SOURCE)) == fact.source)
        swapped = learner.ask(fact.target, SOURCE, CUE, FREE, GAP)
        out["reversed"].append(answer(swapped, world.area(TARGET)) == fact.source)
    out["scan"] = [look == 0 for look in learner.first_looks]
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}


def cell(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows if not np.isnan(r[key])])
    if not values.size:
        return ""
    return f"{values.mean():.2f} ± {values.std(ddof=1) / np.sqrt(values.size):.2f}"


def main() -> None:
    print(f"{len(SEEDS)} seeds, {BASE.objects} objects, facts in one cycle, each presented {REPEATS} times.\n")
    for world_name in WORLDS:
        print(f"World: {world_name}")
        print(f"  {'condition':<18}" + "".join(f"{k:>14}" for k in KEYS))
        for condition in CONDITIONS:
            rows = parallel_map(partial(run, condition, world_name), SEEDS)
            print(f"  {condition:<18}" + "".join(f"{cell(rows, k):>14}" for k in KEYS), flush=True)
        print()


if __name__ == "__main__":
    main()
