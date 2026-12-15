"""Experiment 06: can goal units evaluate the states of a plan, without acting on them?

Paths A B D and A C E are trained 3:1. A cue on A then unrolls the habit, A B D. Protecting C
with an inhibitory weight gives the other path, A C E. So one system can hold either plan.

A voice is read at the last step of each state, once it has settled.

A. Discrimination: does a goal respond to its own state and stay low on the others?
B. Disagreement: do different goals give different verdicts on the same plan?
C. Other goals: a goal shared between two concepts, and one for a concept no plan reaches.
D. Controls: a shuffled goal pattern, and goals that can't read the workspace.
E. Non-interference: is the run identical with and without goals?

The voice is a similarity between two patterns, so A and B are close to guaranteed by
construction. This checks the mechanism. It doesn't show that the system evaluates anything
in a richer sense, and a voice can't yet say that a state leads toward a goal (§4).

Run from the project root:  python experiments/rate/e06_goals.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from e04_chains import LETTERS, cue, make_system, show
from proto import parallel_map
from proto.rate import Config

SEEDS = range(20)
A, B, C, D, E = 0, 1, 2, 3, 4
HABIT = "A B D"
OTHER = "A C E"
PLANS = [(HABIT, None), (OTHER, C)]


def goal_pattern(name: str, concepts: np.ndarray, seed: int) -> np.ndarray:
    """A goal such as 'D', 'D+E' for a shared one, or 'shuffled D' for the control."""
    if name.startswith("shuffled "):
        return np.random.default_rng(seed).permutation(concepts[LETTERS.index(name[-1])])
    return sum(concepts[LETTERS.index(letter)] for letter in name.split("+"))


def trained(config: Config, goals: list[str], seed: int):
    system, concepts = make_system(config, seed)
    for name in goals:
        system.goals.add(goal_pattern(name, concepts, seed))
    for _ in range(10):
        for steps in [(A, B, D)] * 3 + [(A, C, E)]:
            show(system, concepts, [(i,) for i in steps])
    return system, concepts


def voices_in_plan(config: Config, goals: list[str], protected: int | None, seed: int) -> tuple[str, np.ndarray]:
    """Return the plan that unrolled, and each goal's settled voice at the end of each state."""
    system, concepts = trained(config, goals, seed)
    if protected is not None:
        n = config.replication
        system.inhibition.set_weight(np.arange(protected * n, (protected + 1) * n), 0.0)
    plan = cue(system, concepts, A)
    first = system.history[0].t
    voices = [system.history[s.offset - 1 - first].voices for s in system.recorder.states if s.units]
    return plan, np.array(voices)


def table(config: Config, goals: list[str], plan: str, protected: int | None) -> tuple[int, np.ndarray]:
    """How many systems unrolled this plan, and the mean voices over those systems."""
    runs = parallel_map(partial(voices_in_plan, config, goals, protected), SEEDS)
    matching = [voices for outcome, voices in runs if outcome == plan]
    return len(matching), np.mean(matching, axis=0) if matching else np.zeros((0, len(goals)))


def report(name: str, goals: list[str], plan: str, count: int, voices: np.ndarray) -> None:
    print(f"  {name}: plan {plan} in {count}/{len(SEEDS)} systems")
    print("    state " + "".join(f"{goal:>14}" for goal in goals))
    for state, row in zip(plan.split(), voices):
        print(f"    {state:<5} " + "".join(f"{value:14.3f}" for value in row))


def same_run(config: Config, goals: list[str], seed: int) -> bool:
    runs = []
    for names in ([], goals):
        system, concepts = trained(config, names, seed)
        outcome = cue(system, concepts, A)
        runs.append((outcome, np.array([r.activation for r in system.history])))
    return runs[0][0] == runs[1][0] and np.array_equal(runs[0][1], runs[1][1])


def main() -> None:
    config = Config()
    print(f"{len(SEEDS)} systems per condition. Paths A B D and A C E trained 3:1.\n")

    goals = ["A", "B", "C", "D", "E"]
    print("A. Discrimination: each goal's voice at the end of each state of the habit")
    report("habit", goals, HABIT, *table(config, goals, HABIT, None))

    goals = ["D", "E"]
    print("\nB. Disagreement: two goals, same system, each plan")
    for plan, protected in PLANS:
        report(plan, goals, plan, *table(config, goals, plan, protected))

    goals = ["D+E", "F"]
    print("\nC. Other goals: shared between D and E, and F, which no plan reaches")
    for plan, protected in PLANS:
        report(plan, goals, plan, *table(config, goals, plan, protected))

    goals = ["D", "shuffled D"]
    print("\nD. Controls")
    report("shuffled goal pattern", goals, HABIT, *table(config, goals, HABIT, None))
    deaf = replace(config, goal_reads_state=False)
    report("goals can't read the workspace", ["D"], HABIT, *table(deaf, ["D"], HABIT, None))

    identical = parallel_map(partial(same_run, config, ["D", "E"]), SEEDS)
    print("\nE. Non-interference: activity at every step, with and without goals")
    print(f"  identical in {sum(identical)}/{len(SEEDS)} systems")


if __name__ == "__main__":
    main()
