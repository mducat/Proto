from dataclasses import replace

import numpy as np

from proto import CognitiveSystem, Config
from proto.perception.attention import Attention
from proto.core.mesh import Mesh, normalize


def parts(n=3, dim=64, seed=0):
    basis, _ = np.linalg.qr(np.random.default_rng(seed).normal(size=(dim, n)))
    return basis.T


def test_equal_weights_give_the_whole_and_a_lifted_region_a_restricted_view():
    config = Config()
    attention = Attention(config, 3, 0)
    scene = parts()
    whole, restricted = attention.view(scene)
    assert np.allclose(whole, normalize(scene.sum(axis=0))) and not restricted
    attention.weights[:] = [0.0, 1.0, 1.0]
    view, restricted = attention.view(scene)
    assert restricted and view @ scene[0] > 0.95


def test_the_residual_draws_attention_to_what_the_mesh_does_not_know():
    config = replace(Config(), fixation_steps=50)
    scene = parts(3)
    system = CognitiveSystem(config, seed=0)
    for part in scene[:2]:
        system.mesh.imprint(part)
    attention = Attention(config, 3, 0)
    attention._notice(system, scene)
    assert attention.choose() == 2
    lesioned = Attention(replace(config, residual_attention=0.0), 3, 0)
    lesioned._notice(system, scene)
    assert np.allclose(lesioned.weights, 0)


def test_a_rejecting_vote_inhibits_the_region_looked_at():
    config = replace(Config(), fixation_steps=200)
    scene = parts(3)
    system = CognitiveSystem(config, seed=0)
    for part in scene:
        system.mesh.imprint(part)
    system.goals.add(scene[2], 1.0)
    attention = Attention(replace(config, residual_attention=0.0, habit_attention=0.0), 3, 0)
    attention.fixate(system, scene, learn=False, focus=0)
    assert attention.weights[0] > config.attention_fatigue + 1


def test_a_part_seen_under_restricted_views_is_partitioned_once_and_reused():
    config = replace(Config(), allocation="specialise")
    mesh = Mesh(config, np.random.default_rng(0))
    a, b, c, d = parts(4)
    first, second = normalize(a + b + c), normalize(a + b + d)  # wholes sharing the parts a and b
    mesh.imprint(first)
    for _ in range(config.persistent_after):
        mesh.presentation_over()
        mesh.imprint(a, restricted=True)
    assert len(mesh.groups) == 2 and mesh.part_of == {1: 0}
    mesh.imprint(second)
    mesh.presentation_over()
    mesh.imprint(a, restricted=True)
    assert len(mesh.groups) == 3  # the part a is matched, not allocated again
