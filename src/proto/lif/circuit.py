"""A spiking network described as data, and what builds it.

A `Circuit` lists populations and projections and nothing else. It has no conditions, sequences or
time steps, on purpose: whatever can't be written here is control from outside the network, and stays
visibly in Python. `describe` gives the circuit of a configuration, `Circuit.without` lesions a projection,
and `summary` prints it (`python -m proto.lif`).

The order of `projections` is part of the description: those with random connections draw from the
generator in that order. Every object keeps a fixed name, since Brian2 orders objects by name.
"""

import hashlib
import json
from collections import Counter
from dataclasses import asdict, dataclass, field, replace

import brian2 as b2
import numpy as np

from .config import LIFConfig

EXCITATORY = """
dv/dt = (rest - v + (ge + gr + ga + gl + onset) * EXC - (gi + ff) * INH - a * ADAPT + drive) / tau_m + noise * sqrt(2 / tau_m) * xi : volt (unless refractory)
dge/dt = -ge / tau_exc : volt
dga/dt = -ga / tau_exc : volt  # input through associations, which saturates at association_ceiling
dsat/dt = -sat / tau_saturation : 1  # share of this neuron's recurrent synapses that are open, at most 1
gr = RECURRENT : volt  # recurrent input through saturating synapses (0 when they are pulses)
dgl/dt = -gl / tau_link : volt  # input through links from other assemblies, slow like NMDA
dgi/dt = -gi / tau_inh : volt
da/dt = -a / tau_adaptation : volt
donset/dt = -onset / tau_onset : volt  # the onset part of an input, on top of its steady drive
dff/dt = -ff / tau_onset : volt  # feedforward inhibition that the onset of an input sends to every assembly
drive : volt
inh_weight : 1
concept : integer (constant)
replica : integer (constant)
TOTAL"""

INHIBITORY = """
dv/dt = (rest - v + ge * EXC - gi * INH) / tau_m_inh + noise * sqrt(2 / tau_m_inh) * xi : volt (unless refractory)
dge/dt = -ge / tau_exc : volt
dgi/dt = -gi / tau_inh : volt
replica : integer (constant)
"""
END = """
dv/dt = (rest - v + gs * EXC - (gf + gi) * INH - a * ADAPT) / tau_m + noise * sqrt(2 / tau_m) * xi : volt (unless refractory)
dgs/dt = -gs / tau_end_slow : volt
da/dt = -a / tau_end_adaptation : volt  # so that a burst exhausts them for a while
dgf/dt = -gf / tau_end_fast : volt
dgi/dt = -gi / tau_inh : volt
concept : integer (constant)
replica : integer (constant)
"""

# Goal units have no noise: they draw nothing from the generator, so a network with goals runs exactly as
# one without them.
GOAL = """
dv/dt = (rest - v + ge * EXC - gi * INH + bias) / tau_m : volt (unless refractory)
dge/dt = -ge / tau_exc : volt
dgi/dt = -gi / tau_inh : volt
bias : volt
target : integer (constant)
need : integer (constant)
replica : integer (constant)
"""

# Needs and the gate (L16) have no noise either.
NEED = """
dv/dt = (rest - v + drive) / tau_m : volt (unless refractory)
drive : volt
need : integer (constant)
replica : integer (constant)
"""
# Relays between needs and goals (L18): each excited by its need and inhibited by the other relays.
RELAY = """
dv/dt = (rest - v + ge * EXC - gi * INH) / tau_m : volt (unless refractory)
dge/dt = -ge / tau_exc : volt
dgi/dt = -gi / tau_inh : volt
need : integer (constant)
replica : integer (constant)
"""
GATE = """
dv/dt = (rest - v + ge * EXC + bias) / tau_m : volt (unless refractory)
dge/dt = -ge / tau_exc : volt
bias : volt
need : integer (constant)
replica : integer (constant)
"""

# A neuron of a motif (proto.lif.motifs): fast and slow excitation, inhibition, and a drive set from outside
# for the motif's inputs. BLOCK is the magnesium block of the slow synapses, 1 at threshold.
MOTIF = """
dv/dt = (rest - v + (ga + gn * BLOCK) * EXC - gi * INH + drive) / tau_m + noise * sqrt(2 / tau_m) * xi : volt (unless refractory)
dga/dt = -ga / tau_ampa : volt
dgn/dt = -gn / tau_nmda : volt
dgi/dt = -gi / tau_inh : volt
drive : volt
replica : integer (constant)
"""

STDP_MODEL = """
w : volt
learning : 1 (shared)
gain : 1 (shared)  # how much a link transmits; STDP doesn't depend on it
dpre_trace/dt = -pre_trace / tau_stdp : volt (event-driven)
dpost_trace/dt = -post_trace / tau_stdp : volt (event-driven)
"""
STDP_PRE = """
gl_post += w * gain
pre_trace += stdp_plus
w = clip(w - learning * post_trace, 0*mV, link_max)
"""
STDP_POST = """
post_trace += stdp_minus
w = clip(w + learning * pre_trace, 0*mV, link_max)
"""

# Associations between the cores of two assemblies, learned by the minimal triplet rule of Pfister and
# Gerstner (2006), fitted to visual cortex. A presynaptic spike depresses in proportion to recent
# postsynaptic spikes; a postsynaptic spike potentiates in proportion to recent presynaptic spikes
# times its own slower trace, so potentiation grows with the square of the postsynaptic rate. Between
# assemblies that hold a state together bind, and background firing unbinds. No gate is coded.
ASSOCIATION_MODEL = """
w : volt
learning : 1 (shared)
dr1/dt = -r1 / tau_triplet_plus : 1 (event-driven)
do1/dt = -o1 / tau_triplet_minus : 1 (event-driven)
do2/dt = -o2 / tau_triplet_y : 1 (event-driven)
"""
ASSOCIATION_PRE = """
ga_post += w * clip(1 - ga_post / association_ceiling, 0, 1)
r1 += 1
w = clip(w - learning * triplet_minus * o1, 0*mV, association_max)
"""
ASSOCIATION_POST = """
w = clip(w + learning * triplet_plus * r1 * o2, 0*mV, association_max)
o1 += 1
o2 += 1
"""

# How a synaptic input acts on the membrane. Current-based: as a fixed current, whatever the voltage.
# Conductance-based: in proportion to the distance from its reversal potential, scaled so that a
# weight means the same mV at threshold in both. Excitation then weakens as v rises toward E_exc,
# and inhibition is weak near E_inh and strong, shunting, when a neuron is depolarised.
FACTORS = {
    "current": ("1", "1"),
    "conductance": ("(E_exc - v) / exc_span", "(v - E_inh) / inh_span"),
}


def equations(template: str, config: LIFConfig) -> str:
    exc, inh = FACTORS[config.synapses]
    # A saturating assembly is fully connected within itself, so a neuron's recurrent input is the
    # weight times the open share summed over its assembly, less its own: one sum per assembly
    # (`pools`) instead of one per synapse, with the same result.
    if config.saturating:
        recurrent, total = "w_recurrent * (total - sat)", "total : 1 (linked)\n"
    else:
        recurrent, total = "0*mV", ""
    adapt = "(v - E_adaptation) / adaptation_span" if config.bounded_adaptation else "1"
    block = f"(1 + mg / 3.57 * exp(-0.062 * {config.threshold})) / (1 + mg / 3.57 * exp(-0.062 * v / mV))"
    return (template.replace("EXC", exc).replace("INH", inh).replace("ADAPT", adapt)
            .replace("RECURRENT", recurrent).replace("TOTAL", total).replace("BLOCK", block))


@dataclass(frozen=True)
class Population:
    name: str
    equations: str
    size: int  # neurons per unit
    per: str = "concept"  # one unit per "concept", "goal" or "need", or a single "shared" one
    spiking: bool = True  # False: a group of summed variables, with no neurons in it (`pools`)
    on_spike: str = ""  # what a spike changes besides resetting the potential
    initial: dict[str, float | str] = field(default_factory=dict)  # a string is a Brian2 expression
    monitor: str = ""  # name of a monitor of its spikes, if any
    # what the motif that makes it says it is, in plain words ("gate", "gate's hold", "latch", ...), and the population
    # it serves when it is one's own (a gate's hold, a latch's inhibition): read by `Net.kinds` and the run as logic.
    # Notes on the circuit, not part of it: left out of the fingerprint and of a comparison.
    kind: str = field(default="", compare=False)
    of: str = field(default="", compare=False)


@dataclass(frozen=True)
class Projection:
    name: str
    source: str
    target: str
    # "same_assembly", "same_assembly_but_self", "other_assembly", "same_area" (other assemblies of its area), "other_area",
    # "reads_target" (each goal from the assembly it wants), "same_need", "all", "pool" (each neuron into its assembly's
    # sum), "random" (with probability `p`), "even" (each target neuron from the same number of sources drawn,
    # `p` of them: `synapses.draw`) or "matrix" (the synapses and weights of `matrix`).
    connect: str
    p: float = 1.0
    model: str = ""
    on_pre: str = ""
    on_post: str = ""
    weight: float | None = None  # mV: the initial value of `w`, for a model that has one
    switches: tuple[str, ...] = ()  # shared variables that start at 1, such as "learning"
    # for synapses bound by a third signal (`motifs.bind`): the population whose firing lets them be written, and
    # the one whose firing erases them ("": none). Left out of the fingerprint and the shape when empty, so that the
    # circuits written before these fields keep theirs.
    gate: str = ""
    clear: str = ""
    # for bound synapses: the population whose firing scales what they transmit (`Synapse.scale`), as a modulator does
    # ("": none). Left out of the fingerprint when empty.
    scaler: str = ""
    # for synapses learned from a reward: the population whose spikes put their marks to zero (`motifs.reward`; "": none,
    # they fade alone). Left out of the fingerprint when empty.
    ender: str = ""
    # for connect "matrix": the key of a weight matrix (source neurons x target neurons, mV per spike, 0 for no
    # synapse) kept by `synapses.matrix` (a hash of its values). Left out of the fingerprint when empty.
    matrix: str = ""
    # what its synapses do, as data (`Synapse`): the simulators that do not run Brian2's code read it, and `model`,
    # `on_pre` and `on_post` are written from it (`Synapse.code`). None for the first core's projections (`describe`).
    # And the part it plays in the motif that makes it ("source", "hold", "opener", "recurrent", "veto", ...), by
    # which a lesion's cut points are named. Notes, as a population's `kind`: not in the fingerprint.
    synapse: "Synapse | None" = field(default=None, compare=False)
    role: str = field(default="", compare=False)

    @property
    def inhibitory(self) -> bool:
        return self._synapse().onto == "gi"

    @property
    def slow(self) -> bool:
        return self._synapse().onto == "gn"

    def _synapse(self) -> "Synapse":
        if self.synapse is None:
            raise ValueError(f"{self.name} does not say what its synapses do: make it with `proto.lif.motifs` "
                             f"(`excite`, `inhibit`, `bind`, `plastic`)")
        return self.synapse


SCALED = 50.0  # ms: how long a spike of the scaler counts (its neurons fire at about 100 Hz)
BURST = 50.0  # ms a spike counts in a target's burst (`Synapse.burst`)


@dataclass(frozen=True)
class Synapse:
    """What a projection's synapses do, for a population of motifs: the rule (`"fixed"`: a weight that stays;
    `"depress"`: resources used by each spike, with `decay` those that facilitate too; `"plastic"`: the triplet rule;
    `"balance"`: inhibitory plasticity, toward a rate of the target (Vogels et al. 2011);
    `"reward"`: excitation changed by a late reward through an eligibility trace;
    `"bind"`: written in one go under a third signal) and what a spike adds to (`onto`: "ga" fast excitation, "gn"
    slow, "gi" inhibition), with the rule's values as they were given (their text goes into Brian2's code as is)."""

    rule: str = "fixed"
    onto: str = "ga"
    use: float = 0.0  # depress: the share of the resources a spike uses (at rest, when they facilitate)
    recovery: float = 0.0  # depress: ms
    decay: float | None = None  # depress: the facilitation's, ms (None: they depress only)
    a_plus: float = 0.0  # plastic
    a_minus: float = 0.0
    w_max: float = 0.0
    w: float = 0.0  # bind: the weight once written, mV
    window: float = 0.0  # bind: ms
    after: float = 0.0  # bind: ms its neuron was silent for, a first spike that finds the target firing (0: both fire on)
    scale: float = 1.0  # bind: what a spike transmits is multiplied by this while the scaler fires (`Projection.scaler`)
    veto: bool = False  # bind: it inhibits by `w` until it is written, and transmits nothing once written
    tau: float = 20.0  # balance: ms, of both traces (its rate is `a_plus`, mV)
    rate: float = 0.0  # balance: Hz, the rate of the target the rule settles at
    # reward: `a_plus` (mV, what a spike of the reward pays per unit of trace), `a_minus` (mV, what a mark costs),
    # `w_max`, `tau` (ms, how long a presynaptic spike counts) and `window` (ms, the trace's time constant)
    dip: float = 0.0  # reward: mV, what a spike of the punishing neuron (`Projection.clear`) takes off per unit of trace
    ripen: float = 0.0  # reward: ms a mark takes to count (its trace rises with this constant, then fades; 0: at once)
    burst: float = 0.0  # reward: a spike of the target marks only when it has fired more than this many of late (each counted for BURST ms, itself too)

    @property
    def alpha(self) -> float:
        """balance: what each presynaptic spike takes off, in units of `a_plus` (2 x rate x tau)."""
        return 2.0 * self.rate * self.tau / 1000.0

    def code(self) -> tuple[str, str, str, tuple[str, ...]]:
        """Brian2's (model, on_pre, on_post, switches) for these synapses."""
        onto = f"{self.onto}_post"
        if self.rule == "fixed":
            return "w : volt", f"{onto} += w", "", ()
        if self.rule == "depress" and self.decay is not None:
            use = self.use
            model = "\n".join(("w : volt", f"dz/dt = -z / ({self.decay}*ms) : 1 (event-driven)",
                               f"dx/dt = (1 - x) / ({self.recovery}*ms) : 1 (event-driven)"))
            on_pre = "\n".join((f"z += {use} * (1 - {use} - z)", f"{onto} += w * ({use} + z) * x",
                                f"x -= ({use} + z) * x"))
            return model, on_pre, "", ("x",)
        if self.rule == "depress":
            return ("\n".join(("w : volt", f"dx/dt = (1 - x) / ({self.recovery}*ms) : 1 (event-driven)")),
                    "\n".join((f"{onto} += w * {self.use} * x", f"x -= {self.use} * x")), "", ("x",))
        if self.rule == "plastic":
            model = "\n".join(("w : volt", "learning : 1 (shared)", "dr1/dt = -r1 / (16.8*ms) : 1 (event-driven)",
                               "do1/dt = -o1 / (33.7*ms) : 1 (event-driven)",
                               "do2/dt = -o2 / (114.0*ms) : 1 (event-driven)"))
            on_pre = "\n".join((f"{onto} += w", "r1 += 1",
                                f"w = clip(w - learning * {self.a_minus}*mV * o1, 0*mV, {self.w_max}*mV)"))
            on_post = "\n".join((f"w = clip(w + learning * {self.a_plus}*mV * r1 * o2, 0*mV, {self.w_max}*mV)",
                                 "o1 += 1", "o2 += 1"))
            return model, on_pre, on_post, ("learning",)
        if self.rule == "balance":
            model = "\n".join(("w : volt", "learning : 1 (shared)", f"dr1/dt = -r1 / ({self.tau}*ms) : 1 (event-driven)",
                               f"do1/dt = -o1 / ({self.tau}*ms) : 1 (event-driven)"))
            on_pre = "\n".join((f"{onto} += w",
                                f"w = clip(w + learning * {self.a_plus}*mV * (o1 - {self.alpha}), 0*mV, {self.w_max}*mV)",
                                "r1 += 1"))
            on_post = "\n".join((f"w = clip(w + learning * {self.a_plus}*mV * r1, 0*mV, {self.w_max}*mV)", "o1 += 1"))
            return model, on_pre, on_post, ("learning",)
        if self.rule == "reward":
            # `gain` says the reward's part (`paid`), which acts through synapses of its own, in the circuit's text
            # (and `loss` the punishment's, `punished`)
            loss = (f"loss = {self.dip}*mV : volt",) if self.dip else ()
            model = "\n".join(("w : volt", "learning : 1 (shared)", f"dr1/dt = -r1 / ({self.tau}*ms) : 1 (event-driven)",
                               "trace : 1", "marked : second", f"gain = {self.a_plus}*mV : volt") + loss
                              + (("green : 1",) if self.ripen else ()) + (("fired : 1",) if self.burst else ()))
            r1 = "r1"
            count = ()
            if self.burst:
                r1 = "sure"
                count = (f"fired = fired * exp(-(t - marked) / ({BURST}*ms)) + 1", f"sure = r1 * int(fired > {self.burst})")
            green = (f"green = green * exp(-(t - marked) / ({self.ripen}*ms)) + {r1}",) if self.ripen else ()
            on_post = "\n".join((*count, f"trace = trace * exp(-(t - marked) / ({self.window}*ms)) + {r1}", *green, "marked = t",
                                 f"w = clip(w - learning * {self.a_minus}*mV * {r1}, 0*mV, {self.w_max}*mV)"))
            return model, "\n".join((f"{onto} += w", "r1 += 1")), on_post, ("learning",)
        if self.rule == "bind":
            window = self.window
            model = "\n".join(("w : volt", "seen : second", "heard : second", "written : second", "gated : second",
                               "cleared : second"))
            hit = (f"hit = int(t - lastspike_post <= {window}*ms) * int(lastspike_post > heard) "
                   f"* int(t - heard <= {window}*ms) * int(t - gated <= {window}*ms) "
                   f"* int(t - seen <= {window}*ms)")
            if self.after:  # the source starts while the target fires already
                hit = (f"hit = int(t - lastspike_post <= {window}*ms) * int(t - gated <= {window}*ms) "
                       f"* int(t - seen >= {self.after}*ms)")
            sent = f"({self.w}*mV - w)" if self.veto else "w"
            if self.scale != 1.0:
                model += "\nscaled : second"
                sent = f"{sent} * (1 + ({self.scale} - 1) * int(t - scaled <= {SCALED}*ms))"
            on_pre = "\n".join(("w = w * int(cleared < written)", f"{onto} += {sent}", hit,
                                f"w = w + hit * ({self.w}*mV - w)", "written = written + hit * (t - written)",
                                "seen = t", "heard = lastspike_post"))
            return model, on_pre, "", ()
        raise ValueError(f"no synapses of rule {self.rule!r}")

    @property
    def _ripe(self) -> str:
        """reward: what is left of the marks, less those too fresh to count (Brian2's code, from another synapse)."""
        left = f"trace_post * exp(-(t - marked_post) / ({self.window}*ms))"
        return f"({left} - green_post * exp(-(t - marked_post) / ({self.ripen}*ms)))" if self.ripen else left

    def paid(self) -> str:
        """reward: what a spike of the reward's neuron does to a synapse that listens to it (Brian2's code)."""
        return (f"w_post = clip(w_post + learning_post * {self.a_plus}*mV * {self._ripe}"
                f", 0*mV, {self.w_max}*mV)")

    def unmarked(self) -> str:
        """reward: what a spike of the neuron that ends the marks does to a synapse that listens to it (Brian2's code)."""
        return "trace_post = 0" + ("\ngreen_post = 0" if self.ripen else "")

    def punished(self) -> str:
        """reward: what a spike of the punishing neuron does to a synapse that listens to it (Brian2's code)."""
        return (f"w_post = clip(w_post - learning_post * {self.dip}*mV * {self._ripe}"
                f", 0*mV, {self.w_max}*mV)")


@dataclass(frozen=True)
class Circuit:
    populations: tuple[Population, ...]
    projections: tuple[Projection, ...]

    def without(self, *names: str) -> "Circuit":
        """The same circuit with projections removed: a lesion."""
        unknown = set(names) - {p.name for p in self.projections}
        if unknown:
            raise ValueError(f"no projection named {sorted(unknown)}")
        return replace(self, projections=tuple(p for p in self.projections if p.name not in names))

    def __add__(self, other: "Circuit") -> "Circuit":
        """Two circuits side by side, joined by whatever projections name populations of both."""
        joined = Circuit(self.populations + other.populations, self.projections + other.projections)
        names = [p.name for p in joined.populations] + [p.name for p in joined.projections]
        repeated = sorted(n for n, k in Counter(names).items() if k > 1)  # (list.count here: 29 of L52b's 30 s)
        if repeated:
            raise ValueError(f"names used twice: {repeated}")
        return joined

    def summary(self) -> str:
        lines = ["Populations:"]
        for p in self.populations:
            unit = "in all" if p.per == "shared" else f"per {p.per}"
            lines.append(f"  {p.name:<12} {p.size:>4} {unit}{'' if p.spiking else ' (summed variable, no neurons)'}")
        lines.append("Projections:")
        for p in self.projections:
            how = f"{p.connect}, p={p.p}" if p.connect in ("random", "even") else p.connect
            learned = f"  [{', '.join(p.switches)}]" if p.switches else ""
            lines.append(f"  {p.name:<12} {p.source + ' -> ' + p.target:<24} {how}{learned}")
        return "\n".join(lines)


def _fields(p: Projection) -> dict:
    """A projection's fields, those added since the first fingerprints (`gate`, `clear`) only where given."""
    data = asdict(p)
    for late in ("gate", "clear", "scaler", "ender", "matrix"):
        if not data[late]:
            del data[late]
    for note in ("synapse", "role"):  # what the projection says of itself, from the fields above
        del data[note]
    return data


def _population(p: Population) -> dict:
    data = asdict(p)
    for note in ("kind", "of"):
        del data[note]
    return data


def fingerprint(circuit: Circuit, config: LIFConfig | None = None, digits: int = 12) -> str:
    """A hash of the circuit in canonical form: every population and projection with all its fields, in order
    (synapses are drawn from projection names and the seed, and Brian2 lays out neurons in population order),
    and the configuration if given (threshold, noise, time step). Two circuits with one fingerprint are the same
    network for a given seed; printed in the header of an experiment's results, it says which circuit gave them."""
    data = {"populations": [_population(p) for p in circuit.populations],
            "projections": [_fields(p) for p in circuit.projections]}
    if config is not None:
        data["config"] = asdict(config)
    text = json.dumps(data, sort_keys=True, separators=(",", ":"), default=repr)
    return hashlib.sha256(text.encode()).hexdigest()[:digits]


def shape(circuit: Circuit, config: LIFConfig | None = None, rounds: int = 12, digits: int = 12) -> str:
    """A hash of the circuit's graph, blind to names and order: each population coloured by its own data (size,
    equations, initial values), then, round after round, by the colours and synapses of what projects to it and what
    it projects to (Weisfeiler-Lehman refinement); the hash is the histogram of the colours. Two circuits with
    one shape are, but for very rare exceptions, the same graph with other names: the same network, with other
    random draws (synapses drawn from projection names, neurons laid out in another order), so statistically the
    same, not to the bit. `fingerprint` says when they are the same to the bit."""
    def link(p):
        return (p.model, p.on_pre, p.on_post, p.connect, p.p, p.weight, p.switches) + ((p.matrix,) if p.matrix else ())

    def third(p):  # a bound projection's gate and clear, as the colours of their populations
        return ((colour[p.gate], colour[p.clear] if p.clear else "") if p.gate else ()) + (
            (colour[p.scaler],) if p.scaler else ()) + ((colour[p.ender],) if p.ender else ())

    colour = {p.name: hashlib.sha256(json.dumps([p.size, p.equations, p.per, p.spiking, p.on_spike,
                                                 sorted(p.initial.items())], default=repr).encode()).hexdigest()
              for p in circuit.populations}
    for _ in range(rounds):
        ins = {name: [] for name in colour}
        outs = {name: [] for name in colour}
        for p in circuit.projections:
            ins[p.target].append(repr((link(p), colour[p.source]) + third(p)))
            outs[p.source].append(repr((link(p), colour[p.target]) + third(p)))
            if p.gate:  # what a population gates or clears is part of its colour too
                outs[p.gate].append(repr(("gates", link(p), colour[p.target])))
                if p.clear:
                    outs[p.clear].append(repr(("clears", link(p), colour[p.target])))
                if p.scaler:
                    outs[p.scaler].append(repr(("scales", link(p), colour[p.target])))
                if p.ender:
                    outs[p.ender].append(repr(("ends the marks of", link(p), colour[p.target])))
        colour = {name: hashlib.sha256(repr((c, sorted(ins[name]), sorted(outs[name]))).encode()).hexdigest()
                  for name, c in colour.items()}
    data = sorted(colour.values()) + ([json.dumps(asdict(config), sort_keys=True, default=repr)] if config else [])
    return hashlib.sha256("".join(data).encode()).hexdigest()[:digits]


def describe(c: LIFConfig) -> Circuit:
    """The circuit of a configuration, as the experiments use it."""
    populations = [
        # Each spike adds to the neuron's adaptation, which ends a sustained state.
        Population("exc", equations(EXCITATORY, c), c.per_concept, monitor="spikes", initial={"inh_weight": 1.0},
                   on_spike=f"a += {c.adaptation}*mV; sat += {c.saturation} * (1 - sat)"),
        Population("inh", equations(INHIBITORY, c), c.inhibitory, per="shared"),
    ]
    projections = []
    if c.saturating:
        # Each spike opens a share of the free synapses of its neuron, so a neuron's recurrent
        # output saturates as its rate rises, as NMDA synapses do (Wang 1999).
        populations.append(Population("pools", "total : 1", 1, spiking=False))
        projections.append(Projection("exc_exc", "exc", "pools", "pool", model="total_post = sat_pre : 1 (summed)"))
    else:
        projections.append(Projection("exc_exc", "exc", "exc", "same_assembly_but_self", model="w : volt",
                                      on_pre="ge_post += w", weight=c.w_within))
    if c.per_end:
        populations.append(Population("ends", equations(END, c), c.per_end, monitor="end_spikes",
                                      on_spike=f"a += {c.end_adaptation}*mV"))
        fast_weight = c.w_end_fast if c.end_fast_inhibits else 0.0
        projections += [
            Projection("end_slow", "exc", "ends", "same_assembly", on_pre=f"gs_post += {c.w_end_slow}*mV"),
            Projection("end_fast", "exc", "ends", "same_assembly", on_pre=f"gf_post += {fast_weight}*mV"),
            Projection("inh_end", "inh", "ends", "random", p=c.p_inh_exc, on_pre=f"gi_post += {c.w_inh_exc}*mV"),
        ]
    # Links between assemblies start at nothing and change only by STDP: a spike shortly before
    # another strengthens the synapse from the first neuron to the second, and weakens it the other
    # way. Nothing here knows about states or their order; any direction comes from spike timing.
    # With areas, places follow places, and a resource comes on only through its association with its place.
    projections.append(Projection("links", "ends" if c.per_end else "exc", "exc",
                                  "same_area" if c.association_groups else "other_assembly",
                                  model=STDP_MODEL, on_pre=STDP_PRE, on_post=STDP_POST, weight=0.0,
                                  switches=("learning", "gain")))
    if c.association_max:
        projections.append(Projection("associations", "exc", "exc",
                                      "other_area" if c.association_groups else "other_assembly",
                                      model=ASSOCIATION_MODEL, on_pre=ASSOCIATION_PRE, on_post=ASSOCIATION_POST,
                                      weight=0.0, switches=("learning",)))
    projections += [
        Projection("exc_inh", "exc", "inh", "random", p=c.p_exc_inh, on_pre=f"ge_post += {c.w_exc_inh}*mV"),
        Projection("inh_exc", "inh", "exc", "random", p=c.p_inh_exc, on_pre=f"gi_post += {c.w_inh_exc}*mV * inh_weight_post"),
    ]
    if c.goals:
        # Goal units (§4): outside the mesh, each a small population excited by the core of the
        # assembly it wants, and sending nothing back. Its rate is its voice. Which assembly a
        # goal wants is given by hand, as in the rate model.
        # Weighted by needs (L17), the goal units' biases are spread, so that how many of them fire grades the voice.
        spread = {"bias": f"{c.goal_spread}*mV * ((i % {c.per_goal}) / {max(1, c.per_goal - 1)} - 0.5)"} if c.goal_needs else {}
        populations.append(Population("goal_units", equations(GOAL, c), c.per_goal, per="goal", monitor="goal_spikes",
                                      initial=spread))
        reading = c.w_goal_weighted if c.goal_needs else c.w_goal
        projections.append(Projection("goal_reading", "exc", "goal_units", "reads_target", model="w : volt",
                                      on_pre="ge_post += w", weight=reading))
    if c.needs:
        # A population per need, and a gate that their activity excites: it fires when needs are high enough,
        # and is what starts a deliberation (L16), in place of a threshold written in the agent. The gate is
        # either one group that sums every need, or a group per need that reads its own need only.
        if c.gate not in ("summed", "per_need"):
            raise ValueError(f"unknown gate {c.gate!r}")
        per_need = c.gate == "per_need"
        spread = f"{c.gate_spread}*mV * ((i % {c.per_gate}) / {max(1, c.per_gate - 1)} - 0.5)"
        populations += [Population("need_units", equations(NEED, c), c.per_need, per="need", monitor="need_spikes"),
                        Population("gate", equations(GATE, c), c.per_gate, per="need" if per_need else "shared", monitor="gate_spikes",
                                   initial={"bias": spread})]
        projections.append(Projection("need_gate", "need_units", "gate", "same_need" if per_need else "all", on_pre=f"ge_post += {c.w_need_gate}*mV"))
        if c.goals and c.goal_needs:
            # Each need depolarises the goal units of its resource (L17): a goal speaks for a plan in
            # proportion to how much its need is felt, in place of priorities applied by the agent.
            if c.need_relay:
                # Needs compete before they reach the goals (L18): a relay per need, excited by its need and
                # inhibited by the other relays, so that only the strongest need gets through (needs that are
                # equal share). The relays excite the goals in place of the needs, through depressing synapses
                # (each spike uses a share `relay_use` of a resource that recovers over `relay_recovery`), so
                # that the drive levels off as a relay's rate rises with its need: a high need alone would
                # otherwise make a goal speak for a plan that never reaches its resource.
                populations.append(Population("need_relay", equations(RELAY, c), c.per_need, per="need",
                                              monitor="relay_spikes"))
                projections += [
                    Projection("need_relay_input", "need_units", "need_relay", "same_need",
                               on_pre=f"ge_post += {c.w_need_relay}*mV"),
                    Projection("relay_rivalry", "need_relay", "need_relay", "other_need", model="w : volt",
                               on_pre="gi_post += w", weight=c.w_relay_rivalry),
                    Projection("need_goal", "need_relay", "goal_units", "same_need",
                               model="w : volt\ndx/dt = (1 - x) / relay_recovery : 1 (event-driven)",
                               on_pre="ge_post += w * relay_use * x\nx -= relay_use * x", weight=c.w_relay_goal,
                               switches=("x",))]
            else:
                projections.append(Projection("need_goal", "need_units", "goal_units", "same_need", model="w : volt",
                                              on_pre="ge_post += w", weight=c.w_need_goal))
    return Circuit(tuple(populations), tuple(projections))


def namespace(c: LIFConfig) -> dict:
    """The constants the equations refer to."""
    return {
        "rest": c.rest * b2.mV, "tau_m": c.tau_m * b2.ms, "tau_m_inh": c.tau_m_inh * b2.ms,
        "tau_exc": c.tau_exc * b2.ms, "tau_inh": c.tau_inh * b2.ms,
        "relay_use": c.relay_use, "relay_recovery": c.relay_recovery * b2.ms,
        "tau_adaptation": c.tau_adaptation * b2.ms, "noise": c.noise * b2.mV,
        "tau_stdp": c.tau_stdp * b2.ms, "tau_link": c.tau_link * b2.ms, "link_max": c.link_max * b2.mV,
        "stdp_plus": c.stdp_plus * c.link_max * b2.mV,
        "stdp_minus": c.stdp_plus * c.stdp_minus_ratio * c.link_max * b2.mV,
        "tau_end_slow": c.tau_end_slow * b2.ms, "tau_end_adaptation": c.tau_end_adaptation * b2.ms, "tau_end_fast": c.tau_end_fast * b2.ms,
        "tau_onset": c.tau_onset * b2.ms, "tau_saturation": c.tau_saturation * b2.ms,
        "E_exc": c.E_exc * b2.mV, "E_inh": c.E_inh * b2.mV,
        "exc_span": (c.E_exc - c.threshold) * b2.mV, "inh_span": (c.threshold - c.E_inh) * b2.mV,
        "E_adaptation": c.E_adaptation * b2.mV, "adaptation_span": (c.threshold - c.E_adaptation) * b2.mV,
        "w_recurrent": c.within_max / (c.per_concept - 1) * b2.mV,
        "tau_ampa": c.tau_ampa * b2.ms, "tau_nmda": c.tau_nmda * b2.ms, "mg": c.mg,
        "tau_triplet_plus": 16.8 * b2.ms, "tau_triplet_minus": 33.7 * b2.ms, "tau_triplet_y": 114.0 * b2.ms,
        "association_max": c.association_max * b2.mV, "association_ceiling": c.association_ceiling * b2.mV,
        "triplet_minus": c.association_rate * c.association_depression * 7.0e-3 * c.association_max * b2.mV,
        "triplet_plus": c.association_rate * 6.5e-3 * c.association_max * b2.mV,
    }


def _make_group(p: Population, c: LIFConfig, replicas: int, constants: dict):
    """The group of a population, and the unit and replica of each of its neurons."""
    units = {"concept": c.concepts, "goal": len(c.goals), "need": c.needs, "shared": 1}[p.per]
    if not p.spiking:
        return b2.NeuronGroup(replicas * units * p.size, p.equations, name=p.name), None
    reset = f"v = {c.reset}*mV" + (f"; {p.on_spike}" if p.on_spike else "")
    group = b2.NeuronGroup(replicas * units * p.size, p.equations, threshold=f"v > {c.threshold}*mV", reset=reset,
                           refractory=c.refractory * b2.ms, method="euler", namespace=constants, name=p.name)
    group.v = c.rest * b2.mV
    unit = np.tile(np.repeat(np.arange(units), p.size), replicas)
    replica = np.repeat(np.arange(replicas), units * p.size)
    if p.per == "concept":
        group.concept = unit
    elif p.per == "goal":
        group.target = np.asarray(c.goals)[unit]
        group.need = np.asarray(c.goal_needs)[unit] if c.goal_needs else -1
    elif p.per == "need":
        group.need = unit
    group.replica = replica
    for name, value in p.initial.items():
        setattr(group, name, value)
    return group, (unit, replica)


def _connect(synapses, p: Projection, source, target, labels: dict, c: LIFConfig, replicas: int) -> None:
    same = " and replica_pre == replica_post" if replicas > 1 else ""
    if p.connect == "same_assembly":
        synapses.connect("concept_pre == concept_post" + same)
    elif p.connect == "same_assembly_but_self":
        synapses.connect("concept_pre == concept_post and i != j" + same)
    elif p.connect == "other_assembly":
        synapses.connect("concept_pre != concept_post" + same)
    elif p.connect == "reads_target":
        synapses.connect("concept_pre == target_post" + same)  # every neuron: no random draw
    elif p.connect == "same_need":
        synapses.connect("need_pre == need_post" + same)
    elif p.connect == "other_need":
        synapses.connect("need_pre != need_post and need_post >= 0" + same)
    elif p.connect == "all":
        synapses.connect(condition="replica_pre == replica_post" if replicas > 1 else None)
    elif p.connect == "random":
        synapses.connect(condition="replica_pre == replica_post" if replicas > 1 else None, p=p.p)
    elif p.connect == "pool":
        unit, replica = labels[p.source]
        assembly = replica * c.concepts + unit
        synapses.connect(i=np.arange(len(unit)), j=assembly)
        source.total = b2.linked_var(target, "total", index=assembly)
    elif p.connect in ("same_area", "other_area"):
        area = np.asarray(c.association_groups)
        (source_unit, source_replica), (target_unit, target_replica) = labels[p.source], labels[p.target]
        pre, post = np.meshgrid(np.arange(len(source_unit)), np.arange(len(target_unit)), indexing="ij")
        pre, post = pre.ravel(), post.ravel()
        same_area = area[source_unit[pre]] == area[target_unit[post]]
        wanted = (source_unit[pre] != target_unit[post]) & same_area if p.connect == "same_area" else ~same_area
        keep = wanted & (source_replica[pre] == target_replica[post])
        synapses.connect(i=pre[keep], j=post[keep])
    else:
        raise ValueError(f"unknown connection {p.connect!r} in {p.name}")


def build(circuit: Circuit, c: LIFConfig, replicas: int, constants: dict) -> tuple[dict, dict]:
    """The Brian2 objects of a circuit, by name, and the unit and replica of each neuron by population."""
    objects, labels = {}, {}
    monitors = {}
    for p in circuit.populations:
        objects[p.name], labels[p.name] = _make_group(p, c, replicas, constants)
        if p.monitor:
            monitors[p.monitor] = b2.SpikeMonitor(objects[p.name], name=p.monitor)
    for p in circuit.projections:
        if p.gate:
            raise ValueError(f"{p.name}: synapses that listen to a third signal are built merged only (`sim.brian.build_merged`)")
        source, target = objects[p.source], objects[p.target]
        synapses = b2.Synapses(source, target, model=p.model, on_pre=p.on_pre or None, on_post=p.on_post or None,
                               namespace=constants, name=p.name)
        _connect(synapses, p, source, target, labels, c, replicas)
        if p.weight is not None:
            synapses.w = p.weight * b2.mV
        for switch in p.switches:
            setattr(synapses, switch, 1.0)
        objects[p.name] = synapses
    return objects | monitors, labels

