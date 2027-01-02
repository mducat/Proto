"""A circuit of motifs on Brian2: its objects merged into one group of neurons and one set of synapses per kind
(`build_merged`), and `Bench`, which runs it, sets its inputs on and off and reads the rates of its populations."""

import brian2 as b2
import numpy as np

from ..circuit import Circuit, build, namespace
from ..config import LIFConfig
from ..synapses import draw, ender, scaler, third, weights_of
from . import INPUT_DRIVE, REST, _on


def build_merged(circuit: Circuit, c: LIFConfig, constants: dict, seed: int) -> tuple[dict, dict]:
    """The Brian2 objects of a circuit of motifs, merged: one group of neurons for every population, one set of
    synapses for every kind of projection (same model and same effect of a spike), one monitor.

    The circuit is the same as `circuit.build` makes, population for population and projection for projection;
    only the Brian2 objects differ. Brian2 spends a fixed time per object at every step, which in a circuit of
    hundreds of small populations is most of the time. Random connections are drawn here by `draw`, each projection
    from its own generator, so they differ from those `circuit.build` draws.

    Returns the objects (`neurons`, `synapses_{k}`, `spikes`) and the slice of each population in the group.
    """
    equation = circuit.populations[0].equations
    for p in circuit.populations:
        if p.equations != equation or p.per != "shared" or not p.spiking or p.on_spike:
            raise ValueError(f"{p.name} is not a population of motifs")
    slices, start = {}, 0
    for p in circuit.populations:
        slices[p.name] = slice(start, start + p.size)
        start += p.size
    group = b2.NeuronGroup(start, equation, threshold=f"v > {c.threshold}*mV", reset=f"v = {c.reset}*mV",
                           refractory=c.refractory * b2.ms, method="euler", namespace=constants, name="neurons")
    group.v = c.rest * b2.mV
    for p in circuit.populations:
        for name, value in p.initial.items():
            getattr(group, name)[slices[p.name]] = value
    kinds: dict[tuple, list] = {}
    for p in circuit.projections:
        if p.connect not in ("random", "even", "all", "matrix"):
            raise ValueError(f"{p.name} is not a projection of motifs")
        source, target = slices[p.source], slices[p.target]
        n_pre, n_post = source.stop - source.start, target.stop - target.start
        pre, post = draw(p, seed, n_pre, n_post)
        entry = kinds.setdefault((p.model, p.on_pre, p.on_post, p.switches), [[], [], [], [], [], [], p.synapse, []])
        entry[0].append(pre + source.start)
        entry[1].append(post + target.start)
        entry[2].append(np.full(len(pre), weights_of(p, pre, post)))
        if p.gate:  # bound synapses (`bind`): the neuron of the gate and of the clear each one listens to
            gate, clear = third(p, pre, post, slices)
            entry[3].append(gate)
            entry[4].append(clear)
            entry[5].append(scaler(p, pre, post, slices))
            entry[7].append(ender(p, pre, post, slices))
    objects = {"neurons": group, "spikes": b2.SpikeMonitor(group, name="spikes")}
    for k, ((model, on_pre, on_post, switches), (pre, post, w, gate, clear, scales, synapse, ends)) in enumerate(kinds.items()):
        synapses = b2.Synapses(group, group, model=model, on_pre=on_pre or None, on_post=on_post or None,
                               namespace=constants, name=f"synapses_{k}")
        synapses.connect(i=np.concatenate(pre), j=np.concatenate(post))
        synapses.w = np.concatenate(w) * b2.mV
        for switch in switches:
            setattr(synapses, switch, 1.0)
        objects[synapses.name] = synapses
        if gate and synapse.rule == "reward":  # each spike of the reward pays the synapses that listen to it, before
            # they transmit and are marked (order -1), as the GPU simulator does
            gate = np.concatenate(gate)
            pay = b2.Synapses(group, synapses, on_pre=synapse.paid(), namespace=constants, name=f"synapses_{k}_paid",
                              order=-1)
            pay.connect(i=gate, j=np.arange(len(gate)))
            objects[pay.name] = pay
            punisher = np.concatenate(clear)
            heard = np.flatnonzero(punisher >= 0)
            if len(heard):  # and each spike of what punishes takes from those that listen to it, after the reward
                dip = b2.Synapses(group, synapses, on_pre=synapse.punished(), namespace=constants,
                                  name=f"synapses_{k}_punished", order=-1)
                dip.connect(i=punisher[heard], j=heard)
                objects[dip.name] = dip
            ending = np.concatenate(ends)
            heard = np.flatnonzero(ending >= 0)
            if len(heard):  # what ends the marks, after both (objects of one order run by name: paid, punished, unmarked)
                end = b2.Synapses(group, synapses, on_pre=synapse.unmarked(), namespace=constants,
                                  name=f"synapses_{k}_unmarked", order=-1)
                end.connect(i=ending[heard], j=heard)
                objects[end.name] = end
        elif gate:
            # Brian2 numbers the synapses in the order they are connected, so the k-th pair given is synapse k. Each
            # gate or clear neuron's spike stamps its time on the synapses that listen to it, before they transmit
            # (order -1), as the GPU simulator reads the spikes of the same step
            synapses.seen = synapses.heard = synapses.written = synapses.gated = -1000 * b2.second
            synapses.cleared = -2000 * b2.second
            gate, clear = np.concatenate(gate), np.concatenate(clear)
            stamped = [("gated", gate), ("cleared", clear)]
            if synapse.scale != 1.0:
                synapses.scaled = -1000 * b2.second
                stamped.append(("scaled", np.concatenate(scales)))
            for what, neurons in stamped:
                heard = np.flatnonzero(neurons >= 0)
                if len(heard):
                    stamps = b2.Synapses(group, synapses, on_pre=f"{what}_post = t", namespace=constants,
                                         name=f"synapses_{k}_{what}", order=-1)
                    stamps.connect(i=neurons[heard], j=heard)
                    objects[stamps.name] = stamps
    return objects, slices


def _onto_neurons(obj) -> bool:
    """Synapses between neurons, not those that stamp a gate's or a clear's spikes on bound synapses."""
    return isinstance(obj, b2.Synapses) and isinstance(obj.target, b2.NeuronGroup)


class Bench:
    """A circuit of motifs on its own: inputs set on and off, rates read from spikes.

    `merged` (the default since experiment L23's viewer) builds the circuit as a few large Brian2 objects
    (`build_merged`), many times faster; False builds one object per population and projection
    (`circuit.build`), as experiments L19 to L23 first ran. The two draw different random connections.
    """

    def __init__(self, circuit: Circuit, config: LIFConfig, seed: int = 0, merged: bool = True):
        self.config = c = config
        b2.seed(seed)
        b2.defaultclock.dt = c.dt * b2.ms
        if merged:
            self.objects, self.slices = build_merged(circuit, c, namespace(c), seed)
        else:
            self.objects, _ = build(circuit, c, 1, namespace(c))
            self.slices = None
        self.network = b2.Network(*self.objects.values())
        self.sizes = {p.name: p.size for p in circuit.populations}
        self._taken: dict[str, list[np.ndarray]] | None = None  # by population, once `take_spikes` has been called
        self._watched: set[str] | None = None  # the populations whose spikes `take_spikes` keeps; None: every one's

    def watch(self, names) -> None:
        """From now on `take_spikes` keeps the spikes of these populations only (the merged build; all of them by default), as
        the GPU's copies do (`watch`): a long life read as it goes, without the memory of every spike (some 8.5 MB a simulated second
        at 53,000 neurons). The network runs the same."""
        self._watched = set(names)

    def take_spikes(self) -> None:
        """Move the monitor's spikes to one list a population, and empty it (merged build). Called after each step of a
        run that reads as it goes (`proto.lif.live`): otherwise every read goes through every spike since the start, and a
        run's time grows as the square of its length. From then on `spike_times` answers from the lists, up to the last call."""
        if self._taken is None:
            self._taken = {name: [] for name in self.slices}
            self._names = list(self.slices)
            self._of = np.concatenate([np.full(where.stop - where.start, k) for k, where in enumerate(self.slices.values())])
        monitor = self.objects["spikes"]
        which = self._of[np.asarray(monitor.i)]
        if not len(which):
            return
        times, order = np.asarray(monitor.t / b2.ms), np.argsort(which, kind="stable")
        times, which = times[order], which[order]
        cuts = np.flatnonzero(np.diff(which)) + 1
        for k, part in zip(which[np.r_[0, cuts]], np.split(times, cuts)):
            if self._watched is None or self._names[k] in self._watched:
                self._taken[self._names[k]].append(part.copy())
        monitor.resize(0)
        monitor.variables["N"].set_value(0)

    @property
    def t(self) -> float:
        return float(self.network.t / b2.ms)

    def set(self, name: str, on: bool | float, strength: float = INPUT_DRIVE) -> None:
        """An input on (at `strength` mV) or off; `on` may be the drive itself (an event of `play`)."""
        if name.startswith(REST):  # an agent at rest (`rest "b"` in a protocol): on Brian2 it runs on as it is
            return
        on, strength = _on(on, strength)
        drive = (strength if on else 0.0) * b2.mV
        if self.slices is None:
            self.objects[name].drive = drive
        else:
            self.objects["neurons"].drive[self.slices[name]] = drive

    def run(self, duration: float) -> None:
        self.network.run(duration * b2.ms)

    def play(self, events: list[tuple[float, str, bool]], duration: float, every: float = 50.0) -> None:
        """Run for `duration` (ms) in one go, with the inputs set on and off at given times (ms from now): each
        event is (time, input, on), (time, "learning", on) or (time, "recording", on). Times are on a grid of
        `every` ms. The same as `set`, `learning` and `run` in turn, without the fixed time Brian2 spends at the
        start of every run. Brian2 fixes which objects run at the start of a run, so the postsynaptic side of the
        plastic synapses (see `learning`) stays on throughout if learning turns on at all; only the rule's switch
        turns. For the same reason a spike monitor switched inside a run would stay as it was: the run is split at
        the "recording" events (each applied at the next tick of `every`, as `GpuBatch.play` does), and the monitor
        switched between the parts, so that only the spikes of the windows recorded are kept. The monitor does
        not act on the network: the spikes in those windows are those of an unsplit run."""
        marks = [(np.ceil((t - 1e-6) / every) * every, on) for t, name, on in events if name == "recording"]
        marks = sorted(marks, key=lambda m: m[0])
        start, pending = self.t, sorted([e for e in events if e[1] != "recording"], key=lambda e: e[0])
        if any(name == "learning" and on for _, name, on in events):
            self.learning(False)
            for obj in self.objects.values():
                if isinstance(obj, b2.Synapses) and "learning" in obj.variables and hasattr(obj, "post"):
                    obj.post.active = True

        @b2.network_operation(dt=every * b2.ms, when="start")
        def apply(t):
            now = float(t / b2.ms) - start
            while pending and pending[0][0] <= now + 1e-6:
                _, name, on = pending.pop(0)
                self.learning(on, pathway=False) if name == "learning" else self.set(name, on)

        self.network.add(apply)
        done = 0.0
        for until, record in [*marks, (duration, None)]:
            until = min(until, duration)
            if until > done + 1e-6:
                self.network.run((until - done) * b2.ms)
                done = until
            if record is not None:
                self.recording(record)
        self.network.remove(apply)

    def learning(self, on: bool, pathway: bool = True) -> None:
        """Turn on or off every plastic synapse (those with a `learning` switch).

        Off, the postsynaptic side of the rule doesn't run at all: its only effects are the potentiation and
        the postsynaptic traces, and a trace left from before learning turned on has decayed within about
        100 ms (the slowest, 114 ms). Each postsynaptic spike updates every plastic synapse onto its neuron,
        thousands in L25, most of the time of a run."""
        for obj in self.objects.values():
            if isinstance(obj, b2.Synapses) and "learning" in obj.variables:
                obj.learning = 1.0 if on else 0.0
                if pathway and hasattr(obj, "post"):
                    obj.post.active = on

    def recording(self, on: bool) -> None:
        """Turn the spike monitors on or off: off, a long stretch (an exploration) keeps no spikes in memory."""
        for obj in self.objects.values():
            if isinstance(obj, b2.SpikeMonitor):
                obj.active = on

    def weights(self, sources: list[str], targets: list[str], plastic: bool = False) -> np.ndarray:
        """Mean weight (mV) of the synapses from each source population to each target (merged build only),
        as a matrix sources by targets; 0 where there are none. With `plastic`, only the plastic synapses."""
        population = np.full(sum(self.sizes.values()), -1)
        for k, name in enumerate(sources):
            population[self.slices[name]] = k
        target_of = np.full(len(population), -1)
        for k, name in enumerate(targets):
            target_of[self.slices[name]] = k
        total = np.zeros((len(sources), len(targets)))
        count = np.zeros((len(sources), len(targets)))
        for obj in self.objects.values():
            if _onto_neurons(obj) and (not plastic or "learning" in obj.variables):
                a, b = population[np.asarray(obj.i)], target_of[np.asarray(obj.j)]
                keep = (a >= 0) & (b >= 0)
                if keep.any():
                    w = np.asarray(obj.w / b2.mV)
                    if "written" in obj.variables:  # bound synapses: one cleared since it was written reads 0
                        w = w * (np.asarray(obj.cleared) < np.asarray(obj.written))
                    np.add.at(total, (a[keep], b[keep]), w[keep])
                    np.add.at(count, (a[keep], b[keep]), 1)
        return np.divide(total, count, out=np.zeros_like(total), where=count > 0)

    def plastic_state(self) -> list[np.ndarray]:
        """The weights (mV) of the plastic synapses, one array per Brian2 object that has them (merged build)."""
        return [np.asarray(obj.w / b2.mV).copy() for obj in self.objects.values()
                if isinstance(obj, b2.Synapses) and "learning" in obj.variables]

    def load_plastic(self, state: list[np.ndarray]) -> None:
        """Set the plastic weights from `plastic_state` of another bench. Its circuit must be a first part of
        this one (`circuit + more`, with no plastic projection in `more`, and the same seed): the merged build
        then draws the same synapses for that part, in the same order."""
        objects = [obj for obj in self.objects.values() if isinstance(obj, b2.Synapses) and "learning" in obj.variables]
        for obj, w in zip(objects, state, strict=True):
            obj.w = w * b2.mV

    def set_weights(self, links: list[tuple[str, str, float]]) -> None:
        """Set every synapse from a population to another to a weight (mV), for each (source, target, weight)
        (merged build only)."""
        index = {name: k for k, name in enumerate(self.slices)}
        population = np.empty(sum(self.sizes.values()), int)
        for name, where in self.slices.items():
            population[where] = index[name]
        wanted = {(index[s], index[t]): w for s, t, w in links}
        for obj in self.objects.values():
            if _onto_neurons(obj):
                a, b = population[np.asarray(obj.i)], population[np.asarray(obj.j)]
                key = a * len(index) + b
                codes = np.array([s * len(index) + t for s, t in wanted])
                hit = np.isin(key, codes)
                if hit.any():
                    lookup = dict(zip(codes.tolist(), wanted.values()))
                    weights = np.asarray(obj.w / b2.mV).copy()
                    weights[hit] = [lookup[k] for k in key[hit].tolist()]
                    obj.w = weights * b2.mV

    def spike_times(self, name: str) -> np.ndarray:
        """The times (ms) of the spikes of a population."""
        if self.slices is None:
            return np.asarray(self.objects[f"{name}_spikes"].t / b2.ms)
        if self._taken is not None:
            if self._watched is not None and name not in self._watched:
                raise KeyError(f"{name} is not watched: its spikes were not kept (a protocol that builds this name in a way its text does not show: run with --record-all)")
            parts = self._taken[name]
            if len(parts) > 1:
                parts[:] = [np.concatenate(parts)]
            return parts[0] if parts else np.zeros(0)
        monitor, where = self.objects["spikes"], self.slices[name]
        index = np.asarray(monitor.i)
        return np.asarray(monitor.t / b2.ms)[(index >= where.start) & (index < where.stop)]

    def rate(self, name: str, start: float, end: float) -> float:
        """Mean rate of a population between two times (ms), in Hz."""
        times = self.spike_times(name)
        count = np.count_nonzero((times >= start) & (times < end))
        return count / self.sizes[name] / ((end - start) / 1000.0)
