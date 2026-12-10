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
name and the seed (`motifs.draw`), so renaming one redraws it, and adding one leaves the others as they were;
the names of populations are kept.
"""

import re
from contextlib import contextmanager

from .circuit import Circuit
from .config import LIFConfig
from . import motifs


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
                depress: tuple[float, float] | None = None, name: str | None = None) -> str:
        """Excitation from this population to `target` (mV per spike): the name of the projection."""
        name = name or f"{self}_excites_{target}"
        self.net._wire(motifs.excite(name, str(self), str(target), w, slow, p, depress), (str(self), "->", str(target), w))
        return name

    def binds(self, target: str, w: float, gate: str, clear: str = "", slow: bool = False, p: float = 0.5,
              window: float = motifs.BIND_WINDOW, name: str | None = None) -> str:
        """Synapses from this population to `target` written in one go (to `w` mV) while both and `gate` fire,
        erased by `clear` (`motifs.bind`): the name of the projection."""
        name = name or f"{self}_binds_{target}"
        self.net._wire(motifs.bind(name, str(self), str(target), w, str(gate), str(clear or ""), slow, p, window),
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

    def inhibits(self, target: str, w: float, p: float = 0.5, name: str | None = None) -> str:
        """Inhibition from this population to `target` (mV per spike): the name of the projection."""
        name = name or f"{self}_inhibits_{target}"
        self.net._wire(motifs.inhibit(name, str(self), str(target), w, p), (str(self), "-|", str(target), w))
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


class RoleRegister:
    """A `role_register`: `items[role][k]` holds object k in a role, `answer[k]` is its read selector's item;
    `read_holds` are the holds of its reads (removed, every role is read at once)."""

    def __init__(self, net: "Net", name: str, objects: int, roles: int):
        self.name = name
        self.items = [[net[f"{name}_{role}_{k}"] for k in range(objects)] for role in range(roles)]
        self.answer = [net[f"{name}_ans_{k}"] for k in range(objects)]
        self.read_holds = [f"{name}_{role}_r{k}_held" for role in range(roles) for k in range(objects)]


class HeldRegister:
    """A `held_register`: `items[k]` holds item k."""

    def __init__(self, net: "Net", name: str, count: int):
        self.name = name
        self.items = [net[f"{name}_{k}"] for k in range(count)]


class Conjunction:
    """A `conjunction`: `units[g][k]` fires for gate g and source k; `holds` and `releases` are each unit's
    projections from its hold and from its gate (removed: the unit opens whatever the gate, or never)."""

    def __init__(self, net: "Net", name: str, gates: int, sources: int):
        self.name = name
        self.units = [[net[f"{name}_{g}_{k}"] for k in range(sources)] for g in range(gates)]
        self.holds = [f"{u}_held" for row in self.units for u in row]
        self.releases = [f"{u}_release" for row in self.units for u in row]


class Association:
    """An `association`: `items[k]` is taught by teacher k."""

    def __init__(self, net: "Net", name: str, count: int):
        self.name = name
        self.items = [net[f"{name}_{k}"] for k in range(count)]


class PositionRegister:
    """A `position_register`: `items[q]` holds the place one is at, `next[q]` the place a move leads to."""

    def __init__(self, net: "Net", name: str, places: int, two_phase: bool):
        self.name = name
        self.items = [net[f"{name}_{q}"] for q in range(places)]
        self.next = [net[f"{name}_next_{q}"] for q in range(places)] if two_phase else self.items



class RecruitedPool:
    """A `recruited_pool`: `units[j]` fires for the pair it was recruited for; `commitment` are the committed
    latches' projections onto their candidates (removed: a unit taken is taken again), `priority` the candidates'
    holds on the ones after them (removed: the free ones all compete), `match` the units' inhibition of the
    residual (removed: a pair already answered is recruited again)."""

    def __init__(self, net: "Net", name: str, count: int):
        self.name = name
        self.units = [net[f"{name}_{j}"] for j in range(count)]
        self.commitment = [f"{name}_com{j}_holds_{name}_c{j}" for j in range(count)]
        self.priority = [f"{name}_c{k}_before_{j}" for j in range(count) for k in range(j)]
        self.match = [f"{name}_{j}_matches" for j in range(count)]


class LearningWave:
    """`places`: the wave's place latches; `comparators[place][move]`."""

    def __init__(self, net: "Net", name: str, places: int, moves: int):
        self.places = [net[f"{name}{q}"] for q in range(places)]
        self.comparators = [[net[f"{name}x{q}_{m}"] for m in range(moves)] for q in range(places)]


class RecruitedWave:
    """`places`, `climbs` (per object); `comparators`, `inhibitions` (per unit)."""

    def __init__(self, net: "Net", name: str, places: int, units: int):
        self.places = [net[f"{name}{q}"] for q in range(places)]
        self.climbs = [net[f"{name}u{q}"] for q in range(places)]
        self.comparators = [net[f"{name}x{j}"] for j in range(units)]
        self.inhibitions = [net[f"{name}h{j}"] for j in range(units)]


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


class Net:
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
        if getattr(self, "even", False):  # `WIRING = "even"`: every random projection with the same number of
            from dataclasses import replace  # synapses on each target neuron

            circuit = Circuit(circuit.populations, tuple(replace(p, connect="even") if p.connect == "random" else p
                                                         for p in circuit.projections))
        links = self._lesions.get(condition, [])
        return circuit.without(*links) if links else circuit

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
            sign = "-" if "gi_post" in p.on_pre else "+"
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

    def _add(self, circuit: Circuit, entry: str, kinds: list[tuple[str, str]], motif: str, name: str,
             inputs: dict[str, list], outputs: dict[str, list]) -> None:
        """A motif's circuit, noted under the current part; its populations typed by the first pattern of
        `kinds` (regular expressions on the name, with the kind) that matches; and its node, for `graph`."""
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
            self.kinds[p.name] = next((k for pattern, k in kinds if re.fullmatch(pattern, p.name)), "?")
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
        self._add(self._motif(motifs.source, name, size), f"input {name}", [(".*", "input")], "input", name, {},
                  {"out": [name]})
        return self[name]

    def population(self, name: str, size: int = 20) -> Pop:
        """A population of the motifs' neurons driven only by the wiring (the same data as an input)."""
        self._add(self._motif(motifs.source, name, size), f"population {name}", [(".*", "population")],
                  "population", name, {}, {"out": [name]})
        return self[name]

    def sources(self, *names: str) -> Names:
        """Several inputs, by name."""
        return Names({name: self.source(name) for name in names})

    def gate(self, name: str, source: str, by: str, w_relay: float = 10.0, w_hold: float = 4.0, **kwargs) -> Pop:
        """`source` relayed while `by` is on: an AND by disinhibition (`motifs.gated`; `w_relay` the relay of
        `source`, `w_hold` the inhibition of the gate's hold, as the registers name them)."""
        self._add(self._motif(motifs.gated, name, source, by, w_relay, w_hold, **kwargs), f"gate {name} = {source} while {by}",
                  [(re.escape(name), "gate"), (".*_hold", "gate's hold")], "gate", name,
                  {"source": [source], "by": [by]}, {"out": [name]})
        return self[name]

    def latch(self, name: str, set: str, reset: str, w_recurrent: float, slow: bool = True, **kwargs) -> Latch:
        """A population that fires on once set, until reset (`motifs.latch`)."""
        self._add(self._motif(motifs.latch, name, set, reset, w_recurrent, slow, **kwargs),
                  f"latch {name}: set by {set}, reset by {reset}",
                  [(re.escape(name), "latch"), (".*_inh", "latch's inhibition")], "latch", name,
                  {"set": [set], "reset": [reset]}, {"out": [name]})
        return Latch(name, self)

    def selector(self, name: str, inputs: list[str], w_in: float, w_self: float, w_ei: float = 4.0,
                 w_ie: float = 8.0, **kwargs) -> list[Pop]:
        """One candidate out of several, a winner-take-all (`motifs.selector`): an output per input. Returns the
        outputs."""
        n = re.escape(name)
        self._add(self._motif(motifs.selector, name, inputs, w_in, w_self, w_ei, w_ie, **kwargs),
                  f"selector {name}: one of {', '.join(inputs)}",
                  [(rf"{n}_inh", "competition"), (rf"{n}_\d+", "selector output")], "selector", name,
                  {"inputs": list(inputs)}, {"outputs": [f"{name}_{k}" for k in range(len(inputs))]})
        return [self[f"{name}_{k}"] for k in range(len(inputs))]

    def held_register(self, name: str, sources: list[str], gate: str, clear: str, **kwargs) -> "HeldRegister":
        """One item out of several, written from its sources while `gate` is on, kept after they change, emptied
        by `clear` (`motifs.held_register`)."""
        n = re.escape(name)
        self._add(self._motif(motifs.held_register, name, sources, gate, clear, **kwargs),
                  f"register {name}: one of {', '.join(sources)}, written while {gate}, cleared by {clear}",
                  [(".*_hold", "gate's hold"), (rf"{n}_inh", "competition"), (rf"{n}_w\d+", "register write gate"),
                   (rf"{n}_\d+", "register item")], "held register", name,
                  {"sources": sources, "gate": [gate], "clear": [clear]},
                  {"items": [f"{name}_{k}" for k in range(len(sources))]})
        return HeldRegister(self, name, len(sources))

    def written_register(self, name: str, sources: list[str], **kwargs) -> "HeldRegister":
        """One item out of several, written straight from its sources and held by firing (`motifs.written_register`)."""
        n = re.escape(name)
        self._add(self._motif(motifs.written_register, name, sources, **kwargs),
                  f"register {name}: one of {', '.join(sources)}, held by self-excitation",
                  [(rf"{n}_inh", "competition"), (rf"{n}_\d+", "register item")], "written register", name,
                  {"sources": sources}, {"items": [f"{name}_{k}" for k in range(len(sources))]})
        return HeldRegister(self, name, len(sources))

    def pulsed_register(self, name: str, sources: list[str], pulse: str, **kwargs) -> "HeldRegister":
        """One item out of several, written straight from its sources, held silent in facilitating synapses and
        shown at each pulse (`motifs.pulsed_register`; `facilitate=None` its lesion)."""
        n = re.escape(name)
        held = "facilitating synapses" if kwargs.get("facilitate", True) is not None else "nothing (no facilitation)"
        gate, clear = kwargs.get("gate"), kwargs.get("clear")
        self._add(self._motif(motifs.pulsed_register, name, sources, pulse, **kwargs),
                  f"register {name}: one of {', '.join(sources)}, held by {held}, read at each {pulse}"
                  + (f", written while {gate}" if gate else "") + (f", cleared by {clear}" if clear else ""),
                  [(".*_hold", "gate's hold"), (rf"{n}_inh", "competition"), (rf"{n}_w\d+", "register write gate"),
                   (rf"{n}_\d+", "register item")], "pulsed register", name,
                  {"sources": sources, "pulse": [pulse], **({"gate": [gate]} if gate else {}),
                   **({"clear": [clear]} if clear else {})},
                  {"items": [f"{name}_{k}" for k in range(len(sources))]})
        return HeldRegister(self, name, len(sources))

    def conjunction(self, name: str, sources: list[str], gates: list[str], **kwargs) -> "Conjunction":
        """A unit per pair of a gate and a source, which fires for its pair only (`motifs.conjunction`)."""
        n = re.escape(name)
        self._add(self._motif(motifs.conjunction, name, sources, gates, **kwargs),
                  f"conjunction {name}: a unit per pair of {', '.join(gates)} and {', '.join(sources)}",
                  [(".*_hold", "gate's hold"), (rf"{n}_\d+_\d+", "conjunction unit")], "conjunction", name,
                  {"sources": sources, "gates": gates},
                  {"units": [f"{name}_{g}_{k}" for g in range(len(gates)) for k in range(len(sources))]})
        return Conjunction(self, name, len(gates), len(sources))

    def association(self, name: str, sources: list[str], teachers: list[str], **kwargs) -> "Association":
        """An item per teacher, bound by plastic synapses to the sources active while its teacher is
        (`motifs.association`)."""
        self._add(self._motif(motifs.association, name, sources, teachers, **kwargs),
                  f"association {name}: an item per teacher ({', '.join(teachers)}), learned from "
                  f"{len(sources)} sources", [(rf"{re.escape(name)}_\d+", "association item")], "association", name,
                  {"sources": sources, "teachers": teachers}, {"items": [f"{name}_{k}" for k in range(len(teachers))]})
        return Association(self, name, len(teachers))

    def role_register(self, name: str, objects: list[str], roles: list[str], asks: list[str], clear: str,
                      **kwargs) -> RoleRegister:
        """An object per role, written while the role's cue is on, read while its question is on
        (`motifs.role_register`)."""
        n = re.escape(name)
        self._add(self._motif(motifs.role_register, name, objects, roles, asks, clear, **kwargs),
                  f"register {name}: one of {', '.join(objects)} per role ({', '.join(roles)}), written by the "
                  f"role, read into {name}_ans by {', '.join(asks)}, cleared by {clear}",
                  [(".*_hold", "gate's hold"), (rf"{n}_ans_inh", "competition"), (rf"{n}_ans_\d+", "register answer"),
                   (rf"{n}_\d+_w\d+", "register write gate"), (rf"{n}_\d+_r\d+", "register read gate"),
                   (rf"{n}_\d+_inh", "competition"), (rf"{n}_\d+_\d+", "register item")], "role register", name,
                  {"objects": objects, "roles": roles, "asks": asks, "clear": [clear]},
                  {**{f"{role} items": [f"{name}_{r}_{k}" for k in range(len(objects))] for r, role in enumerate(roles)},
                   "answer": [f"{name}_ans_{k}" for k in range(len(objects))]})
        return RoleRegister(self, name, len(objects), len(roles))

    def recruited_pool(self, name: str, sources: list[str], contexts: list[str], units: int, store: str, clear: str,
                       wipe: str, **kwargs) -> RecruitedPool:
        """Units recruited by use, each binding the pair (source, context) it is first needed for
        (`motifs.recruited_pool`)."""
        n = re.escape(name)
        self._add(self._motif(motifs.recruited_pool, name, sources, contexts, units, store, clear, wipe, **kwargs),
                  f"recruited pool {name}: {units} units, each taking a pair of {', '.join(sources)} and "
                  f"{', '.join(contexts)}, recruited while {store}, freed by nothing (fresh cleared by {clear})",
                  [(rf"{n}_new", "residual"), (rf"{n}_known", "detector"), (rf"{n}_c\d+", "candidate"), (rf"{n}_fresh\d+", "latch"),
                   (rf"{n}_k\d+_hold", "gate's hold"), (rf"{n}_k\d+", "gate"),
                   (rf"{n}_com\d+", "latch"), (rf"{n}_(fresh|com)\d+_inh", "latch's inhibition"),
                   (rf"{n}_inh", "competition"), (rf"{n}_\d+", "pool unit")], "recruited pool", name,
                  {"sources": sources, "contexts": contexts, "store": [store], "clear": [clear], "wipe": [wipe],
                   **({"bind": [kwargs["bind"]]} if kwargs.get("bind") else {})},
                  {"units": [f"{name}_{j}" for j in range(units)]})
        return RecruitedPool(self, name, units)

    def phase_ring(self, name: str, holds: list[float], start: str, stop: str, labels: list[str] | None = None,
                   **kwargs) -> PhaseRing:
        """A clock of phases that follow one another in a ring, each ended by its own synapses running down
        (`motifs.phase_ring`); `labels` names the phases in the description."""
        n = re.escape(name)
        labels = labels or [str(k) for k in range(len(holds))]
        self._add(self._motif(motifs.phase_ring, name, holds, start, stop, **kwargs),
                  f"phase ring {name}: {len(holds)} phases ({', '.join(labels)}), started by {start}, stopped by {stop}",
                  [(rf"{n}_\d+_inh", "clock phase's inhibition"), (rf"{n}_\d+", "clock phase")], "phase ring", name,
                  {"start": [start], "stop": [stop]},
                  {label: [f"{name}_{k}"] for k, label in enumerate(labels)})
        return PhaseRing(self, name, len(holds))

    def learning_wave(self, name: str, places: int, moves: int, goals: list[str], see: list[str],
                      teachers: dict[tuple[int, int], str], reset: str, explore: str, **kwargs) -> "LearningWave":
        """A wave from the goal backward through comparators whose links to the place reached are learned
        (`motifs.learning_wave`): a place latch per place, a comparator per pair (place, move)."""
        n = re.escape(name)
        self._add(self._motif(motifs.learning_wave, name, places, moves, goals, see, teachers, reset, explore, **kwargs),
                  f"learning wave {name}: {places} places, a comparator per pair (place, move) taught by "
                  f"{len(teachers)} teachers, the place reached seen while {explore}, reset by {reset}",
                  [(rf"{n}x\d+_\d+", "comparator"), (rf"{n}\d+_inh", "latch's inhibition"), (rf"{n}\d+", "wave place")],
                  "learning wave", name,
                  {"goals": goals, "see": see, "teachers": list(teachers.values()), "reset": [reset],
                   "explore": [explore]},
                  {"places": [f"{name}{q}" for q in range(places)],
                   "comparators": [f"{name}x{q}_{m}" for q in range(places) for m in range(moves)]})
        return LearningWave(self, name, places, moves)

    def recruited_wave(self, name: str, teachers: list[str], places: int, goals: list[str], see_patient: list[str],
                       see_agent: list[str], see_self: list[str], teach: str, teach_self: str, reset: str,
                       explore: str, **kwargs) -> "RecruitedWave":
        """The learning wave on recruited units: a comparator and an inhibition per unit, their links to the
        unit's agent and patient learned while it is bound (`motifs.recruited_wave`)."""
        n = re.escape(name)
        self._add(self._motif(motifs.recruited_wave, name, teachers, places, goals, see_patient, see_agent, see_self,
                              teach, teach_self, reset, explore, **kwargs),
                  f"recruited wave {name}: {places} places and climbs, a comparator and an inhibition per unit of "
                  f"{len(teachers)}, taught while {teach} or {teach_self}, the places seen while {explore}, reset by {reset}",
                  [(rf"{n}[ts]\d+_hold", "gate's hold"), (rf"{n}[ts]\d+", "gate"), (rf"{n}x\d+", "comparator"),
                   (rf"{n}h\d+", "comparator's inhibition"), (rf"{n}u\d+", "wave climb"),
                   (rf"{n}\d+_inh", "latch's inhibition"), (rf"{n}\d+", "wave place")],
                  "recruited wave", name,
                  {"teachers": teachers, "goals": goals, "see patient": see_patient, "see agent": see_agent,
                   "see self": see_self, "teach": [teach, teach_self], "reset": [reset], "explore": [explore]},
                  {"places": [f"{name}{q}" for q in range(places)],
                   "comparators": [f"{name}x{j}" for j in range(len(teachers))]})
        return RecruitedWave(self, name, places, len(teachers))

    def pointers(self, name: str, comparators: dict[tuple[int, int], str], reset: str, **kwargs) -> dict:
        """A pointer per pair (place, move), a latch set by its comparator (`motifs.pointers`): the pairs on a
        shortest way to the goal. Returns the pointers by pair."""
        n = re.escape(name)
        self._add(self._motif(motifs.pointers, name, comparators, reset, **kwargs),
                  f"pointers {name}: a latch per pair, set by its comparator, reset by {reset}",
                  [(rf"{n}\d+_\d+_inh", "latch's inhibition"), (rf"{n}\d+_\d+", "pointer")], "pointers", name,
                  {"comparators": list(comparators.values()), "reset": [reset]},
                  {"pointers": [f"{name}{q}_{m}" for q, m in comparators]})
        return {pair: self[f"{name}{pair[0]}_{pair[1]}"] for pair in comparators}

    def position_register(self, name: str, places: int, moves: list[str], here: list[str], copy: str,
                          transitions: list[tuple[int, int, int]], **kwargs) -> PositionRegister:
        """Where one is, moved by the moves along `transitions` (`motifs.position_register`)."""
        n = re.escape(name)
        self._add(self._motif(motifs.position_register, name, places, moves, here, copy, transitions, **kwargs),
                  f"position register {name}: {places} places, moved by {', '.join(moves)} along "
                  f"{len(transitions)} transitions, the move copied by {copy}",
                  [(".*_hold", "gate's hold"), (rf"{n}(_next)?_inh", "competition"), (rf"{n}_\d+", "position item"),
                   (rf"{n}_next_\d+", "next position item"), (rf"{n}_copy_\d+", "copy gate"),
                   (rf"{n}_t\d+_\d+", "transition gate")], "position register", name,
                  {"moves": moves, "here": here, "copy": [copy], **({"clear": [kwargs["clear"]]} if kwargs.get("clear") else {})},
                  {"items": [f"{name}_{q}" for q in range(places)],
                   **({"next": [f"{name}_next_{q}" for q in range(places)]} if kwargs.get("two_phase", True) else {})})
        return PositionRegister(self, name, places, kwargs.get("two_phase", True))
