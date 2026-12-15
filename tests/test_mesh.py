import numpy as np
from dataclasses import replace

from proto.rate.config import Config
from proto.rate.inhibition import InhibitoryLayer
from proto.rate.mesh import Mesh, normalize


def make_mesh(**overrides) -> Mesh:
    return Mesh(Config(**overrides), np.random.default_rng(0))


def unit_vector(index: int, dim: int = 64) -> np.ndarray:
    x = np.zeros(dim)
    x[index] = 1.0
    return x


def test_mesh_starts_empty():
    mesh = make_mesh()
    assert mesh.n_units == 0
    assert mesh.patterns.shape == (0, 64)


def test_novel_stimulus_allocates_linked_replicas():
    mesh = make_mesh(replication=3)
    units = mesh.imprint(unit_vector(0))
    assert list(units) == [0, 1, 2]
    assert mesh.links[0, 1] == mesh.links[1, 2] == 1.0
    assert np.all(np.diag(mesh.links) == 0)


def test_familiar_stimulus_allocates_nothing():
    mesh = make_mesh()
    first = mesh.imprint(unit_vector(0))
    second = mesh.imprint(unit_vector(0))
    assert mesh.n_units == first.size
    assert list(second) == list(first)


def test_matching_units_drift_toward_stimulus():
    mesh = make_mesh()
    mesh.imprint(unit_vector(0))
    target = 0.9 * unit_vector(0) + np.sqrt(1 - 0.81) * unit_vector(1)
    before = (mesh.patterns @ target).mean()
    mesh.imprint(target)
    assert (mesh.patterns @ target).mean() > before
    assert np.allclose(np.linalg.norm(mesh.patterns, axis=1), 1)


def test_full_mesh_drops_unmatched_stimulus():
    mesh = make_mesh(capacity=3, replication=3)
    mesh.imprint(unit_vector(0))
    assert mesh.imprint(unit_vector(1)).size == 0
    assert mesh.n_units == 3


def test_input_drive_ignores_dissimilar_units():
    mesh = make_mesh()
    mesh.imprint(unit_vector(0))
    mesh.imprint(unit_vector(1))
    drive = mesh.input_drive(unit_vector(0), 0.8)
    assert np.all(drive[:3] > 0.7)
    assert np.all(drive[3:] == 0)


def test_coactive_units_strengthen_their_link():
    mesh = make_mesh()
    mesh.imprint(unit_vector(0))
    mesh.imprint(unit_vector(1))
    mesh.activation[[0, 3]] = 1.0
    mesh.reinforce()
    assert mesh.links[0, 3] > 0
    assert mesh.links[0, 3] == mesh.links[3, 0]
    assert mesh.links[1, 4] == 0


def test_unit_active_without_its_partner_weakens_their_link():
    mesh = make_mesh()
    mesh.imprint(unit_vector(0))
    mesh.imprint(unit_vector(1))
    mesh.links[0, 3] = mesh.links[3, 0] = 0.5
    mesh.activation[0] = 1.0
    mesh.reinforce()
    assert mesh.links[0, 3] < 0.5
    assert mesh.links[0, 3] == mesh.links[3, 0]


def test_successor_links_are_directed():
    mesh = make_mesh()
    mesh.imprint(unit_vector(0))
    mesh.imprint(unit_vector(1))
    mesh.link_successors((0, 1, 2), (3, 4, 5))
    assert mesh.successors[0, 3] > 0
    assert mesh.successors[3, 0] == 0


def test_outgoing_successor_links_share_a_budget():
    mesh = make_mesh(successor_lr=1.0)
    mesh.imprint(unit_vector(0))
    mesh.imprint(unit_vector(1))
    mesh.imprint(unit_vector(2))
    mesh.link_successors((0,), (3,))
    mesh.link_successors((0,), (6,))
    assert mesh.successors[0].sum() == 1
    assert mesh.successors[0, 3] == mesh.successors[0, 6]


def test_inhibition_comes_from_other_units_and_is_weighted():
    layer = InhibitoryLayer(Config(inhibition=0.5))
    activation = np.array([1.0, 0.0, 0.0])
    assert list(layer(activation)) == [0.0, 0.5, 0.5]
    layer.set_weight(np.array([1]), 0.0)
    assert list(layer(activation)) == [0.0, 0.0, 0.5]


def _kinds(spread=0.5, kinds=2, dim=64, seed=0):
    rng = np.random.default_rng(seed)
    base = normalize(rng.normal(size=dim))
    out = []
    for _ in range(kinds):
        offset = rng.normal(size=dim)
        offset = normalize(offset - (offset @ base) * base)
        out.append(normalize(base + spread * offset))
    return base, out


def test_a_persistent_residual_becomes_a_subcategory_of_its_parent():
    config = replace(Config(), allocation="specialise")
    mesh = Mesh(config, np.random.default_rng(0))
    base, (first, second) = _kinds()
    mesh.imprint(base)
    mesh.presentation_over()
    for k in range(config.persistent_after * 2):
        mesh.imprint(first if k % 2 else second)
        mesh.presentation_over()
    assert len(mesh.groups) == 3 and set(mesh.parent.values()) == {0}
    children = [mesh.group_pattern(g) for g in mesh.parent]
    assert max(c @ first for c in children) > 0.95 and max(c @ second for c in children) > 0.95


def test_one_long_presentation_counts_once():
    config = replace(Config(), allocation="specialise")
    mesh = Mesh(config, np.random.default_rng(0))
    base, (first, _) = _kinds()
    mesh.imprint(base)
    mesh.presentation_over()
    for _ in range(50):
        mesh.imprint(first)  # no presentation_over: the same presentation
    assert len(mesh.groups) == 1


def test_a_residual_in_every_presentation_moves_the_group_instead():
    config = replace(Config(), allocation="specialise")
    mesh = Mesh(config, np.random.default_rng(0))
    base, (first, _) = _kinds()
    mesh.imprint(base)
    mesh.presentation_over()
    for _ in range(config.persistent_after):
        mesh.imprint(first)
        mesh.presentation_over()
    assert len(mesh.groups) == 1 and mesh.group_pattern(0) @ first > 0.95
