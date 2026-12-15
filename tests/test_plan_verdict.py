from dataclasses import replace

import numpy as np

from proto.rate import CognitiveSystem, Config
from proto.rate.agent import Agent, world_config
from proto.rate.goals.deliberation import reached_verdict
from proto.rate.mesh import Mesh
from proto.worlds.places import PlaceWorld, make_paths


def system_with_goals(priorities, voices, peaks=None):
    system = CognitiveSystem(replace(Config(), goal_accept=0.4, plan_veto=0.1), seed=0)
    for index, priority in enumerate(priorities):
        pattern = np.zeros(system.config.dim)
        pattern[index] = 1.0
        system.goals.add(pattern, priority)
    system.goals.voices[:] = voices
    system.goals.peaks[:] = voices if peaks is None else peaks
    return system


def test_no_goals_means_no_verdict():
    assert not reached_verdict(CognitiveSystem(Config(), seed=0))


def test_an_accepted_plan_has_a_verdict():
    assert reached_verdict(system_with_goals([1.0], [0.7]))


def test_a_state_voted_against_has_a_verdict():
    assert reached_verdict(system_with_goals([1.0, -1.0], [0.0, 0.7], peaks=[0.0, 0.7]))


def test_a_faint_vote_against_is_no_verdict():
    assert not reached_verdict(system_with_goals([1.0, -1.0], [0.0, 0.02], peaks=[0.0, 0.02]))


def test_forgetting_returns_the_budget_to_other_successors():
    mesh = Mesh(Config(), np.random.default_rng(0))
    for index in range(3):
        pattern = np.zeros(mesh.config.dim)
        pattern[index] = 1.0
        mesh.imprint(pattern)
    a, b, c = np.arange(3), np.arange(3, 6), np.arange(6, 9)
    mesh.successors[np.ix_(a, b)] = 0.3
    mesh.successors[np.ix_(a, c)] = 0.03
    outgoing = mesh.successors[a].sum(axis=1)
    mesh.forget_successors(a, b)
    assert mesh.successors[np.ix_(a, b)].sum() == 0
    assert np.allclose(mesh.successors[a].sum(axis=1), outgoing)


def test_forgetting_the_only_successor_leaves_nothing():
    mesh = Mesh(Config(), np.random.default_rng(0))
    for index in range(2):
        pattern = np.zeros(mesh.config.dim)
        pattern[index] = 1.0
        mesh.imprint(pattern)
    a, b = np.arange(3), np.arange(3, 6)
    mesh.successors[np.ix_(a, b)] = 0.3
    mesh.forget_successors(a, b)
    assert mesh.successors.sum() == 0


def small_world():
    return PlaceWorld(make_paths((0, 1, 2), (0, 3, 4)), {2: "food", 4: "water"})


def test_a_plan_is_not_learned_as_what_preceded_the_next_place():
    config = replace(world_config(), plan_stops_at_verdict=True)
    agent = Agent(config, small_world(), 0)
    agent.explore(5)
    agent.needs["food"] = 1.0
    agent.decide()
    assert agent.system.recorder.states == []


def test_reconfigured_agent_keeps_its_map_and_takes_the_new_rules():
    agent = Agent(world_config(), small_world(), 0)
    agent.explore(5)
    config = replace(world_config(), plan_stops_at_verdict=True)
    copy = agent.reconfigured(config, has_goals=False)
    assert np.array_equal(copy.system.mesh.links, agent.system.mesh.links)
    assert copy.config.plan_stops_at_verdict and copy.system.mesh.config.plan_stops_at_verdict
    assert copy.system.goals.voices.size == 0
    assert agent.system.goals.voices.size == 2 and not agent.config.plan_stops_at_verdict


def test_exploring_does_not_depend_on_goals():
    with_goals = Agent(world_config(), small_world(), 0, has_goals=True)
    without = Agent(world_config(), small_world(), 0, has_goals=False)
    with_goals.explore(10)
    without.explore(10)
    assert np.array_equal(with_goals.system.mesh.links, without.system.mesh.links)
    assert np.array_equal(with_goals.system.mesh.successors, without.system.mesh.successors)
    assert with_goals.place == without.place


def test_failed_plans_are_counted():
    world = PlaceWorld(make_paths((0, 1, 2), (0, 3, 4)), {2: "food", 4: "water"})
    agent = Agent(world_config(), world, 0)
    agent.follow((1,), "food")  # ends short of the food
    assert agent.failed_plans == 1
    agent.follow((2,), "food")  # reaches it
    assert agent.failed_plans == 1
    agent.follow((4,), "food")  # no path from here
    assert agent.failed_plans == 2
