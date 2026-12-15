"""Experiment 10: does deliberation hold up in a larger world that changes?

19 places: a corridor 0 to 7 with food at 7, a branch to water at 10, a dead end at 13, and a longer
second route to the food from place 2 through 14 to 18.

    10 - 9 - 8 - 0 - 1 - 2 - 3 - 4 - 5 - 6 - 7 (food)
                         |\\                  |
                  13-12-11 14 - 15 - 16 - 17 - 18

A. Reaching: from far starts, by how much the agent has explored, and with faster forgetting of links.
B. Life: is wandering still enough in a world this size? Controls remove each rule added for it.
C. Cut path: a path on the short route is cut after exploring. Can the agent go round?
D. Moved resource: water moves after exploring. Control: an agent that doesn't learn from failure.
E. Danger: place 5, on the short route, harms the agent. Can it take the long way, and does the
   strength of its aversion matter over a life? Control: plans that are always thought through.

The rules were traced and picked on seeds 0 to 11, with seeds 300 to 319, 400 to 419 and 500 to 519
showing what was wrong (see docs/experiments/rate/e10_complex_world.md). Seeds 600 to 619 are new. Forgetting a failed path or a
missing resource, voting against danger, pausing after a decision that led nowhere, and goals that
only listen after the state a plan starts from are rules written by hand, like the vote and the retry. A pathfinding algorithm solves this world too. These are functional markers
only (§9.3, §9.4).

Each agent explores once per map, and all conditions on that map start from a copy, since exploring
takes far longer than any condition (230 s against at most 35 s).

Run from the project root:  python experiments/rate/e10_complex_world.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import parallel_map
from proto.rate.agent import RESOURCES, Agent, large_world_config
from proto.rate.config import Config
from proto.worlds.places import PlaceWorld, branching_world

SEEDS = range(600, 620)
EARLY = 1500
EXPLORE = 3000
LIFE = 200_000
PAIRS = [(2, "food"), (2, "water"), (13, "food"), (10, "food"), (7, "water")]


def make_world(danger: bool = False) -> PlaceWorld:
    return branching_world(danger)


def complex_config() -> Config:
    return large_world_config()


def explore(config: Config, danger: bool, seed: int) -> Agent:
    agent = Agent(config, make_world(danger), seed)
    agent.explore(EARLY)
    return agent


def explore_more(agent: Agent) -> Agent:
    for _ in range(EXPLORE - EARLY):
        agent.wander()
    return agent


def pursue(agent: Agent, start: int, need: str, decisions: int = 1) -> tuple[bool, int, int]:
    """Decide and walk until the need is met, for some number of decisions.

    Returns whether it was met, the moves made, and the plans drafted.
    """
    agent.place = start
    agent.needs = {resource: 0.0 for resource in RESOURCES}
    agent.needs[need] = 1.0
    moves = plans = 0
    for _ in range(decisions):
        decision = agent.decide()
        plans += len(decision.deliberation.attempts)
        moves += agent.follow(decision.plan, need)
        if agent.world.resources.get(agent.place) == need:
            return True, moves, plans
    return False, moves, plans


def reach_run(agent: Agent) -> list[bool]:
    return [pursue(agent, start, need)[0] for start, need in PAIRS]


def life_run(config: Config, kind: str, full_in: int, explored: Agent) -> int:
    agent = explored.reconfigured(config, has_goals=kind == "deliberates")
    return agent.live(LIFE, 1 / full_in, deliberates=kind != "wanders")


def cut_run(learns: bool, agent: Agent) -> tuple[bool, int, int]:
    agent.learns_from_failure = learns
    agent.world.paths.discard(frozenset((5, 6)))
    return pursue(agent, 4, "food", decisions=6)


def moved_run(learns: bool, agent: Agent) -> tuple[int, int]:
    agent.learns_from_failure = learns
    del agent.world.resources[10]
    agent.world.resources[13] = "water"
    return agent.live(LIFE, 1 / 40000), agent.failed_plans


def danger_run(config: Config, aversion: float, explored: Agent) -> tuple[bool, int, int]:
    agent = explored.reconfigured(config)
    agent.danger_aversion = aversion
    agent.dangers_entered = 0
    met, moves, _ = pursue(agent, 3, "food", decisions=3)
    return met, moves, agent.dangers_entered


def danger_life_run(config: Config, aversion: float, explored: Agent) -> tuple[int, int]:
    agent = explored.reconfigured(config)
    agent.danger_aversion = aversion
    agent.dangers_entered = 0
    return agent.live(LIFE, 1 / 40000), agent.dangers_entered


def life_cell(lived: np.ndarray) -> str:
    return f"{np.mean(lived) / LIFE:5.2f} ({np.mean(lived >= LIFE):4.2f})"


def main() -> None:
    config = complex_config()
    fast_decay = replace(config, link_decay=1e-5)
    print(f"{len(SEEDS)} agents per condition.\n")

    early = parallel_map(partial(explore, config, False), SEEDS)
    maps = parallel_map(explore_more, early)
    decay_early = parallel_map(partial(explore, fast_decay, False), SEEDS)
    decay_maps = parallel_map(explore_more, decay_early)
    danger_maps = parallel_map(explore_more, parallel_map(partial(explore, config, True), SEEDS))

    print("A. Reaching the resource with one decision, by moves explored")
    print("  condition        moves  " + "".join(f"{f'{s} {n}':>10}" for s, n in PAIRS) + "      mean")
    for name, moves, agents in [("default", EARLY, early), ("default", EXPLORE, maps),
                                ("link decay 1e-5", EARLY, decay_early), ("link decay 1e-5", EXPLORE, decay_maps)]:
        rows = np.mean(parallel_map(reach_run, agents), axis=0)
        print(f"  {name:<15} {moves:5d}  " + "".join(f"{v:10.2f}" for v in rows) + f"{rows.mean():10.2f}", flush=True)

    print(f"\nB. Life: mean share of {LIFE} steps lived (share surviving), after {EXPLORE} moves of exploring")
    arms = [("deliberates", config, "deliberates", maps),
            ("plans run on", replace(config, plan_stops_at_verdict=False), "deliberates", maps),
            ("no pause", replace(config, rethink_moves=0), "deliberates", maps),
            ("judges its start", replace(config, plan_judges_start=True), "deliberates", maps),
            ("link decay 1e-5", fast_decay, "deliberates", decay_maps),
            ("first plan", config, "first", maps),
            ("wanders", config, "wanders", maps)]
    print(f"  {'':<17}" + "".join(f"{f'fatal {f}':>16}" for f in (40000, 20000, 10000)))
    for name, c, kind, agents in arms:
        cells = [life_cell(np.array(parallel_map(partial(life_run, c, kind, full_in), agents)))
                 for full_in in (40000, 20000, 10000)]
        print(f"  {name:<17}" + "".join(f"{cell:>16}" for cell in cells), flush=True)

    print("\nC. Cut path: 5-6 is cut, hungry at 4, up to 6 decisions")
    print("  condition               met   moves   plans")
    for name, learns in [("learns from failure", True), ("doesn't", False)]:
        rows = parallel_map(partial(cut_run, learns), maps)
        met = [r for r in rows if r[0]]
        moves = f"{np.mean([r[1] for r in met]):.1f}" if met else "-"
        print(f"  {name:<21} {len(met):2d}/{len(SEEDS)}   {moves:>5}   {np.mean([r[2] for r in rows]):5.1f}", flush=True)

    print("\nD. Moved resource: water moves from 10 to 13, need fatal after 40000 steps")
    print("  condition                    life   failed plans")
    for name, learns in [("learns from failure", True), ("doesn't", False)]:
        rows = parallel_map(partial(moved_run, learns), maps)
        print(f"  {name:<21} {life_cell(np.array([r[0] for r in rows]))}   {np.mean([r[1] for r in rows]):12.1f}", flush=True)

    print("\nE. Danger at 5: hungry at 3, up to 3 decisions, then over a life (fatal after 40000)")
    print("  condition        aversion    met   moves   entered danger          life   entered per life")
    arms = [("default", config, a) for a in (1.0, 0.3, 0.1, 0.0)]
    arms.append(("plans run on", replace(config, plan_stops_at_verdict=False), 1.0))
    arms += [("judges its start", replace(config, plan_judges_start=True), a) for a in (1.0, 0.3)]
    for name, c, aversion in arms:
        rows = parallel_map(partial(danger_run, c, aversion), danger_maps)
        met = [r for r in rows if r[0]]
        moves = f"{np.mean([r[1] for r in met]):.1f}" if met else "-"
        entered = np.mean([r[2] > 0 for r in rows])
        lives = parallel_map(partial(danger_life_run, c, aversion), danger_maps)
        print(f"  {name:<15} {aversion:9.1f}  {len(met):2d}/{len(SEEDS)}   {moves:>5}   {entered:14.2f}   "
              f"{life_cell(np.array([x[0] for x in lives]))}   {np.mean([x[1] for x in lives]):16.1f}", flush=True)


if __name__ == "__main__":
    main()
