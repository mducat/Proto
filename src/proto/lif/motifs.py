"""A library of small circuits, each doing one thing, each tested alone (experiment L19).

The rate model's failures in experiments 19 to 23 each lacked one operation: a conjunction that needs all
its parts (AND), a value held until replaced (a latch), a content copied only when a gate is open, one
candidate out of several. Here such operations are motifs: fragments of a `Circuit` (populations and
projections, no control flow) that compose with `+` and are lesioned with `Circuit.without`. A motif's
neurons are of their own kind (`circuit.MOTIF`): fast (AMPA-like) and slow (NMDA-like) excitation, the slow
one blocked by magnesium at rest, inhibition, and a drive for the inputs.

`Bench` runs a motif, sets its inputs on and off, and reads the rates of its populations.
"""

import brian2 as b2
import numpy as np

from .circuit import MOTIF, Circuit, Population, Projection, build, equations, namespace
from .config import LIFConfig

INPUT_DRIVE = 25.0  # mV of steady drive to an input that is on: about 30 Hz


def source(c: LIFConfig, name: str, size: int = 20) -> Circuit:
    """An input: neurons that fire when `Bench.set` turns them on."""
    return Circuit((Population(name, equations(MOTIF, c), size, per="shared", monitor=f"{name}_spikes"),), ())


def excite(name: str, source_: str, target: str, w: float, slow: bool = False, p: float = 1.0) -> Projection:
    """Excitation from one population to another, fast or slow, each pair with probability p."""
    on_pre = f"{'gn' if slow else 'ga'}_post += w"
    return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model="w : volt", on_pre=on_pre,
                      weight=w)


def inhibit(name: str, source_: str, target: str, w: float, p: float = 1.0) -> Projection:
    return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model="w : volt",
                      on_pre="gi_post += w", weight=w)


def and_gate(c: LIFConfig, name: str, a: str, b: str, w: float, slow: bool, size: int = 20, p: float = 0.5) -> Circuit:
    """AND of two populations: an output that each excites with weight w, fast or slow.

    Fast, the output sums its inputs and the AND is a threshold: one input alone must stay below it and both
    above, which only a narrow band of weights does. Slow, the magnesium block makes the input of one
    population weak at rest and that of two strong once the first has depolarised the neuron: a product, not
    a sum.
    """
    out = Population(name, equations(MOTIF, c), size, per="shared", monitor=f"{name}_spikes")
    return Circuit((out,), (excite(f"{name}_from_{a}", a, name, w, slow, p),
                            excite(f"{name}_from_{b}", b, name, w, slow, p)))


def latch(c: LIFConfig, name: str, set_: str, reset: str, w_recurrent: float, slow: bool = True, size: int = 40,
          w_set: float = 10.0, w_reset: float = 15.0, w_ei: float = 2.0, w_ie: float = 2.0, p: float = 0.5) -> Circuit:
    """A latch: set by one population, it fires on through its own recurrent excitation once the set is off,
    until another population inhibits it (reset). A small inhibitory population of its own, excited by it,
    keeps its rate moderate (`w_ei`, `w_ie`; 0 removes it). Slow recurrence holds a steady rate; fast
    recurrence tends to run away or die out."""
    held = Population(name, equations(MOTIF, c), size, per="shared", monitor=f"{name}_spikes")
    populations = [held]
    projections = [
        excite(f"{name}_set", set_, name, w_set, p=p),
        excite(f"{name}_recurrent", name, name, w_recurrent, slow, p),
        inhibit(f"{name}_reset", reset, name, w_reset, p=p),
    ]
    if w_ei and w_ie:
        populations.append(Population(f"{name}_inh", equations(MOTIF, c), size // 4, per="shared"))
        projections += [excite(f"{name}_to_inh", name, f"{name}_inh", w_ei, p=p),
                        inhibit(f"{name}_feedback", f"{name}_inh", name, w_ie, p=p)]
    return Circuit(tuple(populations), tuple(projections))


def selector(c: LIFConfig, name: str, inputs: list[str], w_in: float, w_self: float, w_ei: float, w_ie: float,
             size: int = 40, p: float = 0.5) -> Circuit:
    """One candidate out of several: an output per input (`{name}_{k}`), each excited by its input and by
    itself (slow), all exciting one inhibitory population that inhibits them all. The output with the most
    input wins and silences the others; its self-excitation keeps it ahead (a winner-take-all). `w_ie` 0
    removes the competition (the lesion)."""
    outputs = [f"{name}_{k}" for k in range(len(inputs))]
    populations = [Population(o, equations(MOTIF, c), size, per="shared", monitor=f"{o}_spikes") for o in outputs]
    populations.append(Population(f"{name}_inh", equations(MOTIF, c), size // 2, per="shared"))
    projections = []
    for source_, out in zip(inputs, outputs):
        projections += [excite(f"{out}_input", source_, out, w_in, p=p),
                        excite(f"{out}_self", out, out, w_self, slow=True, p=p),
                        excite(f"{out}_to_inh", out, f"{name}_inh", w_ei, p=p)]
        if w_ie:
            projections.append(inhibit(f"{out}_inhibited", f"{name}_inh", out, w_ie, p=p))
    return Circuit(tuple(populations), tuple(projections))


def register(c: LIFConfig, name: str, sources: list[str], gate: str, w_gate: float, w_write: float, w_self: float,
             w_ei: float, w_ie: float, w_clear: float = 0.0, size: int = 40, p: float = 0.5) -> Circuit:
    """A register of one item out of several, written only while a gate is on.

    Each source has a gated write (`{name}_write_{k}`): an AND of the source and the gate (fast synapses). The
    writes set the items (`{name}_{k}`), which hold through slow self-excitation and compete through one
    inhibitory population: an item written silences the one held before, and once the gate is off nothing
    is written, whatever the sources do. With `w_clear`, the gate also excites the inhibitory population, so
    that opening it weakens the item held while the new one is written.
    """
    writes = [f"{name}_write_{k}" for k in range(len(sources))]
    circuit = Circuit((), ())
    for source_, write in zip(sources, writes):
        circuit = circuit + and_gate(c, write, source_, gate, w_gate, slow=False, p=p)
    circuit = circuit + selector(c, name, writes, w_write, w_self, w_ei, w_ie, size, p)
    if w_clear:
        circuit = circuit + Circuit((), (excite(f"{name}_clear", gate, f"{name}_inh", w_clear, p=p),))
    return circuit


class Bench:
    """A circuit of motifs on its own: inputs set on and off, rates read from spikes."""

    def __init__(self, circuit: Circuit, config: LIFConfig, seed: int = 0):
        self.config = c = config
        b2.seed(seed)
        b2.defaultclock.dt = c.dt * b2.ms
        objects, _ = build(circuit, c, 1, namespace(c))
        self.objects = objects
        self.network = b2.Network(*objects.values())
        self.sizes = {p.name: p.size for p in circuit.populations}

    @property
    def t(self) -> float:
        return float(self.network.t / b2.ms)

    def set(self, name: str, on: bool, strength: float = INPUT_DRIVE) -> None:
        self.objects[name].drive = (strength if on else 0.0) * b2.mV

    def run(self, duration: float) -> None:
        self.network.run(duration * b2.ms)

    def rate(self, name: str, start: float, end: float) -> float:
        """Mean rate of a population between two times (ms), in Hz."""
        times = np.asarray(self.objects[f"{name}_spikes"].t / b2.ms)
        count = np.count_nonzero((times >= start) & (times < end))
        return count / self.sizes[name] / ((end - start) / 1000.0)
