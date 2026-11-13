"""Experiment 09: should goals judge only a plan's last state, and what should a rejection blame?

Same world as experiment 08. Rules are compared on new agents, none used for tuning.

Evaluation:
  peak  each goal's best voice at any point in the plan (what experiments 07 and 08 use)
  last  each goal's voice at the plan's last new state, where it stops advancing

Blame, when a plan is rejected:
  all     every state after the query (what experiments 07 and 08 use)
  last    only the last new state, so repeated rejection backs up along the plan
  branch  the states after the last place where another path was open

A. Choosing and reaching: share reaching the resource, from three starts, for each need.
B. Life: needs rise with time, thinking included, compared with an agent that only wanders.

The plain test of "evaluate only the last state" is the pair last + last. These are functional
markers only (§9.3, §9.4).

Run from the project root:  python experiments/rate/e09_evaluation.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from e08_world import EXPLORE, life_run, make_world, pursue
from proto import parallel_map
from proto.worlds.agent import RESOURCES, Agent, world_config

SEEDS = range(200, 220)
STARTS = (0, 2, 9)
LIFE = 200_000
RULES = [
    ("peak", "all", 6), ("peak", "last", 6), ("peak", "last", 12), ("peak", "branch", 6),
    ("last", "all", 6), ("last", "last", 6), ("last", "last", 12), ("last", "branch", 6),
]


def rule_config(evaluation: str, blame: str, attempts: int):
    return replace(world_config(), plan_evaluation=evaluation, plan_blame=blame, plan_attempts=attempts)


def choice_run(config, seed: int) -> list[tuple[bool, int]]:
    agent = Agent(config, make_world(), seed)
    agent.explore(EXPLORE)
    runs = [pursue(agent, start, need) for start in STARTS for need in RESOURCES]
    return [(reached, attempts) for reached, _, attempts, _ in runs]


def main() -> None:
    print(f"{len(SEEDS)} agents per rule. Hub 0, arms 1-2-3 (food), 4-5-6 (water), 7-8-9 (nothing).\n")

    print("A. Share reaching the resource, by start and need")
    header = "".join(f"{f'{start} {need[0]}':>7}" for start in STARTS for need in RESOURCES)
    print(f"  {'evaluation':<11}{'blame':<8}{'tries':>5}{header}{'mean':>7}{'plans':>7}")
    for rule in RULES:
        runs = np.array(parallel_map(partial(choice_run, rule_config(*rule)), SEEDS), dtype=float)
        reached, attempts = runs[:, :, 0].mean(axis=0), runs[:, :, 1].mean()
        cells = "".join(f"{value:7.2f}" for value in reached)
        print(f"  {rule[0]:<11}{rule[1]:<8}{rule[2]:>5}{cells}{reached.mean():7.2f}{attempts:7.1f}", flush=True)

    print(f"\nB. Life: mean share of {LIFE} steps lived, and share of agents surviving")
    print(f"  {'evaluation':<11}{'blame':<8}{'tries':>5}" + "".join(f"{f'full in {n}':>17}" for n in (40000, 10000)))
    for rule in RULES:
        cells = []
        for full_in in (40000, 10000):
            lived = np.array(parallel_map(partial(life_run, rule_config(*rule), 1 / full_in, "goals", LIFE), SEEDS))
            cells.append(f"{np.mean(lived) / LIFE:7.2f} ({np.mean(lived >= LIFE):.2f})")
        print(f"  {rule[0]:<11}{rule[1]:<8}{rule[2]:>5}" + "".join(f"{cell:>17}" for cell in cells), flush=True)
    cells = []
    for full_in in (40000, 10000):
        lived = np.array(parallel_map(partial(life_run, world_config(), 1 / full_in, "wander", LIFE), SEEDS))
        cells.append(f"{np.mean(lived) / LIFE:7.2f} ({np.mean(lived >= LIFE):.2f})")
    print(f"  {'wanders':<24}" + "".join(f"{cell:>17}" for cell in cells))


if __name__ == "__main__":
    main()
