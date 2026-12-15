import numpy as np
import pytest

from proto.rate import Config
from proto.rate.agent import Agent, world_config
from proto.worlds.places import PlaceWorld, make_paths


def make_world():
    return PlaceWorld(make_paths((0, 1, 2), (0, 3, 4)), {2: "food", 4: "water"})


def test_world_knows_neighbours_and_distances():
    world = make_world()
    assert world.neighbours(0) == [1, 3]
    assert world.distance(0, "food") == 2
    assert world.distance(2, "water") == 4
    assert world.distance(0, "gold") is None


def test_move_needs_a_path_and_reaching_a_resource_satisfies_the_need():
    agent = Agent(world_config(), make_world(), 0)
    agent.needs["food"] = 0.9
    assert not agent.move_to(2)
    assert agent.place == 0
    assert agent.move_to(1)
    assert agent.needs["food"] == 0.9
    assert agent.move_to(2)
    assert agent.needs["food"] == 0.0


def test_needs_rise_with_time_and_a_full_need_is_fatal():
    agent = Agent(world_config(), make_world(), 0)
    assert agent.live(10_000, need_rate=1e-4, deliberates=False) <= 10_500
    assert not agent.alive or max(agent.needs.values()) < 1


def test_plan_places_keep_the_walk_back_from_a_dead_end_but_not_resources():
    agent = Agent(world_config(), make_world(), 0)
    food_concept = len(agent.world.places)
    r = agent.config.replication
    states = ((0, 1, 2), (r, r + 1), (2 * r, food_concept * r), (r,))
    assert agent.plan_places(states) == (1, 2, 1)


def test_follow_stops_at_a_missing_path_and_at_the_target():
    agent = Agent(world_config(), make_world(), 0)
    assert agent.follow((1, 4)) == 1
    agent = Agent(world_config(), make_world(), 0)
    assert agent.follow((1, 2, 1)) == 2
    agent = Agent(world_config(), make_world(), 0)
    assert agent.follow((1, 2, 1, 0, 3, 4), "water") == 6
    assert agent.place == 4


@pytest.fixture(scope="module")
def explored():
    agent = Agent(world_config(), make_world(), 0)
    agent.explore(1000)
    return agent


def reach(agent, need, place):
    agent.place = 0
    agent.needs = {"food": 0.0, "water": 0.0}
    agent.needs[need] = 1.0
    return place in agent.decide().plan


def test_exploring_binds_a_resource_to_its_place(explored):
    n = explored.config.replication
    places = len(explored.world.places)
    food = explored.system.mesh.links[np.ix_(range(2 * n, 3 * n), range(places * n, (places + 1) * n))]
    assert food.mean() > 0.8


def test_the_need_chooses_the_plan_on_one_map(explored):
    assert reach(explored, "food", 2)
    assert reach(explored, "water", 4)


def test_deciding_leaves_the_map_and_the_weights_unchanged(explored):
    links = explored.system.mesh.links.copy()
    successors = explored.system.mesh.successors.copy()
    reach(explored, "water", 4)
    assert np.array_equal(links, explored.system.mesh.links)
    assert np.array_equal(successors, explored.system.mesh.successors)
    assert explored.system.mesh.recalling is False


def test_default_config_keeps_trained_chains_as_they_were():
    assert Config().return_inhibition == 0.0
    assert Config().successor_share_power == 1.0


def test_a_door_opens_once_per_key_and_lets_the_agent_back():
    from proto.worlds.places import key_world

    world = key_world()
    assert 3 not in world.neighbours(2) and 2 in world.neighbours(3)
    world.enter(8, 9)
    assert 3 in world.neighbours(2) and 6 in world.neighbours(5)
    world.enter(2, 3)
    assert not world.has_key and 3 not in world.neighbours(2) and 6 not in world.neighbours(5)
