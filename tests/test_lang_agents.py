"""Several agents in one network (`agents`, `channel`; `agent` in the protocol)."""

import pytest

from proto.lif.lang.compiler.compile import build, compile_net
from proto.lif.lang.runner.protocol import experiment

NET = """agents "a", "b"
index i : 3
input wipe
input cue : 3
bus say : 3
say[i] += cue[i]
bus heard : 3
channel heard <- say : w=HEARD
state kept : 3 cleared by wipe
kept[i] <- heard[i]
"""
PARAMS = """HOLD = {"w_recurrent": 0.8, "slow": 1.0}
say : w=12
heard : w=12
kept : w_recurrent=0.9, relay=12, clear=20
"""
PROTOCOL = """experiment TWOA
conditions "said", "cut"
seeds [0, 1]
measure told = correct("b kept")
measure own = wrong("a kept")
schedule:
    off recording
    agent "a"
    pulse cue[2] for 300
    wait 400
    agent "b"
    read kept over 200 above 20 as "b kept" expect 2
    agent "a"
    read kept over 200 above 20 as "a kept" expect None
"""


@pytest.fixture
def folder(tmp_path):
    for name, text in (("net", NET), ("consts", 'HEARD = 0 if condition == "cut" else 30\n'), ("params", PARAMS),
                       ("protocol", PROTOCOL)):
        (tmp_path / f"circuit.{name}").write_text(text, encoding="utf-8")
    return tmp_path


def test_each_agent_is_the_whole_circuit_and_the_channel_alone_joins_them(folder):
    _, net, _ = compile_net(folder, "said")
    one = net.circuit()
    _, pair = build(folder)("said")
    _, cut = build(folder)("cut")
    assert len(pair.populations) == 2 * len(one.populations)
    across = [p for p in pair.projections if p.source[:2] != p.target[:2]]
    assert len(across) == 6 and all("heard" in p.target and "say" in p.source for p in across)
    assert len(cut.projections) == 2 * len(one.projections) == len(pair.projections) - 6


def test_what_one_says_is_kept_by_the_other_and_not_by_itself(folder):
    e = experiment(folder)
    said, cut = e.run(("said", 0)), e.run(("cut", 0))
    assert said["told"] == 1 and said["own"] == 0
    assert cut["told"] == 0


REST = """experiment TWOR
conditions "said"
seeds [0]
measure deaf = correct("deaf")
measure told = correct("told")
measure held = correct("held")
schedule:
    off recording
    rest "b"
    agent "a"
    pulse cue[2] for 300
    wait 400
    rouse "b"
    agent "b"
    read kept over 200 above 20 as "deaf" expect 2
    agent "a"
    pulse cue[1] for 300
    wait 400
    agent "b"
    read kept over 200 above 20 as "told" expect 1
    rest "b"
    wait 600
    rouse "b"
    wait 300
    read kept over 200 above 20 as "held" expect 1
"""


def test_an_agent_at_rest_hears_nothing_on_the_gpu_keeps_what_it_held_and_brian2_computes_it_throughout(
        folder, monkeypatch):
    (folder / "circuit.protocol").write_text(REST, encoding="utf-8")
    e = experiment(folder)
    assert e.run(("said", 0))["deaf"] == 1  # Brian2 ignores the rest: b heard the first word
    try:
        rested = e.run_gpu([("said", 0)])[0]
    except ImportError:  # no GPU here
        return
    assert rested["deaf"] == 0 and rested["told"] == 1 and rested["held"] == 1  # at rest, deaf; what it held, kept
    monkeypatch.setenv("PROTO_NO_REST", "1")
    assert e.run_gpu([("said", 0)])[0]["deaf"] == 1  # the run to compare with: every agent computed throughout
