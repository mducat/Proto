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


def test_a_selector_lets_the_strongest_input_through():
    from proto.lif.motifs import selector

    c = LIFConfig()
    circuit = source(c, "i0") + source(c, "i1") + selector(c, "s", ["i0", "i1"], w_in=6.0, w_self=0.4, w_ei=4.0, w_ie=8.0)
    bench = Bench(circuit, c, seed=0)
    bench.set("i0", True, 22.0)
    bench.set("i1", True, 25.0)
    bench.run(500)
    weak, strong = bench.rate("s_0", 100, 500), bench.rate("s_1", 100, 500)
    assert strong > 10 and weak < strong / 5


def test_a_register_is_written_only_through_its_gate_and_holds_the_last_item():
    from proto.lif.motifs import register

    c = LIFConfig()
    circuit = source(c, "x0") + source(c, "x1") + source(c, "g")
    circuit = circuit + register(c, "r", ["x0", "x1"], "g", w_gate=4.0, w_write=32.0, w_self=0.6, w_ei=4.0, w_ie=8.0)
    bench = Bench(circuit, c, seed=0)

    def phase(gate, on, duration):
        bench.set("g", gate)
        bench.set("x0", on == 0)
        bench.set("x1", on == 1)
        start = bench.t
        bench.run(duration)
        return [bench.rate(f"r_{k}", start + 100, start + duration) for k in range(2)]

    phase(1, 0, 200)
    held = phase(0, None, 500)
    ungated = phase(0, 1, 300)
    phase(1, 1, 200)
    last = phase(0, None, 500)
    assert held[0] > 15 and held[1] < 2
    assert ungated[1] < 2 and ungated[0] > 15
    assert last[1] > 15 and last[0] < 2


def test_the_position_register_takes_one_move_and_only_one():
    from proto.lif.motifs import position_register

    c = LIFConfig()
    transitions = [(0, 0, 1), (1, 0, 2)]  # a line of three places, one move: 0 -> 1 -> 2
    circuit = source(c, "copy") + source(c, "m0")
    for q in range(3):
        circuit = circuit + source(c, f"h{q}")
    circuit = circuit + position_register(c, "pos", 3, ["m0"], [f"h{q}" for q in range(3)], "copy", transitions)
    bench = Bench(circuit, c, seed=0)
    for name, on, duration in (("h0", True, 200), ("h0", False, 300), ("m0", True, 200), ("m0", False, 200),
                               ("copy", True, 200), ("copy", False, 300)):
        bench.set(name, on)
        bench.run(duration)
    t = bench.t
    rates = [bench.rate(f"pos_{q}", t - 150, t) for q in range(3)]
    assert rates[1] > 15 and rates[0] < 2 and rates[2] < 2  # one step, not two


def node_rates(circuit, c):
    """A node's rate with the place alone (held at 83 Hz), the move alone, and both."""
    bench = Bench(circuit, c, seed=0)
    out = []
    for place, move in ((35.0, False), (None, True), (25.0, True)):
        if place:
            bench.set("place", True, place)
            bench.run(1000)
        bench.set("move", move)
        start = bench.t
        bench.run(200)
        out.append(bench.rate("y", start, start + 200))
        bench.set("place", False)
        bench.set("move", False)
        bench.run(500)
    return out


def test_a_gate_by_disinhibition_passes_its_input_only_while_released():
    from proto.lif.motifs import gated

    c = LIFConfig()
    circuit = source(c, "place", size=40) + source(c, "move") + gated(c, "y", "place", "move", 6.0, 10.0, 10.0)
    place, move, both = node_rates(circuit, c)
    assert move == 0 and place < 3 and both > 15


def test_depressing_synapses_level_off_the_drive_of_an_input_held():
    c = LIFConfig()
    rates = {}
    for depress in (None, (0.3, 300.0)):
        w = 6.0 if depress is None else 70.0
        circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", w, False, depress=depress)
        bench = Bench(circuit, c, seed=0)
        out = []
        for drive in (25.0, 50.0):  # about 47 and 129 Hz
            bench.set("a", True, drive)
            start = bench.t
            bench.run(500)
            out.append(bench.rate("y", start + 100, start + 500))
            bench.set("a", False)
            bench.run(300)
        rates[depress is None] = out
    fast, depressing = rates[True], rates[False]
    assert fast[1] > 3 * fast[0] + 5  # a fast input alone drives the output more as it fires faster
    assert depressing[1] <= depressing[0] + 2  # a depressing one doesn't
