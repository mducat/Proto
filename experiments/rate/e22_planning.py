"""Experiment 22: planning moves toward a goal on a grid, from transitions learned apart (§9.7, §4).

Roadmap step 8. Experiments 18 to 21 asked the system to recall a cycle of facts in order, which tests
that an object can act in its other role but not that the system can use what it knows. Here the facts are
transitions of a small world: six places on a grid of 2 by 3, and four moves (up, down, left, right). A
transition is lived in turn, as an agent lives it: where it is (the source's area), the move (a third area,
the relation's), where it arrives (the target's area). Each of the 14 transitions is presented 10 times,
apart and in shuffled order, so no path of two steps or more was ever lived as a sequence.

All conditions have experiment 20's settled recall and a node over the three states of a transition
(`conjunction_states` 4; `planning_condition`):

  concepts and nodes   the design
  goal not held        the goal is not held while thinking
  no nodes             the lesion of the nodes: only pairwise links bind a transition
  no concepts          the lesion of the concepts: a place where one arrives isn't the place one leaves

Questions, without learning:
  transition   cue a place (source's area) and a move (relation's area) at once: is the place it leads to
               the first in the target's area?
  plan         for every ordered pair of places two steps or more apart: cue the start for 100 steps, then
               let the stream run for 3000 steps with the goal held as trust (the inhibitory weight of its
               copy in the target's area and of its concept at 0.5, §3). The plan is the moves in the order
               they come up (repeats in a row merged). It is carried out on the grid from the start:
                 legal    share of plans whose moves stay on the grid, up to the goal or the end
                 reached  share of plans that reach the goal
                 chance   share of random walks of the same number of moves that reach the goal
                 steps    moves of a reaching plan, over the shortest path
                 moves    moves in a plan
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e22_planning.py
"""

from functools import partial

import numpy as np

from proto import parallel_map
from proto.roles import (GRID, PLANNING, RELATION, SOURCE, TARGET, RoleLearner, RoleWorld, answer,
                         planning_condition)

SEEDS = range(20)
REPEATS = 10
VIEWS = 5
GAP, CUE, FREE = 400, 100, 3000
KEYS = ("transition", "legal", "reached", "chance", "steps", "moves")


def distance(world: RoleWorld, a: int, b: int) -> int:
    cols = world.grid[1]
    return abs(a // cols - b // cols) + abs(a % cols - b % cols)


def carry_out(world: RoleWorld, start: int, goal: int, moves: list[int]) -> tuple[bool, bool, int]:
    """Legal (every move stays on the grid until the goal or the end), reached, and moves to the goal."""
    place = start
    for i, move in enumerate(moves):
        place = world.move(place, move)
        if place is None:
            return False, False, i
        if place == goal:
            return True, True, i + 1
    return True, False, len(moves)


def chance(world: RoleWorld, start: int, goal: int, n: int, rng: np.random.Generator, walks: int = 200) -> float:
    """Share of random walks of n legal moves that reach the goal."""
    if n == 0:
        return 0.0
    hits = 0
    for _ in range(walks):
        place = start
        for _ in range(n):
            place = rng.choice([f.target for f in world.facts if f.source == place])
            if place == goal:
                hits += 1
                break
    return hits / walks


def plan_moves(world: RoleWorld, states: list[list[tuple[int, int]]]) -> list[int]:
    """The moves of a stream of states, in the order they come up, repeats in a row merged."""
    moves = []
    for labels in states:
        for k, area in labels:
            if area == world.area(RELATION) and k in world.relations and (not moves or moves[-1] != k):
                moves.append(k)
    return moves


def run(name: str, seed: int) -> dict:
    config, trust = planning_condition(name)
    world = RoleWorld(config, seed, grid=GRID)
    learner = RoleLearner(config, world, seed, "areas")
    learner.learn_concepts(VIEWS)
    learner.learn_facts(REPEATS, GAP, seed)
    out = {k: [] for k in KEYS}
    for fact in world.facts:
        came = learner.ask(fact.source, SOURCE, CUE, 1500, GAP, also=((fact.relation, RELATION),))
        out["transition"].append(answer(came, world.area(TARGET)) == fact.target)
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
            if reached:
                out["steps"].append(n / distance(world, start, goal))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}


def cell(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows if not np.isnan(r[key])])
    if not values.size:
        return ""
    if values.size == 1:
        return f"{values.mean():.2f}"
    return f"{values.mean():.2f} ± {values.std(ddof=1) / np.sqrt(values.size):.2f}"


def main(seeds=SEEDS) -> None:
    print(f"{len(seeds)} seeds, a grid of {GRID[0]} by {GRID[1]}, each transition presented {REPEATS} times.\n")
    print(f"  {'condition':<22}" + "".join(f"{k:>14}" for k in KEYS))
    for name in PLANNING:
        rows = parallel_map(partial(run, name), seeds)
        print(f"  {name:<22}" + "".join(f"{cell(rows, k):>14}" for k in KEYS), flush=True)


if __name__ == "__main__":
    import sys

    main(range(int(sys.argv[1])) if len(sys.argv) > 1 else SEEDS)
