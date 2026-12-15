from dataclasses import replace

import numpy as np

from proto.rate import Config
from proto.rate.channels import drive, split
from proto.rate.mesh import Mesh

TWO = replace(Config(), input_channels="two")


def mesh_with(config, *concepts):
    mesh = Mesh(config, np.random.default_rng(0))
    for concept in concepts:
        mesh.imprint(concept)
    return mesh


def concepts(n=2, dim=64):
    basis, _ = np.linalg.qr(np.random.default_rng(1).normal(size=(dim, n)))
    return basis.T


def test_one_channel_is_resemblance_alone():
    a, b = concepts()
    mesh = mesh_with(Config(), a, b)
    total, residual = drive(Config(), mesh, a, 0.8)
    assert np.allclose(total, mesh.input_drive(a, 0.8)) and residual == 1.0


def test_at_rest_the_whole_input_is_residual():
    a, b = concepts()
    parts = split(TWO, mesh_with(TWO, a, b), a)
    assert np.allclose(parts.residual, a) and not parts.match.any()


def test_a_predicted_input_leaves_little_residual_and_an_unpredicted_one_all():
    a, b = concepts()
    mesh = mesh_with(TWO, a, b)
    mesh.activation[:3] = 0.6  # the units of a
    assert np.linalg.norm(split(TWO, mesh, a).residual) < 0.05
    assert np.linalg.norm(split(TWO, mesh, b).residual) > 0.99


def test_a_weak_prediction_matches_only_as_much_as_it_predicts():
    a, b = concepts()
    mesh = mesh_with(TWO, a, b)
    mesh.activation[:3] = 0.25  # half of a full prediction
    assert abs(np.linalg.norm(split(TWO, mesh, a).match) - 0.5) < 0.01


def test_a_surprise_suppresses_the_active_units_and_excites_the_others():
    a, b = concepts()
    mesh = mesh_with(TWO, a, b)
    mesh.activation[:3] = 0.6
    total, _ = drive(TWO, mesh, b, 1.0)
    assert (total[:3] < 0).all() and (total[3:] > 0.9).all()
    lesioned, _ = drive(replace(TWO, residual_gain=0.0, residual_reset=0.0), mesh, b, 1.0)
    assert np.abs(lesioned).max() < 0.01


def test_without_the_match_a_predicted_input_drives_nothing():
    a, b = concepts()
    config = replace(TWO, match_gain=0.0)
    mesh = mesh_with(config, a, b)
    mesh.activation[:3] = 0.6
    total, _ = drive(config, mesh, a, 1.0)
    assert np.abs(total).max() < 0.05


def test_residual_plasticity_learns_a_surprise_and_not_a_thought():
    from proto.rate import CognitiveSystem, Stimulus

    config = replace(TWO, plasticity="residual")
    a, b = concepts()
    system = CognitiveSystem(config, seed=0)
    system.mesh.imprint(a)
    system.mesh.imprint(b)
    system.run(200)  # no input: no surprise, nothing learned
    assert system.surprise_trace == 0 and not system.mesh.links[:3, 3:].any()
    system.run(500, [Stimulus(a, 1.5), Stimulus(b, 1.5)])
    assert system.mesh.links[:3, 3:].mean() > 0.3


def test_the_default_plasticity_is_the_gate():
    from proto.rate import CognitiveSystem

    system = CognitiveSystem(Config(), seed=0)
    assert system.plasticity() == 0.0  # nothing held
