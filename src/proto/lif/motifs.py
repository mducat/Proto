"""A library of small circuits, each doing one thing, each tested alone (experiment L19).

The rate model's failures in experiments 19 to 23 each lacked one operation: a conjunction that needs all
its parts (AND), a value held until replaced (a latch), a content copied only when a gate is open, one
candidate out of several. Here such operations are motifs: fragments of a `Circuit` (populations and
projections, no control flow) that compose with `+` and are lesioned with `Circuit.without`. A motif's
neurons are of their own kind (`circuit.MOTIF`): fast (AMPA-like) and slow (NMDA-like) excitation, the slow
one blocked by magnesium at rest, inhibition, and a drive for the inputs.

`Bench` runs a motif, sets its inputs on and off, and reads the rates of its populations.
"""

import hashlib
import zlib
from pathlib import Path

import brian2 as b2
import numpy as np

from .circuit import MOTIF, Circuit, Population, Projection, build, equations, namespace
from .config import LIFConfig

REST = "rest "  # an event named `rest <prefix>`: the populations whose names start so are at rest (on) or roused (off)
INPUT_DRIVE = 25.0  # mV of steady drive to an input that is on: about 47 Hz (20 neurons)
# an input's rate against its drive (mV, Hz): 20 neurons of LIFConfig(), the mean of 4 seeds over 2 s on the GPU
INPUT_RATES = ((12, 4.0), (14, 8.5), (16, 13.9), (18, 21.0), (20, 27.8), (22, 36.1), (25, 47.5), (28, 58.2),
               (32, 72.8), (36, 87.0), (40, 100.1), (45, 114.6), (50, 128.8), (60, 154.5), (70, 177.5), (80, 197.3),
               (100, 230.9))


def drive_for(hz: float) -> float:
    """The drive (mV) that makes an input fire at `hz`, from `INPUT_RATES` (4 to 231 Hz)."""
    mv, rates = zip(*INPUT_RATES)
    if not rates[0] <= hz <= rates[-1]:
        raise ValueError(f"an input's rate is {rates[0]:g} to {rates[-1]:g} Hz (INPUT_RATES), not {hz:g}")
    return float(np.interp(hz, rates, mv))


def _on(on, strength: float) -> tuple[bool, float]:
    """`set`'s `on`: True or False (or 1 and 0), or a drive in mV as a float (on, at that drive)."""
    if isinstance(on, float) and on:
        return True, on
    return bool(on), strength


def source(c: LIFConfig, name: str, size: int = 20) -> Circuit:
    """An input: neurons that fire when `Bench.set` turns them on."""
    return Circuit((Population(name, equations(MOTIF, c), size, per="shared", monitor=f"{name}_spikes"),), ())


def excite(name: str, source_: str, target: str, w: float, slow: bool = False, p: float = 1.0,
           depress: tuple[float, float] | None = None,
           facilitate: tuple[float, float, float] | None = None) -> Projection:
    """Excitation from one population to another, fast or slow, each pair with probability p.

    With `depress` (use, recovery in ms), the synapses depress (Tsodyks and Markram 1997): a spike uses a
    share `use` of a resource that recovers over `recovery`, and transmits w times what it used. The drive
    of a population then levels off as its rate rises, instead of growing with it.

    With `facilitate` (use at rest U, facilitation's decay, recovery, in ms), the share used grows with each
    spike and decays back to U (Mongillo, Barak and Tsodyks 2008): u = U + z, z += U (1 - u) at a spike, before
    the spike uses u x. A synapse that has just carried a burst transmits up to 1/U times more for about the
    facilitation's decay, with no spikes needed in between: a trace held in the synapses.
    """
    variable = "gn" if slow else "ga"
    if facilitate is not None:
        use, decay, recovery = facilitate
        model = "\n".join(("w : volt", f"dz/dt = -z / ({decay}*ms) : 1 (event-driven)",
                           f"dx/dt = (1 - x) / ({recovery}*ms) : 1 (event-driven)"))
        on_pre = "\n".join((f"z += {use} * (1 - {use} - z)", f"{variable}_post += w * ({use} + z) * x",
                            f"x -= ({use} + z) * x"))
        return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model=model, on_pre=on_pre,
                          weight=w, switches=("x",))
    if depress is None:
        return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model="w : volt",
                          on_pre=f"{variable}_post += w", weight=w)
    use, recovery = depress
    return Projection(name, source_, target, "random" if p < 1 else "all", p=p,
                      model="\n".join(("w : volt", f"dx/dt = (1 - x) / ({recovery}*ms) : 1 (event-driven)")),
                      on_pre="\n".join((f"{variable}_post += w * {use} * x", f"x -= {use} * x")),
                      weight=w, switches=("x",))


def by_matrix(name: str, source_: str, target: str, weights: np.ndarray, inhibitory: bool = False) -> Projection:
    """Fast excitation (or inhibition) from one population to another through a matrix of weights, source neurons
    x target neurons in mV per spike (0: no synapse): a network trained elsewhere (L82's eye)."""
    return Projection(name, source_, target, "matrix", model="w : volt",
                      on_pre=("gi_post" if inhibitory else "ga_post") + " += w", matrix=matrix(weights))


def inhibit(name: str, source_: str, target: str, w: float, p: float = 1.0) -> Projection:
    return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model="w : volt",
                      on_pre="gi_post += w", weight=w)


def and_gate(c: LIFConfig, name: str, a: str, b: str, w: float, slow: bool, size: int = 20, p: float = 0.5,
             w_b: float | None = None, depress: tuple[float, float] | None = None,
             depress_b: tuple[float, float] | None | str = "same") -> Circuit:
    """AND of two populations: an output that each excites with weight w, fast or slow.

    Fast, the output sums its inputs and the AND is a threshold: one input alone must stay below it and both
    above, which only a narrow band of weights does. Slow, the magnesium block makes the input of one
    population weak at rest and that of two strong once the first has depolarised the neuron: a product, not
    a sum. `w_b`, if given, is the weight from `b` (for inputs of different sizes or rates). With `depress`,
    the inputs reach the output through depressing synapses (`excite`): an input held for long can't drive
    the output past a ceiling, however fast it fires. `depress_b` sets b's synapses apart ("same": as a's;
    None: not depressing), since a depressing synapse answers the onset of an input most: an input that
    comes and goes is better left fast.
    """
    out = Population(name, equations(MOTIF, c), size, per="shared", monitor=f"{name}_spikes")
    return Circuit((out,), (excite(f"{name}_from_{a}", a, name, w, slow, p, depress),
                            excite(f"{name}_from_{b}", b, name, w if w_b is None else w_b, slow, p,
                                   depress if depress_b == "same" else depress_b)))


def gated(c: LIFConfig, name: str, a: str, gate: str, w: float, w_hold: float = 4.0, w_release: float = 8.0,
          hold_drive: float = 30.0, size: int = 20, hold_size: int = 20, p: float = 0.5,
          depress: tuple[float, float] | None = None) -> Circuit:
    """An AND by disinhibition: `a` excites the output, which a population of its own (`{name}_hold`, driven
    tonically by `hold_drive`) keeps inhibited; the gate inhibits that population, and so releases the output.

    The gate brings no excitation, so it can't fire the output alone; and while the gate is off, the hold's
    inhibition stands against `a` whatever its rate (as long as it is stronger than `a`'s strongest drive).
    The hold's drive is set from outside by `Bench`, as a tonic input (`hold_drive` mV). With `depress`, `a`
    reaches the output through depressing synapses (`excite`): an input held on drives it about as much
    whatever its rate.
    """
    out = Population(name, equations(MOTIF, c), size, per="shared", monitor=f"{name}_spikes")
    hold = Population(f"{name}_hold", equations(MOTIF, c), hold_size, per="shared", monitor=f"{name}_hold_spikes",
                      initial={"drive": f"{hold_drive}*mV"})
    return Circuit((out, hold), (excite(f"{name}_from_{a}", a, name, w, p=p, depress=depress),
                                 inhibit(f"{name}_held", f"{name}_hold", name, w_hold, p=p),
                                 inhibit(f"{name}_release", gate, f"{name}_hold", w_release, p=p)))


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


def selector(c: LIFConfig, name: str, inputs: list[str | list[str]], w_in: float, w_self: float, w_ei: float, w_ie: float,
             size: int = 40, p: float = 0.5) -> Circuit:
    """One candidate out of several: an output per input (`{name}_{k}`), each excited by its input and by
    itself (slow), all exciting one inhibitory population that inhibits them all. The output with the most
    input wins and silences the others; its self-excitation keeps it ahead (a winner-take-all). `w_ie` 0
    removes the competition (the lesion). An input may be a list of populations, which all excite its
    output."""
    outputs = [f"{name}_{k}" for k in range(len(inputs))]
    populations = [Population(o, equations(MOTIF, c), size, per="shared", monitor=f"{o}_spikes") for o in outputs]
    populations.append(Population(f"{name}_inh", equations(MOTIF, c), size // 2, per="shared"))
    projections = []
    for source_, out in zip(inputs, outputs):
        if isinstance(source_, str):
            projections.append(excite(f"{out}_input", source_, out, w_in, p=p))
        else:
            projections += [excite(f"{out}_from_{s}", s, out, w_in, p=p) for s in source_]
        projections += [excite(f"{out}_self", out, out, w_self, slow=True, p=p),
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


def _items(c: LIFConfig, name: str, count: int, w_self: float, w_ei: float, w_ie: float, size: int,
           p: float) -> Circuit:
    """Items of a register: populations that hold by slow self-excitation and compete through one
    inhibitory population (`{name}_inh`); `w_ie` 0 removes the competition."""
    items = [f"{name}_{k}" for k in range(count)]
    populations = [Population(item, equations(MOTIF, c), size, per="shared", monitor=f"{item}_spikes")
                   for item in items]
    populations.append(Population(f"{name}_inh", equations(MOTIF, c), size // 2, per="shared"))
    projections = []
    for item in items:
        projections += [excite(f"{item}_self", item, item, w_self, slow=True, p=p),
                        excite(f"{item}_to_inh", item, f"{name}_inh", w_ei, p=p)]
        if w_ie:
            projections.append(inhibit(f"{item}_inhibited", f"{name}_inh", item, w_ie, p=p))
    return Circuit(tuple(populations), tuple(projections))


def written_register(c: LIFConfig, name: str, sources: list[str], w_write: float = 20.0, w_self: float = 0.7,
                     w_ei: float = 4.0, w_ie: float = 8.0, size: int = 40, p: float = 0.5) -> Circuit:
    """A register of one item out of several (`{name}_{k}`), held by slow self-excitation as the registers of
    L44 hold theirs (`_items`), written straight from its sources (fast synapses, no gate): the item held fires
    all along. The counterpart, held by firing, of `pulsed_register`."""
    circuit = _items(c, name, len(sources), w_self, w_ei, w_ie, size, p)
    return circuit + Circuit((), tuple(excite(f"{name}_{k}_write", source_, f"{name}_{k}", w_write, p=p)
                                       for k, source_ in enumerate(sources)))


def role_register(c: LIFConfig, name: str, objects: list[str], roles: list[str], asks: list[str], clear: str,
                  w_relay: float = 10.0, w_hold: float = 10.0, w_release: float = 10.0, w_write: float = 32.0,
                  w_self: float = 0.65, w_ei: float = 4.0, w_ie: float = 8.0, w_clear: float = 15.0,
                  w_read: float = 6.0, w_answer_self: float = 0.4, size: int = 40,
                  w_read_hold: float | None = None, p: float = 0.5) -> Circuit:
    """A fact held as roles (who, on whom, ...): a register of one object per role, written and read through
    gates by disinhibition (`gated`).

    Per role r, the items `{name}_{role}_{k}` hold an object by slow self-excitation and compete through an
    inhibitory population of the role's own, so that each role holds one object and the roles don't compete
    with each other: the same object can fill two roles. An object is written into a role only while that
    role's cue (`roles[r]`) is on: object k excites the write `{name}_{role}_w{k}` (`w_relay`), which a hold
    of its own inhibits, and the cue silences the holds of its role's writes. `clear` inhibits every item.
    A question asks for a role (`asks[r]`): it releases the reads `{name}_{role}_r{k}`, relays of the role's
    items, into an answer, a selector `{name}_ans_{k}` over the objects (`selector`): the object held in the
    role asked wins, whatever the other roles hold. `w_read_hold` sets the reads' holds apart (by default
    `w_hold`): an item just written fires fast, and can leak through a hold as strong as the writes'.
    """
    role_names = [f"{name}_{role}" for role in range(len(roles))]
    circuit = Circuit((), ())
    reads = [[] for _ in objects]
    for role, (held, cue, ask) in enumerate(zip(role_names, roles, asks)):
        circuit = circuit + _items(c, held, len(objects), w_self, w_ei, w_ie, size, p)
        for k, obj in enumerate(objects):
            write, read = f"{held}_w{k}", f"{held}_r{k}"
            circuit = circuit + gated(c, write, obj, cue, w_relay, w_hold, w_release, p=p)
            circuit = circuit + gated(c, read, f"{held}_{k}", ask, w_relay, w_hold if w_read_hold is None else w_read_hold,
                                      w_release, p=p)
            circuit = circuit + Circuit((), (excite(f"{write}_writes", write, f"{held}_{k}", w_write, p=p),
                                             inhibit(f"{held}_{k}_clear", clear, f"{held}_{k}", w_clear, p=p)))
            reads[k].append(read)
    return circuit + selector(c, f"{name}_ans", reads, w_read, w_answer_self, w_ei, w_ie, size, p)


def position_register(c: LIFConfig, name: str, places: int, moves: list[str], here: list[str], copy: str,
                      transitions: list[tuple[int, int, int]], w_item: float = 2.0, w_input: float = 6.0,
                      w_write: float = 24.0, w_here: float = 32.0, w_self: float = 0.65, w_ei: float = 4.0,
                      w_ie: float = 8.0, size: int = 40, p: float = 0.5, two_phase: bool = True,
                      clear: str | None = None, w_clear: float = 15.0,
                      depress: tuple[float, float] | None = None, disinhibit: bool = False, w_relay: float = 5.0,
                      w_hold: float = 10.0, w_release: float = 10.0) -> Circuit:
    """Where one is, updated by the moves: two registers, as in a master-slave flip-flop (a composition).

    The current place (`{name}_{q}`) and the next one (`{name}_next_{q}`) are registers of one place out
    of `places`, each held by self-excitation under its own competition. The current place is set from
    outside through `here` (perceiving where one is). Each transition (place, move, place reached) has a node
    `{name}_t{place}_{move}`, an AND of the current place and the move, which writes the place reached into
    the next register. A copy gate then writes the next place into the current register, through an AND of
    each next item and the gate (`{name}_copy_{q}`). The current place doesn't change while a move is on,
    so a move can't be taken twice: the order of the two phases, given from outside, plays a clock.
    With `two_phase` False the nodes write the current register directly and there is no next one (the
    lesion): the place reached replaces the place the node reads while the move is still on. With `clear`, a
    population that inhibits the next register (`w_clear`), turned on before each move, empties it: a move
    into a wall then leaves it empty, and the copy writes nothing. With `depress`, the ANDs (the nodes and the
    copy) take the items they read through depressing synapses, so that an item held long and firing fast
    can't fire them alone; the moves and the copy gate, which come and go, stay fast (`and_gate`). With
    `disinhibit`, the nodes and the copy are gates by disinhibition instead of ANDs (`gated`): the item excites
    the node (`w_relay`), a hold of the node's own inhibits it (`w_hold`), and the move or the copy gate
    silences the hold (`w_release`).
    """
    now, nxt = f"{name}", f"{name}_next" if two_phase else f"{name}"
    circuit = _items(c, now, places, w_self, w_ei, w_ie, size, p)
    if two_phase:
        circuit = circuit + _items(c, nxt, places, w_self, w_ei, w_ie, size, p)
    for q in range(places):
        circuit = circuit + Circuit((), (excite(f"{now}_{q}_here", here[q], f"{now}_{q}", w_here, p=p),))
        if not two_phase:
            continue
        gate = f"{name}_copy_{q}"
        if disinhibit:
            circuit = circuit + gated(c, gate, f"{nxt}_{q}", copy, w_relay, w_hold, w_release, p=p)
        else:
            circuit = circuit + and_gate(c, gate, f"{nxt}_{q}", copy, w_item, slow=False, p=p, w_b=w_input,
                                         depress=depress, depress_b=None)
        circuit = circuit + Circuit((), (excite(f"{gate}_writes", gate, f"{now}_{q}", w_write, p=p),))
    if clear and two_phase:
        circuit = circuit + Circuit((), tuple(inhibit(f"{nxt}_{q}_clear", clear, f"{nxt}_{q}", w_clear, p=p)
                                              for q in range(places)))
    for place, move, reached in transitions:
        node = f"{name}_t{place}_{move}"
        if disinhibit:
            circuit = circuit + gated(c, node, f"{now}_{place}", moves[move], w_relay, w_hold, w_release, p=p)
        else:
            circuit = circuit + and_gate(c, node, f"{now}_{place}", moves[move], w_item, slow=False, p=p, w_b=w_input,
                                         depress=depress, depress_b=None)
        circuit = circuit + Circuit((), (excite(f"{node}_writes", node, f"{nxt}_{reached}", w_write, p=p),))
    return circuit


def move_chooser(c: LIFConfig, name: str, places: list[str], field: list[str] | dict[tuple[int, int], str],
                 transitions: list[tuple[int, int, int]],
                 moves: int, go: str, w_relay: float = 10.0, w_hold: float = 10.0, w_release: float = 10.0,
                 w_value: float = 8.0, w_self: float = 0.4, w_ei: float = 4.0, w_ie: float = 8.0, w_go: float = 6.0,
                 size: int = 40, p: float = 0.5, stay: bool = True, w_stay: float | None = None,
                 w_go_hold: float | None = None, stay_values: list[str] | None = None,
                 depress: tuple[float, float] | None = None) -> Circuit:
    """Choose the move toward a goal, from where one is: a composition of gates and a selector.

    `field` holds one population per place, firing faster the closer the place is to the goal (a value).
    Each transition (place, move, place reached) has a preview node `{name}_v{place}_{move}`, a gate by
    disinhibition (`gated`) through which the value of the place reached passes only while `places[place]`
    (the current place, held) releases it: from where one is, what each move leads to is worth. The nodes of a
    move excite its output in a selector (`{name}_{move}`), which lets the most valuable move through. A go
    gate per move (`{name}_go_{move}`, a gate released by `go`) passes the chosen move on only while the clock
    says to move, so that the move it drives (into a position register) comes in phases. With `stay`, the
    selector has one more candidate (`{name}_{moves}`), excited by the value of the current place itself
    (`{name}_v{place}_stay`) and with no go gate: where no move leads to a better place (at the goal), it wins
    and nothing moves. `w_stay` (default `w_relay`) weighs the value of the current place on its way to
    stay: below `w_relay`, a place must be worth clearly more than its best neighbour for stay to win.
    `w_go_hold` (default `w_hold`) is the hold of the go gates: a move chosen strongly (a selector output
    firing fast) leaks through a weak one when the clock says not to move.

    `field` may instead give a population per transition, `{(place, move): population}`, whose activity says
    that the move is worth taking from the place (the pointers of `wave_pointers`); the stay candidate then
    reads `stay_values`, one population per place (the goal input at that place, say). With `depress`, the
    preview nodes read their values through depressing synapses (`gated`): a value held on, such as a
    pointer, then drives a node about as much whatever its rate.
    """
    circuit = Circuit((), ())
    per_transition = isinstance(field, dict)
    by_move: list[list[str]] = [[] for _ in range(moves + stay)]
    for place, move, reached in transitions:
        node = f"{name}_v{place}_{move}"
        value = field[(place, move)] if per_transition else field[reached]
        circuit = circuit + gated(c, node, value, places[place], w_relay, w_hold, w_release, p=p, depress=depress)
        by_move[move].append(node)
    if stay:
        for place in range(len(places)):
            node = f"{name}_v{place}_stay"
            value = stay_values[place] if stay_values is not None else field[place]
            circuit = circuit + gated(c, node, value, places[place], w_relay if w_stay is None else w_stay,
                                      w_hold, w_release, p=p)
            by_move[moves].append(node)
    circuit = circuit + selector(c, name, by_move, w_value, w_self, w_ei, w_ie, size, p)
    for move in range(moves):
        circuit = circuit + gated(c, f"{name}_go_{move}", f"{name}_{move}", go, w_go,
                                  w_hold if w_go_hold is None else w_go_hold, w_release, p=p)
    return circuit


def value_field(c: LIFConfig, name: str, goals: list[str], transitions: list[tuple[int, int, int]],
                base: float = 14.0, w_goal: float = 14.0, w_spread: float = 1.3, size: int = 20,
                p: float = 0.5, normalise: bool = True) -> Circuit:
    """A value per place, built from the goal: activity spread backward along the transitions.

    One population per place (`{name}{place}`), held near threshold by a tonic drive (`base`, mV), excited
    strongly by the goal at that place (`goals[place]`, an input) and weakly by the places it leads to
    (`w_spread`): each transition (place, move, place reached) carries the value of the place reached back to
    the place. The goal fires fastest, its neighbours less, and so on, falling with the distance. A place
    with more neighbours would sum more of them and seem closer; each place's spread is divided by its number
    of neighbours over 3, as a scaling of its total input (`normalise` False: `w_spread` for every place).
    The drop is geometric, so places far from the goal differ little.
    """
    places = sorted({t[0] for t in transitions} | {t[2] for t in transitions})
    degree = {q: sum(1 for t in transitions if t[0] == q) for q in places}
    populations = tuple(Population(f"{name}{q}", equations(MOTIF, c), size, per="shared", monitor=f"{name}{q}_spikes",
                                   initial={"drive": f"{base}*mV"}) for q in places)
    projections = [excite(f"{name}{q}_goal", goals[q], f"{name}{q}", w_goal, p=p) for q in places]
    for place, _, reached in transitions:
        projections.append(excite(f"{name}{place}_from_{reached}", f"{name}{reached}", f"{name}{place}",
                                  w_spread * 3 / degree[place] if normalise else w_spread, p=p))
    return Circuit(populations, tuple(projections))


def wave_pointers(c: LIFConfig, name: str, goals: list[str], transitions: list[tuple[int, int, int]], reset: str,
                  w_place_set: float = 10.0, w_place_rec: float = 0.45, w_wave: float = 0.25, w_up: float = 12.0,
                  w_down: float = 30.0, w_point: float = 20.0, w_point_rec: float = 0.7, point_size: int = 40,
                  w_place_ie: float = 8.0, w_point_ie: float = 12.0, p: float = 0.5) -> Circuit:
    """Where to go from each place, toward a goal: a wave from the goal, and pointers set where it came from.

    Each place is a latch (`{name}{place}`, L19's) set by the goal at that place (`goals[place]`) and by the
    places it leads to (`w_wave`, slow synapses): once the goal is on, a wave of latches turning on spreads
    backward along the transitions, one place after another, without fading, and around whatever transitions
    don't exist (walls). It reaches each place first from a neighbour one step closer to the goal.

    Each transition (place, move, place reached) has a comparator (`{name}x{place}_{move}`, a population with
    no drive of its own), excited by the place reached (`w_up`) and inhibited by the place (`w_down`): it
    fires only in the time between the wave reaching the place reached and its reaching the place, that is
    when the move leads one step closer. It sets a pointer (`{name}k{place}_{move}`, a latch, `w_point`) that
    holds after the wave has passed. The pointers that hold say, from each place, which moves are on a
    shortest path to the goal; `reset` clears the places and the pointers. The distance is in the order of
    the wave, not in a rate, so it doesn't fade with the distance (as `value_field`'s does).
    """
    places = sorted({t[0] for t in transitions} | {t[2] for t in transitions})
    circuit = Circuit((), ())
    for q in places:
        circuit = circuit + latch(c, f"{name}{q}", goals[q], reset, w_place_rec, slow=True, w_set=w_place_set,
                                  w_ei=4.0, w_ie=w_place_ie, p=p)
    for place, move, reached in transitions:
        x, k = f"{name}x{place}_{move}", f"{name}k{place}_{move}"
        circuit = circuit + Circuit(
            (Population(x, equations(MOTIF, c), 20, per="shared", monitor=f"{x}_spikes"),),
            (excite(f"{name}{place}_from_{reached}", f"{name}{reached}", f"{name}{place}", w_wave, slow=True, p=p),
             excite(f"{x}_up", f"{name}{reached}", x, w_up, p=p),
             inhibit(f"{x}_down", f"{name}{place}", x, w_down, p=p)))
        circuit = circuit + latch(c, k, x, reset, w_point_rec, slow=True, size=point_size, w_set=w_point, w_ei=4.0,
                                  w_ie=w_point_ie, p=p)
    return circuit


def plastic(name: str, source_: str, target: str, w_max: float, a_plus: float, a_minus: float,
            p: float = 0.5, slow: bool = False) -> Projection:
    """Excitation (fast) whose weight is learned, from 0, by the minimal triplet rule (Pfister and Gerstner 2006;
    the time constants of the core's associations): a postsynaptic spike potentiates in proportion to recent
    presynaptic spikes times its own slower trace, a presynaptic spike depresses in proportion to recent
    postsynaptic spikes. Two populations that fire together bind; one that fires while the other is silent
    leaves the weight as it is. The weight stays between 0 and `w_max` (mV); `Bench.learning` turns the rule on
    and off. With `slow`, the learned excitation is slow (NMDA-like, blocked by magnesium at rest): two inputs
    that come together lift the block and add up more than linearly, one alone barely does."""
    model = "\n".join(("w : volt", "learning : 1 (shared)", "dr1/dt = -r1 / (16.8*ms) : 1 (event-driven)",
                       "do1/dt = -o1 / (33.7*ms) : 1 (event-driven)", "do2/dt = -o2 / (114.0*ms) : 1 (event-driven)"))
    on_pre = "\n".join((f"{'gn' if slow else 'ga'}_post += w", "r1 += 1", f"w = clip(w - learning * {a_minus}*mV * o1, 0*mV, {w_max}*mV)"))
    on_post = "\n".join((f"w = clip(w + learning * {a_plus}*mV * r1 * o2, 0*mV, {w_max}*mV)", "o1 += 1", "o2 += 1"))
    return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model=model, on_pre=on_pre,
                      on_post=on_post, weight=0.0, switches=("learning",))


BIND_WINDOW = 20.0  # ms: how recent a spike must be to count in `bind`'s coincidence


def bind(name: str, source_: str, target: str, w: float, gate: str, clear: str = "", slow: bool = False, p: float = 0.5,
         window: float = BIND_WINDOW) -> Projection:
    """Excitation written in one go by a third signal, and held in the synapse: a fast Hebbian link.

    Each synapse starts at 0 and takes the weight `w` (mV) at a presynaptic spike that finds the three firing
    within the last `window` ms: its presynaptic neuron twice (this spike and one before it), its postsynaptic
    neuron twice (its last spike, and the one this synapse heard at its presynaptic spike before, `heard`), and one
    neuron of `gate` once (the synapse's own, chosen once: `third`). So it takes sustained firing of both ends,
    about 1 / window or more (50 Hz at 20 ms), under the write signal: a three-factor rule (pre, post, a write
    signal), bounded (0 or `w`), all or none synapse by synapse. Two spikes of the postsynaptic neuron and not one:
    with one, a stray spike of a neuron (the noise, a weak input) while the source fired fast wrote all its
    synapses from the source, the neuron then fired with the source, and a unit crept in neuron by neuron over
    the writes (L80). With `clear`, a spike of one neuron of it (the synapse's own) after
    the synapse was written puts it back to 0, when the synapse is next used. Nothing else changes it: it holds
    without activity, and reading it (the source firing alone) leaves it as it is.

    A spike is transmitted at the weight before this spike's writing. On Brian2 the gate and the clear reach the
    synapses through synapses of their own (`build_merged`); the GPU simulator reads the neurons' last spikes.
    """
    variable = "gn" if slow else "ga"
    model = "\n".join(("w : volt", "seen : second", "heard : second", "written : second", "gated : second",
                       "cleared : second"))
    on_pre = "\n".join(("w = w * int(cleared < written)", f"{variable}_post += w",
                        f"hit = int(t - lastspike_post <= {window}*ms) * int(lastspike_post > heard) "
                        f"* int(t - heard <= {window}*ms) * int(t - gated <= {window}*ms) "
                        f"* int(t - seen <= {window}*ms)",
                        f"w = w + hit * ({w}*mV - w)", "written = written + hit * (t - written)", "seen = t",
                        "heard = lastspike_post"))
    return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model=model, on_pre=on_pre, weight=0.0,
                      gate=gate, clear=clear)


def third(p, pre: np.ndarray, post: np.ndarray, slices: dict) -> tuple[np.ndarray, np.ndarray]:
    """For a bound projection's synapses (`pre`, `post`, numbered within their populations): the neuron of its gate
    and the neuron of its clear (-1 with no clear) that each synapse listens to, numbered within the circuit. One
    neuron each, by the synapse's ends, so that both simulators give a synapse the same ones."""
    gate = slices[p.gate]
    listens = gate.start + (pre + post) % (gate.stop - gate.start)
    if not p.clear:
        return listens, np.full(len(pre), -1, np.int64)
    clear = slices[p.clear]
    return listens, clear.start + (pre + 2 * post) % (clear.stop - clear.start)


def held_register(c: LIFConfig, name: str, sources: list[str], gate: str, clear: str, w_relay: float = 10.0,
                  w_hold: float = 20.0, w_release: float = 10.0, w_write: float = 32.0, w_self: float = 0.65,
                  w_ei: float = 4.0, w_ie: float = 8.0, w_clear: float = 15.0, size: int = 40,
                  depress: tuple[float, float] | None = None, p: float = 0.5) -> Circuit:
    """A register of one item out of several (`{name}_{k}`), written from its sources only while a gate is on,
    through gates by disinhibition (`{name}_w{k}`, as `role_register`'s writes), and emptied by `clear`: it keeps
    what its sources said when the gate was last open, after they have changed. With `depress`, the gates take
    their sources through depressing synapses (`gated`), so that a source firing fast can't leak through."""
    circuit = _items(c, name, len(sources), w_self, w_ei, w_ie, size, p)
    for k, source_ in enumerate(sources):
        write = f"{name}_w{k}"
        circuit = circuit + gated(c, write, source_, gate, w_relay, w_hold, w_release, p=p, depress=depress)
        circuit = circuit + Circuit((), (excite(f"{write}_writes", write, f"{name}_{k}", w_write, p=p),
                                         inhibit(f"{name}_{k}_clear", clear, f"{name}_{k}", w_clear, p=p)))
    return circuit


def pulsed_register(c: LIFConfig, name: str, sources: list[str], pulse: str, w_write: float = 20.0,
                    w_self: float = 80.0, w_pulse: float = 6.5, w_ei: float = 3.0, w_ie: float = 20.0,
                    facilitate: tuple[float, float, float] | None = (0.03, 1500.0, 200.0), size: int = 40,
                    gate: str | None = None, clear: str | None = None, w_relay: float = 10.0,
                    w_hold: float = 20.0, w_release: float = 10.0, w_clear: float = 15.0,
                    p: float = 0.5) -> Circuit:
    """A register of one item out of several (`{name}_{k}`) held in its synapses, silent between reads
    (Mongillo, Barak and Tsodyks 2008).

    Source k writes item k (fast synapses), whose self-excitation facilitates (`excite(..., facilitate=...)`):
    the burst of a write leaves its synapses transmitting up to 1/U times more for about the facilitation's
    decay, though the item falls silent. A pulse (`pulse`) excites every item a little: the item written last
    ignites, the others stay below threshold, and the item's burst refreshes its synapses and silences the
    others through one inhibitory population (`{name}_inh`). So the item is read, and held, at each pulse, and
    fades in a few seconds without them. `facilitate=None` (or a decay of 0) is the lesion: the same synapses,
    depressing, at the use at rest U, and the burst of a write leaves nothing behind.

    With `gate`, source k writes only while the gate is on, through a gate by disinhibition (`{name}_w{k}`, as
    `held_register`'s writes); with `clear`, it inhibits the items (`{name}_{k}_clear`), so that they miss the
    pulses and their facilitation decays."""
    use, decay, recovery = facilitate or (0.03, 0.0, 200.0)
    items = [f"{name}_{k}" for k in range(len(sources))]
    populations = [Population(item, equations(MOTIF, c), size, per="shared", monitor=f"{item}_spikes")
                   for item in items]
    populations.append(Population(f"{name}_inh", equations(MOTIF, c), size // 2, per="shared"))
    projections, writes = [], Circuit((), ())
    for k, (source_, item) in enumerate(zip(sources, items)):
        if gate is not None:
            writes = writes + gated(c, f"{name}_w{k}", source_, gate, w_relay, w_hold, w_release, p=p)
            source_ = f"{name}_w{k}"
        if clear is not None:
            projections.append(inhibit(f"{item}_clear", clear, item, w_clear, p=p))
        projections += [excite(f"{item}_write", source_, item, w_write, p=p),
                        excite(f"{item}_self", item, item, w_self, p=p,
                               **({"facilitate": facilitate} if decay > 0 else {"depress": (use, recovery)})),
                        excite(f"{item}_to_inh", item, f"{name}_inh", w_ei, p=p),
                        inhibit(f"{item}_inhibited", f"{name}_inh", item, w_ie, p=p),
                        excite(f"{item}_pulsed", pulse, item, w_pulse, p=p)]
    return Circuit(tuple(populations), tuple(projections)) + writes


def conjunction(c: LIFConfig, name: str, sources: list[str], gates: list[str], w_relay: float = 10.0,
                w_hold: float = 20.0, w_release: float = 10.0, size: int = 20,
                depress: tuple[float, float] | None = None, p: float = 0.5) -> Circuit:
    """A unit per pair of a gate and a source (`{name}_{g}_{k}`): source k relayed while gate g is on, through a
    gate by disinhibition (`gated`). Each unit fires for its pair only, so that what is learned from it depends
    on both: a conjunctive code, as many units as pairs."""
    circuit = Circuit((), ())
    for g, gate in enumerate(gates):
        for k, source_ in enumerate(sources):
            circuit = circuit + gated(c, f"{name}_{g}_{k}", source_, gate, w_relay, w_hold, w_release, size=size,
                                      p=p, depress=depress)
    return circuit


def association(c: LIFConfig, name: str, sources: list[str], teachers: list[str], w_teach: float = 10.0,
                w_max: float = 16.0, a_plus: float = 0.5, a_minus: float = 0.1, size: int = 20,
                p: float = 0.5) -> Circuit:
    """Pairs learned in one go: a population per item (`{name}_{k}`), excited by every source through plastic
    synapses that start at 0 (`plastic`), and fired while learning by its teacher (`teachers[k]`, `w_teach`).
    A source active while a teacher is binds to that teacher's item; once learned, the source alone fires it.
    The items are apart from the sources and the teachers, so that what is learned is read without being
    written back: an association, as in L26 the register's node teaches the comparator."""
    circuit = Circuit((), ())
    for k, teacher in enumerate(teachers):
        item = f"{name}_{k}"
        circuit = circuit + Circuit(
            (Population(item, equations(MOTIF, c), size, per="shared", monitor=f"{item}_spikes"),),
            (excite(f"{item}_taught", teacher, item, w_teach, p=p),)
            + tuple(plastic(f"{item}_from_{j}", s, item, w_max, a_plus, a_minus, p) for j, s in enumerate(sources)))
    return circuit


def learning_position_register(c: LIFConfig, name: str, places: int, moves: list[str], here: list[str],
                               see: list[str], copy: str, clear: str, w_max: float = 24.0, a_plus: float = 0.05,
                               a_minus: float = 0.1, w_relay: float = 7.0, w_hold: float = 16.0,
                               w_release: float = 16.0, w_here: float = 32.0, w_see: float = 32.0,
                               w_write: float = 20.0, w_self: float = 0.65, w_ei: float = 4.0, w_ie: float = 8.0,
                               w_clear: float = 15.0, size: int = 40, p: float = 0.5,
                               depress: tuple[float, float] | None = None) -> Circuit:
    """The position register of L21 (master-slave, with gates and a clear), whose transitions are learned.

    A node per place and move (`{name}_t{place}_{move}`, a gate released by the move), for every pair, walls
    included, as if the network had a node ready for each conjunction it could meet. Each node projects to
    every item of the next register through plastic synapses (`plastic`), all at 0: nothing is known of
    where a move leads. While exploring, `see` (perceiving the place reached) drives the next register's item
    while the move is on, and the node of the place left and the move binds to it; `here` (perceiving the
    place one is at) drives the current register. Into a wall nothing new is seen and the node learns nothing:
    it stays silent, and the register keeps its place (a learned "stay" would close a loop through the copy). Once learned, the moves update the register without perception, as in L21.

    The gates' holds are stronger than in L21 (16 mV, released by 16) and the copy's write weaker (20 mV):
    once a node has learned, a place firing fast leaks through its nodes into the next register, and back
    through the copy, a loop that the learned weights make run away.
    """
    now, nxt = name, f"{name}_next"
    circuit = _items(c, now, places, w_self, w_ei, w_ie, size, p) + _items(c, nxt, places, w_self, w_ei, w_ie, size, p)
    for q in range(places):
        gate = f"{name}_copy_{q}"
        circuit = circuit + Circuit((), (excite(f"{now}_{q}_here", here[q], f"{now}_{q}", w_here, p=p),
                                         excite(f"{nxt}_{q}_see", see[q], f"{nxt}_{q}", w_see, p=p),
                                         inhibit(f"{nxt}_{q}_clear", clear, f"{nxt}_{q}", w_clear, p=p)))
        circuit = circuit + gated(c, gate, f"{nxt}_{q}", copy, w_relay, w_hold, w_release, p=p, depress=depress)
        circuit = circuit + Circuit((), (excite(f"{gate}_writes", gate, f"{now}_{q}", w_write, p=p),))
    for place in range(places):
        for move, move_input in enumerate(moves):
            node = f"{name}_t{place}_{move}"
            circuit = circuit + gated(c, node, f"{now}_{place}", move_input, w_relay, w_hold, w_release, p=p,
                                      depress=depress)
            circuit = circuit + Circuit((), tuple(plastic(f"{node}_to_{q}", node, f"{nxt}_{q}", w_max, a_plus, a_minus, p)
                                                  for q in range(places)))
    return circuit


def learning_wave(c: LIFConfig, name: str, places: int, moves: int, goals: list[str], see: list[str],
                  teachers: dict[tuple[int, int], str], reset: str, explore: str, w_max: float = 24.0,
                  a_plus: float = 0.05, a_minus: float = 0.1, w_place_set: float = 10.0, w_place_rec: float = 0.45,
                  w_place_ie: float = 8.0, w_see: float = 32.0, w_explore: float = 15.0, w_teach: float = 10.0,
                  w_explore_x: float = 0.0, w_spread: float = 1.0, w_down: float = 30.0, p: float = 0.5) -> Circuit:
    """The wave of `wave_pointers`, whose links are learned: a place latch per place (`{name}{q}`) and a
    comparator per pair (place, move) (`{name}x{place}_{move}`), walls included.

    The wave spreads through the comparators: a comparator excites its own place (`w_spread`, slow) and is
    inhibited by it (`w_down`), and is excited by the place its move leads to through plastic synapses, from
    every place, that start at 0 (`plastic`). Once learned, a place the wave has reached fires the comparators of
    the pairs that lead to it, whose places then turn on, and so on backward from the goal; a comparator fires
    only until its own place is on, when its move leads one step closer (it can then set a pointer, `pointers`).

    Learning: while exploring, the pair's node in the position register (`teachers[(place, move)]`, active
    while the move is taken from the place) fires the comparator (`w_teach`), and the place reached is seen
    (`see`, `w_see`): the place reached binds to the comparator, the backward image of the register's
    transition. `explore`, on while exploring, inhibits the places (`w_explore`) so that seeing a place sets no
    latch and starts no wave. With `w_explore_x`, `explore` also excites the comparators, and the teacher fires
    one only with it (an AND by summation): outside exploration a node of the register that leaks sets no
    pointer."""
    circuit = Circuit((), ())
    for q in range(places):
        circuit = circuit + latch(c, f"{name}{q}", goals[q], reset, w_place_rec, slow=True, w_set=w_place_set,
                                  w_ei=4.0, w_ie=w_place_ie, p=p)
        circuit = circuit + Circuit((), (excite(f"{name}{q}_see", see[q], f"{name}{q}", w_see, p=p),
                                         inhibit(f"{name}{q}_explore", explore, f"{name}{q}", w_explore, p=p)))
    for place in range(places):
        for move in range(moves):
            x = f"{name}x{place}_{move}"
            circuit = circuit + Circuit(
                (Population(x, equations(MOTIF, c), 20, per="shared", monitor=f"{x}_spikes"),),
                (excite(f"{x}_spreads", x, f"{name}{place}", w_spread, slow=True, p=p),
                 inhibit(f"{x}_down", f"{name}{place}", x, w_down, p=p),
                 excite(f"{x}_taught", teachers[(place, move)], x, w_teach, p=p))
                + ((excite(f"{x}_exploring", explore, x, w_explore_x, p=p),) if w_explore_x else ())
                + tuple(plastic(f"{x}_from_{q}", f"{name}{q}", x, w_max, a_plus, a_minus, p) for q in range(places)))
    return circuit


def recruited_wave(c: LIFConfig, name: str, teachers: list[str], places: int, goals: list[str], see_patient: list[str],
                   see_agent: list[str], see_self: list[str], teach: str, teach_self: str, reset: str, explore: str,
                   w_max: float = 24.0, a_plus: float = 0.5, a_minus: float = 0.1, w_place_set: float = 10.0,
                   w_place_rec: float = 0.6, w_place_ie: float = 8.0, w_see: float = 64.0, w_explore: float = 60.0,
                   w_explore_climb: float = 0.0, w_teach: float = 10.0, w_spread: float = 1.0, w_down: float = 30.0, w_relay: float = 62.0,
                   depress: tuple[float, float] | None = (0.2, 50.0), p: float = 0.5) -> Circuit:
    """`learning_wave` on units recruited by use: a comparator per unit (`{name}x{j}`), not per pair, and every link
    that depends on the unit's pair (its agent, its patient) learned while the pair is bound.

    A place latch per object (`{name}{q}`, set by `goals[q]`), and a climb per object (`{name}u{q}`, which excites
    the place, `w_spread`, slow): the wave reaches a place through its climb. Per unit j: a comparator, excited by
    every place through plastic synapses (the patient's place, learned) and exciting every climb through plastic
    synapses (the agent's, learned); an inhibition of its own (`{name}h{j}`), excited by every place through plastic
    synapses (the agent's place, learned), which inhibits the comparator (`w_down`). Once learned, the comparator
    fires when the wave has reached its patient and until it reaches its agent, as `learning_wave`'s does.

    Learning, while the unit fires (its pair bound) and `explore` inhibits the places (`w_explore`; the climbs too
    with `w_explore_climb`, else the wiring shuts them when they must be silent), in three times cued from outside,
    each binding one link, as only its two ends fire together:
    - `teach` and the patient seen (`see_patient[q]`, onto the place): the unit fires the comparator through a
      gate (`{name}t{j}`, `w_teach`), and the patient's place binds to it;
    - `teach` and the agent seen by its climb (`see_agent[q]`, onto the climb): the comparator binds to the
      agent's climb; the places are silent;
    - `teach_self` and the agent seen by its place (`see_self[q]`): the unit fires its inhibition through a gate
      (`{name}s{j}`), and the agent's place binds to it; the comparator is silent."""
    circuit = Circuit((), ())
    for q in range(places):
        place, climb = f"{name}{q}", f"{name}u{q}"
        circuit = circuit + latch(c, place, goals[q], reset, w_place_rec, slow=True, w_set=w_place_set,
                                  w_ei=4.0, w_ie=w_place_ie, p=p)
        circuit = circuit + Circuit(
            (Population(climb, equations(MOTIF, c), 20, per="shared", monitor=f"{climb}_spikes"),),
            (excite(f"{place}_sees_patient", see_patient[q], place, w_see, p=p),
             excite(f"{place}_sees_self", see_self[q], place, w_see, p=p),
             inhibit(f"{place}_explore", explore, place, w_explore, p=p),
             excite(f"{climb}_sees_agent", see_agent[q], climb, w_see, p=p),
             excite(f"{climb}_spreads", climb, place, w_spread, slow=True, p=p))
            + ((inhibit(f"{climb}_explore", explore, climb, w_explore_climb, p=p),) if w_explore_climb else ()))
    for j, unit in enumerate(teachers):
        x, h = f"{name}x{j}", f"{name}h{j}"
        circuit = circuit + gated(c, f"{name}t{j}", unit, teach, w_relay, w_hold=20.0, w_release=10.0, p=p,
                                  depress=depress)
        circuit = circuit + gated(c, f"{name}s{j}", unit, teach_self, w_relay, w_hold=20.0, w_release=10.0, p=p,
                                  depress=depress)
        circuit = circuit + Circuit(
            (Population(x, equations(MOTIF, c), 20, per="shared", monitor=f"{x}_spikes"),
             Population(h, equations(MOTIF, c), 20, per="shared", monitor=f"{h}_spikes")),
            (excite(f"{x}_taught", f"{name}t{j}", x, w_teach, p=p),
             excite(f"{h}_taught", f"{name}s{j}", h, w_teach, p=p),
             inhibit(f"{x}_down", h, x, w_down, p=p))
            + tuple(plastic(f"{x}_from_{q}", f"{name}{q}", x, w_max, a_plus, a_minus, p) for q in range(places))
            + tuple(plastic(f"{x}_climbs_{q}", x, f"{name}u{q}", w_max, a_plus, a_minus, p) for q in range(places))
            + tuple(plastic(f"{h}_from_{q}", f"{name}{q}", h, w_max, a_plus, a_minus, p) for q in range(places)))
    return circuit


def pointers(c: LIFConfig, name: str, comparators: dict[tuple[int, int], str], reset: str, w_point: float = 20.0,
             w_point_rec: float = 0.7, point_size: int = 40, w_point_ie: float = 12.0, p: float = 0.5) -> Circuit:
    """A pointer per pair (`{name}{place}_{move}`), a latch set by its comparator, as in `wave_pointers`."""
    circuit = Circuit((), ())
    for (place, move), x in comparators.items():
        circuit = circuit + latch(c, f"{name}{place}_{move}", x, reset, w_point_rec, slow=True, size=point_size,
                                  w_set=w_point, w_ei=4.0, w_ie=w_point_ie, p=p)
    return circuit


def recruited_pool(c: LIFConfig, name: str, sources: list[str], contexts: list[str], units: int, store: str,
                   clear: str, wipe: str, w_max: float = 3.0, a_plus: float = 0.5, a_minus: float = 0.1,
                   w_store: float = 25.0, w_new: float = 15.0, w_first: float = 40.0, w_once: float = 20.0,
                   w_fresh_set: float = 20.0, w_fresh_recurrent: float = 0.8, w_fresh_ie: float = 24.0,
                   w_clear: float = 60.0, w_drive: float = 35.0, w_commit: float = 2.0, w_committed: float = 40.0,
                   w_match: float = 20.0, w_ei: float = 4.0, w_ie: float = 16.0, size: int = 20,
                   bind: str | None = None, w_bind_relay: float = 20.0, w_known: float = 0.0,
                   w_known_shuts: float = 60.0, p: float = 0.5) -> Circuit:
    """Units recruited by use: a pool of `units` units (`{name}_{j}`), none for a pair in advance, each taking the
    pair (a source and a context, e.g. an object and a relation) it is first needed for, and keeping it.

    Two phases, each cued from outside. While `store` is on (learning off), a residual (`{name}_new`) fires if no
    unit answers the pair held: `store` excites it, every unit inhibits it. It drives a candidate per unit
    (`{name}_c{j}`), each holding off the ones after it (`w_first`), so that the first free one wins; it sets a
    latch (`{name}_fresh{j}`: recruited for this pair), which holds every candidate off (one unit per pair), drives
    its unit, and sets a second latch (`{name}_com{j}`: committed), which holds its candidate off for good. Then,
    with learning on and `store` off, the unit driven by its fresh latch fires with the source and the context
    held, and its plastic synapses from them bind (`plastic`); the other units are silent and learn nothing.
    `clear` empties the fresh latches; `wipe` empties the committed ones (at the start, as the latches can start
    lit). The units compete through one inhibitory population (`{name}_inh`), so that a pair answered whole
    beats a half.

    With `bind` (a cue on while the pair is bound, learning on), the fresh latch commits its unit only then,
    through a gate by disinhibition that `bind` opens (`{name}_k{j}`): set while `store` is on, the committed
    latch held its candidate off before the fresh latch had settled, so that the residual, back, recruited a
    second unit for the pair.

    With `w_known`, the units reach the residual through a detector of a pair known (`{name}_known`), which they
    excite (`w_known`) and which shuts the residual (`w_known_shuts`): its threshold tells a unit answering its
    whole pair (about 30 Hz) from one answering half of it (under 10), which inhibit the residual alike when they
    reach it directly."""
    pops = [Population(f"{name}_new", equations(MOTIF, c), 40, per="shared", monitor=f"{name}_new_spikes"),
            Population(f"{name}_inh", equations(MOTIF, c), 20, per="shared")]
    projections = [excite(f"{name}_stored", store, f"{name}_new", w_store, p=1.0)]
    if w_known:
        pops.append(Population(f"{name}_known", equations(MOTIF, c), 20, per="shared", monitor=f"{name}_known_spikes"))
        projections.append(inhibit(f"{name}_known_shuts", f"{name}_known", f"{name}_new", w_known_shuts, p=p))
    circuit = Circuit(tuple(pops), tuple(projections))
    for j in range(units):
        u, cand = f"{name}_{j}", f"{name}_c{j}"
        fresh, com = f"{name}_fresh{j}", f"{name}_com{j}"
        circuit = circuit + Circuit(
            (Population(u, equations(MOTIF, c), size, per="shared", monitor=f"{u}_spikes"),
             Population(cand, equations(MOTIF, c), size, per="shared", monitor=f"{cand}_spikes")), ())
        circuit = circuit + latch(c, fresh, cand, clear, w_fresh_recurrent, w_set=w_fresh_set, w_reset=w_clear,
                                  w_ei=4.0, w_ie=w_fresh_ie, p=p)
        commits = fresh
        if bind is not None:  # committed only while bound
            commits = f"{name}_k{j}"
            circuit = circuit + gated(c, commits, fresh, bind, w_bind_relay, w_hold=20.0, w_release=10.0, p=p)
        circuit = circuit + latch(c, com, commits, wipe, 0.6, w_set=w_commit, w_reset=w_clear, w_ei=4.0, w_ie=8.0, p=p)
        projections = [plastic(f"{u}_from_{x}", x, u, w_max, a_plus, a_minus, p) for x in [*sources, *contexts]]
        projections += [excite(f"{cand}_from_new", f"{name}_new", cand, w_new, p=p),
                        *[inhibit(f"{name}_c{k}_before_{j}", f"{name}_c{k}", cand, w_first, p=p) for k in range(j)],
                        inhibit(f"{com}_holds_{cand}", com, cand, w_committed, p=p),
                        excite(f"{fresh}_drives_{u}", fresh, u, w_drive, p=p),
                        *[inhibit(f"{fresh}_once_{k}", f"{fresh}_inh", f"{name}_c{k}", w_once, p=p)
                          for k in range(units)],
                        (excite(f"{u}_matches", u, f"{name}_known", w_known, p=p) if w_known else
                         inhibit(f"{u}_matches", u, f"{name}_new", w_match, p=p)),
                        excite(f"{u}_to_inh", u, f"{name}_inh", w_ei, p=p),
                        inhibit(f"{u}_inhibited", f"{name}_inh", u, w_ie, p=p)]
        circuit = circuit + Circuit((), tuple(projections))
    return circuit


def phase_ring(c: LIFConfig, name: str, holds: list[float], start: str, stop: str, w_recurrent: float = 1.2,
               use: float = 0.15, recovery: float = 500.0, w_forward: float = 0.8, w_others: float = 16.0,
               w_ei: float = 4.0, w_ie: float = 8.0, w_start: float = 10.0, w_stop: float = 40.0, size: int = 40,
               p: float = 0.5) -> Circuit:
    """A clock: phases (`{name}_{k}`, one per entry of `holds`) that follow one another in a ring, one at a time.

    Each phase holds by its slow self-excitation, through depressing synapses (Tsodyks and Markram 1997): as
    its resources run down it collapses by itself, after a time set by `use`, `recovery` and how long it holds
    the next phase off. Its inhibitory population (`{name}_{k}_inh`) keeps its rate moderate, holds the next phase
    off (`holds[k]` mV: the longer the phase lasts) and silences every other phase (`w_others`). It excites the
    next phase through slow synapses (`w_forward`), which outlast its inhibition when it collapses: the next one
    is carried on as the inhibition lifts. The last phase carries on the first. `start` sets the first phase;
    `stop` silences them all. No timer is coded: the resources of each phase's own synapses are its timer."""
    n = len(holds)
    phases = [f"{name}_{k}" for k in range(n)]
    populations, projections = [], [excite(f"{name}_start", start, phases[0], w_start, p=p)]
    for k, phase in enumerate(phases):
        nxt, inh = phases[(k + 1) % n], f"{phase}_inh"
        populations += [Population(phase, equations(MOTIF, c), size, per="shared", monitor=f"{phase}_spikes"),
                        Population(inh, equations(MOTIF, c), size // 4, per="shared")]
        projections += [excite(f"{phase}_recurrent", phase, phase, w_recurrent / use, slow=True, p=p,
                               depress=(use, recovery)),
                        excite(f"{phase}_to_inh", phase, inh, w_ei, p=p),
                        inhibit(f"{phase}_feedback", inh, phase, w_ie, p=p),
                        excite(f"{phase}_forward", phase, nxt, w_forward, slow=True, p=p),
                        inhibit(f"{phase}_hold", inh, nxt, holds[k], p=p)]
        projections += [inhibit(f"{phase}_others_{j}", inh, other, w_others, p=p)
                        for j, other in enumerate(phases) if other not in (phase, nxt)]
        projections.append(inhibit(f"{phase}_stop", stop, phase, w_stop, p=p))
    return Circuit(tuple(populations), tuple(projections))


def key(name: str) -> int:
    """A stable 32-bit key for a population or projection, from its name."""
    return zlib.crc32(name.encode())


MATRICES: dict[str, np.ndarray] = {}
MATRIX_FOLDER = Path(__file__).resolve().parents[3] / ".matrices"  # each matrix kept by its key, for other processes


def matrix(values: np.ndarray) -> str:
    """The key of a weight matrix (source neurons x target neurons, mV per spike, 0 for no synapse), kept for
    `draw` and `weights_of`: a hash of its values, so that a circuit's fingerprint says which weights it has."""
    values = np.ascontiguousarray(values, dtype=np.float32)
    k = hashlib.sha256(repr(values.shape).encode() + values.tobytes()).hexdigest()[:16]
    if k not in MATRICES:
        MATRICES[k] = values
        MATRIX_FOLDER.mkdir(exist_ok=True)
        path = MATRIX_FOLDER / f"{k}.npy"
        if not path.exists():
            np.save(path, values)
    return k


def matrix_of(k: str) -> np.ndarray:
    if k not in MATRICES:
        MATRICES[k] = np.load(MATRIX_FOLDER / f"{k}.npy")
    return MATRICES[k]


def weights_of(p, pre: np.ndarray, post: np.ndarray):
    """The initial weights of a projection's synapses: its matrix's at (pre, post), else its one weight."""
    if p.connect == "matrix":
        return matrix_of(p.matrix)[pre, post].astype(float)
    return p.weight if p.weight is not None else 0.0


def draw(p, seed: int, n_pre: int, n_post: int) -> tuple[np.ndarray, np.ndarray]:
    """A projection's synapses (pre, post), drawn from a generator of its own, keyed by the seed and its name, so
    that adding or removing other projections leaves its synapses as they were (from L46; before, one generator
    for the whole circuit drew the projections in order, and any change to the circuit redrew those after it).
    A projection by a matrix has its nonzero entries, whatever the seed."""
    if p.connect == "matrix":
        m = matrix_of(p.matrix)
        if m.shape != (n_pre, n_post):
            raise ValueError(f"{p.name}: a matrix of {m.shape} between {n_pre} and {n_post} neurons")
        return np.nonzero(m)
    if p.connect == "all":
        return np.nonzero(np.ones((n_pre, n_post), bool))
    rng = np.random.default_rng((seed, 1, key(p.name)))
    if p.connect == "even":  # each target neuron has the same number of synapses, from sources drawn: none is left
        k = min(n_pre, max(1, round(p.p * n_pre)))  # with 0 or 3 of the 10 it has on average (`wiring even`)
        scores = rng.random((n_pre, n_post))
        return np.nonzero(scores <= np.partition(scores, k - 1, axis=0)[k - 1])
    return np.nonzero(rng.random((n_pre, n_post)) < p.p)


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
        entry = kinds.setdefault((p.model, p.on_pre, p.on_post, p.switches), [[], [], [], [], []])
        entry[0].append(pre + source.start)
        entry[1].append(post + target.start)
        entry[2].append(np.full(len(pre), weights_of(p, pre, post)))
        if p.gate:  # bound synapses (`bind`): the neuron of the gate and of the clear each one listens to
            gate, clear = third(p, pre, post, slices)
            entry[3].append(gate)
            entry[4].append(clear)
    objects = {"neurons": group, "spikes": b2.SpikeMonitor(group, name="spikes")}
    for k, ((model, on_pre, on_post, switches), (pre, post, w, gate, clear)) in enumerate(kinds.items()):
        synapses = b2.Synapses(group, group, model=model, on_pre=on_pre or None, on_post=on_post or None,
                               namespace=constants, name=f"synapses_{k}")
        synapses.connect(i=np.concatenate(pre), j=np.concatenate(post))
        synapses.w = np.concatenate(w) * b2.mV
        for switch in switches:
            setattr(synapses, switch, 1.0)
        objects[synapses.name] = synapses
        if gate:
            # Brian2 numbers the synapses in the order they are connected, so the k-th pair given is synapse k. Each
            # gate or clear neuron's spike stamps its time on the synapses that listen to it, before they transmit
            # (order -1), as the GPU simulator reads the spikes of the same step
            synapses.seen = synapses.heard = synapses.written = synapses.gated = -1000 * b2.second
            synapses.cleared = -2000 * b2.second
            gate, clear = np.concatenate(gate), np.concatenate(clear)
            for what, neurons in (("gated", gate), ("cleared", clear)):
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
        monitor, where = self.objects["spikes"], self.slices[name]
        index = np.asarray(monitor.i)
        return np.asarray(monitor.t / b2.ms)[(index >= where.start) & (index < where.stop)]

    def rate(self, name: str, start: float, end: float) -> float:
        """Mean rate of a population between two times (ms), in Hz."""
        times = self.spike_times(name)
        count = np.count_nonzero((times >= start) & (times < end))
        return count / self.sizes[name] / ((end - start) / 1000.0)
