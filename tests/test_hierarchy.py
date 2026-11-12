from dataclasses import replace

import numpy as np

from proto import CognitiveSystem, Config, Stimulus
from proto.inhibition import InhibitoryLayer
from proto.roles import RELATION, SOURCE, TARGET, RoleWorld, hierarchy_config


def rng_pattern(seed: int, dim: int = 64) -> np.ndarray:
    return np.random.default_rng(seed).normal(size=dim)


def test_a_node_has_no_pattern_gets_no_input_and_keeps_its_links():
    config = replace(Config(), conjunction_nodes=True)
    system = CognitiveSystem(config, seed=0)
    mesh = system.mesh
    a, b = mesh.imprint(rng_pattern(1)), mesh.imprint(rng_pattern(2))
    node = mesh.bind([0, 1], t=0)
    units = mesh.groups[node]
    assert np.allclose(mesh.patterns[units], 0)
    assert np.allclose(mesh.input_drive(rng_pattern(1), 1.0)[units], 0)
    assert mesh.links[np.ix_(units, a)].min() == config.node_link
    assert mesh.bound(node, 0) and mesh.bound(node, 1)
    mesh.activation[units] = 1.0  # a node active alone: plain Hebbian depression would weaken its links
    before = mesh.links.copy()
    mesh.reinforce(1.0)
    assert np.allclose(mesh.links[np.ix_(units, b)], before[np.ix_(units, b)])


def test_two_objects_seen_together_make_one_node_and_seeing_them_again_makes_none():
    config = replace(Config(), conjunction_nodes=True, input_channels="two", plasticity="residual")
    system = CognitiveSystem(config, seed=0)
    x, y = rng_pattern(1), rng_pattern(2)
    system.mesh.imprint(x)
    system.mesh.imprint(y)
    for _ in range(3):
        system.run(300, [Stimulus(x, 1.5), Stimulus(y, 1.5)])
        system.run(300)
    assert len(system.mesh.nodes) == 1
    (node,) = system.mesh.nodes
    assert system.mesh.bound(node, 0) and system.mesh.bound(node, 1)


def test_inhibition_by_area():
    layer = InhibitoryLayer(Config())
    activation = np.array([1.0, 1.0, 1.0, 0.0])
    areas = np.array([0.0, 0.0, 1.0, 1.0])
    plain = layer(activation)
    assert np.allclose(plain, Config().inhibition * (3 - activation))
    split = layer(activation, areas)
    assert np.allclose(split, Config().inhibition * np.array([1, 1, 0, 1]))
    half = layer(activation, areas, across=0.5)
    assert np.allclose(half, Config().inhibition * np.array([1.5, 1.5, 1, 2]))


def concept_world(seed: int = 0) -> tuple[RoleWorld, CognitiveSystem]:
    config = replace(hierarchy_config(), concept_area=True)
    world = RoleWorld(config, seed, ("place",))
    system = CognitiveSystem(config, seed)
    return world, system


def test_the_identity_pathway_makes_concepts_and_its_input_is_predicted_by_them_only():
    world, system = concept_world()
    stimuli = world.stimuli(0, world.area(SOURCE), 1.5)
    assert [s.concept for s in stimuli] == [False, True]
    assert len(world.stimuli(0, world.area(SOURCE), 1.5, alone=False)) == 1
    system.run(300, stimuli)
    mesh = system.mesh
    assert len(mesh.concepts) == 1 and len(mesh.groups) == 2
    (concept,) = mesh.concepts
    copy = 1 - concept
    # seen alone, an object's copy and its concept get linked
    assert mesh.links[np.ix_(mesh.groups[copy], mesh.groups[concept])].mean() > 0.3
    # the identity pathway is predicted by the concept: its residual is small once the concept is active
    assert system.concept_residual < 0.7


def test_a_concept_drives_its_copies_only_in_thought():
    world, system = concept_world()
    system.run(300, world.stimuli(0, world.area(SOURCE), 1.5))
    mesh = system.mesh
    (concept,) = mesh.concepts
    copy = mesh.groups[1 - concept]
    external = np.zeros(mesh.n_units)
    reached = {}
    for perceiving, recalling in ((True, True), (False, False), (False, True)):
        mesh.perceiving, mesh.recalling = perceiving, recalling
        mesh.activation[:] = 0.0
        mesh.adaptation[:] = 0.0
        for _ in range(30):
            mesh.activation[mesh.groups[concept]] = 1.0  # the concept held
            mesh.update(external)
        reached[perceiving, recalling] = float(mesh.activation[copy].mean())
    assert reached[False, True] > 0.3  # in thought
    assert reached[True, True] < 0.1 and reached[False, False] < 0.1  # perceiving, or not recalling


def test_in_the_crossed_world_only_source_and_relation_together_tell_the_target():
    config = hierarchy_config(crossed=True)
    world = RoleWorld(config, 0, ("place",), crossed=True)
    assert len(world.facts) == 6 and len(world.relations) == 2
    assert world.roles_of(world.relations[0]) == [RELATION]
    for fact in world.facts:
        by_source = {f.target for f in world.facts if f.source == fact.source}
        by_relation = {f.target for f in world.facts if f.relation == fact.relation}
        assert len(by_source) == 2 and len(by_relation) == 3
        both = {f.target for f in world.facts if f.source == fact.source and f.relation == fact.relation}
        assert both == {fact.target}
    assert world.area(SOURCE) != world.area(TARGET) != world.area(RELATION)
