"""Experiment 19: a hierarchy for role binding, concepts over the copies and nodes over the facts (§9.7).

Roadmap step 8, "both at once". Experiment 18's areas design gives an object one group of units per area
(its copies), so a fact can be asked both ways but a target never acts in turn. Two levels are added above
the copies:

  level 1, concepts   an identity pathway (`concept_area`) encodes an object the same way whatever its role.
                      Its groups are the concepts, linked to the object's copies when the object is seen
                      alone. The pathway sees one object at a time, has its own inhibition, learns at its own
                      surprise, and a concept drives its copies only in thought (no input, recalling).
  level 2, nodes      a state, with the one just before it, that binds copies no node binds yet allocates a
                      node (`conjunction_nodes`): units with no pattern, linked at once to those copies, and
                      not changed after. In thought a node doubles its drive (`node_gain`).

Conditions, all with areas (`role_areas` = 2) and the settings of experiment 18:
  flat                    neither level: experiment 18's areas design (with room for five groups in the
                          workspace)
  concepts                level 1 only: the lesion of the nodes
  nodes                   level 2 only: the lesion of the concepts
  concepts and nodes      both levels
  both, area inhibition   both, with nodes at gain 1, and each area of input, the concepts and the nodes
                          inhibited by their own activity and half of the others' (`area_inhibition`)

Worlds: experiment 18's cycle of six facts by place, by time, and mixed; and a crossed world (by place):
three sources, two relations and three targets, source i under relation j acting on target (i + j) mod 3,
so that only the source and the relation together tell the target.

Questions as in experiment 18 (a cue of 100 steps, 1500 of free recall, no learning): forward, backward,
reversed, chain, novel. In the crossed world: crossed (cue the source and the relation at once: is the
target the first object in the target's area?) and any (cue the source alone: is the first target one of
its two). Perceived: share of presentations in which every object of the fact was held in a state.
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e19_hierarchy.py
"""

from functools import partial

import numpy as np

from proto import parallel_map
from proto.roles import (HIERARCHY, RELATION, SOURCE, TARGET, WORLDS, RoleLearner, RoleWorld, answer,
                         hierarchy_condition)

SEEDS = range(20)
REPEATS = 10
VIEWS = 5
GAP, CUE, FREE = 400, 100, 1500
CYCLE_KEYS = ("forward", "backward", "reversed", "chain", "novel", "perceived", "nodes")
CROSSED_KEYS = ("crossed", "any", "perceived", "nodes")


def perceived(learner: RoleLearner) -> list[bool]:
    """For each presentation, whether every object of its fact was held in a state, in its area."""
    world, out = learner.world, []
    unit_label = learner.unit_labels()
    order = [f for f in learner.presented]
    for fact, states in zip(order, learner.perceived):
        held = set(learner.read(states, unit_label))
        wanted = {(fact.source, world.area(SOURCE)), (fact.target, world.area(TARGET))}
        if fact.relation is not None:
            wanted.add((fact.relation, world.area(RELATION)))
        out.append(wanted <= held)
    return out


def run(name: str, world_name: str, seed: int) -> dict:
    crossed = world_name == "crossed"
    config = hierarchy_condition(name, crossed)
    world = RoleWorld(config, seed, ("place",) if crossed else WORLDS[world_name], crossed=crossed)
    learner = RoleLearner(config, world, seed, "areas")
    learner.learn_concepts(VIEWS)
    learner.learn_facts(REPEATS, GAP, seed)
    out = {k: [] for k in CROSSED_KEYS + CYCLE_KEYS}
    out["perceived"] = perceived(learner)
    out["nodes"] = [len(learner.system.mesh.nodes) / len(world.facts)]
    for fact in world.facts:
        if crossed:
            came = learner.ask(fact.source, SOURCE, CUE, FREE, GAP, also=((fact.relation, RELATION),))
            out["crossed"].append(answer(came, world.area(TARGET)) == fact.target)
            came = learner.ask(fact.source, SOURCE, CUE, FREE, GAP)
            targets = {f.target for f in world.facts if f.source == fact.source}
            out["any"].append(answer(came, world.area(TARGET)) in targets)
            continue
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
    for world_name in (*WORLDS, "crossed"):
        keys = CROSSED_KEYS if world_name == "crossed" else CYCLE_KEYS
        print(f"World: {world_name}")
        print(f"  {'condition':<24}" + "".join(f"{k:>14}" for k in keys))
        for name in HIERARCHY:
            rows = parallel_map(partial(run, name, world_name), SEEDS)
            print(f"  {name:<24}" + "".join(f"{cell(rows, k):>14}" for k in keys), flush=True)
        print()


if __name__ == "__main__":
    main()
