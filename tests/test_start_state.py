from dataclasses import replace

import numpy as np

from proto.rate import Config
from proto.rate.agent import RESOURCES, Agent, large_world_config
from proto.rate.goals.units import GoalUnits
from proto.worlds.places import PlaceWorld, make_paths


def test_silence_forgets_voices_and_peaks():
    goals = GoalUnits(Config())
    goals.add(np.ones(Config().dim))
    goals.voices[:] = 0.5
    goals.peaks[:] = 0.7
    goals.silence()
    assert goals.voices[0] == 0 and goals.peaks[0] == 0


def hungry_on_danger(judges_start: bool):
    world = PlaceWorld(make_paths((0, 1, 2, 3)), {0: "water", 1: "danger", 3: "food"})
    config = replace(large_world_config(), plan_judges_start=judges_start)
    agent = Agent(config, world, 0)
    agent.explore(300)
    agent.place = 1
    agent.needs = {resource: 0.0 for resource in RESOURCES}
    agent.needs["food"] = 1.0
    return agent.decide()


def test_judging_the_start_blocks_an_agent_standing_on_danger():
    decision = hungry_on_danger(judges_start=True)
    assert decision.deliberation.outcome == "stuck" and decision.plan == ()


def test_goals_that_listen_after_the_start_let_it_plan_its_way_out():
    decision = hungry_on_danger(judges_start=False)
    assert decision.deliberation.outcome == "accepted" and 3 in decision.plan
