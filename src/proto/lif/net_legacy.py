"""The motifs of the experiments written in Python (L22 to L61), over `proto.lif.net`: registers written by roles,
conjunctions, associations, recruited pools, waves, pointers and position registers, each with the handle it returns.

A circuit's folder (`proto.lif.lang`) uses none of them: it is written from the few motifs `Net` keeps (an input, a
gate, a latch, a selector, a register, a ring) and wires. These stay for the experiments that call them, and are not
added to. Their populations are typed here by patterns on their names (the motifs they are made of say other kinds:
a register's write gate is a gate), which the motifs `Net` keeps no longer need.
"""

import re

from . import motifs


class RoleRegister:
    """A `role_register`: `items[role][k]` holds object k in a role, `answer[k]` is its read selector's item;
    `read_holds` are the holds of its reads (removed, every role is read at once)."""

    def __init__(self, net: "Net", name: str, objects: int, roles: int):
        self.name = name
        self.items = [[net[f"{name}_{role}_{k}"] for k in range(objects)] for role in range(roles)]
        self.answer = [net[f"{name}_ans_{k}"] for k in range(objects)]
        self.read_holds = [f"{name}_{role}_r{k}_held" for role in range(roles) for k in range(objects)]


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


class LegacyMotifs:
    """What `Net` adds for the experiments written in Python (see the module)."""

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
        from .net import HeldRegister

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
        from .net import HeldRegister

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
