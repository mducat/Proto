"""Experiment 21: a place scene seen through attention, so that its objects are not held at once (§9.7).

Roadmap step 8. In experiment 20, facts seen in turn chained and answered backward, but a fact seen at once
held recall: its source and target were active together for the whole presentation and locked into one
attractor. An eye doesn't see a scene of two objects at once: it fixates one, then the other. Here a place
scene in the areas design goes through attention (`role_scan`): two fixations with a blank between them,
what is fixated entering the area of its region (left: the source's, right: the target's), with a faint
view of the other region, and the identity pathway seeing the object fixated. The role then comes from
the position, the order from the fixations.

All conditions have experiment 20's settled recall (`scan_condition`):

  at once                                         experiment 20: both objects at once (the reference)
  scanned from the left                           the scan starts on the left (`scan_origin`): the order
                                                  of fixations matches the roles
  scanned from anywhere                           attention starts wherever its other sources take it:
                                                  the order says nothing about the roles
  scanned from anywhere, recall area              and experiment 20's recall area, whose links go from
                                                  the source's area to the target's, whatever the order
  scanned from anywhere, recall area, undirected  the same links set both ways: the lesion of direction

Worlds: place, and mixed (three facts by place, three by time); facts by time are shown as before. Questions
and measures as in experiment 20, with scan: the share of place scenes whose first fixation is on the
source. Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e21_scan.py
"""

from functools import partial

import numpy as np

from proto import parallel_map
from proto.roles import SCAN, SOURCE, TARGET, WORLDS, RoleLearner, RoleWorld, answer, scan_condition

SEEDS = range(20)
REPEATS = 10
VIEWS = 5
GAP, CUE, FREE = 400, 100, 1500
KEYS = ("forward", "backward", "reversed", "chain", "novel", "perceived", "scan")


def perceived(learner: RoleLearner) -> list[bool]:
    """For each presentation, whether both objects of its fact were held in a state, each in its area."""
    world, unit_label = learner.world, learner.unit_labels()
    out = []
    for fact, states in zip(learner.presented, learner.perceived):
        held = set(learner.read(states, unit_label))
        out.append({(fact.source, world.area(SOURCE)), (fact.target, world.area(TARGET))} <= held)
    return out


def run(name: str, world_name: str, seed: int) -> dict:
    config = scan_condition(name)
    world = RoleWorld(config, seed, WORLDS[world_name])
    learner = RoleLearner(config, world, seed, "areas")
    learner.learn_concepts(VIEWS)
    learner.learn_facts(REPEATS, GAP, seed)
    out = {k: [] for k in KEYS}
    out["perceived"] = perceived(learner)
    out["scan"] = [look == 0 for look in learner.first_looks]
    for fact in world.facts:
        came = learner.ask(fact.source, SOURCE, CUE, FREE, GAP)
        forward = answer(came, world.area(TARGET)) == fact.target
        out["forward"].append(forward)
        out["chain"].append(answer(came, world.area(TARGET), 1) == world.after(fact.target))
        if fact.source == world.novel:
            out["novel"].append(forward)
        back = learner.ask(fact.target, TARGET, CUE, FREE, GAP)
        out["backward"].append(answer(back, world.area(SOURCE)) == fact.source)
        swapped = learner.ask(fact.target, SOURCE, CUE, FREE, GAP)
        out["reversed"].append(answer(swapped, world.area(TARGET)) == fact.source)
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}


def cell(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows if not np.isnan(r[key])])
    if not values.size:
        return ""
    return f"{values.mean():.2f} ± {values.std(ddof=1) / np.sqrt(values.size):.2f}"


def main() -> None:
    print(f"{len(SEEDS)} seeds, each fact presented {REPEATS} times.\n")
    for world_name in ("place", "mixed"):
        print(f"World: {world_name}")
        print(f"  {'condition':<48}" + "".join(f"{k:>14}" for k in KEYS))
        for name in SCAN:
            rows = parallel_map(partial(run, name, world_name), SEEDS)
            print(f"  {name:<48}" + "".join(f"{cell(rows, k):>14}" for k in KEYS), flush=True)
        print()


if __name__ == "__main__":
    main()
