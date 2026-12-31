"""The GPU simulator (proto.lif.sim.gpu) against Brian2's bench: the same synapses, and runs reproducible to the bit.
The motifs' own tests run on it with PROTO_GPU=1 (tests/test_motifs.py)."""

import numpy as np
import pytest

cp = pytest.importorskip("cupy")
try:
    cp.cuda.runtime.getDeviceCount()
except cp.cuda.runtime.CUDARuntimeError:
    pytest.skip("no CUDA device", allow_module_level=True)

from proto.lif import LIFConfig  # noqa: E402
from proto.lif.circuit import Circuit  # noqa: E402
from proto.lif.sim.gpu import GpuBench  # noqa: E402
from proto.lif.motifs import Bench, and_gate, excite, gated, latch, plastic, source  # noqa: E402


def circuit_of_every_synapse(c):
    # plain fast and slow, inhibitory (inside the latch and the gate), depressing, and plastic synapses (fast and slow)
    circuit = source(c, "a") + source(c, "b") + source(c, "y") + and_gate(c, "and", "a", "b", 4.0, slow=True)
    circuit = circuit + latch(c, "hold", "a", "b", 0.6) + gated(c, "g", "a", "b", 7.0, 16.0, 16.0, depress=(0.2, 50.0))
    return circuit + Circuit((), (plastic("a_to_y", "a", "y", 24.0, 0.05, 0.1), plastic("b_to_y", "b", "y", 12.0, 0.05, 0.1),
                                  plastic("b_to_y_slow", "b", "y", 2.0, 0.05, 0.1, slow=True),
                                  excite("a_dep", "a", "y", 3.0, depress=(0.3, 300.0), p=0.5)))


def test_the_gpu_draws_the_synapses_brian2_draws():
    c = LIFConfig()
    circuit = circuit_of_every_synapse(c)
    brian, gpu = Bench(circuit, c, seed=3), GpuBench(circuit, c, seed=3)
    names = [p.name for p in circuit.populations]
    assert np.allclose(brian.weights(names, names), gpu.weights(names, names))
    assert [len(w) for w in brian.plastic_state()] == [len(w) for w in gpu.plastic_state()]


def test_a_weight_asked_again_is_read_as_it_stands():
    # `weights` keeps where the synapses of a question lie: a second read gives the weights of its moment, in a
    # batch as alone, and equals a read that kept nothing
    c = LIFConfig()
    circuit = circuit_of_every_synapse(c)
    from proto.lif.sim.gpu import GpuBatch
    batch = GpuBatch([(circuit, 2), (circuit, 5)], c)
    names = [p.name for p in circuit.populations]
    asked = [(["a", "b"], ["y"], False), (names, names, False), (["a", "b"], ["y"], True), (["a"], ["y"], False)]
    before = [[copy.weights(*q) for q in asked] for copy in batch.copies]
    for copy in batch.copies:
        for name in ("a", "b", "y"):
            copy.set(name, True)
    batch.run(300)                                         # the plastic links learn
    batch.copies[1].set_weights([("a", "y", 0.123)])       # and one link is set, in the second copy alone
    for k, copy in enumerate(batch.copies):
        again = [copy.weights(*q) for q in asked]
        copy._found.clear()
        fresh = [copy.weights(*q) for q in asked]
        assert all(np.array_equal(x, y) for x, y in zip(again, fresh))
        assert not np.array_equal(again[0], before[k][0])  # the weights moved, and the read follows them
        assert np.isclose(again[3][0, 0], 0.123) == (k == 1)


def test_a_seed_gives_the_same_run_twice_and_learns_as_brian2_does():
    c = LIFConfig()
    circuit = circuit_of_every_synapse(c)
    runs = []
    for _ in range(2):
        bench = GpuBench(circuit, c, seed=1)
        bench.set("a", True)
        bench.set("b", True)
        bench.set("y", True)
        bench.run(300)
        runs.append((bench.spike_times("y"), bench.spike_times("and"), bench.plastic_state()))
    (y1, and1, w1), (y2, and2, w2) = runs
    assert np.array_equal(y1, y2) and np.array_equal(and1, and2)
    assert all(np.array_equal(a, b) for a, b in zip(w1, w2))
    # a and b fire with y: both links bind, about as much as on Brian2 (the noise differs)
    brian = Bench(circuit, c, seed=1)
    for name in ("a", "b", "y"):
        brian.set(name, True)
    brian.run(300)
    for gpu_w, brian_w in zip(w1, brian.plastic_state()):
        assert gpu_w.mean() > 0.2 and abs(gpu_w.mean() - brian_w.mean()) < 0.25 * brian_w.mean()


def test_a_copy_in_a_batch_gives_the_run_it_gives_alone():
    # three copies: two seeds of one circuit, one lesioned circuit; each with its own inputs and learning
    from proto.lif.sim.gpu import GpuBatch

    c = LIFConfig()
    full = circuit_of_every_synapse(c)
    lesioned = full.without("a_dep")
    plans = [(full, 1, ("a", "y"), True), (full, 2, ("a", "b", "y"), False), (lesioned, 1, ("b", "y"), True)]
    batch = GpuBatch([(circuit, seed) for circuit, seed, _, _ in plans], c)
    events = [[(0.0, name, True) for name in on] + [(0.0, "learning", learn), (150.0, "learning", False)]
              for _, _, on, learn in plans]
    batch.play(events, 300.0)
    for copy, (circuit, seed, on, learn) in zip(batch.copies, plans):
        alone = GpuBench(circuit, c, seed=seed)
        alone.play([(0.0, name, True) for name in on] + [(0.0, "learning", learn), (150.0, "learning", False)],
                   300.0)
        for name in ("y", "and", "hold"):
            assert np.array_equal(copy.spike_times(name), alone.spike_times(name))
        assert all(np.array_equal(a, b) for a, b in zip(copy.plastic_state(), alone.plastic_state()))
        names = [p.name for p in circuit.populations]
        assert np.array_equal(copy.weights(names, names), alone.weights(names, names))


def test_steps_replayed_from_cuda_graphs_give_the_run_launched_step_by_step(monkeypatch):
    # stretches of 500 steps from a graph, the rest launched one by one; inputs and learning changed between runs,
    # and runs of 5, 73.4 and 126.6 ms, so that steps fall on both sides of a stretch
    from proto.lif.sim import gpu

    c = LIFConfig()
    circuit = circuit_of_every_synapse(c)
    runs = []
    for graphs in (False, True):
        monkeypatch.setattr(gpu, "GRAPHS", graphs)
        bench = GpuBench(circuit, c, seed=4)
        bench.play([(0.0, "a", True), (0.0, "y", True), (0.0, "learning", True), (100.0, "b", True),
                    (150.0, "learning", False), (250.0, "a", False)], 300.0, every=50.0)
        for ms in (5.0, 73.4, 126.6):
            bench.run(ms)
        names = [p.name for p in circuit.populations]
        runs.append(([bench.spike_times(name) for name in names], bench.plastic_state(), bench.t,
                     bench.weights(names, names)))
    (s1, w1, t1, m1), (s2, w2, t2, m2) = runs
    assert t1 == t2 and sum(len(x) for x in s1) > 1000
    assert all(np.array_equal(a, b) for a, b in zip(s1, s2))
    assert all(np.array_equal(a, b) for a, b in zip(w1, w2)) and np.array_equal(m1, m2)


def test_a_copy_records_only_the_populations_it_watches():
    from proto.lif.sim.gpu import GpuBatch

    c = LIFConfig()
    circuit = circuit_of_every_synapse(c)
    batch = GpuBatch([(circuit, 1), (circuit, 1)], c)
    batch.copies[0].watch(["y"])
    batch.play([[(0.0, name, True) for name in ("a", "b", "y")]] * 2, 200.0)
    watched, every = batch.copies
    assert np.array_equal(watched.spike_times("y"), every.spike_times("y")) and len(every.spike_times("y"))
    assert len(every.spike_times("and"))
    with pytest.raises(KeyError):  # not recorded: an error, not an empty train a measure would read as silence
        watched.spike_times("and")


def test_a_population_added_that_feeds_nothing_leaves_the_run_as_it_was():
    # each projection drawn from its own generator, each neuron's noise keyed by its population (from L46)
    c = LIFConfig()
    circuit = circuit_of_every_synapse(c)
    more = Circuit(source(c, "idle").populations + source(c, "z").populations,
                   (excite("a_to_idle", "a", "idle", 5.0), excite("z_to_idle", "z", "idle", 5.0)))
    runs = []
    for built in (circuit, more + circuit):  # the new populations first: every neuron's place moves
        bench = GpuBench(built, c, seed=2)
        for name in ("a", "b", "y"):
            bench.set(name, True)
        bench.run(200)
        runs.append([bench.spike_times(name) for name in ("y", "and", "hold", "g")])
        names = [p.name for p in circuit.populations]
        runs[-1].append(bench.weights(names, names))
    assert all(np.array_equal(x, y) for x, y in zip(*runs))
    brian = [Bench(built, c, seed=2) for built in (circuit, more + circuit)]
    names = [p.name for p in circuit.populations]
    assert np.array_equal(brian[0].weights(names, names), brian[1].weights(names, names))


def test_facilitating_synapses_transmit_as_brian2s_do():
    # without noise both simulators are deterministic: the same spikes, to the step, through synapses that
    # facilitate (L48); the same synapses at the use at rest, depressing only, never fire y
    from dataclasses import replace

    c = replace(LIFConfig(), noise=0.0)
    for facilitate in ((0.1, 500.0, 100.0), None):
        kind = {"facilitate": facilitate} if facilitate else {"depress": (0.1, 100.0)}
        circuit = source(c, "a") + source(c, "y") + Circuit((), (excite("a_y", "a", "y", 40.0, p=0.5, **kind),))
        times = []
        for make in (Bench, GpuBench):
            bench = make(circuit, c, seed=0)
            bench.set("a", True)
            bench.run(400)
            times.append(np.sort(bench.spike_times("y")))
        brian, gpu = times
        assert len(brian) == len(gpu) and np.allclose(brian, gpu, atol=0.15)
        assert (len(brian) > 100) == (facilitate is not None)


def test_bound_synapses_are_written_by_three_signals_and_erased_as_brian2s_are():
    # a link written in one go (`bind`): only while its source, its target and its gate fire together; read back by
    # the source alone, which leaves it as it is; erased by its clear. Without noise both simulators give the same
    # weights after each phase and the same spikes, to the step
    from dataclasses import replace

    from proto.lif.motifs import bind, drive_for

    c = replace(LIFConfig(), noise=0.0)
    circuit = source(c, "a") + source(c, "y") + source(c, "gate") + source(c, "clear")
    circuit = circuit + Circuit((), (bind("a_y", "a", "y", 12.0, gate="gate", clear="clear"),))
    phases = [({"a", "y"}, 0.0),             # no gate: nothing written
              ({"a", "gate"}, 0.0),          # the target silent: nothing written
              ({"y", "gate"}, 0.0),          # the source silent
              ({"a", "y", "gate"}, 12.0),    # the three: written whole
              ({"a"}, 12.0),                 # read: y fires through the link, which stays
              ({"clear"}, 0.0),              # erased, before the link is used again
              ({"a"}, 0.0)]                  # and reads nothing
    seen = []
    for make in (Bench, GpuBench):
        bench = make(circuit, c, seed=0)
        weights, rates = [], []
        for on, _ in phases:
            for name in ("a", "y", "gate", "clear"):
                bench.set(name, drive_for(100.0) if name in on else False)  # over 1 / window, 50 Hz
            start = bench.t
            bench.run(150)
            for name in on:  # a silence between phases, longer than the window: a spike counts for 20 ms
                bench.set(name, False)
            bench.run(50)
            weights.append(float(bench.weights(["a"], ["y"])[0, 0]))
            rates.append(bench.rate("y", start, bench.t))
        seen.append((weights, rates, np.sort(bench.spike_times("y"))))
    (brian_w, brian_rates, brian_y), (gpu_w, gpu_rates, gpu_y) = seen
    assert gpu_w == pytest.approx([w for _, w in phases])
    assert brian_w == pytest.approx(gpu_w)
    assert gpu_rates[4] > 20 and gpu_rates[6] == 0 and gpu_rates[1] == 0
    assert len(brian_y) == len(gpu_y) and np.allclose(brian_y, gpu_y, atol=0.15)


def test_a_bound_synapse_needs_sustained_firing():
    # an end under 1 / window (20 ms: 50 Hz) writes nothing, however long: two of its spikes are never within the
    # window. A leak of a few Hz through a write signal, or a stray spike of a target, leaves the store as it was
    from dataclasses import replace

    from proto.lif.motifs import bind, drive_for

    c = replace(LIFConfig(), noise=0.0)
    circuit = source(c, "a") + source(c, "y") + source(c, "gate")
    circuit = circuit + Circuit((), (bind("a_y", "a", "y", 12.0, gate="gate"),))
    for hz_a, hz_y, written in ((30.0, 100.0, False), (100.0, 30.0, False), (100.0, 100.0, True)):
        bench = GpuBench(circuit, c, seed=0)
        bench.set("a", drive_for(hz_a))
        bench.set("y", drive_for(hz_y))
        bench.set("gate", drive_for(100.0))
        bench.run(1000)
        assert (bench.weights(["a"], ["y"])[0, 0] > 0) == written


def test_inhibitory_plasticity_changes_the_weights_as_on_brian2():
    # without noise both simulators are deterministic: the same spikes to the step, and the same weights learned, up
    # where the target fires above the rule's rate and down where it is silent
    from dataclasses import replace

    from proto.lif.motifs import balance

    c = replace(LIFConfig(), noise=0.0)
    for on, drive in ((True, 25.0), (False, 0.0)):
        circuit = source(c, "i") + source(c, "e") + Circuit((), (
            balance("i_to_e", "i", "e", 2.0, rate=1.0, eta=0.2, w_max=6.0, tau=20.0),))
        gpu, brian = (B(circuit, c, seed=1) for B in (GpuBench, Bench))
        for bench in (gpu, brian):
            bench.set("i", True, 25.0)
            bench.set("e", on, drive)
            bench.run(400)
        assert np.array_equal(np.round(gpu.spike_times("e") / c.dt), np.round(brian.spike_times("e") / c.dt))
        w_gpu, w_brian = gpu.plastic_state()[0], brian.plastic_state()[0]
        assert np.allclose(w_gpu, w_brian, atol=1e-3)
        assert w_gpu.mean() > 2.05 if on else w_gpu.mean() < 1.95, (on, w_gpu.mean())


def test_inhibitory_plasticity_settles_near_its_rate_on_both_simulators():
    from proto.lif.motifs import balance

    c = LIFConfig()
    circuit = source(c, "i") + source(c, "e") + Circuit((), (
        balance("i_to_e", "i", "e", 0.0, rate=8.0, eta=0.2, w_max=30.0),))
    rates = []
    for bench in (GpuBench(circuit, c, seed=1), Bench(circuit, c, seed=1)):
        bench.set("i", True, 25.0)
        bench.set("e", True, 25.0)
        bench.run(8000)
        rates.append(bench.rate("e", 5000, 8000))
    assert all(4.0 < r < 14.0 for r in rates), rates  # about 47 Hz without it


def _rewarded(c):
    from proto.lif.motifs import reward

    return source(c, "x") + source(c, "z") + source(c, "y") + source(c, "r") + Circuit((), tuple(
        reward(f"{s}_to_y", s, "y", "r", w=1.0, eta=0.06, cost=0.02, w_max=3.0, trace=800.0) for s in "xz"))


@pytest.mark.parametrize("paid", [True, False])
def test_a_late_reward_changes_the_synapses_marked_as_on_brian2(paid):
    # `x` fires with `y`, `z` later without it; the reward comes 500 ms after: spike for spike and weight for weight on
    # both simulators, the synapses from `x` alone paid, and weakened by their marks when nothing pays them
    from dataclasses import replace

    c = replace(LIFConfig(), noise=0.0)
    circuit = _rewarded(c)
    benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
    for bench in benches:
        bench.set("x", True, 25.0)
        bench.set("y", True, 20.0)
        bench.run(150)
        bench.set("x", False)
        bench.set("y", False)
        bench.run(100)
        bench.set("z", True, 25.0)
        bench.run(100)
        bench.set("z", False)
        bench.run(300)
        bench.set("r", paid, 25.0)
        bench.run(100)
    gpu, brian = benches
    for name in "xyzr":
        assert np.array_equal(np.round(gpu.spike_times(name) / c.dt), np.round(brian.spike_times(name) / c.dt)), name
    w_gpu, w_brian = (b.weights(["x", "z"], ["y"], plastic=True)[:, 0] for b in benches)
    assert np.allclose(w_gpu, w_brian, atol=1e-3), (w_gpu, w_brian)
    assert (w_gpu[0] > 1.1) if paid else (w_gpu[0] < 0.95), w_gpu
    assert abs(w_gpu[1] - 1.0) < 0.05 * abs(w_gpu[0] - 1.0) + 1e-6, w_gpu


def test_what_punishes_takes_from_the_same_synapses_as_on_brian2():
    # `x` then `z` fire with `y`, and what punishes fires with `z`, no reward: `z` loses by its fresh marks, and `x`
    # less, by what is left of its own
    from dataclasses import replace

    from proto.lif.motifs import reward

    c = replace(LIFConfig(), noise=0.0)
    parts = [source(c, n) for n in "xzyrp"]
    circuit = sum(parts[1:], parts[0]) + Circuit((), tuple(
        reward(f"{s}_to_y", s, "y", "r", w=1.0, eta=0.06, cost=0.001, w_max=3.0, trace=800.0, punisher="p", dip=0.02)
        for s in "xz"))
    benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
    for bench in benches:
        for name in "xz":
            bench.set(name, True, 25.0)
            bench.set("y", True, 20.0)
            bench.run(150)
            bench.set("p", name == "z", 25.0)
            bench.run(100)
            for n in (name, "y", "p"):
                bench.set(n, False)
            bench.run(100)
    gpu, brian = benches
    for name in "xyzp":
        assert np.array_equal(np.round(gpu.spike_times(name) / c.dt), np.round(brian.spike_times(name) / c.dt)), name
    w_gpu, w_brian = (b.weights(["x", "z"], ["y"], plastic=True)[:, 0] for b in benches)
    assert np.allclose(w_gpu, w_brian, atol=1e-3), (w_gpu, w_brian)
    assert w_gpu[1] < w_gpu[0] < 0.95, w_gpu


@pytest.mark.parametrize("ripen", [0.0, 100.0])
def test_what_ends_a_mark_keeps_a_later_reward_from_it_as_on_brian2(ripen):
    # `x` fires with `y`, what ends the marks fires, `z` fires with `y`, and the reward comes: `z` alone is paid, and `w`,
    # which fires with `x` and whose marks nothing ends, is paid too
    from dataclasses import replace

    from proto.lif.motifs import reward

    c = replace(LIFConfig(), noise=0.0)
    parts = [source(c, n) for n in "xzwyre"]
    circuit = sum(parts[1:], parts[0]) + Circuit((), tuple(
        reward(f"{s}_to_y", s, "y", "r", w=1.0, eta=0.06, cost=0.001, w_max=3.0, trace=800.0, ripen=ripen,
               ender="" if s == "w" else "e") for s in "xzw"))
    benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
    for bench in benches:
        for first in (True, False):
            for name in ("xw" if first else "z"):
                bench.set(name, True, 25.0)
            bench.set("y", True, 20.0)
            bench.run(150)
            for name in "xzwy":
                bench.set(name, False)
            bench.run(50)
            bench.set("e", first, 25.0)
            bench.run(60)
            bench.set("e", False)
            bench.run(50)
        bench.set("r", True, 25.0)
        bench.run(100)
    gpu, brian = benches
    for name in "xyzwre":
        assert np.array_equal(np.round(gpu.spike_times(name) / c.dt), np.round(brian.spike_times(name) / c.dt)), name
    w_gpu, w_brian = (b.weights(["x", "z", "w"], ["y"], plastic=True)[:, 0] for b in benches)
    assert np.allclose(w_gpu, w_brian, atol=1e-3), (w_gpu, w_brian)
    assert w_gpu[0] < 1.0 and w_gpu[1] > 1.1 and w_gpu[2] > 1.05, w_gpu


def test_a_mark_that_ripens_is_paid_late_and_not_at_once_as_on_brian2():
    # `x` with `y` and the reward just after, `z` with `y` and the reward 300 ms after: `z` gains more
    from dataclasses import replace

    from proto.lif.motifs import reward

    c = replace(LIFConfig(), noise=0.0)
    parts = [source(c, n) for n in "xzyrp"]
    circuit = sum(parts[1:], parts[0]) + Circuit((), tuple(
        reward(f"{s}_to_y", s, "y", "r", w=1.0, eta=0.06, cost=0.001, w_max=30.0, trace=500.0, ripen=250.0,
               punisher="p", dip=0.02) for s in "xz"))
    benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
    for bench in benches:
        for name, late in (("x", 0), ("z", 300)):
            for n in (name, "y"):
                bench.set(n, True, 25.0)
            bench.run(60)
            for n in (name, "y"):
                bench.set(n, False)
            bench.run(20 + late)
            bench.set("r", True, 25.0)
            bench.run(60)
            bench.set("r", False)
            bench.set("p", True, 25.0)
            bench.run(40)
            bench.set("p", False)
            bench.run(3000)
    gpu, brian = benches
    for name in "xyzrp":
        assert np.array_equal(np.round(gpu.spike_times(name) / c.dt), np.round(brian.spike_times(name) / c.dt)), name
    w_gpu, w_brian = (b.weights(["x", "z"], ["y"], plastic=True)[:, 0] for b in benches)
    assert np.allclose(w_gpu, w_brian, atol=1e-3), (w_gpu, w_brian)
    assert w_gpu[1] - 1 > 1.3 * (w_gpu[0] - 1) > 0, w_gpu


def test_a_mark_that_needs_a_burst_is_left_by_the_cell_that_fires_on_and_not_by_the_other_as_on_brian2():
    # `x` drives `y`, which fires on, and `u`, which is stopped after a spike or two; the reward pays both the same
    from dataclasses import replace

    from proto.lif.motifs import reward

    c = replace(LIFConfig(), noise=0.0)
    parts = [source(c, n) for n in "xyur"]
    for burst, both in ((4.0, False), (0.0, True)):
        circuit = sum(parts[1:], parts[0]) + Circuit((), tuple(
            reward(f"x_to_{t}", "x", t, "r", w=1.0, eta=0.06, cost=0.001, w_max=30.0, trace=500.0, burst=burst) for t in "yu"))
        benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
        for bench in benches:
            for n in "xyu":
                bench.set(n, True, 40.0)
            bench.run(30)
            bench.set("u", False)
            bench.run(120)
            for n in "xy":
                bench.set(n, False)
            bench.set("r", True, 25.0)
            bench.run(60)
        gpu, brian = benches
        fired = [len(brian.spike_times(n)) / brian.sizes[n] for n in "yu"]
        assert fired[0] > 8 and 1 <= fired[1] <= 4, fired
        w_gpu, w_brian = (b.weights(["x"], ["y", "u"], plastic=True)[0] for b in benches)
        assert np.allclose(w_gpu, w_brian, atol=1e-3), (w_gpu, w_brian)
        assert w_gpu[0] > 1.01 and (w_gpu[1] > 1.001 if both else w_gpu[1] == 1.0), w_gpu


def test_a_synapse_that_inhibits_until_written_frees_its_target_from_that_source_alone_as_on_brian2():
    # `u` is driven all along; `x` and `z` hold it back; written with `x`, it fires on under `x` and not under `z`, until cleared
    from dataclasses import replace

    from proto.lif.motifs import bind

    c = replace(LIFConfig(), noise=0.0)
    parts = [source(c, n) for n in "xzugk"]
    circuit = sum(parts[1:], parts[0]) + Circuit((), tuple(bind(f"{s}_u", s, "u", 1.3, gate="g", clear="k", p=1.0, veto=True) for s in "xz"))
    benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
    spans = {}
    for bench in benches:
        now = 0.0
        def during(name, on, ms, drive=60.0):
            nonlocal now
            for n in on:
                bench.set(n, True, 160.0 if n == "u" and "g" in on else drive)
            bench.run(ms)
            spans[name] = (now + 20, now + ms)
            now += ms
            for n in on:
                bench.set(n, False)
        during("x before", "xu", 100)
        during("written", "xug", 100)
        during("x after", "xu", 100)
        during("z after", "zu", 100)
        during("cleared", "k", 60)
        during("x cleared", "xu", 100)
    gpu, brian = benches
    for name in "xzugk":
        assert np.array_equal(np.round(gpu.spike_times(name) / c.dt), np.round(brian.spike_times(name) / c.dt)), name
    at = brian.spike_times("u")
    rate = {k: ((at >= a) & (at < b)).sum() / brian.sizes["u"] / (b - a) * 1000 for k, (a, b) in spans.items()}
    assert rate["x after"] > 50 and max(rate["x before"], rate["z after"], rate["x cleared"]) < rate["x after"] / 3, rate


def test_a_synapse_that_inhibits_once_written_holds_back_what_fired_at_the_write_as_on_brian2():
    # `u` is driven all along; `x` does nothing to it until written with it (`inhibit`), holds it back after, and `z`,
    # not written, still does nothing; cleared, `x` does nothing again (S10's mark)
    from dataclasses import replace

    from proto.lif.motifs import bind

    c = replace(LIFConfig(), noise=0.0)
    parts = [source(c, n) for n in "xzugk"]
    circuit = sum(parts[1:], parts[0]) + Circuit((), tuple(bind(f"{s}_u", s, "u", 1.3, gate="g", clear="k", p=1.0, inhibit=True) for s in "xz"))
    benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
    spans = {}
    for bench in benches:
        now = 0.0
        def during(name, on, ms, drive=60.0):
            nonlocal now
            for n in on:
                bench.set(n, True, drive)
            bench.run(ms)
            spans[name] = (now + 20, now + ms)
            now += ms
            for n in on:
                bench.set(n, False)
        during("x before", "xu", 100)
        during("written", "xug", 100)
        during("x after", "xu", 100)
        during("z after", "zu", 100)
        during("cleared", "k", 60)
        during("x cleared", "xu", 100)
    gpu, brian = benches
    for name in "xzugk":
        assert np.array_equal(np.round(gpu.spike_times(name) / c.dt), np.round(brian.spike_times(name) / c.dt)), name
    at = brian.spike_times("u")
    rate = {k: ((at >= a) & (at < b)).sum() / brian.sizes["u"] / (b - a) * 1000 for k, (a, b) in spans.items()}
    free = min(rate["x before"], rate["z after"], rate["x cleared"])
    assert free > 50 and rate["x after"] < free / 3, rate


def test_a_synapse_that_inhibits_once_written_is_neither_a_veto_nor_slow():
    import pytest

    from proto.lif.motifs import bind

    assert bind("x_u", "x", "u", 1.0, gate="g", inhibit=True).synapse.onto == "gi"
    for more in ({"veto": True}, {"slow": True}):
        with pytest.raises(ValueError):
            bind("x_u", "x", "u", 1.0, gate="g", inhibit=True, **more)


def _order_and_scale(by):
    from dataclasses import replace

    from proto.lif.motifs import bind

    c = replace(LIFConfig(), noise=0.0)
    parts = [source(c, n) for n in "xyzgmu"]
    sources = sum(parts[1:], parts[0])
    links = (bind("x_y", "x", "y", 1.0, gate="g", after=50.0), bind("z_y", "z", "y", 1.0, gate="g", after=50.0),
             bind("x_u", "x", "u", 3.0, gate="g"))
    if by != 1.0:  # as the language makes them (`scaled by`)
        rule = replace(links[2].synapse, scale=by)
        links = links[:2] + (replace(links[2], synapse=rule, scaler="m", model=rule.code()[0], on_pre=rule.code()[1]),)
    return c, sources + Circuit((), links)


def test_a_mark_goes_to_what_fired_before_as_on_brian2():
    # `y` fires before `x` starts: marked (`after`). `z` starts before `y`: not
    c, circuit = _order_and_scale(1.0)
    benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
    for bench in benches:
        bench.set("g", True, 45.0)
        for name in "zyx":
            bench.set(name, True, 45.0)
            bench.run(60)
        bench.run(60)
    gpu, brian = benches
    for name in "xyzu":
        assert np.array_equal(np.round(gpu.spike_times(name) / c.dt), np.round(brian.spike_times(name) / c.dt)), name
    w_gpu, w_brian = (b.weights(["x", "z"], ["y"])[:, 0] for b in benches)
    assert np.allclose(w_gpu, w_brian, atol=1e-3), (w_gpu, w_brian)
    assert w_gpu[0] > 0.3 and w_gpu[1] == 0, w_gpu


def test_a_modulator_scales_what_bound_synapses_send_as_on_brian2():
    rates = {}
    for by in (1.0, 3.0):
        c, circuit = _order_and_scale(by)
        benches = [B(circuit, c, seed=1) for B in (GpuBench, Bench)]
        for bench in benches:
            for name in "gxu":
                bench.set(name, True, 45.0)
            bench.run(150)  # written
            bench.set("g", False)
            bench.set("u", False)
            bench.run(100)
            bench.set("m", True, 45.0)
            bench.run(150)
            bench.set("m", False)
            bench.run(150)
        gpu, brian = benches
        for name in "xum":
            assert np.array_equal(np.round(gpu.spike_times(name) / c.dt),
                                  np.round(brian.spike_times(name) / c.dt)), (by, name)
        t = gpu.spike_times("u")
        rates[by] = [int(((t > a) & (t < b)).sum()) for a, b in ((170, 250), (260, 400), (460, 550))]
    assert rates[3.0][1] > 1.5 * rates[1.0][1] and rates[3.0][0] == rates[1.0][0], rates


def test_a_circuit_with_a_late_reward_runs_the_same_alone_and_in_a_batch():
    from proto.lif.sim.gpu import GpuBatch

    c = LIFConfig()
    circuit = _rewarded(c)
    events = [(0.0, "x", 25.0), (0.0, "y", 20.0), (600.0, "r", 25.0), (800.0, "r", False)]
    alone = GpuBench(circuit, c, seed=2)
    alone.play(events, 1000)
    batch = GpuBatch([(circuit, 1), (circuit, 2)], c)
    batch.play([events, events], 1000)
    for name in "xy":
        assert np.array_equal(alone.spike_times(name), batch.copies[1].spike_times(name))
    assert np.array_equal(alone.weights(["x", "z"], ["y"]), batch.copies[1].weights(["x", "z"], ["y"]))


def test_a_life_s_row_is_kept_as_it_ends_and_the_batch_s_rows_are_the_same(tmp_path, monkeypatch):
    from proto.lif.lang.runner import rows
    from proto.lif.lang.runner.protocol import experiment

    (tmp_path / "circuit.net").write_text("input go, quiet\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment ERL\nconditions "intact"\nseeds "ERL"\nmeasure n = len(reads("a"))\n'
        "schedule:\n    for k in range(1 + 3 * (1 - seed % 2)):\n        pulse go for 300 at 150 Hz\n"
        "        wait until go within 1000\n        wait 200\n        read rate of go over 200 as \"a\" label k\n        wait 300\n",
        encoding="utf-8")
    monkeypatch.setenv("ERL_SEEDS", "0,1")
    e = experiment(tmp_path)
    jobs, seen = [("intact", 0), ("intact", 1)], []

    class Kept(rows.Rows):
        def early(self, job, row):
            super().early(job, row)
            seen.append((job, [r["seed"] for r in rows.load(self.path)["rows"]["intact"]]))

    kept = Kept("ERL", "h", [0, 1], e.keys, path=tmp_path / "rows.json")
    with_early = e.run_gpu(jobs, keep=kept)
    assert seen == [(("intact", 1), [1]), (("intact", 0), [1, 0])]  # the short life first, alone in the file
    assert [r["seed"] for r in rows.load(kept.path)["rows"]["intact"]] == [0, 1]
    without = e.run_gpu(jobs)
    assert [r["trace"] for r in with_early] == [r["trace"] for r in without] and with_early[0]["trace"][0][3] > 0
