"""The tools for writing circuits that run no simulation: the static checker (`compiler.lint`), the bench (`only`,
`compiler.bench`), and the knobs found and moved by `runner.sensitivity`."""

from pathlib import Path

import numpy as np
import pytest

from proto.lif.lang import compile_net
from proto.lif.lang.compiler import lint
from proto.lif.lang.runner import sensitivity

NET = """
part "inputs"
    input tonic, a, b, c
part "logic"
    g = a & b : GATE                 # opened by b
    h = a & dead : GATE              # opened by a population nothing excites: never opened
    bus dead
    n = !c
    o = slow(any(g, h)) : w=3
    bus far
    far += h                         # reached only through the gate never opened
part "after"
    p = o & c : GATE
"""
PARAMS = "GATE = {w_relay: 8, w_hold: 30} ?T_GATE\nBIAS = 4 ?T_BIAS\nZERO = 0 ?T_ZERO\nfar : w=BIAS\n"

def gated(net: str) -> str:
    """The text of a test's circuit with `&` as the gate by disinhibition, as these tests were written (a file with
    no declaration reads it as a conjunction by a veto); one that declares what its `&` is is left."""
    return net if " conjunctions" in net else net + "\ngate conjunctions\n"


def folder(tmp_path: Path, net: str = NET, params: str = PARAMS, protocol: str | None = None) -> Path:
    (tmp_path / "circuit.net").write_text(gated(net), encoding="utf-8")
    (tmp_path / "circuit.consts").write_text("", encoding="utf-8")
    (tmp_path / "circuit.params").write_text(params, encoding="utf-8")
    if protocol is not None:
        (tmp_path / "circuit.protocol").write_text(protocol, encoding="utf-8")
    return tmp_path


PROTOCOL = """experiment T
conditions "intact"
seeds "T"
measure kept = expected()
schedule:
    on tonic
    pulse a, b for 200
    wait 300
"""


def test_lint_flags_what_cannot_fire(tmp_path):
    found = lint.lint(folder(tmp_path, protocol=PROTOCOL))
    assert found["no input"] == ["dead"]
    assert found["never on"] == ["c"]                          # the protocol never turns c on
    assert list(found["gates"]) == ["h", "p"]                  # their sources fire, their openers never do (c off)
    assert found["dead"] == ["far"]                            # reached only through h
    assert {"g", "o", "n"} <= found["fires"]
    assert "gates never opened (2)" in lint.report(found)


def test_lint_finds_where_a_protocol_that_waits_stops(tmp_path):
    """Its waits answered by chance reach the branches a wait that runs out does not: an input hidden by a variable
    of the same name is found with no run."""
    waiting = PROTOCOL + """    wait until o within 300
    if which is not None:
        pulse c for 100
"""
    found = lint.lint(folder(tmp_path, protocol=waiting))
    assert found["stops"] == [] and found["never on"] == []    # c is turned on, once `o` has answered
    found = lint.lint(folder(tmp_path, protocol=waiting + "        c = 3\n"))
    assert len(found["stops"]) == 1 and "'c'" in found["stops"][0] and "`pulse c for 100`" in found["stops"][0]
    assert "the protocol stops (1)" in lint.report(found)


def test_lint_weights_out_of_range(tmp_path):
    found = lint.lint(folder(tmp_path, params=PARAMS.replace("w_hold: 30", "w_hold: 400")))
    assert {name for name, _ in found["weights"]} == {"g_held", "h_held", "p_held"}


def test_reached_needs_a_gate_opener():
    from proto.lif.circuit import Circuit, Population, Projection

    pop = lambda name, **kw: Population(name, "", 20, **kw)  # noqa: E731
    exc = lambda name, s, t: Projection(name, s, t, "all", on_pre="ga_post += w", weight=8.0)  # noqa: E731
    inh = lambda name, s, t: Projection(name, s, t, "all", on_pre="gi_post += w", weight=30.0)  # noqa: E731
    circuit = Circuit((pop("a"), pop("b"), pop("g"), pop("g_hold", initial={"drive": "30.0*mV"})),
                      (exc("g_from_a", "a", "g"), inh("g_held", "g_hold", "g"), inh("g_release", "b", "g_hold")))
    assert lint.gates(circuit) == {"g": {"hold": "g_hold", "openers": ["b"], "sources": ["a"]}}
    assert lint.spontaneous(circuit) == {"g_hold"}
    assert "g" not in lint.reached(circuit, {"a", "g_hold"})
    assert "g" in lint.reached(circuit, {"a", "b", "g_hold"})


def test_only_cuts_the_circuit_to_its_parts_and_makes_inputs_of_the_rest(tmp_path):
    (tmp_path / "whole").mkdir()
    (tmp_path / "bench").mkdir()
    whole = compile_net(folder(tmp_path / "whole"))[1]
    c, net, L = compile_net(folder(tmp_path / "bench", NET + 'only "after"\n'))
    circuit = net.circuit()
    names = {p.name for p in circuit.populations}
    assert names == {"p", "p_hold", "o", "c", "tonic"}         # what reaches p made inputs; tonic kept
    assert net.bench_inputs == ["tonic", "c", "o"]
    assert net.kinds["o"] == "input (bench)" and net.kinds["c"] == "input"
    o = next(p for p in circuit.populations if p.name == "o")
    assert o.monitor == "o_spikes"
    assert {p.name for p in circuit.projections} == {"p_from_o", "p_held", "p_release"}
    assert len(whole.circuit().populations) > len(circuit.populations)
    with pytest.raises(KeyError, match="no part"):
        compile_net(folder(tmp_path / "bench", NET + 'only "nowhere"\n'))


def test_only_takes_a_pattern_and_a_part_by_its_start(tmp_path):
    c, net, L = compile_net(folder(tmp_path, NET + 'only "lo", "far*"\n'))
    names = {p.name for p in net.circuit().populations}
    assert {"g", "h", "n", "o", "far"} <= names and "p" not in names


def test_knobs_found_as_written_and_moved(tmp_path, monkeypatch):
    monkeypatch.setenv("T_BIAS", "9")                          # the environment is not read
    found = sensitivity.knobs(folder(tmp_path))
    assert found == {"T_GATE": {"w_relay": 8, "w_hold": 30}, "T_BIAS": 4, "T_ZERO": 0}
    moves = sensitivity.moves(found, 0.2)
    assert [m[0] for m in moves] == ["T_GATE.w_relay", "T_GATE.w_hold", "T_BIAS"]   # a zero is not moved
    assert moves[0][1:] == ({"T_GATE": "w_relay=6.4"}, {"T_GATE": "w_relay=9.6"})
    assert moves[2][1:] == ({"T_BIAS": "3.2"}, {"T_BIAS": "4.8"})
    assert [m[0] for m in sensitivity.moves(found, 0.2, "BIAS")] == ["T_BIAS"]


def test_a_set_knob_moved_changes_the_circuit(tmp_path, monkeypatch):
    f = folder(tmp_path)
    base = compile_net(f)[1].circuit()
    monkeypatch.setenv("T_GATE", "w_hold=36")
    moved = compile_net(f)[1].circuit()
    w = lambda circuit: {p.name: p.weight for p in circuit.projections}["g_held"]  # noqa: E731
    assert (w(base), w(moved)) == (30.0, 36.0)


def test_shapes_ranks_and_interaction():
    assert sensitivity.shape("loss", "loss") == "peak" and sensitivity.shape("noise", "gain") == "slope"
    assert sensitivity.shape("loss", "noise") == "edge" and sensitivity.shape("noise", "same") == "flat"
    rows = [("weak", (0.01, 0.05), (0.0, 0.05), (), "", True), ("strong", (-0.3, 0.05), (0.02, 0.05), (), "", True)]
    assert [r[0] for r in sensitivity.ranked(rows)] == ["strong", "weak"]
    base = np.array([0.2, 0.4, 0.6, 0.8])
    a, b = base + 0.1, base + 0.1
    ab = base + np.array([0.5, 0.52, 0.48, 0.5])               # more than the sum of the two moves: they interact
    x, se, n = sensitivity.interaction(base, a, b, ab)
    assert n == 4 and x == pytest.approx(0.3) and x > 2 * se
