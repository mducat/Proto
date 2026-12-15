"""Experiment 07: can a vote among goals choose a plan against habit, by trying plans in sequence?

A query (a cue on A) unrolls a plan with learning off. Goal units vote on it. A rejected plan
loses trust through the inhibitory weights, units outside it gain trust, and the query comes back.

A. Goal against habit: which plan is accepted, by training ratio and goal?
B. Conflict: two goals with equal priority that no single plan satisfies, and unequal priorities.
C. Controls: no goals, goals that can't read the workspace, a shuffled goal, no change of weights,
   and distrust with no trust moved to other units.
D. Limit: how strong can a habit be before the alternative can't be reached?
E. Middle step: can a goal be served by a step inside a plan, when both plans end the same way?

The vote, the retry and the weight rule are written by hand (`goals/deliberation.py`), so this shows that
the parts can work together. It does not show that deliberation emerges from them. These are
functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/rate/e07_vote.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial

import numpy as np

from e04_chains import LETTERS, make_system, show
from proto import parallel_map
from proto.rate import Config
from proto.rate.goals.deliberation import deliberate

SEEDS = range(20)
TRIALS = 40
A, B, C, D, E = 0, 1, 2, 3, 4
BRANCHES = ((A, B, D), (A, C, E))
SAME_END = ((A, B, D), (A, C, D))


def goal_pattern(name: str, concepts: np.ndarray, seed: int) -> np.ndarray:
    if name.startswith("shuffled "):
        return np.random.default_rng(seed).permutation(concepts[LETTERS.index(name[-1])])
    return concepts[LETTERS.index(name)]


def run(config: Config, paths: tuple, habit: int, goals: tuple, seed: int) -> str:
    """Train the paths habit:1, deliberate, and describe the outcome and each attempt's plan."""
    system, concepts = make_system(config, seed)
    for name, priority in goals:
        system.goals.add(goal_pattern(name, concepts, seed), priority)
    for _ in range(TRIALS // (habit + 1)):
        for path in [paths[0]] * habit + [paths[1]]:
            show(system, concepts, [(i,) for i in path])
    result = deliberate(system, concepts[A])
    n = config.replication
    plans = [
        " ".join("".join(sorted({LETTERS[u // n] for u in state})) for state in attempt.states)
        for attempt in result.attempts
    ]
    return f"{result.outcome}: " + " | ".join(plans)


def report(name: str, config: Config, goals: tuple, habit: int = 3, paths: tuple = BRANCHES) -> None:
    outcomes = Counter(parallel_map(partial(run, config, paths, habit, goals), SEEDS))
    print(f"  {name}")
    for text, count in outcomes.most_common(3):
        print(f"    {count:2d}/{len(SEEDS)}  {text}")


def main() -> None:
    config = Config()
    print(f"{len(SEEDS)} systems per condition, about {TRIALS} training trials, A C E trained last.")
    print(f"A plan is accepted at support {config.goal_accept}. Plans in order, separated by |.\n")

    print("A. Goal against habit")
    for habit in [1, 3]:
        for goal in ["D", "E"]:
            report(f"{habit}:1 for A B D, goal {goal}", config, ((goal, 1.0),), habit)

    print("\nB. Conflict at 3:1")
    report("goals D and E, priorities 0.6 and 0.6", config, (("D", 0.6), ("E", 0.6)))
    report("goals D and E, priorities 0.6 and 1.0", config, (("D", 0.6), ("E", 1.0)))
    report("goals D and E, priorities 1.0 and 0.6", config, (("D", 1.0), ("E", 0.6)))
    report("goals D and E, priorities 1.0 and 1.0", config, (("D", 1.0), ("E", 1.0)))
    report("goal F, which no plan reaches", config, (("F", 1.0),))

    print("\nC. Controls at 3:1, goal E")
    report("intact", config, (("E", 1.0),))
    report("no goals", config, ())
    report("goals can't read the workspace", replace(config, goal_reads_state=False), (("E", 1.0),))
    report("shuffled goal pattern", config, (("shuffled E", 1.0),))
    report("no change of weights", replace(config, plan_distrust=0.0, plan_trust=1.0), (("E", 1.0),))
    report("distrust only, no trust moved", replace(config, plan_trust=1.0), (("E", 1.0),))

    print("\nD. Limit: goal E, by strength of habit")
    for habit in [1, 3, 5, 7, 9]:
        report(f"{habit}:1", config, (("E", 1.0),), habit)

    print("\nE. Middle step: A B D and A C D at 3:1, goal C")
    report("goal C", config, (("C", 1.0),), paths=SAME_END)


if __name__ == "__main__":
    main()
