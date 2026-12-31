"""A layer over `Circuit` and `proto.lif.motifs` for writing circuits of motifs that read as what they do.

An experiment's circuit was written as names built by hand (`f"pop_ans_{op}"`), motifs added one by one and
a list of projections between them, and lesions as lists of projection names. Here:

- a `Net` adds motifs and returns handles on what they contain: a `Pop` is a population's name (a `str`, so
  it goes wherever a name does) that can wire itself to another (`a.excites(b, w)`, `a.inhibits(b, w)`);
  a register's handle gives its items and its answer, a latch's its links;
- `with net.part("..."):` names a block of the circuit; `net.describe()` lists the circuit block by block,
  as a netlist of what feeds what;
- `net.lesion(condition, *links)` declares a lesion next to what it cuts; `net.circuit(condition)` gives the
  circuit with that condition's links removed;
- every population has a kind, in plain words ("input", "gate", "gate's hold", "register item", ...), set by
  the motif that makes it, its inner populations included (`net.kinds`, `pop.kind`). A base circuit written
  by hand is typed as far as its data shows: "input" (nothing projects to it), "gate's hold", "competition",
  else "written by hand". An input that the wiring drives becomes "input, driven from inside". The names
  stay as the motifs make them: the kind is beside the name, not in it.

The circuit is the same data as before (`Circuit`), and the same as writing it by hand in the same order:
motifs are added in the order they are written, and the wiring between them after them all, in its own
order, as the experiments' lists of extra projections were. Projections are named for what they link
(`{source}_excites_{target}`, `{source}_inhibits_{target}`); a projection's synapses are drawn from its
name and the seed (`synapses.draw`), so renaming one redraws it, and adding one leaves the others as they were;
the names of populations are kept.
"""

import re
from contextlib import contextmanager

from dataclasses import replace

from .circuit import Circuit
from .config import LIFConfig
from . import motifs
from .net_legacy import (Association, Conjunction, LearningWave, LegacyMotifs, PositionRegister,  # noqa: F401
                         RecruitedPool, RecruitedWave, RoleRegister)


def _plain(value):
    """Names as plain strings, in lists and tuples too, so that the circuit's data holds no handles."""
    if isinstance(value, str):
        return str(value)
    if isinstance(value, (list, tuple)):
        return type(value)(_plain(v) for v in value)
    return value


class Pop(str):
    """A population of a `Net`, by name, with the wiring from it."""

    net: "Net"

    def __new__(cls, name: str, net: "Net") -> "Pop":
        pop = super().__new__(cls, name)
        pop.net = net
        return pop

    def __reduce__(self):  # copied or pickled, a plain name
        return str, (str(self),)

    @property
    def kind(self) -> str:
        """What this population is, in plain words (see `Net.kinds`)."""
        return self.net.kinds.get(str(self), "not made yet")

    def excites(self, target: str, w: float, slow: bool = False, p: float = 0.5,
                depress: tuple[float, float] | None = None, name: str | None = None, role: str = "",
                facilitate: tuple[float, float, float] | None = None) -> str:
        """Excitation from this population to `target` (mV per spike): the name of the projection. `role`: the part
        it plays in what is being written (`Projection.role`)."""
        name = name or f"{self}_excites_{target}"
        self.net._wire(motifs.excite(name, str(self), str(target), w, slow, p, depress, facilitate, role=role),
                       (str(self), "->", str(target), w))
        return name

    def balances(self, target: str, w: float, rate: float, eta: float, w_max: float, tau: float = 20.0, p: float = 0.5,
                 name: str | None = None) -> str:
        """Inhibition from this population to `target` whose weight is learned, from `w` (mV), toward `rate` (Hz) of
        the target (`motifs.balance`): the name of the projection."""
        name = name or f"{self}_balances_{target}"
        self.net._wire(motifs.balance(name, str(self), str(target), w, rate, eta, w_max, tau, p),
                       (str(self), "-|", str(target), w))
        return name

    def is_paid(self, target: str, gate: str, w: float, eta: float, cost: float, w_max: float, trace: float,
                tau: float = 20.0, p: float = 0.5, name: str | None = None, ripen: float = 0.0,
                burst: float = 0.0) -> str:
        """Excitation from this population to `target` whose weight is learned, from `w` (mV), by the late reward
        `gate` (`motifs.reward`): the name of the projection."""
        name = name or f"{self}_rewarded_{target}"
        self.net._wire(motifs.reward(name, str(self), str(target), str(gate), w, eta, cost, w_max, trace, tau, p,
                                      ripen=ripen, burst=burst),
                       (str(self), "->", str(target), w))
        return name

    def binds(self, target: str, w: float, gate: str, clear: str = "", slow: bool = False, p: float = 0.5,
              window: float = motifs.BIND_WINDOW, after: float = 0.0, name: str | None = None,
              veto: bool = False, inhibit: bool = False) -> str:
        """Synapses from this population to `target` written in one go (to `w` mV) while both and `gate` fire,
        erased by `clear` (`motifs.bind`): the name of the projection."""
        name = name or f"{self}_binds_{target}"
        self.net._wire(motifs.bind(name, str(self), str(target), w, str(gate), str(clear or ""), slow, p, window, after,
                                    veto, inhibit),
                       (str(self), "~>", str(target), w))
        return name

    def weighs(self, target: str, weights, name: str | None = None) -> list[str]:
        """Synapses from this population to `target` by a matrix (its neurons x the target's, mV per spike, signed):
        the positive weights onto the fast excitation, the negative ones onto the inhibition. The names of the
        projections made (none for a matrix of zeros)."""
        import numpy as np

        weights = np.asarray(weights, dtype=float)
        name = name or f"{self}_weighs_{target}"
        made = []
        for suffix, part, inhibitory, op in (("exc", np.where(weights > 0, weights, 0.0), False, "->"),
                                             ("inh", np.where(weights < 0, -weights, 0.0), True, "-|")):
            if part.any():
                made.append(f"{name}_{suffix}")
                self.net._wire(motifs.by_matrix(made[-1], str(self), str(target), part, inhibitory),
                               (str(self), op, str(target), float(part[part > 0].mean())))
        return made

    def inhibits(self, target: str, w: float, p: float = 0.5, name: str | None = None, role: str = "") -> str:
        """Inhibition from this population to `target` (mV per spike): the name of the projection."""
        name = name or f"{self}_inhibits_{target}"
        self.net._wire(motifs.inhibit(name, str(self), str(target), w, p, role=role), (str(self), "-|", str(target), w))
        return name


class Names:
    """Populations by name, as attributes (`cue.clear`) or items (`cue["clear"]`); iterated, the populations in
    order. No methods of its own, so that no population's name (`clear`, `copy`, `items`, ...) is shadowed."""

    def __init__(self, pops: dict[str, Pop]):
        self.__dict__.update(pops)

    def __getitem__(self, name: str) -> Pop:
        return self.__dict__[name]

    def __iter__(self):
        return iter(self.__dict__.values())

    def __len__(self) -> int:
        return len(self.__dict__)


class Latch(Pop):
    """A latch's population; `set_link` and `reset_link` are its projections from its set and its reset."""

    @property
    def set_link(self) -> str:
        return f"{self}_set"

    @property
    def reset_link(self) -> str:
        return f"{self}_reset"



class HeldRegister:
    """A `held_register`: `items[k]` holds item k."""

    def __init__(self, net: "Net", name: str, count: int):
        self.name = name
        self.items = [net[f"{name}_{k}"] for k in range(count)]











class PhaseRing:
    """A `phase_ring`: `phases[k]` fires during phase k; `forward` and `hold` are each phase's projections onto the
    next (removed: nothing carries the next phase on, or nothing holds it off); `closing` carries the first phase
    on from the last (removed: the ring runs once)."""

    def __init__(self, net: "Net", name: str, count: int):
        self.name = name
        self.phases = [net[f"{name}_{k}"] for k in range(count)]
        self.forward = [f"{phase}_forward" for phase in self.phases]
        self.hold = [f"{phase}_hold" for phase in self.phases]
        self.closing = self.forward[-1]


class Net(LegacyMotifs):
    """A circuit of motifs being written: motifs in the order they are added, the wiring between them after."""

    def __init__(self, c: LIFConfig, base: Circuit | None = None, base_name: str = "base"):
        """`base`: a circuit to start from, written by hand (`base_name` names its block)."""
        self.c = c
        # the motifs' populations and projections as lists, and their names: `Circuit.__add__` copies both tuples
        # and counts every name at each motif added, which made a circuit of 17,000 motifs take 30 s (L65 on lib/map)
        self._populations: list = []
        self._projections: list = []
        self._names: set[str] = set()
        self._joined: Circuit | None = None
        self._motifs = base or Circuit((), ())
        self._wires = []
        self._part = base_name if base else None
        self._lesions: dict[str, list[str]] = {}
        self.parts: dict[str | None, list] = {self._part: []} if base else {}
        self.kinds: dict[str, str] = {}  # every population's kind, in the order they are made
        # a node per motif, for `graph`: its kind of motif, name, part, populations, and its ports (inputs: the
        # populations passed to it; outputs: those of its own that the rest of the circuit reads)
        self.nodes: list[dict] = []
        # what a circuit's folder says beside its motifs (`proto.lif.lang`)
        self.agents: list[str] = []  # `agents "a", "b"`: the network is the circuit once per agent (`network`)
        self.channels: list[tuple[str, str, float]] = []  # `channel heard <- said : w=...`, between the agents
        self.drives: dict[str, float] = {}  # an input's drive when on (mV), where its role gives one
        self.even = False  # `WIRING = "even"`: every random projection with the same number of synapses a neuron
        self.by_lot = ""  # `WIRING_BY_LOT`: a pattern of target populations whose projections stay drawn link by link
        if base:
            self.parts[base_name].append(f"{len(base.populations)} populations, {len(base.projections)} projections")
            fed = {p.target for p in base.projections}
            for p in base.populations:
                self.kinds[p.name] = ("input" if p.name not in fed else "gate's hold" if p.name.endswith("_hold")
                                      else "competition" if p.name.endswith("_inh") else "written by hand")
            self.nodes.append({"motif": "written by hand", "name": base_name, "part": base_name,
                               "pops": [p.name for p in base.populations], "inputs": {}, "outputs": {}})

    @property
    def _motifs(self) -> Circuit:
        """The motifs added so far, as a circuit (made when asked for, kept until the next motif)."""
        if self._joined is None:
            self._joined = Circuit(tuple(self._populations), tuple(self._projections))
        return self._joined

    @_motifs.setter
    def _motifs(self, circuit: Circuit) -> None:
        self._populations, self._projections = list(circuit.populations), list(circuit.projections)
        self._names = {p.name for p in self._populations} | {p.name for p in self._projections}
        self._joined = circuit

    # names

    def __getitem__(self, name: str) -> Pop:
        """A population already in the circuit, or one a motif added below will make."""
        return Pop(name, self)

    def each(self, prefix: str, count: int) -> list[Pop]:
        """`{prefix}_0` to `{prefix}_{count - 1}`."""
        return [self[f"{prefix}_{k}"] for k in range(count)]

    # blocks, lesions and the result

    @contextmanager
    def part(self, name: str):
        """A named block: what is added inside is listed under it by `describe`."""
        before = self._part
        self._part = name
        self.parts.setdefault(name, [])
        try:
            yield
        finally:
            self._part = before

    def extend(self, condition: str | None = None) -> "Net":
        """A new net that starts from this one's circuit (with `condition`'s lesion), keeping its kinds and its
        parts: an experiment built on another's. This circuit's wiring stays before what the new net adds, so
        that the circuit is the one the new experiment got from `build` before."""
        new = Net(self.c, self.circuit(condition))
        new.kinds = dict(self.kinds)
        new.parts = {part: list(entries) for part, entries in self.parts.items()}
        new.nodes = [dict(node) for node in self.nodes]
        new._part = None
        return new

    def lesion(self, condition: str, *links: str) -> None:
        """Projections that `condition` removes."""
        self._lesions.setdefault(condition, []).extend(links)

    def lesions(self, condition: str) -> list[str]:
        """The projections that `condition` removes, as declared so far."""
        return list(self._lesions.get(condition, []))

    def circuit(self, condition: str | None = None) -> Circuit:
        """The circuit, with the links of `condition`'s lesion removed (none if it declared none)."""
        circuit = self._motifs + Circuit((), tuple(self._wires))
        if self.even:
            import re

            lot = re.compile(self.by_lot) if self.by_lot else None
            circuit = Circuit(circuit.populations, tuple(
                replace(p, connect="even") if p.connect == "random" and not (lot and lot.fullmatch(p.target)) else p
                for p in circuit.projections))
        links = self._lesions.get(condition, [])
        return circuit.without(*links) if links else circuit

    def network(self, condition: str | None = None) -> Circuit:
        """What is simulated for `condition`: the circuit, once per agent and joined by the channels if the net
        has agents (`several`)."""
        circuit = self.circuit(condition)
        return several(circuit, self.agents, self.channels) if self.agents else circuit

    def network_kinds(self) -> dict[str, str]:
        """The kind of every population of `network`: each agent's under its name."""
        if not self.agents:
            return dict(self.kinds)
        return {f"{a}_{name}": kind for a in self.agents for name, kind in self.kinds.items()}

    def mark(self) -> tuple[int, int, int]:
        """Where the circuit stands, for `since`."""
        return len(self._populations), len(self._projections), len(self._wires)

    def populations_since(self, mark: tuple[int, int, int]) -> list:
        """The populations made since `mark`."""
        return self._populations[mark[0]:]

    def since(self, mark: tuple[int, int, int]) -> list:
        """The projections made since `mark`: the motifs', then the wiring."""
        return self._projections[mark[1]:] + self._wires[mark[2]:]

    def sizes(self) -> dict[str, int]:
        return {p.name: p.size for p in self._populations}

    @property
    def current_part(self) -> str | None:
        """The part being written (`with net.part(...)`)."""
        return self._part

    def describe(self) -> str:
        """The circuit block by block: the motifs added and what feeds what, each population with its kind; then
        how many populations of each kind, and the lesions."""
        kind = lambda name: self.kinds.get(name, "?")  # noqa: E731
        lines = []
        for part, entries in self.parts.items():
            lines.append(f"{part}:")
            for entry in entries:
                if isinstance(entry, tuple):  # a wire, written with the kinds of its ends
                    source, arrow, target, w = entry
                    entry = f"{source} ({kind(source)}) {arrow} {target} ({kind(target)})  {w:g} mV"
                lines.append(f"  {entry}")
        counts: dict[str, int] = {}
        for k in self.kinds.values():
            counts[k] = counts.get(k, 0) + 1
        lines.append("populations by kind: " + ", ".join(f"{k} {n}" for k, n in counts.items()))
        for condition, links in self._lesions.items():
            lines.append(f"lesion {condition!r}: removes {len(links)} projections ({', '.join(links[:3])}"
                         + (", ..." if len(links) > 3 else "") + ")")
        return "\n".join(lines)

    def graph(self) -> dict:
        """The circuit as a graph of motifs, for a blueprint (`proto.lif.view.blueprint`): a node per motif, with its
        ports, and links between ports. Each projection is counted once: inside a node (both ends its own), or
        in a link. A link joins a node's output port (the port that holds its source; "inner" if none does) to
        another's input port (the port the source was passed to; else, "{port} (driven)" for the port that holds
        its target, when the wiring drives it). Links of the same ports, sign and plasticity are one link, with
        their projections listed, with their ends (`ends`: source and target populations). An output port that no
        link leaves from (its populations read only inside the node) is left out. Nodes made in a loop (the
        same kind of motif in the same part, names alike but for their numbers) share a group, which a blueprint can
        fold into one node. Inside a node, `inner` lists its own projections with their ends, sign, plasticity and
        weight, so that a blueprint can open it; `holds` maps each hold of a gate by disinhibition to its gate (the
        population it inhibits), so that a blueprint can draw the pair as one gate with a lock."""
        circuit = self.circuit()
        nodes = [{**node, "id": k, "inputs": {p: list(v) for p, v in node["inputs"].items()},
                  "outputs": {p: list(v) for p, v in node["outputs"].items()}, "internal": [], "inner": [], "holds": {}}
                 for k, node in enumerate(self.nodes)]
        owner = {pop: node["id"] for node in nodes for pop in node["pops"]}
        links: dict[tuple, dict] = {}
        for p in circuit.projections:
            source, target = nodes[owner[p.source]], nodes[owner[p.target]]
            sign = "-" if p.inhibitory else "+"
            plastic = "learning" in p.switches or bool(p.gate)
            if source is target:
                source["internal"].append(p.name)
                source["inner"].append({"name": p.name, "source": p.source, "target": p.target, "sign": sign,
                                        "plastic": plastic, "w": p.weight or 0.0})
                if sign == "-" and self.kinds.get(p.source) == "gate's hold":
                    source["holds"][p.source] = p.target
                continue
            out = next((port for port, pops in source["outputs"].items() if p.source in pops), None)
            if out is None:
                out = "inner"
                source["outputs"].setdefault(out, []).append(p.source)
            into = next((port for port, pops in target["inputs"].items() if p.source in pops), None)
            if into is None:
                own = next((port for port, pops in target["outputs"].items() if p.target in pops), "inner")
                into = f"{own} (driven)"
                pops = target["inputs"].setdefault(into, [])
                if p.target not in pops:
                    pops.append(p.target)
            link = links.setdefault((source["id"], out, target["id"], into, sign, plastic),
                                    {"source": source["id"], "out": out, "target": target["id"], "into": into,
                                     "sign": sign, "plastic": plastic, "projections": [], "ends": [], "weights": []})
            link["projections"].append(p.name)
            link["ends"].append([p.source, p.target])
            link["weights"].append(p.weight or 0.0)
        families: dict[tuple, list] = {}
        for node in nodes:
            families.setdefault((node["part"], node["motif"], re.sub(r"\d+", "#", node["name"])), []).append(node)
        for (_, _, pattern), members in families.items():
            for node in members:
                node["group"] = pattern if len(members) > 1 else None
        for link in links.values():
            weights = link.pop("weights")
            link["w"] = [min(weights), max(weights)]
        read = {(link["source"], link["out"]) for link in links.values()}
        for node in nodes:  # an output port only if the rest of the circuit reads it
            node["outputs"] = {port: pops for port, pops in node["outputs"].items() if (node["id"], port) in read}
        return {"nodes": nodes, "links": list(links.values()), "lesions": dict(self._lesions), "kinds": self.kinds,
                "parts": [part for part in self.parts if part is not None]}

    def blueprint(self, path, title: str) -> None:
        """Write the circuit as a blueprint: a page that draws `graph()` (see `proto.lif.view.blueprint`)."""
        from .view.blueprint import write

        write(self.graph(), path, title)

    def _note(self, entry: str) -> None:
        self.parts.setdefault(self._part, []).append(entry)

    def _motif(self, make, *args, **kwargs) -> Circuit:
        """A motif of `proto.lif.motifs`, its names passed as plain strings."""
        return make(self.c, *_plain(args), **{k: _plain(v) for k, v in kwargs.items()})

    def _add(self, circuit: Circuit, entry: str, kinds: list[tuple[str, str]] | None, motif: str, name: str,
             inputs: dict[str, list], outputs: dict[str, list]) -> None:
        """A motif's circuit, noted under the current part; its populations typed as the motif says
        (`Population.kind`), or, for a motif of `net_legacy`, by the first pattern of `kinds` (regular expressions
        on the name, with the kind) that matches; and its node, for `graph`."""
        names = [p.name for p in circuit.populations] + [p.name for p in circuit.projections]
        repeated = sorted({n for n in names if n in self._names} | {n for n in set(names) if names.count(n) > 1})
        if repeated:  # as `Circuit.__add__` says it
            raise ValueError(f"names used twice: {repeated}")
        self._names.update(names)
        self._populations += circuit.populations
        self._projections += circuit.projections
        self._joined = None
        self._note(entry)
        for p in circuit.populations:
            self.kinds[p.name] = (p.kind or "?") if kinds is None else \
                next((k for pattern, k in kinds if re.fullmatch(pattern, p.name)), "?")
        self.nodes.append({"motif": motif, "name": name, "part": self._part,
                           "pops": [p.name for p in circuit.populations],
                           "inputs": {port: list(_plain(pops)) for port, pops in inputs.items()},
                           "outputs": {port: list(_plain(pops)) for port, pops in outputs.items()}})

    def _wire(self, projection, entry) -> None:
        self._wires.append(projection)
        if self.kinds.get(projection.target) == "input":  # an input the circuit drives: a command
            self.kinds[projection.target] = "input, driven from inside"
        self._note(entry)

    # motifs

    def source(self, name: str, size: int = 20) -> Pop:
        """An input, turned on and off from outside."""
        self._add(self._motif(motifs.source, name, size), f"input {name}", None, "input", name, {},
                  {"out": [name]})
        return self[name]

    def population(self, name: str, size: int = 20) -> Pop:
        """A population of the motifs' neurons driven only by the wiring (the same data as an input)."""
        self._add(self._motif(motifs.source, name, size, kind="population"), f"population {name}", None,
                  "population", name, {}, {"out": [name]})
        return self[name]

    def sources(self, *names: str) -> Names:
        """Several inputs, by name."""
        return Names({name: self.source(name) for name in names})

    def gate(self, name: str, source: str, by: str, w_relay: float = 10.0, w_hold: float = 4.0, **kwargs) -> Pop:
        """`source` relayed while `by` is on: an AND by disinhibition (`motifs.gated`; `w_relay` the relay of
        `source`, `w_hold` the inhibition of the gate's hold, as the registers name them)."""
        self._add(self._motif(motifs.gated, name, source, by, w_relay, w_hold, **kwargs), f"gate {name} = {source} while {by}",
                  None, "gate", name,
                  {"source": [source], "by": [by]}, {"out": [name]})
        return self[name]

    def latch(self, name: str, set: str, reset: str, w_recurrent: float, slow: bool = True, **kwargs) -> Latch:
        """A population that fires on once set, until reset (`motifs.latch`)."""
        self._add(self._motif(motifs.latch, name, set, reset, w_recurrent, slow, **kwargs),
                  f"latch {name}: set by {set}, reset by {reset}",
                  None, "latch", name,
                  {"set": [set], "reset": [reset]}, {"out": [name]})
        return Latch(name, self)

    def selector(self, name: str, inputs: list[str], w_in: float, w_self: float, w_ei: float = 4.0,
                 w_ie: float = 8.0, **kwargs) -> list[Pop]:
        """One candidate out of several, a winner-take-all (`motifs.selector`): an output per input. Returns the
        outputs."""
        self._add(self._motif(motifs.selector, name, inputs, w_in, w_self, w_ei, w_ie, **kwargs),
                  f"selector {name}: one of {', '.join(inputs)}", None, "selector", name,
                  {"inputs": list(inputs)}, {"outputs": [f"{name}_{k}" for k in range(len(inputs))]})
        return [self[f"{name}_{k}"] for k in range(len(inputs))]


    def written_register(self, name: str, sources: list[str], **kwargs) -> "HeldRegister":
        """One item out of several, written straight from its sources and held by firing (`motifs.written_register`)."""
        self._add(self._motif(motifs.written_register, name, sources, **kwargs),
                  f"register {name}: one of {', '.join(sources)}, held by self-excitation", None,
                  "written register", name,
                  {"sources": sources}, {"items": [f"{name}_{k}" for k in range(len(sources))]})
        return HeldRegister(self, name, len(sources))






    def phase_ring(self, name: str, holds: list[float], start: str, stop: str, labels: list[str] | None = None,
                   **kwargs) -> PhaseRing:
        """A clock of phases that follow one another in a ring, each ended by its own synapses running down
        (`motifs.phase_ring`); `labels` names the phases in the description."""
        labels = labels or [str(k) for k in range(len(holds))]
        self._add(self._motif(motifs.phase_ring, name, holds, start, stop, **kwargs),
                  f"phase ring {name}: {len(holds)} phases ({', '.join(labels)}), started by {start}, stopped by {stop}",
                  None, "phase ring", name,
                  {"start": [start], "stop": [stop]},
                  {label: [f"{name}_{k}"] for k, label in enumerate(labels)})
        return PhaseRing(self, name, len(holds))


def several(circuit: Circuit, agents: list[str], channels: list[tuple[str, str, float]]) -> Circuit:
    """One network of several agents, each the whole of `circuit` under its name (`a_current_3`), its synapses drawn
    for itself, joined by the channels alone: in each agent `heard` (an array, or one population) is driven by the
    `said` of every other, unit by unit, at `w` mV (0: no synapse, the channel cut)."""
    names = [p.name for p in circuit.populations]

    def members(stem):
        found = [n for n in names if re.fullmatch(re.escape(stem) + r"(_\d+)?", n)]
        if not found:
            raise KeyError(f"channel: no population {stem!r}")
        return found

    populations, projections = [], []
    for a in agents:
        populations += [replace(p, name=f"{a}_{p.name}", monitor=f"{a}_{p.monitor}" if p.monitor else "",
                                of=f"{a}_{p.of}" if p.of else "")
                        for p in circuit.populations]
        projections += [replace(p, name=f"{a}_{p.name}", source=f"{a}_{p.source}", target=f"{a}_{p.target}",
                                gate=f"{a}_{p.gate}" if p.gate else "", clear=f"{a}_{p.clear}" if p.clear else "",
                                scaler=f"{a}_{p.scaler}" if p.scaler else "",
                                ender=f"{a}_{p.ender}" if p.ender else "")
                        for p in circuit.projections]
    for heard, said, w in channels:
        ears, mouths = members(heard), members(said)
        if len(ears) != len(mouths):
            raise ValueError(f"channel {heard} <- {said}: {len(mouths)} populations onto {len(ears)}")
        if w:
            projections += [motifs.excite(f"{b}_{e}_hears_{a}_{m}", f"{a}_{m}", f"{b}_{e}", w)
                            for a in agents for b in agents if a != b for e, m in zip(ears, mouths)]
    return Circuit(tuple(populations), tuple(projections))
