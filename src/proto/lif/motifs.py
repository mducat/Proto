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

INPUT_DRIVE = 25.0  # mV of steady drive to an input that is on: about 47 Hz (20 neurons)


def source(c: LIFConfig, name: str, size: int = 20) -> Circuit:
    """An input: neurons that fire when `Bench.set` turns them on."""
    return Circuit((Population(name, equations(MOTIF, c), size, per="shared", monitor=f"{name}_spikes"),), ())


def excite(name: str, source_: str, target: str, w: float, slow: bool = False, p: float = 1.0,
           depress: tuple[float, float] | None = None) -> Projection:
    """Excitation from one population to another, fast or slow, each pair with probability p.

    With `depress` (use, recovery in ms), the synapses depress (Tsodyks and Markram 1997): a spike uses a
    share `use` of a resource that recovers over `recovery`, and transmits w times what it used. The drive
    of a population then levels off as its rate rises, instead of growing with it.
    """
    variable = "gn" if slow else "ga"
    if depress is None:
        return Projection(name, source_, target, "random" if p < 1 else "all", p=p, model="w : volt",
                          on_pre=f"{variable}_post += w", weight=w)
    use, recovery = depress
    return Projection(name, source_, target, "random" if p < 1 else "all", p=p,
                      model="\n".join(("w : volt", f"dx/dt = (1 - x) / ({recovery}*ms) : 1 (event-driven)")),
                      on_pre="\n".join((f"{variable}_post += w * {use} * x", f"x -= {use} * x")),
                      weight=w, switches=("x",))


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


def build_merged(circuit: Circuit, c: LIFConfig, constants: dict, rng: np.random.Generator) -> tuple[dict, dict]:
    """The Brian2 objects of a circuit of motifs, merged: one group of neurons for every population, one set of
    synapses for every kind of projection (same model and same effect of a spike), one monitor.

    The circuit is the same as `circuit.build` makes, population for population and projection for projection;
    only the Brian2 objects differ. Brian2 spends a fixed time per object at every step, which in a circuit of
    hundreds of small populations is most of the time. Random connections are drawn here from `rng`, in the
    order of the projections, so they differ from those `circuit.build` draws.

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
        if p.connect not in ("random", "all") or p.on_post:
            raise ValueError(f"{p.name} is not a projection of motifs")
        source, target = slices[p.source], slices[p.target]
        n_pre, n_post = source.stop - source.start, target.stop - target.start
        keep = rng.random((n_pre, n_post)) < p.p if p.connect == "random" else np.ones((n_pre, n_post), bool)
        pre, post = np.nonzero(keep)
        entry = kinds.setdefault((p.model, p.on_pre, p.switches), [[], [], []])
        entry[0].append(pre + source.start)
        entry[1].append(post + target.start)
        entry[2].append(np.full(len(pre), p.weight if p.weight is not None else 0.0))
    objects = {"neurons": group, "spikes": b2.SpikeMonitor(group, name="spikes")}
    for k, ((model, on_pre, switches), (pre, post, w)) in enumerate(kinds.items()):
        synapses = b2.Synapses(group, group, model=model, on_pre=on_pre or None, namespace=constants,
                               name=f"synapses_{k}")
        synapses.connect(i=np.concatenate(pre), j=np.concatenate(post))
        synapses.w = np.concatenate(w) * b2.mV
        for switch in switches:
            setattr(synapses, switch, 1.0)
        objects[synapses.name] = synapses
    return objects, slices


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
            self.objects, self.slices = build_merged(circuit, c, namespace(c), np.random.default_rng((seed, 1)))
        else:
            self.objects, _ = build(circuit, c, 1, namespace(c))
            self.slices = None
        self.network = b2.Network(*self.objects.values())
        self.sizes = {p.name: p.size for p in circuit.populations}

    @property
    def t(self) -> float:
        return float(self.network.t / b2.ms)

    def set(self, name: str, on: bool, strength: float = INPUT_DRIVE) -> None:
        drive = (strength if on else 0.0) * b2.mV
        if self.slices is None:
            self.objects[name].drive = drive
        else:
            self.objects["neurons"].drive[self.slices[name]] = drive

    def run(self, duration: float) -> None:
        self.network.run(duration * b2.ms)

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
