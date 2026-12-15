"""The replay (`proto.lif.lang.viewer.replay`): the protocol's `world` and `display` lines, and the page's data."""

import json

import numpy as np

from proto.lif.lang.runner.protocol import Run, _runtime, translate
from proto.lif.lang.viewer.replay import VERSION, members, page, replay_data, series


class Bench:
    """Spikes by population, as a bench gives them."""

    def __init__(self, spikes: dict, size: int = 10):
        self.spikes = spikes
        self.sizes = {name: size for name in spikes}

    def spike_times(self, name):
        return np.asarray(self.spikes[name], float)


def firing(t0, t1, hz=100, size=10):
    return list(np.arange(t0, t1, 1000 / (hz * size)))


def test_world_and_display_lines_are_recorded_and_leave_the_run_alone():
    code = translate('world place p with x=1, y=2, label="lamp"\n'
                     'world note "the way is shut"\n'
                     'wait 100\n'
                     'world agent "agent" with at=p\n'
                     'display need as flag label "a need"\n'
                     'display current as one names ["a", "b"]\n')
    run = Run(0)
    scope = {**_runtime(run), "p": np.int64(3), "need": "need", "current": "current"}
    exec(code, scope)
    assert run.events == [] and run.t == 100
    assert run.world == [{"t": 0.0, "kind": "place", "id": 3, "fields": {"x": 1, "y": 2, "label": "lamp"}},
                         {"t": 0.0, "kind": "note", "id": "the way is shut", "fields": {}},
                         {"t": 100.0, "kind": "agent", "id": "agent", "fields": {"at": 3}}]
    assert run.displays == [{"stem": "need", "kind": "flag", "label": "a need", "names": None},
                            {"stem": "current", "kind": "one", "label": "current", "names": ["a", "b"]}]
    json.dumps(run.world)  # plain values only


def test_a_display_is_its_changes_over_the_run():
    bench = Bench({"need": firing(200, 600), "current_0": firing(0, 300), "current_1": firing(500, 800),
                   "want_0_1": firing(100, 400), "want_1_0": firing(100, 400), "other": []})
    assert members(bench.sizes, "want") == [("want_0_1", "0_1"), ("want_1_0", "1_0")]
    flag = series(bench, {"stem": "need", "kind": "flag"}, 1000.0)
    assert [v for _, v in flag] == [False, True, False] and flag[1][0] == 200.0
    one = series(bench, {"stem": "current", "kind": "one", "names": ["door", "key"]}, 1000.0)
    assert [v for _, v in one] == ["door", None, "key", None]
    many = series(bench, {"stem": "want", "kind": "set", "names": {"0_1": "at"}}, 1000.0)
    assert [v for _, v in many] == [[], ["at", "1_0"], []]
    assert series(bench, {"stem": "absent", "kind": "flag"}, 1000.0) == []


def test_the_page_holds_its_data_and_its_version():
    bench = Bench({"need": firing(200, 600)})
    info = {"world": [{"t": 0.0, "kind": "place", "id": 0, "fields": {"x": 0, "y": 0}},
                      {"t": 5000.0, "kind": "note", "id": "after the end", "fields": {}}],
            "displays": [{"stem": "need", "kind": "flag", "label": "a need", "names": None}],
            "questions": [{"label": "first 1", "t": 100.0}],
            "reads": [{"window": (300.0, 400.0), "kind": "first"}, {"got": 3, "kind": "ms", "t": 400.0}]}
    trace = [("first", "one", 2, 2, None), ("ms", None, None, 3, None)]
    data = replay_data(bench, info, trace, 1000.0, "L0 a title", "whole", 0)
    assert data["version"] == VERSION and data["format"] == "proto-replay"
    assert len(data["world"]) == 1  # what is after the end of the run is left out
    assert [m["kind"] for m in data["marks"]] == ["question", "read"] and data["marks"][1]["ok"]
    html = page(data)
    assert "const DATA = {" in html and '"a need"' in html and "/*DATA*/" not in html


def test_the_experiment_page_has_a_card_for_the_replay():
    """The page of `view` shows a run's replay in a frame: the replay's page given the run's data, escaped."""
    from importlib import resources

    template = resources.files("proto.lif.view").joinpath("motifs.html").read_text(encoding="utf-8")
    assert 'id="replayFrame"' in template and "replayCard(r);" in template
    assert 'D.replay_page.replace("/*DATA*/", () => data)' in template
    assert r'.replace(/<\//g, "<\\/")' in template  # a `</` of the data doesn't end the frame's script
