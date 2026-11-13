import json
import re

import numpy as np
import pytest

from proto import Config
from proto.worlds.agent import Agent, world_config
from proto.viewers.agent import RecordingAgent, Sampler, apply_settings, main
from proto.worlds.places import PlaceWorld, make_paths


def small_world():
    return PlaceWorld(make_paths((0, 1, 2), (0, 3, 4)), {2: "food", 4: "water"})


def live(agent_class, record):
    agent = agent_class(world_config(), small_world(), 3)
    agent.explore(15)
    if record:
        agent.log = []
        agent.system.observers.append(Sampler(agent, 10, agent.system.t))
    lived = agent.live(6000, 1 / 3000)
    return agent, lived


def test_recording_does_not_change_the_life():
    plain, lived = live(Agent, record=False)
    recorded, recorded_lived = live(RecordingAgent, record=True)
    assert lived == recorded_lived
    assert plain.place == recorded.place and plain.needs == recorded.needs
    assert np.array_equal(plain.system.mesh.successors, recorded.system.mesh.successors)
    assert any(event["kind"] == "decide" for event in recorded.log)


def test_attempts_carry_peaks_and_a_vote_per_state():
    agent, _ = live(RecordingAgent, record=True)
    for event in agent.log:
        if event["kind"] == "decide":
            for attempt in event["attempts"]:
                assert len(attempt["votes"]) == len(attempt["states"])
                assert len(attempt["peaks"]) == len(agent.resource_patterns)


def test_settings_are_parsed_by_type():
    config = apply_settings(Config(), ["plan_attempts=3", "plan_veto=0.2", "plan_stops_at_verdict=True"])
    assert config.plan_attempts == 3 and config.plan_veto == 0.2 and config.plan_stops_at_verdict is True
    with pytest.raises(SystemExit):
        apply_settings(Config(), ["no_such_parameter=1"])
    with pytest.raises(SystemExit):
        apply_settings(Config(), ["plan_stops_at_verdict=maybe"])


def test_the_page_holds_the_recorded_life(tmp_path):
    out = tmp_path / "life.html"
    main(["--world", "hub", "--seed", "1", "--explore", "5", "--life", "3000", "--fatal", "2000",
          "--cut", "0-1", "--out", str(out)])
    page = out.read_text(encoding="utf-8")
    payload = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S).group(1)
    data = json.loads(payload)
    assert data["meta"]["lived"] > 0 and data["samples"] and data["events"]
    assert [0, 1] not in data["world_life"]["paths"] and [0, 1] in data["world_explored"]["paths"]
    assert len(data["samples"][0][3]) == len(data["names"])
    assert list((tmp_path / ".cache").glob("*.pkl"))
