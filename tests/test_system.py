from dataclasses import replace

import numpy as np
import pytest

from proto.rate import CognitiveSystem, Config, Stimulus
from proto.rate.workspace import binding, stability


def make_system(config=None, seed=0, n_concepts=2):
    config = config or Config()
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(99).normal(size=(config.dim, n_concepts)))
    concepts = basis.T
    for concept in concepts:
        system.mesh.imprint(concept)
    return system, concepts


def test_binding_of_one_pattern_and_of_two_unlinked_patterns():
    patterns = np.eye(4)[:2]
    links = np.zeros((2, 2))
    assert binding(patterns, links, np.array([1.0, 0.0])) == pytest.approx(1.0)
    assert binding(patterns, links, np.array([1.0, 1.0])) == pytest.approx(1 / np.sqrt(2))
    assert binding(patterns, links, np.zeros(2)) == 0.0


def test_links_bind_different_patterns_unless_the_control_ignores_them():
    patterns = np.eye(4)[:2]
    links = np.array([[0.0, 1.0], [1.0, 0.0]])
    both = np.array([1.0, 1.0])
    assert binding(patterns, links, both) == pytest.approx(1.0)
    assert binding(patterns, None, both) == pytest.approx(1 / np.sqrt(2))


def link_groups(system, first, second, weight):
    system.mesh.links[np.ix_(first, second)] = weight
    system.mesh.links[np.ix_(second, first)] = weight


def test_linked_pair_ignites_together():
    system, concepts = make_system()
    link_groups(system, [0, 1, 2], [3, 4, 5], 1.0)
    both = [Stimulus(concepts[0], 0.8), Stimulus(concepts[1], 0.8)]
    system.run(60, both, learn=False)
    assert system.workspace.ignited
    assert set(system.workspace.units) == {0, 1, 2, 3, 4, 5}
    assert system.workspace.coherence > 0.95


def test_control_measure_cannot_ignite_a_linked_pair():
    system, concepts = make_system(replace(Config(), bind_by_links=False))
    link_groups(system, [0, 1, 2], [3, 4, 5], 1.0)
    both = [Stimulus(concepts[0], 0.8), Stimulus(concepts[1], 0.8)]
    system.run(60, both, learn=False)
    assert not system.workspace.ignited


def cross_links_after_all_on(config):
    system, concepts = make_system(config)
    system.run(500, [Stimulus(concept, 0.8) for concept in concepts])
    return system, system.mesh.links[np.ix_([0, 1, 2], [3, 4, 5])].mean()


def test_links_do_not_form_outside_an_ignited_state():
    system, link = cross_links_after_all_on(replace(Config(), inhibition=0.0))
    assert not any(r.ignited for r in system.history)
    assert link == 0


def test_ungated_control_forms_links_from_any_coactivity():
    _, link = cross_links_after_all_on(replace(Config(), inhibition=0.0, gate_plasticity=False))
    assert link > 0.1


def test_first_binding_forms_when_second_concept_arrives_during_a_state():
    system, concepts = make_system()
    a, b = concepts
    for _ in range(20):
        system.run(30, [Stimulus(a, 2.0)])
        system.run(70, [Stimulus(a, 2.0), Stimulus(b, 2.0)])
        system.run(300)
    assert system.mesh.links[np.ix_([0, 1, 2], [3, 4, 5])].mean() > 0.9


def train_chain(system, concepts, trials=20, gap=400):
    for _ in range(trials):
        for concept in concepts:
            system.run(100, [Stimulus(concept, 1.2)])
        system.run(gap)
    system.run(1000, learn=False)
    system.recorder.states.clear()


def state_sequence(system):
    return [s.units[0] // system.config.replication for s in system.recorder.states]


def test_cue_unrolls_a_trained_chain_in_order():
    system, concepts = make_system(n_concepts=4)
    train_chain(system, concepts)
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(1200, learn=False)
    assert state_sequence(system) == [0, 1, 2, 3]


def test_chain_runs_forward_only_from_a_middle_cue():
    system, concepts = make_system(n_concepts=4)
    train_chain(system, concepts)
    system.run(30, [Stimulus(concepts[2], 0.8)], learn=False)
    system.run(1200, learn=False)
    assert state_sequence(system) == [2, 3]


def test_chain_steps_stay_separate_coalitions():
    system, concepts = make_system(n_concepts=3)
    train_chain(system, concepts)
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(1000, learn=False)
    for state in system.recorder.states:
        assert len({u // 3 for u in state.units}) == 1


def test_untrained_cue_produces_a_single_state():
    system, concepts = make_system(n_concepts=4)
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(1200, learn=False)
    assert state_sequence(system) == [0]


def train_branches(system, concepts, middles):
    a, d = concepts[0], concepts[3]
    for middle in middles:
        for concept in (a, concepts[middle], d):
            system.run(100, [Stimulus(concept, 1.2)])
        system.run(400)
    system.run(1000, learn=False)
    system.recorder.states.clear()


def test_branch_point_starts_the_branch_trained_more_often():
    system, concepts = make_system(n_concepts=4)
    train_branches(system, concepts, [1, 1, 1, 2] * 5)
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(800, learn=False)
    assert state_sequence(system) == [0, 1, 3]


def test_split_drive_control_leaves_a_branch_point_stuck():
    system, concepts = make_system(replace(Config(), relative_successors=False), n_concepts=4)
    train_branches(system, concepts, [1, 2] * 10)
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(800, learn=False)
    assert state_sequence(system) == [0]


def test_inhibitory_weight_redirects_a_branch():
    system, concepts = make_system(n_concepts=4)
    train_branches(system, concepts, [1, 1, 1, 2] * 5)
    system.inhibition.set_weight(np.array([6, 7, 8]), 0.0)
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(800, learn=False)
    assert state_sequence(system) == [0, 2, 3]


def test_long_training_keeps_chain_steps_from_merging():
    system, concepts = make_system(n_concepts=4)
    train_chain(system, concepts, trials=100)
    cross = system.mesh.links[np.ix_([3, 4, 5], [6, 7, 8])].mean()
    assert cross < 0.1
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(1200, learn=False)
    assert state_sequence(system) == [0, 1, 2, 3]


def test_states_far_apart_in_time_are_not_linked_as_successors():
    system, concepts = make_system()
    system.run(30, [Stimulus(concepts[0], 0.8)])
    system.run(1000)
    system.run(30, [Stimulus(concepts[1], 0.8)])
    assert system.mesh.successors.sum() == 0


def test_cue_recalls_linked_partner_into_the_state():
    system, concepts = make_system()
    link_groups(system, [0, 1, 2], [3, 4, 5], 1.0)
    system.run(60, [Stimulus(concepts[0], 0.8)], learn=False)
    assert system.mesh.activation[3:6].mean() > 0.8
    assert set(system.workspace.units) == {0, 1, 2, 3, 4, 5}


def test_cue_does_not_recall_unlinked_concept():
    system, concepts = make_system()
    system.run(60, [Stimulus(concepts[0], 0.8)], learn=False)
    assert system.mesh.activation[3:6].mean() < 0.05
    assert set(system.workspace.units) == {0, 1, 2}


def test_stability_of_settled_and_of_changed_activity():
    assert stability(np.array([1.0, 0.0]), np.array([2.0, 0.0])) == pytest.approx(1.0)
    assert stability(np.array([1.0, 0.0]), np.array([0.0, 1.0])) == 0.0
    assert stability(np.array([1.0, 0.0]), np.zeros(2)) == 0.0


def test_empty_system_can_step_without_input():
    system = CognitiveSystem(seed=0)
    system.run(5)
    assert system.mesh.n_units == 0
    assert not system.workspace.ignited


def test_same_seed_reproduces_the_same_run():
    results = []
    for _ in range(2):
        system, concepts = make_system(seed=3)
        system.run(50, [Stimulus(concepts[0], 0.8)], learn=False)
        results.append(system.mesh.activation.copy())
    assert np.array_equal(results[0], results[1])


def test_weak_stimulus_does_not_ignite():
    system, concepts = make_system()
    system.run(30, [Stimulus(concepts[0], 0.3)], learn=False)
    assert not any(r.ignited for r in system.history)


def test_strong_stimulus_ignites_and_holds_its_content():
    system, concepts = make_system()
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    assert system.workspace.ignited
    assert system.workspace.content @ concepts[0] > 0.95
    assert set(system.workspace.units) <= {0, 1, 2}


def test_ignited_state_outlasts_the_stimulus_then_is_recorded():
    system, concepts = make_system()
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(5, learn=False)
    assert system.workspace.ignited
    system.run(300, learn=False)
    assert not system.workspace.ignited
    assert len(system.recorder.states) == 1
    assert system.recorder.states[0].offset > 30


def test_stimulus_can_ignite_a_mesh_that_started_empty():
    system = CognitiveSystem(seed=0)
    x = np.random.default_rng(1).normal(size=system.config.dim)
    system.run(30, [Stimulus(x, 0.8)])
    assert system.mesh.n_units == system.config.replication
    assert system.workspace.ignited


def test_inhibition_selects_one_of_two_equal_stimuli():
    system, concepts = make_system()
    both = [Stimulus(concepts[0], 0.8), Stimulus(concepts[1], 0.8)]
    system.run(100, both, learn=False)
    groups = sorted([system.mesh.activation[:3].mean(), system.mesh.activation[3:6].mean()])
    assert groups[1] > 0.8
    assert groups[0] < 0.1


def test_without_inhibition_both_stimuli_stay_active():
    system, concepts = make_system(replace(Config(), inhibition=0.0))
    both = [Stimulus(concepts[0], 0.8), Stimulus(concepts[1], 0.8)]
    system.run(100, both, learn=False)
    assert system.mesh.activation[:6].min() > 0.8
    assert system.history[-1].coherence < 0.75


def test_sustained_rivalry_produces_alternating_states():
    system, concepts = make_system()
    both = [Stimulus(concepts[0], 0.7), Stimulus(concepts[1], 0.7)]
    system.run(1500, both, learn=False)
    winners = [s.units[0] // 3 for s in system.recorder.states]
    assert len(winners) >= 4
    assert all(a != b for a, b in zip(winners, winners[1:]))


def test_without_adaptation_the_first_state_never_ends():
    system, concepts = make_system(replace(Config(), adaptation_strength=0.0))
    both = [Stimulus(concepts[0], 0.7), Stimulus(concepts[1], 0.7)]
    system.run(1500, both, learn=False)
    assert system.recorder.states == []
    assert system.workspace.ignited


def test_recorded_history_feeds_back_only_to_matching_units():
    system, concepts = make_system()
    system.run(30, [Stimulus(concepts[0], 0.8)], learn=False)
    system.run(300, learn=False)
    feedback = system.recorder.feedback(system.mesh)
    assert np.all(feedback[:3] > 0)
    assert np.all(feedback[3:6] < 0.01)
