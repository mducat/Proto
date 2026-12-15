from dataclasses import replace

import numpy as np
import pytest

from proto.rate import CognitiveSystem, Config, Stimulus


def make_system(config=None, seed=0, n_concepts=3):
    config = config or Config()
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(99).normal(size=(config.dim, n_concepts)))
    concepts = basis.T
    for concept in concepts:
        system.mesh.imprint(concept)
    return system, concepts


def test_voice_follows_the_held_content():
    system, concepts = make_system()
    system.goals.add(concepts[0])
    system.goals.add(concepts[1])
    system.run(100, [Stimulus(concepts[0], 0.8)], learn=False)
    assert system.workspace.ignited
    assert system.goals.voices[0] > 0.9
    assert abs(system.goals.voices[1]) < 0.1


def test_voice_fades_once_no_state_is_held():
    system, concepts = make_system()
    system.goals.add(concepts[0])
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(600, learn=False)
    assert not system.workspace.ignited
    assert abs(system.goals.voices[0]) < 0.01


def test_goals_do_not_change_the_run():
    runs = []
    for with_goals in (False, True):
        system, concepts = make_system()
        if with_goals:
            system.goals.add(concepts[0])
            system.goals.add(concepts[1])
        for concept in concepts:
            system.run(100, [Stimulus(concept, 1.2)])
        system.run(400)
        runs.append(np.array([r.activation for r in system.history]))
    assert np.array_equal(runs[0], runs[1])


def test_control_that_cannot_read_the_state_stays_silent():
    system, concepts = make_system(replace(Config(), goal_reads_state=False))
    system.goals.add(concepts[0])
    system.run(100, [Stimulus(concepts[0], 0.8)], learn=False)
    assert system.workspace.ignited
    assert system.goals.voices[0] == 0


def test_history_records_voices_with_one_value_per_goal():
    system, concepts = make_system()
    system.run(5, learn=False)
    assert system.history[-1].voices.size == 0
    system.goals.add(concepts[0])
    system.run(5, learn=False)
    assert system.history[-1].voices.size == 1


def test_goal_pattern_is_normalized():
    system, concepts = make_system()
    system.goals.add(5 * concepts[0])
    assert np.linalg.norm(system.goals.patterns[0]) == pytest.approx(1.0)
