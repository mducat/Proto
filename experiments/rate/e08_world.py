"""Experiment 08: can an agent use goals set by its needs to act in a small world?

The world is a hub with three arms of three places. Food is at the end of one, water at the end
of another, and nothing at the end of the third. The agent explores at random with no needs, which
builds a map (successor links between places, and links between a place and what it holds).

A. Map: what forms, by how much the agent has explored?
B. Latent learning: with a need set only after exploring, does the first plan go to the resource?
C. Controls for B.
D. Same map, other need: from each start, including a dead end, does the need choose the plan?
E. Life: needs rise with time, thinking included. How long does the agent last, against
   agents that follow the first plan or only wander, and as the world gets faster?

Seeds 100 to 119 are used here because the parameters were picked by probing on seeds 0 to 11.
A pathfinding algorithm solves this world in a few lines, so success says nothing about the
architecture being better. It shows that these mechanisms hold up in a task. Vote, retry and
action are written by hand. These are functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/rate/e08_world.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial

import numpy as np

from proto import parallel_map
from proto.worlds.agent import RESOURCES, Agent, world_config
from proto.worlds.places import PlaceWorld, hub_world

SEEDS = range(100, 120)
EXPLORE = 1000
HUB = 0
PLACE_OF = {"food": 3, "water": 6}


def make_world() -> PlaceWorld:
    return hub_world()


def block(agent: Agent, matrix: np.ndarray, first: int, second: int) -> float:
    n = agent.config.replication
    return float(matrix[np.ix_(range(first * n, (first + 1) * n), range(second * n, (second + 1) * n))].mean())


def map_run(config, moves: int, seed: int) -> tuple[int, float, float, int]:
    agent = Agent(config, make_world(), seed)
    agent.explore(moves)
    links = agent.system.mesh.links
    places = len(agent.world.places)
    merged = sum(block(agent, links, i, j) > 0.3 for i in range(places) for j in range(i + 1, places))
    known = sum(
        block(agent, agent.system.mesh.successors, i, j) > 0
        for i in agent.world.places for j in agent.world.neighbours(i)
    )
    return merged, block(agent, links, 3, places), block(agent, links, 6, places + 1), known


def pursue(agent: Agent, start: int, need: str) -> tuple[bool, int, int, str]:
    """Set one need at a start, decide, and walk the plan.

    Returns whether the resource was reached, the moves, the attempts, and the decision's outcome.
    """
    agent.place = start
    agent.needs = {resource: 0.0 for resource in RESOURCES}
    agent.needs[need] = 1.0
    decision = agent.decide()
    moves = agent.follow(decision.plan, decision.target)
    return agent.place == PLACE_OF[need], moves, len(decision.deliberation.attempts), decision.deliberation.outcome


def single_run(config, has_goals: bool, seed: int) -> tuple[bool, int, int, str]:
    """A fresh explored agent, a first need from the hub."""
    agent = Agent(config, make_world(), seed, has_goals)
    agent.explore(EXPLORE)
    return pursue(agent, HUB, "food")


def report_single(name: str, config, has_goals: bool = True) -> None:
    runs = parallel_map(partial(single_run, config, has_goals), SEEDS)
    reached = [r for r in runs if r[0]]
    moves = f"{np.mean([r[1] for r in reached]):.1f}" if reached else "-"
    attempts = f"{np.mean([r[2] for r in runs]):.1f}"
    outcomes = ", ".join(f"{k} {v}" for k, v in Counter(r[3] for r in runs).most_common())
    print(f"  {name:<34} {len(reached):2d}/{len(SEEDS)}   {moves:>5}   {attempts:>8}   {outcomes}")


def starts_run(config, seed: int) -> list[bool]:
    agent = Agent(config, make_world(), seed)
    agent.explore(EXPLORE)
    return [pursue(agent, start, need)[0] for start in (0, 2, 9) for need in RESOURCES]


def life_run(config, need_rate: float, kind: str, steps: int, seed: int) -> int:
    agent = Agent(config, make_world(), seed, has_goals=kind == "goals")
    agent.explore(EXPLORE)
    agent.needs = {resource: 0.0 for resource in RESOURCES}
    return agent.live(steps, need_rate, deliberates=kind != "wander")


def main() -> None:
    config = world_config()
    print(f"{len(SEEDS)} agents per condition. Hub 0, arms 1-2-3 (food), 4-5-6 (water), 7-8-9 (nothing).\n")

    print("A. Map, by moves explored")
    print("  moves   merged pairs   food link   water link   known steps of 18")
    for moves in [100, 300, 1000]:
        rows = parallel_map(partial(map_run, config, moves), SEEDS)
        merged, food, water, known = (np.mean(column) for column in zip(*rows))
        print(f"  {moves:5d}   {merged:12.1f}   {food:9.2f}   {water:10.2f}   {known:17.1f}")

    print(f"\nB. Latent learning: after {EXPLORE} moves with no needs, hungry at the hub (food is 3 moves away)")
    print(f"  {'condition':<34} reached  moves  attempts   outcomes")
    report_single("intact", config)

    print("\nC. Controls, same task")
    report_single("no goals: follows the first plan", config, has_goals=False)
    report_single("goals can't read the workspace", replace(config, goal_reads_state=False))
    report_single("no change of weights", replace(config, plan_distrust=0.0))
    report_single("no successor learning", replace(config, successor_lr=0.0))
    report_single("no inhibition of return", replace(config, return_inhibition=0.0))
    report_single("rare successors lose their share", replace(config, successor_share_power=1.0))

    print("\nD. Same map, other need: share reaching the resource, one agent acting in turn")
    print("  start   " + "".join(f"{r:>8}" for r in RESOURCES))
    table = np.mean(parallel_map(partial(starts_run, config), SEEDS), axis=0).reshape(3, 2)
    for start, row in zip((0, 2, 9), table):
        print(f"  {start:5d}   " + "".join(f"{value:8.2f}" for value in row))

    print("\nE. Life: 200000 steps at most, mean share lived and share of agents surviving")
    print("  steps to a fatal need   deliberates      first plan          wanders")
    for full_in in [40000, 20000, 10000, 5000]:
        cells = []
        for kind in ("goals", "first", "wander"):
            lived = np.array(parallel_map(partial(life_run, config, 1 / full_in, kind, 200_000), SEEDS))
            cells.append(f"{np.mean(lived) / 200_000:5.2f} ({np.mean(lived >= 200_000):4.2f})")
        print(f"  {full_in:21d}   " + "   ".join(f"{cell:>14}" for cell in cells))


if __name__ == "__main__":
    main()
