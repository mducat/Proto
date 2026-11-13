import pytest

from proto.lif import LIFConfig
from proto.lif.motifs import Bench, and_gate, latch, source


def test_circuits_compose_and_refuse_a_name_used_twice():
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", 4.0, slow=False)
    assert [p.name for p in circuit.populations] == ["a", "b", "y"]
    assert {p.name for p in circuit.projections} == {"y_from_a", "y_from_b"}
    with pytest.raises(ValueError):
        source(c, "a") + source(c, "a")


def rates(circuit, c, read, inputs, steps):
    bench = Bench(circuit, c, seed=0)
    out = []
    for setting, duration in steps:
        for name, on in zip(inputs, setting):
            bench.set(name, on)
        start = bench.t
        bench.run(duration)
        out.append(bench.rate(read, start + 100, start + duration))
    return out


def test_an_and_gate_fires_with_both_inputs_only():
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", 0.3, slow=True)
    none, a, b, both = rates(circuit, c, "y", ("a", "b"), [((0, 0), 400), ((1, 0), 400), ((0, 1), 400), ((1, 1), 400)])
    assert none == 0 and both > 10 and both > 4 * max(a, b)


def test_a_latch_holds_after_its_set_and_stops_at_its_reset():
    c = LIFConfig()
    circuit = source(c, "s") + source(c, "r") + latch(c, "m", "s", "r", 0.6, slow=True, w_ei=4.0, w_ie=8.0)
    before, set_, held, reset, after = rates(circuit, c, "m", ("s", "r"),
                                             [((0, 0), 300), ((1, 0), 200), ((0, 0), 800), ((0, 1), 200), ((0, 0), 600)])
    assert before == 0 and held > 20 and after < 2
