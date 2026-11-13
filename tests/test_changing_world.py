import numpy as np

from proto.worlds.agent import DANGER_HARM, Agent, world_config
from proto.worlds.places import PlaceWorld, make_paths


def make_world(danger=False):
    resources = {2: "food", 4: "water"}
    if danger:
        resources[1] = "danger"
    return PlaceWorld(make_paths((0, 1, 2), (0, 3, 4)), resources)


def test_danger_harms_only_while_needs_run_and_is_counted():
    agent = Agent(world_config(), make_world(danger=True), 0)
    agent.move_to(1)
    assert agent.dangers_entered == 1
    assert agent.needs["food"] == 0.0
    agent.move_to(0)
    agent.need_rate = 1e-9
    agent.move_to(1)
    assert agent.dangers_entered == 2
    assert agent.needs["food"] >= DANGER_HARM


def test_danger_can_be_fatal():
    agent = Agent(world_config(), make_world(danger=True), 0)
    agent.need_rate = 1e-9
    agent.needs["water"] = 0.9
    agent.move_to(1)
    assert not agent.alive


def test_a_world_without_danger_has_no_goal_for_it():
    assert Agent(world_config(), make_world(), 0).system.goals.voices.size == 2
    assert Agent(world_config(), make_world(danger=True), 0).system.goals.voices.size == 3


def test_danger_goal_votes_against():
    agent = Agent(world_config(), make_world(danger=True), 0)
    agent.needs["food"] = 1.0
    agent.decide()
    assert list(agent.system.goals.priorities) == [1.0, 0.0, -1.0]


def test_priorities_are_relative_to_the_strongest_need():
    agent = Agent(world_config(), make_world(), 0)
    agent.needs = {"food": 0.6, "water": 0.3}
    agent.decide()
    assert list(agent.system.goals.priorities) == [1.0, 0.5]


def test_a_missing_path_is_forgotten_in_both_directions():
    agent = Agent(world_config(), make_world(), 0)
    successors = agent.system.mesh.successors
    successors[np.ix_(agent.units_of(0), agent.units_of(4))] = 0.2
    successors[np.ix_(agent.units_of(4), agent.units_of(0))] = 0.2
    successors[np.ix_(agent.units_of(0), agent.units_of(1))] = 0.2
    assert agent.follow((4,)) == 0
    assert successors[np.ix_(agent.units_of(0), agent.units_of(4))].sum() == 0
    assert successors[np.ix_(agent.units_of(4), agent.units_of(0))].sum() == 0
    assert successors[np.ix_(agent.units_of(0), agent.units_of(1))].sum() > 0


def water_link_block(agent, place):
    n = agent.config.replication
    water = np.arange((len(agent.world.places) + 1) * n, (len(agent.world.places) + 2) * n)
    return np.ix_(agent.units_of(place), water)


def test_a_missing_resource_loses_its_link_to_the_place_on_a_plan():
    agent = Agent(world_config(), make_world(), 0)
    agent.system.mesh.links[water_link_block(agent, 3)] = 1.0
    agent.follow((3,), "water")
    assert agent.system.mesh.links[water_link_block(agent, 3)].sum() == 0


def test_control_keeps_what_failed():
    agent = Agent(world_config(), make_world(), 0)
    agent.learns_from_failure = False
    agent.system.mesh.links[water_link_block(agent, 3)] = 1.0
    agent.follow((3,), "water")
    assert agent.system.mesh.links[water_link_block(agent, 3)].sum() > 0
