"""Experiment 23: a position register while planning on the grid of experiment 22 (§9.7, §4, §2).

Roadmap step 8. In experiment 22 nothing held where one is while thinking: the start was shown for a moment
and then faded, and recall fell into hubs made by the moves the transitions share. Here a position register
holds a drive (`position_hold`, 1.0) on the source's copy of the place one is at while the stream runs, a
working memory given by hand. With `position_update`, each state that ignites with a place in the target's
area other than the one held moves the register there: a place reached is now where one is.

All conditions are experiment 22's (`position_condition`):

  no register                        experiment 22's design, the goal held
  position held                      the start held for the whole recall, never moved
  position updated                   the register follows the places reached, the goal held
  position updated, goal not held    the same without the goal

Questions as in experiment 22: transition (cue a place and a move; with a register, the place is held after
the cue), and plan (legal, reached, chance, moves). Held: the mean activity of the units the register drives,
while it drives them, during the plans. Means over 20 seeds with standard errors. Functional markers only
(§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e23_position.py
"""

from functools import partial

import numpy as np
from e22_planning import CUE, FREE, GAP, REPEATS, VIEWS, carry_out, chance, distance, plan_moves

from proto import parallel_map
from proto.report import cell
from proto.rate.roles import GRID, POSITION, RELATION, SOURCE, TARGET, RoleLearner, RoleWorld, answer, position_condition

SEEDS = range(20)
KEYS = ("transition", "legal", "reached", "chance", "moves", "held")


def run(name: str, seed: int) -> dict:
    config, trust = position_condition(name)
    world = RoleWorld(config, seed, grid=GRID)
    learner = RoleLearner(config, world, seed, "areas")
    learner.learn_concepts(VIEWS)
    learner.learn_facts(REPEATS, GAP, seed)
    out = {k: [] for k in KEYS}
    for fact in world.facts:
        came = learner.ask(fact.source, SOURCE, CUE, 1500, GAP, also=((fact.relation, RELATION),))
        out["transition"].append(answer(came, world.area(TARGET)) == fact.target)
    system = learner.system

    def watch(record):
        if system.held is not None:
            units = np.flatnonzero(system.held[: record.activation.size] > 0)
            out["held"].append(float(record.activation[units].mean()))

    system.observers.append(watch)
    rng = np.random.default_rng((seed, 22))
    places = world.grid[0] * world.grid[1]
    for start in range(places):
        for goal in range(places):
            if distance(world, start, goal) < 2:
                continue
            moves = plan_moves(world, learner.plan(start, goal, CUE, FREE, GAP, trust))
            legal, reached, n = carry_out(world, start, goal, moves)
            out["legal"].append(legal)
            out["reached"].append(reached)
            out["chance"].append(chance(world, start, goal, len(moves), rng))
            out["moves"].append(len(moves))
    system.observers.remove(watch)
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}


def main(seeds=SEEDS) -> None:
    print(f"{len(seeds)} seeds, a grid of {GRID[0]} by {GRID[1]}, each transition presented {REPEATS} times.\n")
    print(f"  {'condition':<34}" + "".join(f"{k:>14}" for k in KEYS))
    for name in POSITION:
        rows = parallel_map(partial(run, name), seeds)
        print(f"  {name:<34}" + "".join(f"{cell(rows, k):>14}" for k in KEYS), flush=True)


if __name__ == "__main__":
    import sys

    main(range(int(sys.argv[1])) if len(sys.argv) > 1 else SEEDS)
