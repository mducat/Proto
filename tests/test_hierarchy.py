from dataclasses import replace

import numpy as np

from proto.rate import CognitiveSystem, Config, Stimulus
from proto.rate.inhibition import InhibitoryLayer
from proto.rate.roles import RELATION, SOURCE, TARGET, RoleLearner, RoleWorld, hierarchy_config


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


def test_a_recall_group_follows_each_concept_and_is_linked_one_way_from_source_to_target():
    from proto.rate.roles import release_condition

    config = release_condition("settled, recall area")
    world = RoleWorld(config, 0, ("time",))
    learner = RoleLearner(config, world, 0, "areas")
    learner.learn_concepts(5)
    mesh = learner.system.mesh
    assert set(mesh.recall) == mesh.concepts
    recall = mesh.recall_units()
    assert np.allclose(mesh.patterns[recall > 0], 0)
    fact = world.facts[1]
    for _ in range(2):
        learner.present(fact, 400)
    labels = learner.labels()
    concept_of = {labels[g][0]: g for g in mesh.concepts}
    rs, rt = mesh.groups[mesh.recall[concept_of[fact.source]]], mesh.groups[mesh.recall[concept_of[fact.target]]]
    assert mesh.successors[np.ix_(rs, rt)].sum() > 0.5
    assert mesh.successors[np.ix_(rt, rs)].sum() == 0


def test_tiring_nodes_adapt_faster():
    config = replace(Config(), conjunction_nodes=True, node_adaptation=3.0)
    system = CognitiveSystem(config, seed=0)
    mesh = system.mesh
    mesh.imprint(rng_pattern(1))
    mesh.imprint(rng_pattern(2))
    node = mesh.bind([0, 1], t=0)
    gain = mesh._adaptation_gain()
    assert np.allclose(gain[mesh.groups[node]], 3.0) and np.allclose(gain[mesh.groups[0]], 1.0)


def test_content_coherence_leaves_out_concepts():
    from proto.rate.workspace import Workspace

    coherences = {}
    for content in (False, True):
        config = replace(hierarchy_config(), concept_area=True, content_coherence=content)
        world = RoleWorld(config, 0, ("place",))
        system = CognitiveSystem(config, 0)
        system.run(300, world.stimuli(0, world.area(SOURCE), 1.5))  # object 0: a copy and its concept
        system.run(300, world.stimuli(1, world.area(SOURCE), 1.5))  # object 1: another copy and concept
        mesh = system.mesh
        copy0 = next(g for g in range(len(mesh.groups)) if g not in mesh.concepts)
        concept1 = max(mesh.concepts)  # the second object's concept, unlinked to the first's copy
        mesh.activation[:] = 0.0
        mesh.activation[mesh.groups[copy0]] = 1.0
        mesh.activation[mesh.groups[concept1]] = 1.0
        workspace = Workspace(config)
        workspace.update(0, mesh)
        workspace.update(1, mesh)
        coherences[content] = workspace.coherence
    assert coherences[False] < 0.8 < coherences[True]


def overlap_during_a_place_fact(scan: bool) -> float:
    """Share of the steps of a place presentation in which the source and target copies are both active."""
    from proto.rate.roles import scan_condition

    config = scan_condition("scanned from the left" if scan else "at once")
    world = RoleWorld(config, 0, ("place",))
    learner = RoleLearner(config, world, 0, "areas")
    learner.learn_concepts(5)
    learner.learn_facts(10, 400, 0)  # the facts once learned: seen at once, their copies then hold each other
    labels = learner.labels()
    fact = world.facts[1]
    source = learner.system.mesh.groups[labels.index((fact.source, world.area(SOURCE)))]
    target = learner.system.mesh.groups[labels.index((fact.target, world.area(TARGET)))]
    both = []
    learner.system.observers.append(
        lambda r: both.append(min(r.activation[source].mean(), r.activation[target].mean()) > 0.5))
    learner.present(fact, 0)
    return float(np.mean(both))


def test_a_scanned_scene_never_holds_source_and_target_together():
    assert overlap_during_a_place_fact(False) > 0.5
    assert overlap_during_a_place_fact(True) < 0.1


def test_the_grid_world_has_a_transition_for_every_move_that_stays_on_the_grid():
    from proto.rate.roles import GRID, MOVES, planning_config

    world = RoleWorld(planning_config(), 0, grid=GRID)
    assert len(world.facts) == 14 and len(world.relations) == len(MOVES)
    up, down, left, right = world.relations
    assert world.move(0, right) == 1 and world.move(0, down) == 3
    assert world.move(0, up) is None and world.move(2, right) is None
    assert world.novel is None


def test_a_transition_lived_in_three_steps_gets_one_node_over_its_three_copies():
    from proto.rate.roles import GRID, planning_config

    config = planning_config()
    world = RoleWorld(config, 0, grid=GRID)
    learner = RoleLearner(config, world, 0, "areas")
    learner.learn_concepts(5)
    fact = world.facts[0]
    learner.present(fact, 400)
    mesh = learner.system.mesh
    labels = learner.labels()
    assert len(mesh.nodes) == 1
    (node,) = mesh.nodes
    bound = {labels[g] for g in range(len(mesh.groups))
             if g not in mesh.nodes and g not in mesh.concepts and mesh.bound(node, g)}
    assert bound == {(fact.source, world.area(SOURCE)), (fact.relation, world.area(RELATION)),
                     (fact.target, world.area(TARGET))}


def test_the_position_register_drives_only_the_source_copy_of_the_place_held():
    from proto.rate.roles import GRID, position_condition

    config, _ = position_condition("position updated")
    world = RoleWorld(config, 0, grid=GRID)
    learner = RoleLearner(config, world, 0, "areas")
    learner.learn_concepts(5)
    labels = learner.unit_labels()
    learner._hold(2, labels)
    held = np.flatnonzero(learner.system.held > 0)
    assert held.size and all(labels[int(u)] == (2, world.area(SOURCE)) for u in held)
    mesh = learner.system.mesh
    mesh.activation[:] = 0.0
    learner.system.mesh.recalling = True
    learner.system.run(100, learn=False)
    assert mesh.activation[held].mean() > mesh.activation[np.setdiff1d(np.arange(mesh.n_units), held)].mean()
