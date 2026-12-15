from dataclasses import replace

import numpy as np
import pytest

from proto.rate import CognitiveSystem, Config, Stimulus
from proto.rate.goals.deliberation import Attempt, blamed_states, deliberate, last_new_state, reject_plan

A, B, C, D, E = 0, 1, 2, 3, 4


def trained_system(goals, config=None, seed=0):
    """Paths A B D and A C E, trained 3:1, with the given (concept, priority) goals."""
    config = config or Config()
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(99).normal(size=(config.dim, 5)))
    concepts = basis.T
    for concept in concepts:
        system.mesh.imprint(concept)
    for concept, priority in goals:
        system.goals.add(concepts[concept], priority)
    for _ in range(10):
        for path in [(A, B, D)] * 3 + [(A, C, E)]:
            for concept in path:
                system.run(100, [Stimulus(concepts[concept], 1.2)])
            system.run(400)
    return system, concepts


def plans(system, result):
    return [[s[0] // system.config.replication for s in attempt.states] for attempt in result.attempts]


def test_no_goals_keep_the_first_plan():
    system, concepts = trained_system([])
    result = deliberate(system, concepts[A])
    assert result.outcome == "accepted"
    assert plans(system, result) == [[A, B, D]]


def test_goal_served_by_the_habit_accepts_it_at_once():
    system, concepts = trained_system([(D, 1.0)])
    result = deliberate(system, concepts[A])
    assert result.outcome == "accepted"
    assert plans(system, result) == [[A, B, D]]


def test_goal_against_the_habit_rejects_it_and_accepts_the_other_plan():
    system, concepts = trained_system([(E, 1.0)])
    result = deliberate(system, concepts[A])
    assert result.outcome == "accepted"
    assert plans(system, result) == [[A, B, D], [A, C, E]]


def test_equal_goals_that_no_plan_satisfies_stay_undecided():
    system, concepts = trained_system([(D, 0.6), (E, 0.6)])
    result = deliberate(system, concepts[A])
    assert result.outcome == "undecided"
    assert plans(system, result)[:2] == [[A, B, D], [A, C, E]]


def test_higher_priority_settles_the_conflict():
    system, concepts = trained_system([(D, 0.6), (E, 1.0)])
    result = deliberate(system, concepts[A])
    assert result.outcome == "accepted"
    assert plans(system, result)[-1] == [A, C, E]


def test_without_changing_weights_the_same_plan_repeats():
    config = replace(Config(), plan_distrust=0.0, plan_trust=1.0)
    system, concepts = trained_system([(E, 1.0)], config)
    result = deliberate(system, concepts[A], max_attempts=3)
    assert result.outcome == "undecided"
    assert plans(system, result) == [[A, B, D]] * 3


def test_distrust_without_moving_trust_gets_stuck():
    system, concepts = trained_system([(E, 1.0)], replace(Config(), plan_trust=1.0))
    result = deliberate(system, concepts[A])
    assert result.outcome == "stuck"
    assert plans(system, result) == [[A, B, D], [A]]


def test_rejecting_moves_trust_but_leaves_the_query_alone():
    system = CognitiveSystem(Config())
    system.mesh.n_units = 9
    assert reject_plan(system, Attempt(((0, 1, 2), (3, 4, 5)), 0.0))
    weights = system.inhibition(np.eye(9)[8]) / Config().inhibition  # all units but the active one
    assert weights[:3] == pytest.approx(1.0)
    assert weights[3:6] == pytest.approx(3.0)
    assert weights[6:8] == pytest.approx(0.0)


def test_last_new_state_ignores_the_walk_back():
    assert last_new_state(((0, 1), (2, 3), (4, 5), (2, 3))) == 2
    assert last_new_state(((0, 1),)) == 0


def test_blame_of_a_plan_by_each_rule():
    states = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10, 11), (6, 7, 8))
    system = CognitiveSystem(replace(Config(), plan_blame="all"))
    system.mesh.n_units = 15
    assert blamed_states(system, states) == states[1:]

    system = CognitiveSystem(replace(Config(), plan_blame="last"))
    system.mesh.n_units = 15
    assert blamed_states(system, states) == (states[3],)
    assert blamed_states(system, states[:1]) == ()

    system = CognitiveSystem(replace(Config(), plan_blame="branch"))
    system.mesh.n_units = 15
    assert blamed_states(system, states) == states[1:4]  # nowhere else to go: blame the whole plan
    system.mesh.successors[3, 12] = 0.5  # the second state also leads somewhere else
    assert blamed_states(system, states) == states[2:4]


def test_voting_on_the_last_state_ignores_a_goal_passed_on_the_way():
    config = replace(Config(), plan_evaluation="last")
    system, concepts = trained_system([(B, 1.0)], config)
    result = deliberate(system, concepts[A], max_attempts=1)
    assert result.attempts[0].support > 0.8
    assert result.attempts[0].last_support < 0.1
    assert result.outcome != "accepted"


def test_a_plan_of_only_the_query_cannot_be_rejected():
    system = CognitiveSystem(Config())
    system.mesh.n_units = 3
    assert not reject_plan(system, Attempt(((0, 1, 2),), 0.0))
    assert not reject_plan(system, Attempt((), 0.0))
