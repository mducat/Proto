import json
import re

import numpy as np
import pytest

from proto.rate import Config
from proto.rate.agent import Agent, world_config
from proto.rate.viewers.agent import RecordingAgent, Sampler, apply_settings, main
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


def test_the_fact_graph_reads_each_fact_from_its_own_units():
    from types import SimpleNamespace

    from proto.lif.view.motifs import FACT_LINKS, fact_graph

    x = SimpleNamespace(UNITS=3, OBJECTS=4, STORED=2)
    facts = [(0, 0, 1), (1, 1, 2)]  # unit j of pu learned fact n's agent and relation, unit 2 - n of au its patient
    units = {(0, 0, 1): (0, 2), (1, 1, 2): (1, 1)}

    class Bench:
        def weights(self, sources, targets, plastic=False):
            w = np.zeros((len(sources), len(targets)))
            for (r, a, b), (j, k) in units.items():
                pool, obj = (j, a) if targets[0].startswith("pu") else (k, b)
                w[obj, pool] += 5
                w[x.OBJECTS + r, pool] += 5
            return w

    series = {}
    for kind, link in FACT_LINKS.items():
        for j in range(x.UNITS):
            for q in range(x.OBJECTS):
                series["{}>{}".format(*link(j, j, q, q))] = [0.0, 0.0]
    series["pu_0>pa_1"] = [0.0, 7.0]  # the first fact's recall, learned in the second phase
    data = {"weights": {"times": [0.0, 500.0], "series": series}}
    g = fact_graph(Bench(), x, facts, {(0, 0, 1): 100.0}, data)
    assert "weights" not in data and g["objects"] == [0, 1, 2] and g["times"] == [0.0, 500.0]
    first, second = g["facts"]
    assert (first["unit"], first["agent_unit"], second["unit"], second["agent_unit"]) == (0, 2, 1, 1)
    assert first["links"]["recall"] == [0.0, 7.0] and second["links"]["recall"] == [0.0, 0.0]
    assert first["shown"] == 100.0 and second["shown"] is None


def test_the_motif_scenes_are_registered_once_by_experiment():
    from proto.lif.view.motifs.common import scenes

    every = scenes()
    names = [s.name for s in every]
    assert len(names) == len(set(names)) and {"and", "amplified_steps", "pulsed_register"} <= set(names)
    assert [s.experiment for s in every] == sorted(s.experiment for s in every)
    assert {s.name for s in every if s.gpu} >= {"learned", "planner", "clock", "held_step", "amplified_steps"}
    assert not any(s.gpu for s in every if s.experiment < 25)  # the motifs alone run on Brian2
