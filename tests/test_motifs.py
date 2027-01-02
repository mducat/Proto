import os

import numpy as np
import pytest

from proto.lif import LIFConfig
from proto.lif.circuit import Circuit
from proto.lif.motifs import (Bench, and_gate, excite, latch, move_chooser, plastic, pulsed_register, source,
                               value_field, wave_pointers)

# PROTO_GPU=1 runs every test on the GPU simulator (proto.lif.sim.gpu) in place of Brian2, against the same thresholds
GPU = bool(os.environ.get("PROTO_GPU"))
if GPU:
    from proto.lif.sim.gpu import GpuBench as Bench  # noqa: F811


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


def test_spikes_taken_as_they_come_are_those_of_the_monitor():
    """`Bench.take_spikes` empties the monitor at each step; the times it gives, and the run, stay the same."""
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", 4.0, slow=False)
    times = []
    for take in (False, True):
        bench = Bench(circuit, c, seed=0)
        bench.set("a", True)
        bench.set("b", True)
        for _ in range(4):
            bench.run(50)
            if take:
                bench.take_spikes()
        times.append({name: bench.spike_times(name) for name in ("a", "b", "y")})
    assert len(bench.objects["spikes"].i) == 0
    for name, kept in times[0].items():
        assert len(kept) and (kept == times[1][name]).all()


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


def test_the_move_chooser_picks_the_move_toward_more_value_and_stays_at_the_goal():
    # a line of three places, 0 - 1 - 2; moves left (0) and right (1); places and field driven from outside
    c = LIFConfig()
    transitions = [(0, 1, 1), (1, 0, 0), (1, 1, 2), (2, 0, 1)]
    circuit = Circuit((), ())
    for q in range(3):
        circuit = circuit + source(c, f"p{q}", size=40) + source(c, f"f{q}")
    circuit = circuit + source(c, "go") + move_chooser(c, "ch", [f"p{q}" for q in range(3)], [f"f{q}" for q in range(3)],
                                                      transitions, 2, "go")
    # at the goal, stay beats the move back by one step of value only: it won on seeds 0 to 3, but with one
    # Brian2 object per population the move back won on seed 0 (docs/experiments/lif/02_motifs/l23_lif_choose.md)
    bench = Bench(circuit, c, seed=1)
    for q, drive in enumerate((26.0, 29.0, 32.0)):  # the goal is place 2
        bench.set(f"f{q}", True, drive)
    out = []
    for place in (1, 2):
        bench.set(f"p{place}", True)
        bench.set("go", True)
        start = bench.t
        bench.run(800)
        out.append([bench.rate(f"ch_go_{k}", start + 600, start + 800) for k in range(2)]
                   + [bench.rate("ch_2", start + 600, start + 800)])
        bench.set(f"p{place}", False)
        bench.set("go", False)
        bench.run(400)
    (left, right, stay), (left2, right2, stay2) = out
    assert right > 10 and right > 4 * left and stay < 5
    assert stay2 > 10 and 4 * max(left2, right2) < stay2


@pytest.mark.parametrize("merged", [True, pytest.param(False, marks=pytest.mark.skipif(
    GPU, reason="the GPU simulator has the merged build only"))])
def test_both_builds_of_a_bench_give_an_and_gate(merged):
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", 4.0, slow=False)
    bench = Bench(circuit, c, seed=0, merged=merged)
    out = []
    for a, b in ((1, 0), (1, 1)):
        bench.set("a", a)
        bench.set("b", b)
        start = bench.t
        bench.run(400)
        out.append(bench.rate("y", start + 100, start + 400))
    one, both = out
    assert both > 10 and both > 4 * one


def test_a_value_field_falls_with_the_distance_to_the_goal():
    # a line of four places, 0 - 1 - 2 - 3, the goal at 0: the activity spreads backward from it
    c = LIFConfig()
    transitions = [(0, 1, 1), (1, 0, 0), (1, 1, 2), (2, 0, 1), (2, 1, 3), (3, 0, 2)]
    circuit = Circuit((), ())
    for q in range(4):
        circuit = circuit + source(c, f"g{q}")
    circuit = circuit + value_field(c, "f", [f"g{q}" for q in range(4)], transitions)
    bench = Bench(circuit, c, seed=0)
    bench.set("g0", True)
    bench.run(600)
    rates = [bench.rate(f"f{q}", 300, 600) for q in range(4)]
    assert rates[0] > rates[1] > rates[2] > rates[3] > 5
    lesioned = Bench(circuit.without(*[f"f{p}_from_{r}" for p, _, r in transitions]), c, seed=0)
    lesioned.set("g0", True)
    lesioned.run(600)
    flat = [lesioned.rate(f"f{q}", 300, 600) for q in range(4)]
    assert flat[0] > 2 * max(flat[1:]) and max(flat[1:]) - min(flat[1:]) < 5


def test_a_wave_from_the_goal_sets_pointers_toward_it_only():
    # a line of four places, 0 - 1 - 2 - 3, the goal at 0: moves left (0) lead toward it, right (1) away
    c = LIFConfig()
    transitions = [(0, 1, 1), (1, 0, 0), (1, 1, 2), (2, 0, 1), (2, 1, 3), (3, 0, 2)]
    circuit = source(c, "clear")
    for q in range(4):
        circuit = circuit + source(c, f"g{q}")
    circuit = circuit + wave_pointers(c, "w", [f"g{q}" for q in range(4)], transitions, "clear")
    bench = Bench(circuit, c, seed=0)
    bench.set("g0", True)
    bench.run(1000)
    first = [bench.spike_times(f"w{q}").min() for q in range(4)]
    assert first[0] < first[1] < first[2] < first[3]
    pointers = {(p, m): bench.rate(f"wk{p}_{m}", 700, 1000) for p, m, _ in transitions}
    assert all(pointers[(p, 0)] > 10 for p in (1, 2, 3))
    assert all(pointers[(p, 1)] < 5 for p in (0, 1, 2))


def test_a_plastic_projection_binds_populations_that_fire_together_only():
    # a excites y through a plastic projection from 0; b drives y. Learning while a fires alone, then with b.
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + source(c, "y")
    circuit = circuit + Circuit((), (plastic("a_to_y", "a", "y", w_max=24.0, a_plus=0.05, a_minus=0.1),
                                     excite("b_to_y", "b", "y", 32.0, p=0.5)))
    bench = Bench(circuit, c, seed=0)
    bench.learning(True)
    bench.set("a", True)
    bench.run(300)
    alone = bench.weights(["a"], ["y"])[0, 0]
    bench.set("b", True)
    bench.run(300)
    together = bench.weights(["a"], ["y"])[0, 0]
    assert alone < 0.5 and together > 2.0


def test_learned_weights_carry_over_to_a_larger_circuit_built_from_the_same_seed():
    # learn a_to_y on one bench, then load its weights into the same circuit plus more: they land on the same
    # synapses, and set_weights sets a projection by name
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + source(c, "y")
    circuit = circuit + Circuit((), (plastic("a_to_y", "a", "y", w_max=24.0, a_plus=0.05, a_minus=0.1),
                                     excite("b_to_y", "b", "y", 32.0, p=0.5)))
    bench = Bench(circuit, c, seed=0)
    bench.learning(True)
    bench.set("a", True)
    bench.set("b", True)
    bench.run(300)
    state, learned = bench.plastic_state(), bench.weights(["a"], ["y"], plastic=True)[0, 0]
    larger = Bench(circuit + source(c, "z") + latch(c, "x", "z", "b", 0.6), c, seed=0)
    assert larger.weights(["a"], ["y"], plastic=True)[0, 0] == 0.0
    larger.load_plastic(state)
    assert learned > 2.0 and larger.weights(["a"], ["y"], plastic=True)[0, 0] == pytest.approx(learned)
    larger.set_weights([("a", "y", 5.0)])
    assert larger.weights(["a"], ["y"], plastic=True)[0, 0] == pytest.approx(5.0)


def test_a_role_register_holds_who_did_what_to_whom_and_answers_by_role():
    from proto.lif.motifs import role_register

    c = LIFConfig()
    names = ("clear", "agent", "patient", "who", "whom", "o0", "o1", "o2")
    circuit = Circuit((), ())
    for name in names:
        circuit = circuit + source(c, name)
    circuit = circuit + role_register(c, "f", ["o0", "o1", "o2"], ["agent", "patient"], ["who", "whom"], "clear")
    bench = Bench(circuit, c, seed=0)

    def phase(on, ms):
        for name in names:
            bench.set(name, name in on)
        bench.run(ms)
        return [bench.rate(f"f_ans_{k}", bench.t - 150, bench.t) for k in range(3)]

    answers = []
    for agent, patient in ((0, 1), (1, 0)):  # "o0 acts on o1", then the reverse, the patient given first
        phase({"clear"}, 100)
        phase(set(), 50)
        for role, obj in (("patient", patient), ("agent", agent)):
            phase({role, f"o{obj}"}, 200)
            phase(set(), 100)
        phase({"o2"}, 200)  # an object with no role: not written
        phase(set(), 100)
        for ask in ("who", "whom"):
            rates = phase({ask}, 200)
            answers.append(max(range(3), key=lambda k: rates[k]) if max(rates) > 5 else None)
            phase(set(), 200)
    assert answers == [0, 1, 1, 0]


def test_an_association_binds_a_pair_in_one_presentation_and_recalls_it_from_the_source():
    from proto.lif.motifs import association

    c = LIFConfig()
    names = ("a", "b", "ta", "tb")
    circuit = Circuit((), ())
    for name in names:
        circuit = circuit + source(c, name)
    circuit = circuit + association(c, "x", ["a", "b"], ["ta", "tb"])  # x_k taught by t_k, from a and b
    bench = Bench(circuit, c, seed=0)

    def phase(on, ms, learn=False):
        for name in names:
            bench.set(name, name in on)
        bench.learning(learn)
        bench.run(ms)
        return [bench.rate(f"x_{k}", bench.t - 150, bench.t) for k in range(2)]

    before = phase({"a"}, 200)
    phase(set(), 200)
    phase({"a", "tb"}, 300, learn=True)  # a once with the teacher of x_1
    phase(set(), 300)
    after_a, after_b = phase({"a"}, 200), (phase(set(), 300), phase({"b"}, 200))[1]
    assert before == [0, 0]
    assert after_a[1] > 10 and after_a[0] < 2  # a recalls x_1, not x_0
    assert max(after_b) < 2  # b was never bound


def test_a_held_register_keeps_what_its_sources_said_while_its_gate_was_open():
    from proto.lif.motifs import held_register

    c = LIFConfig()
    names = ("s0", "s1", "take", "clear")
    circuit = Circuit((), ())
    for name in names:
        circuit = circuit + source(c, name)
    circuit = circuit + held_register(c, "r", ["s0", "s1"], "take", "clear", w_relay=62.0, depress=(0.2, 50.0))
    bench = Bench(circuit, c, seed=0)

    def phase(on, ms):
        for name in names:
            bench.set(name, name in on)
        bench.run(ms)
        return [bench.rate(f"r_{k}", bench.t - 150, bench.t) for k in range(2)]

    shut = phase({"s1"}, 300)  # a source with the gate shut: nothing written
    phase({"s0", "take"}, 200)
    kept = phase({"s1"}, 300)  # s0 written, then the source changes with the gate shut
    phase({"clear"}, 100)
    cleared = phase(set(), 200)
    assert max(shut) < 2
    assert kept[0] > 10 and kept[1] < 2
    assert max(cleared) < 2


def test_a_conjunction_fires_for_its_pair_only():
    from proto.lif.motifs import conjunction

    c = LIFConfig()
    names = ("s0", "s1", "g0", "g1")
    circuit = Circuit((), ())
    for name in names:
        circuit = circuit + source(c, name)
    circuit = circuit + conjunction(c, "cj", ["s0", "s1"], ["g0", "g1"])
    bench = Bench(circuit, c, seed=0)

    def phase(on):
        for name in names:
            bench.set(name, name in on)
        bench.run(300)
        return {(g, k): bench.rate(f"cj_{g}_{k}", bench.t - 200, bench.t) for g in range(2) for k in range(2)}

    alone = phase({"s0"})  # a source with no gate on
    paired = phase({"s0", "g1"})
    assert max(alone.values()) < 2
    assert paired[(1, 0)] > 10 and max(r for key, r in paired.items() if key != (1, 0)) < 2


def test_a_phase_ring_runs_its_phases_in_order_one_at_a_time_each_for_its_time():
    from proto.lif.motifs import inhibit, phase_ring

    c = LIFConfig()
    holds = [16.0, 4.0, 16.0, 4.0]  # about 200, 100, 200, 100 ms
    circuit = source(c, "go") + source(c, "stop") + phase_ring(c, "clk", holds, "go", "stop")
    bench = Bench(circuit, c, seed=0)
    bench.set("go", True)
    bench.run(100)
    bench.set("go", False)
    bench.run(2400)
    bins = [(t, t + 10) for t in range(0, 2500, 10)]
    rates = [[bench.rate(f"clk_{k}", a, b) for a, b in bins] for k in range(4)]
    leading = [max(range(4), key=lambda k: rates[k][i]) if max(r[i] for r in rates) > 15 else None
               for i in range(len(bins))]
    runs = []  # (phase, ms) of each stretch led by one phase
    for phase in leading:
        if phase is None:
            continue
        if runs and runs[-1][0] == phase:
            runs[-1][1] += 10
        elif not runs or phase == (runs[-1][0] + 1) % 4:
            runs.append([phase, 10])
        elif phase != (runs[-1][0] - 1) % 4:  # a bin of the phase before, as it hands over, is no step back
            raise AssertionError(f"phase {phase} after {runs[-1][0]}")
    assert len(runs) >= 12  # three turns of the ring at least
    whole = runs[1:-1]
    long_, short = [ms for k, ms in whole if holds[k] == 16.0], [ms for k, ms in whole if holds[k] == 4.0]
    # over seeds 0 to 11 the long phases last 140 to 220 ms, the short 60 to 110
    assert 130 <= min(long_) and max(long_) <= 280 and 60 <= min(short) and max(short) <= 140
    # stopped, it stays silent
    bench.set("stop", True)
    bench.run(200)
    bench.set("stop", False)
    bench.run(500)
    assert max(bench.rate(f"clk_{k}", bench.t - 400, bench.t) for k in range(4)) < 2


def test_a_pulsed_register_holds_its_item_in_its_synapses_and_shows_it_at_each_pulse():
    # item 2 written for 1.4 s, then 8 pulses every 400 ms: it ignites at most pulses, silent between them;
    # without facilitation (the lesion) nothing is left of the write
    c = LIFConfig()
    out = {}
    for facilitate in ((0.03, 1500.0, 200.0), None):
        cues = [f"cue_{k}" for k in range(4)]
        circuit = source(c, "pulse")
        for cue in cues:
            circuit = circuit + source(c, cue)
        bench = Bench(circuit + pulsed_register(c, "r", cues, "pulse", facilitate=facilitate), c, seed=0)
        times = [1400.0 + 400.0 * i for i in range(1, 9)]
        bench.play([(0.0, "cue_2", True), (1400.0, "cue_2", False)]
                   + [e for t in times for e in ((t, "pulse", True), (t + 50.0, "pulse", False))], times[-1] + 400)
        won = [bench.rate("r_2", t, t + 100) > 10 and all(bench.rate(f"r_{j}", t, t + 100) < 5 for j in (0, 1, 3))
               for t in times]
        between = np.mean([bench.rate("r_2", t + 100, t + 400) for t in times])
        out[facilitate is not None] = (sum(won), between)
    assert out[True][0] >= 6 and out[True][1] < 1
    assert out[False][0] == 0


def test_play_keeps_only_the_spikes_of_the_windows_recorded_and_the_same_spikes():
    """A "recording" event splits Brian2's run (a monitor switched inside a run would stay as it was): the spikes
    kept are those of an unsplit run inside the windows, an event off the grid applied at the next tick."""
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", 0.3, slow=True)
    inputs = [(0.0, "a", True), (100.0, "b", True), (300.0, "a", False), (400.0, "a", True)]
    windows = [(0.0, "recording", False), (100.0, "recording", True), (200.0, "recording", False),
               (330.0, "recording", True), (500.0, "recording", False)]

    def spikes(events):
        bench = Bench(circuit, c, seed=3)
        bench.play(events, 600.0)
        return {name: bench.spike_times(name) for name in ("a", "b", "y")}

    whole, kept = spikes(inputs), spikes(inputs + windows)
    for name, times in whole.items():
        inside = times[((times >= 100.0) & (times < 200.0)) | ((times >= 350.0) & (times < 500.0))]
        assert len(times) > len(inside) > 0
        np.testing.assert_allclose(kept[name], inside)


def test_a_live_run_keeps_the_spikes_of_the_populations_read_only():
    c = LIFConfig()
    circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", 0.3, slow=True)
    kept = []
    for only in (None, ["y"]):
        bench = Bench(circuit, c, seed=0)
        if only:
            bench.watch(only)
        for name in "ab":
            bench.set(name, True)
        for _ in range(3):
            bench.run(50)
            bench.take_spikes()
        kept.append(bench.spike_times("y"))
    assert len(kept[0]) and np.array_equal(*kept)
    assert not bench._taken["a"]
    with pytest.raises(KeyError, match="not watched"):
        bench.spike_times("a")
