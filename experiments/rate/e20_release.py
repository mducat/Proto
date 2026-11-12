"""Experiment 20: releasing a bound fact, so that recall chains and still answers backward (§9.7).

Roadmap step 8. In experiment 19, concepts over an object's copies made facts chain and a node per fact made
them answerable backward, but with both the chain was lost: by place the completed fact held recall, by
time recall moved on without settling into states. All conditions here have experiment 19's concepts and
nodes (`release_condition`):

  e19                               experiment 19's design
  content coherence                 coherence is measured on the content (copies and nodes), not on the
                                    concepts and recall groups that steer it (`content_coherence`)
  concept competition               inhibition among concepts four times as strong (`concept_inhibition`)
  settled                           both: recall should settle into one state per object
  settled, tiring nodes             and nodes tire three times faster than copies (`node_adaptation`)
  settled, recall area              and a recall group per concept, in an area of its own with a sharp
                                    competition, linked from the source's object to the target's whenever a
                                    state binds a copy in the source's area with one in the target's
                                    (`recall_area`)
  settled, recall area, undirected  the same links set both ways: the lesion of direction

Worlds, questions and measures as in experiment 19 (place, time, mixed; forward, backward, reversed, chain,
novel; perceived; nodes per fact). Means over 20 seeds with standard errors. Functional markers only
(§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e20_release.py
"""

from functools import partial

import numpy as np

from proto import parallel_map
from proto.roles import RELEASE, SOURCE, TARGET, WORLDS, RoleLearner, RoleWorld, answer, release_condition

SEEDS = range(20)
REPEATS = 10
VIEWS = 5
GAP, CUE, FREE = 400, 100, 1500
KEYS = ("forward", "backward", "reversed", "chain", "novel", "perceived", "nodes")


def perceived(learner: RoleLearner) -> list[bool]:
    """For each presentation, whether both objects of its fact were held in a state, each in its area."""
    world, unit_label = learner.world, learner.unit_labels()
    out = []
    for fact, states in zip(learner.presented, learner.perceived):
        held = set(learner.read(states, unit_label))
        out.append({(fact.source, world.area(SOURCE)), (fact.target, world.area(TARGET))} <= held)
    return out


def run(name: str, world_name: str, seed: int) -> dict:
    config = release_condition(name)
    world = RoleWorld(config, seed, WORLDS[world_name])
    learner = RoleLearner(config, world, seed, "areas")
    learner.learn_concepts(VIEWS)
    learner.learn_facts(REPEATS, GAP, seed)
    out = {k: [] for k in KEYS}
    out["perceived"] = perceived(learner)
    out["nodes"] = [len(learner.system.mesh.nodes) / len(world.facts)]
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
    for world_name in WORLDS:
        print(f"World: {world_name}")
        print(f"  {'condition':<34}" + "".join(f"{k:>14}" for k in KEYS))
        for name in RELEASE:
            rows = parallel_map(partial(run, name, world_name), SEEDS)
            print(f"  {name:<34}" + "".join(f"{cell(rows, k):>14}" for k in KEYS), flush=True)
        print()


if __name__ == "__main__":
    main()
