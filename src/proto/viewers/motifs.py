"""Record the motifs of the spiking core (experiments L19 to L32) on one seed and write a page to inspect them.

Each scenario is one motif run as its experiment runs it, with its main condition and a lesion: the AND's
truth table, the latch's phases, the selector's trials, the register's writes, the gate by disinhibition against
the AND it replaces, the position register's walk on the grid (with ANDs and with gates),
the walk toward a goal of the move chooser, its walk around walls guided by a wave (L24), and the position
register's transitions learned by exploring, then walked on (L25: the first moves of the exploration are shown,
with the weights of their pairs as they learn; the rest is played unseen, and the map learned is drawn on the
grid), and the planner's wave links learned in the same exploration, then a walk planned on them (L26: the
pointers set by the wave are drawn on the grid), and facts held as roles, a fact and its reverse (L27),
six facts learned in one presentation, asked by a filler (L28), recalls chained on them (L29), and facts of
several relations bound by conjunctions (L30: the items, the conjunctions and the associations drawn as a
circuit, lit by their rates at a time chosen), recalls chained across relations (L31), their program run by the network (L32), on its own clock (L33), facts bound by units recruited
by use (L34), the programs on them (L35), on units committed only while bound (L36), on facts
stored twice (L37), the relation found by trying (L38), a path of two steps
(L39), and the same on recruited units (L40). L26's to L40's circuits come from their experiments, in experiments/lif/.
For each, the page shows the rate of every population over time (in bins of `--bin` ms), the phases (which
inputs were on), and what the motif was supposed to do. For the walk, it also shows the place held after each
step against the place expected.

Run from the project root (in PowerShell, for Cython), with --gpu to run L25 and L26 on the GPU (proto.lif.gpu):

    .venv\\Scripts\\python -m proto.viewers.motifs --seed 0 --gpu

and open the page it writes (in results/traces/).
"""

import argparse
import base64
import json
import time
from importlib import resources
from pathlib import Path

import brian2 as b2
import numpy as np

from .. import parallel_map
from ..lif import LIFConfig
from ..lif.motifs import Bench, and_gate, gated, latch, learning_position_register, move_chooser, position_register, value_field, wave_pointers, register, selector, source

ROWS, COLS = 2, 3
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))
MOVE_NAMES = ("up", "down", "left", "right")
TRANSITIONS = [(p, m, (p // COLS + dr) * COLS + p % COLS + dc) for p in range(ROWS * COLS)
               for m, (dr, dc) in enumerate(MOVES) if 0 <= p // COLS + dr < ROWS and 0 <= p % COLS + dc < COLS]


def make_bench(circuit, c: LIFConfig, seed: int, gpu: bool):
    """A `Bench`, or with `gpu` a `GpuBench` (proto.lif.gpu), which has the methods the scenarios call."""
    if gpu:
        from ..lif.gpu import GpuBench
        return GpuBench(circuit, c, seed)
    return Bench(circuit, c, seed)


def synapses_of(bench, sources: str | list[str], targets: list[str]) -> list[tuple]:
    """The plastic synapses from some populations to others: (Brian2 object, indices), to read them fast; on a
    GpuBench, (the bench, indices)."""
    sources = [sources] if isinstance(sources, str) else sources
    if hasattr(bench, "plastic_synapses"):
        idx = bench.plastic_synapses(sources, targets)
        return [(bench, idx)] if len(idx) else []
    out = []
    for obj in bench.objects.values():
        if isinstance(obj, b2.Synapses) and "learning" in obj.variables:
            i, j = np.asarray(obj.i), np.asarray(obj.j)
            to, of = np.zeros(len(j), bool), np.zeros(len(i), bool)
            for name in targets:
                tgt = bench.slices[name]
                to |= (j >= tgt.start) & (j < tgt.stop)
            for name in sources:
                src = bench.slices[name]
                of |= (i >= src.start) & (i < src.stop)
            idx = np.flatnonzero(of & to)
            if len(idx):
                out.append((obj, idx))
    return out


def mean_weights(track: dict[str, list[tuple]]) -> dict[str, float]:
    """Mean weight (mV) of each set of synapses found by `synapses_of`, reading each object once."""
    read = {}
    out = {}
    for label, found in track.items():
        parts = []
        for obj, idx in found:
            if id(obj) not in read:
                read[id(obj)] = obj.plastic_weights() if hasattr(obj, "plastic_weights") else np.asarray(obj.w[:] / b2.mV)
            parts.append(read[id(obj)][idx])
        out[label] = round(float(np.concatenate(parts).mean()), 3)
    return out


def record(bench: Bench, populations: list[str], schedule: list[tuple[str, dict, float]], bin_ms: float,
           track: dict[str, list[tuple]] | None = None, every: float = 20.0) -> dict:
    """Run a schedule of (label, inputs on with their drive, duration) and bin every population's spikes, from
    the bench's time at the start (times on the page count from there). An input named "learning" turns the
    rule of the plastic synapses on (`Bench.learning`) for its phase. With `track` ({label: synapses from
    `synapses_of`}), their mean weight is sampled every `every` ms (and at the end of each phase), under
    "weights", with the times of the samples."""
    phases = []
    on: set[str] = set()
    since, learning = bench.t, False
    weights = {label: [w] for label, w in mean_weights(track or {}).items()}
    sampled = [0.0]
    for label, inputs, duration in schedule:
        inputs = dict(inputs)
        learn = inputs.pop("learning", None) is not None
        for name in on - set(inputs):
            bench.set(name, False)
        for name, drive in inputs.items():
            bench.set(name, True, drive)
        if learn != learning:
            bench.learning(learn)
            learning = learn
        on = set(inputs)
        start = bench.t
        if track:  # in pieces of `every` ms (the last one shorter), the weights read after each
            left = duration
            while left > 1e-6:
                bench.run(min(every, left))
                left -= every
                for name, w in mean_weights(track).items():
                    weights[name].append(w)
                sampled.append(round(bench.t - since, 1))
        else:
            bench.run(duration)
        phases.append({"label": label, "start": start - since, "end": bench.t - since,
                       "inputs": sorted(on | ({"learning"} if learn else set()))})
    if learning:
        bench.learning(False)
    end = bench.t - since
    edges = np.arange(0.0, end + bin_ms, bin_ms)
    rates = {}
    for name in populations:
        times = bench.spike_times(name) - since
        counts, _ = np.histogram(times[times >= 0], edges)
        rates[name] = np.round(counts / bench.sizes[name] / (bin_ms / 1000.0), 1).tolist()
    data = {"bin": bin_ms, "end": end, "phases": phases, "rates": rates}
    if track:
        data["weights"] = {"times": sampled, "series": weights}
    return data


def packed_rates(bench: Bench, populations: list[str], since: float, end: float, bin_ms: float = 20.0) -> dict:
    """Every population's rate, for the blueprint card's activity: per bin of `bin_ms`, in Hz rounded and capped
    at 255, one byte a bin, in base64; silent populations are left out (read as 0)."""
    edges = np.arange(0.0, end + bin_ms, bin_ms)
    rates = {}
    for name in populations:
        times = bench.spike_times(name) - since
        counts, _ = np.histogram(times[times >= 0], edges)
        hz = np.minimum(255, np.round(counts / bench.sizes[name] / (bin_ms / 1000.0))).astype(np.uint8)
        if hz.any():
            rates[name] = base64.b64encode(hz.tobytes()).decode("ascii")
    return {"bin": bin_ms, "n": len(edges) - 1, "rates": rates}


def scenario_and(seed: int, bin_ms: float) -> list[dict]:
    out = []
    for label, slow, w, lesion in (("AND, slow synapses (0.3 mV)", True, 0.3, None),
                                   ("AND, one input lesioned", True, 0.3, "y_from_b")):
        c = LIFConfig()
        circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", w, slow)
        if lesion:
            circuit = circuit.without(lesion)
        schedule = [("00", {}, 500), ("10", {"a": 25.0}, 500), ("01", {"b": 25.0}, 500), ("11", {"a": 25.0, "b": 25.0}, 500)]
        data = record(Bench(circuit, c, seed), ["a", "b", "y"], schedule, bin_ms)
        out.append({"name": label, "group": "L19 AND", "summary": circuit.summary(),
                    "expect": "y fires only in 11", **data})
    return out


def scenario_latch(seed: int, bin_ms: float) -> list[dict]:
    out = []
    for label, kwargs, lesion in (("latch, slow recurrence", {}, None),
                                  ("latch, no feedback inhibition", {"w_ei": 0.0, "w_ie": 0.0}, None),
                                  ("latch, no recurrence", {}, "m_recurrent")):
        c = LIFConfig()
        params = {"w_ei": 4.0, "w_ie": 8.0} | kwargs
        circuit = source(c, "s") + source(c, "r") + latch(c, "m", "s", "r", 0.6, True, **params)
        if lesion:
            circuit = circuit.without(lesion)
        schedule = [("before", {}, 300), ("set", {"s": 25.0}, 200), ("held", {}, 1000), ("reset", {"r": 25.0}, 200),
                    ("after", {}, 1000)]
        data = record(Bench(circuit, c, seed), ["s", "r", "m"], schedule, bin_ms)
        out.append({"name": label, "group": "L19 latch", "summary": circuit.summary(),
                    "expect": "m fires from the set to the reset, without input in between", **data})
    return out


def scenario_selector(seed: int, bin_ms: float) -> list[dict]:
    out = []
    for label, w_self, w_ie in (("selector", 0.4, 8.0), ("selector, no competition", 0.4, 0.0), ("sticky selector", 0.6, 8.0)):
        c = LIFConfig()
        inputs = ["i0", "i1", "i2"]
        circuit = source(c, "i0") + source(c, "i1") + source(c, "i2")
        circuit = circuit + selector(c, "s", inputs, w_in=6.0, w_self=w_self, w_ei=4.0, w_ie=w_ie)
        schedule = []
        for trial, drives in (("one", (25, 0, 0)), ("two", (25, 22, 0)), ("three", (25, 22, 20)),
                              ("second strongest", (22, 25, 20)), ("equal", (25, 25, 25))):
            schedule += [(trial, {inputs[k]: float(d) for k, d in enumerate(drives) if d}, 500), ("rest", {}, 500)]
        data = record(Bench(circuit, c, seed), inputs + ["s_0", "s_1", "s_2"], schedule, bin_ms)
        out.append({"name": label, "group": "L20 selector", "summary": circuit.summary(),
                    "expect": "the output of the strongest input fires, the others are silent", **data})
    return out


def scenario_register(seed: int, bin_ms: float) -> list[dict]:
    out = []
    for label, changes, lesions in (("register", {}, ()), ("register, no gate", {}, ("r_write_0_from_g", "r_write_1_from_g", "r_write_2_from_g"))):
        c = LIFConfig()
        sources = ["x0", "x1", "x2"]
        circuit = source(c, "x0") + source(c, "x1") + source(c, "x2") + source(c, "g")
        circuit = circuit + register(c, "r", sources, "g", **(dict(w_gate=4.0, w_write=32.0, w_self=0.6, w_ei=4.0, w_ie=8.0) | changes))
        if lesions:
            circuit = circuit.without(*lesions)
        schedule = [("idle", {}, 300), ("write 0", {"g": 25.0, "x0": 25.0}, 200), ("hold", {}, 500),
                    ("source 1, gate off", {"x1": 25.0}, 300), ("hold", {}, 300), ("write 1", {"g": 25.0, "x1": 25.0}, 200),
                    ("hold", {}, 500)]
        data = record(Bench(circuit, c, seed), sources + ["g", "r_0", "r_1", "r_2"], schedule, bin_ms)
        out.append({"name": label, "group": "L20 register", "summary": circuit.summary(),
                    "expect": "r_0 from its write to the write of item 1, then r_1; nothing while the gate is off", **data})
    return out


def scenario_position(seed: int, bin_ms: float) -> list[dict]:
    rng = np.random.default_rng((seed, 21))
    start = int(rng.integers(ROWS * COLS))
    moves = [int(m) for m in rng.integers(len(MOVES), size=8)]
    out = []
    for label, changes in (("position register", {}), ("position register, one phase", {"two_phase": False}),
                           ("position register, gates (L22)", {"clear": None, "disinhibit": True, "w_relay": 6.0})):
        c = LIFConfig()
        circuit = source(c, "copy") + source(c, "clear")
        for k in range(len(MOVES)):
            circuit = circuit + source(c, f"m{k}")
        for q in range(ROWS * COLS):
            circuit = circuit + source(c, f"h{q}")
        circuit = circuit + position_register(c, "pos", ROWS * COLS, [f"m{k}" for k in range(len(MOVES))],
                                              [f"h{q}" for q in range(ROWS * COLS)], "copy", TRANSITIONS,
                                              **({"clear": "clear"} | changes))
        schedule = [(f"here {start}", {f"h{start}": 25.0}, 200), ("rest", {}, 300)]
        expected, place = [], start
        clear = {"clear": 25.0} if changes.get("clear", "clear") else {}
        for m in moves:
            schedule += [("clear", clear, 100), ("rest", {}, 50), (MOVE_NAMES[m], {f"m{m}": 25.0}, 200),
                         ("rest", {}, 200), ("copy", {"copy": 25.0}, 200), ("rest", {}, 300)]
            place = next((q for p, mm, q in TRANSITIONS if p == place and mm == m), place)
            expected.append(place)
        names = ([f"m{k}" for k in range(len(MOVES))] + ["clear", "copy"] + [f"pos_{q}" for q in range(ROWS * COLS)]
                 + ([f"pos_next_{q}" for q in range(ROWS * COLS)] if changes.get("two_phase", True) else []))
        bench = Bench(circuit, c, seed)
        data = record(bench, names, schedule, bin_ms)
        held, from_held, before = [], [], start
        for step, m in enumerate(moves):
            end = data["phases"][2 + 6 * step + 5]["end"]
            rates = [bench.rate(f"pos_{q}", end - 150, end) for q in range(ROWS * COLS)]
            held.append(int(np.argmax(rates)) if max(rates) > 5 else None)
            # where the move leads from the place held before it: each step judged on its own
            from_held.append(None if before is None else
                             next((q for p, mm, q in TRANSITIONS if p == before and mm == m), before))
            before = held[-1]
        out.append({"name": label, "group": "L21 position", "summary": circuit.summary(),
                    "expect": "after each step, the place reached is held",
                    "walk": {"rows": ROWS, "cols": COLS, "start": start, "moves": [MOVE_NAMES[m] for m in moves],
                             "expected": expected, "held": held, "from_held": from_held}, **data})
    return out


def scenario_gate(seed: int, bin_ms: float) -> list[dict]:
    """A node of the position register on a bench (L22): a threshold AND against a gate by disinhibition."""
    out = []
    for label, kind, lesion in (("threshold AND (2 and 6 mV)", "and", None), ("gate by disinhibition", "gate", None),
                                ("gate, no hold", "gate", "y_held")):
        c = LIFConfig()
        circuit = source(c, "place", size=40) + source(c, "move")
        if kind == "and":
            circuit = circuit + and_gate(c, "y", "place", "move", 2.0, False, w_b=6.0)
        else:
            circuit = circuit + gated(c, "y", "place", "move", 6.0, 10.0, 10.0)
        if lesion:
            circuit = circuit.without(lesion)
        schedule = [("idle", {}, 300), ("place 47", {"place": 25.0}, 1200), ("rest", {}, 500),
                    ("place 83", {"place": 35.0}, 1200), ("rest", {}, 500), ("move", {"move": 25.0}, 200),
                    ("rest", {}, 500), ("place 47", {"place": 25.0}, 1000), ("both", {"place": 25.0, "move": 25.0}, 200),
                    ("rest", {}, 500)]
        names = ["place", "move", "y"] + (["y_hold"] if kind == "gate" else [])
        data = record(Bench(circuit, c, seed), names, schedule, bin_ms)
        out.append({"name": label, "group": "L22 gate", "summary": circuit.summary(),
                    "expect": "y fires only in both, never on the place alone however fast, nor on the move alone",
                    **data})
    return out


GRID = 3  # the chooser's grid, 3 by 3 (L23)
GRID_MOVES = [(p, m, (p // GRID + dr) * GRID + p % GRID + dc) for p in range(GRID * GRID)
              for m, (dr, dc) in enumerate(MOVES) if 0 <= p // GRID + dr < GRID and 0 <= p % GRID + dc < GRID]
FIELD = (32.0, 29.0, 26.0, 23.0, 20.0)  # mV by distance to the goal, as in L23


def scenario_choose(seed: int, bin_ms: float) -> list[dict]:
    """The move chooser of L23 on the 3 by 3 grid: its value field given, without its stay candidate, and the
    field built in the network from the goal."""
    places = GRID * GRID
    dist = lambda a, b: abs(a // GRID - b // GRID) + abs(a % GRID - b % GRID)
    lead = lambda q, m: next((r for p, mm, r in GRID_MOVES if p == q and mm == m), q)
    rng = np.random.default_rng((seed, 23))
    start = int(rng.integers(places))
    goal = int(rng.choice([q for q in range(places) if dist(start, q) >= 2]))
    out = []
    for label, stay, built in (("move chooser", True, False), ("move chooser, no stay", False, False),
                               ("move chooser, field built", True, True)):
        c = LIFConfig()
        circuit = source(c, "copy") + source(c, "go")
        for q in range(places):
            circuit = circuit + source(c, f"h{q}") + source(c, f"g{q}" if built else f"f{q}")
        if built:
            circuit = circuit + value_field(c, "f", [f"g{q}" for q in range(places)], GRID_MOVES)
        circuit = circuit + position_register(c, "pos", places, [f"ch_go_{k}" for k in range(len(MOVES))],
                                              [f"h{q}" for q in range(places)], "copy", GRID_MOVES,
                                              clear=None, disinhibit=True, w_relay=7.0)
        circuit = circuit + move_chooser(c, "ch", [f"pos_{q}" for q in range(places)], [f"f{q}" for q in range(places)],
                                         GRID_MOVES, len(MOVES), "go", stay=stay, w_go_hold=18.0)
        field = {f"g{goal}": 25.0} if built else {f"f{q}": FIELD[dist(q, goal)] for q in range(places)}
        schedule = [(f"here {start}", field | {f"h{start}": 25.0}, 200), ("rest", field, 500)]
        for _ in range(8):
            schedule += [("go", field | {"go": 25.0}, 200), ("rest", field, 200), ("copy", field | {"copy": 25.0}, 200),
                         ("rest", field, 300)]
        names = ([f"f{q}" for q in range(places)] + ["go", "copy"] + [f"ch_{k}" for k in range(len(MOVES) + stay)]
                 + [f"ch_go_{k}" for k in range(len(MOVES))] + [f"pos_{q}" for q in range(places)]
                 + [f"pos_next_{q}" for q in range(places)])
        bench = Bench(circuit, c, seed)
        data = record(bench, names, schedule, bin_ms)
        moves, held, expected, from_held, before = [], [], [], [], start
        for step in range(8):
            go = data["phases"][2 + 4 * step]
            rates = [bench.rate(f"ch_go_{k}", go["start"] + 50, go["end"]) for k in range(len(MOVES))]
            move = int(np.argmax(rates)) if max(rates) > 5 else None
            end = data["phases"][2 + 4 * step + 3]["end"]
            item = [bench.rate(f"pos_{q}", end - 150, end) for q in range(places)]
            moves.append("stay" if move is None else MOVE_NAMES[move])
            if before is None:
                expected.append(None)
                from_held.append(None)
            else:
                closer = [lead(before, m) for m in range(len(MOVES)) if dist(lead(before, m), goal) < dist(before, goal)]
                chosen = None if move is None else lead(before, move)
                expected.append(chosen if chosen in closer else (closer[0] if closer else before))
                from_held.append(before if move is None else chosen)
            held.append(int(np.argmax(item)) if max(item) > 5 else None)
            before = held[-1]
        inputs = ["go", "copy"] + ([] if built else [f"f{q}" for q in range(places)])
        out.append({"name": label, "group": "L23 choose", "summary": circuit.summary(), "inputs": inputs,
                    "expect": f"from {start}, the moves go one place closer to the goal ({goal}) at each step, then stay there"
                              + (f"; the field (f) is built from the goal input at {goal}" if built else ""),
                    "walk": {"rows": GRID, "cols": GRID, "start": start, "goal": goal, "moves": moves,
                             "expected": expected, "held": held, "from_held": from_held,
                             "expected_label": "toward the goal"}, **data})
    return out


WALL_SIZE = 5  # L24's grid, with its walls (pairs of places a wall separates)
WALLS = [(1, 2), (6, 7), (11, 12), (16, 17), (12, 17), (13, 18)]
WALL_MOVES = [(p, m, (p // WALL_SIZE + dr) * WALL_SIZE + p % WALL_SIZE + dc) for p in range(WALL_SIZE * WALL_SIZE)
              for m, (dr, dc) in enumerate(MOVES)
              if 0 <= p // WALL_SIZE + dr < WALL_SIZE and 0 <= p % WALL_SIZE + dc < WALL_SIZE
              and frozenset((p, (p // WALL_SIZE + dr) * WALL_SIZE + p % WALL_SIZE + dc)) not in {frozenset(w) for w in WALLS}]


def scenario_walls(seed: int, bin_ms: float) -> list[dict]:
    """The chooser of L24 on the 5 by 5 grid with walls: guided by a wave from the goal, and by L23's field."""
    places = WALL_SIZE * WALL_SIZE

    def distances(goal):
        d, todo = {goal: 0}, [goal]
        while todo:
            q = todo.pop(0)
            for p, _, r in WALL_MOVES:
                if r == q and p not in d:
                    d[p] = d[q] + 1
                    todo.append(p)
        return d

    lead = lambda q, m: next((r for p, mm, r in WALL_MOVES if p == q and mm == m), q)
    rng = np.random.default_rng((seed, 24))
    start = int(rng.integers(places))
    goal = int(rng.choice([q for q in range(places) if distances(q)[start] >= 4]))
    dist = distances(goal)
    out = []
    for label, wave in (("wave from the goal", True), ("spread field (L23)", False)):
        c = LIFConfig()
        circuit = source(c, "copy") + source(c, "go") + source(c, "clear")
        for q in range(places):
            circuit = circuit + source(c, f"h{q}") + source(c, f"g{q}")
        goals = [f"g{q}" for q in range(places)]
        if wave:
            circuit = circuit + wave_pointers(c, "w", goals, WALL_MOVES, "clear")
            values = {(p, m): f"wk{p}_{m}" for p, m, _ in WALL_MOVES}
            extra = {"stay_values": goals, "depress": (0.3, 300.0), "w_relay": 120.0, "w_value": 12.0, "w_stay": 10.0}
        else:
            circuit = circuit + value_field(c, "f", goals, WALL_MOVES)
            values, extra = [f"f{q}" for q in range(places)], {}
        circuit = circuit + position_register(c, "pos", places, [f"ch_go_{k}" for k in range(len(MOVES))],
                                              [f"h{q}" for q in range(places)], "copy", WALL_MOVES,
                                              clear=None, disinhibit=True, w_relay=7.0)
        circuit = circuit + move_chooser(c, "ch", [f"pos_{q}" for q in range(places)], values, WALL_MOVES, len(MOVES),
                                         "go", w_go_hold=18.0, **extra)
        on = {f"g{goal}": 25.0}
        schedule = [(f"here {start}", on | {f"h{start}": 25.0}, 200), ("wave" if wave else "field", on, 1200)]
        for _ in range(16):
            schedule += [("go", on | {"go": 25.0}, 200), ("rest", on, 200), ("copy", on | {"copy": 25.0}, 200),
                         ("rest", on, 300)]
        guide = [f"w{q}" for q in range(places)] if wave else [f"f{q}" for q in range(places)]
        names = (guide + ["go", "copy"] + [f"ch_{k}" for k in range(len(MOVES) + 1)]
                 + [f"ch_go_{k}" for k in range(len(MOVES))] + [f"pos_{q}" for q in range(places)])
        bench = Bench(circuit, c, seed)
        data = record(bench, names, schedule, bin_ms)
        moves, held, expected, from_held, before = [], [], [], [], start
        for step in range(16):
            go = data["phases"][2 + 4 * step]
            rates = [bench.rate(f"ch_go_{k}", go["start"] + 50, go["end"]) for k in range(len(MOVES))]
            move = int(np.argmax(rates)) if max(rates) > 5 else None
            end = data["phases"][2 + 4 * step + 3]["end"]
            item = [bench.rate(f"pos_{q}", end - 150, end) for q in range(places)]
            moves.append("stay" if move is None else MOVE_NAMES[move])
            if before is None:
                expected.append(None)
                from_held.append(None)
            else:
                closer = [lead(before, m) for m in range(len(MOVES)) if dist[lead(before, m)] < dist[before]]
                chosen = None if move is None else lead(before, move)
                expected.append(chosen if chosen in closer else (closer[0] if closer else before))
                from_held.append(before if move is None else chosen)
            held.append(int(np.argmax(item)) if max(item) > 5 else None)
            before = held[-1]
        out.append({"name": label, "group": "L24 walls", "summary": circuit.summary(), "inputs": ["go", "copy"],
                    "expect": f"from {start}, the moves go one place closer to the goal ({goal}, {dist[start]} moves "
                              "away around the walls) at each step, then stay there"
                              + ("; w are the places of the wave, latched in the order it reached them" if wave else ""),
                    "walk": {"rows": WALL_SIZE, "cols": WALL_SIZE, "start": start, "goal": goal, "moves": moves,
                             "expected": expected, "held": held, "from_held": from_held, "walls": WALLS,
                             "expected_label": "toward the goal"}, **data})
    return out


EXPLORE = 400  # moves explored before the test walk, as in L25
SHOWN = 6  # the first moves of the exploration, shown
MAP_EVERY = 10  # moves between two readings of the map while exploring
L25_GATES = {"depress": (0.2, 50.0), "w_relay": 62.0}  # L25's gates read the places through depressing synapses


def _learned(seed: int, bin_ms: float, depress: bool, gpu: bool = False) -> list[dict]:
    """The register of L25 on L24's grid: its transitions learned while exploring random moves (the place reached
    seen during the move, then perceived), then a walk of 16 random moves with nothing perceived."""
    places = WALL_SIZE * WALL_SIZE
    lead = lambda q, m: next((r for p, mm, r in WALL_MOVES if p == q and mm == m), q)
    c = LIFConfig()
    circuit = source(c, "copy") + source(c, "clear")
    for k in range(len(MOVES)):
        circuit = circuit + source(c, f"m{k}")
    for q in range(places):
        circuit = circuit + source(c, f"h{q}") + source(c, f"s{q}")
    circuit = circuit + learning_position_register(c, "pos", places, [f"m{k}" for k in range(len(MOVES))],
                                                   [f"h{q}" for q in range(places)], [f"s{q}" for q in range(places)],
                                                   "copy", "clear", **(L25_GATES if depress else {}))
    bench = make_bench(circuit, c, seed, gpu)
    bench.learning(False)
    rng = np.random.default_rng((seed, 25))
    place = first = int(rng.integers(places))
    walk = []
    for _ in range(EXPLORE):
        move = int(rng.integers(len(MOVES)))
        walk.append((place, move, lead(place, move)))
        place = lead(place, move)
    pairs = [(p, m) for p in range(places) for m in range(len(MOVES))]
    visits = {pair: 0 for pair in pairs}

    def map_now() -> tuple[float, np.ndarray]:
        w = bench.weights([f"pos_t{p}_{m}" for p, m in pairs], [f"pos_next_{q}" for q in range(places)], plastic=True)
        right = [w[k].max() < 1.0 if lead(p, m) == p else (w[k].max() >= 1.0 and int(np.argmax(w[k])) == lead(p, m))
                 for k, (p, m) in enumerate(pairs)]
        return float(np.mean(right)), w

    curve = [[0, map_now()[0]]]
    out = []
    shown = list(dict.fromkeys((p, m, r) for p, m, r in walk[:SHOWN])) if depress else []
    # each pair shown is followed: its mean weight to the place its move leads to, and to every other place
    track = {}
    for p, m, r in shown:
        others = [f"pos_next_{q}" for q in range(places) if q != r or r == p]
        track[f"{p} {MOVE_NAMES[m]}: to {r}" if r != p else f"{p} {MOVE_NAMES[m]}: (a wall)"] =             synapses_of(bench, f"pos_t{p}_{m}", [f"pos_next_{r}"]) if r != p else []
        track[f"{p} {MOVE_NAMES[m]}: elsewhere"] = synapses_of(bench, f"pos_t{p}_{m}", others)
    track = {k: v for k, v in track.items() if v}
    if depress:  # the first moves, shown, with the clock of L25 while exploring
        schedule = [(f"here {first}", {f"h{first}": 25.0}, 200), ("rest", {}, 300)]
        for p, m, r in walk[:SHOWN]:
            visits[(p, m)] += 1
            move, seen = {f"m{m}": 25.0, "learning": True}, ({f"s{r}": 25.0} if r != p else {})
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50), (MOVE_NAMES[m], move, 50),
                         (f"{MOVE_NAMES[m]}, see {r}" if seen else f"{MOVE_NAMES[m]}, a wall", move | seen, 150),
                         ("rest", {"learning": True}, 100),
                         (f"here {r}", {f"h{r}": 25.0}, 200) if seen else ("rest", {}, 200), ("rest", {}, 200)]
        met = sorted({q for p, _, r in walk[:SHOWN] for q in (p, r)})
        names = (["clear"] + [f"m{k}" for k in range(len(MOVES))] + [f"s{q}" for q in met] + [f"h{q}" for q in met]
                 + [f"pos_t{p}_{m}" for p, m, _ in shown] + [f"pos_next_{q}" for q in met] + [f"pos_{q}" for q in met])
        data = record(bench, names, schedule, bin_ms, track=track)
        data["learn"] = {"pairs": [{"label": f"{p} {MOVE_NAMES[m]}", "node": f"pos_t{p}_{m}", "move": f"m{m}",
                                    "seen": f"s{r}" if r != p else None, "post": f"pos_next_{r}" if r != p else None,
                                    "to": f"{p} {MOVE_NAMES[m]}: to {r}" if r != p else None,
                                    "elsewhere": f"{p} {MOVE_NAMES[m]}: elsewhere", "place": p, "reached": r,
                                    # its first step shown: from its clear to the end of the step
                                    "window": [data["phases"][2 + 7 * k]["start"], data["phases"][2 + 7 * k + 6]["end"]]}
                                   for p, m, r in shown
                                   for k in [next(k for k, step in enumerate(walk[:SHOWN]) if step == (p, m, r))]]}
        curve.append([SHOWN, map_now()[0]])
        exploring = {"name": f"exploring, the first {SHOWN} moves", "group": "L25 learned transitions",
                     "summary": circuit.summary(),
                     "inputs": ["clear"] + [n for n in names if n[0] in "msh" and n[1:].isdigit()],
                     "expect": "while a move is on, its node from the place held (pos_t) binds to the place seen (s, "
                               "which drives pos_next); the rule learns from the move on to 100 ms after it. The "
                               "place reached is then perceived (h) and set in pos. Into a wall nothing is seen and "
                               "the node learns nothing. The card below follows one pair as it learns", **data}
        out.append(exploring)
        rest, done = walk[SHOWN:], SHOWN
    else:
        bench.set(f"h{first}", True)
        bench.run(200)
        bench.set(f"h{first}", False)
        bench.run(300)
        rest, done = walk, 0
    # the rest of the exploration, unseen, as L25 plays it, one move at a time so that the pairs followed and the
    # map can be read between moves
    across = {label: [] for label in track}
    bench.recording(False)
    for k, (p, m, r) in enumerate(rest):
        visits[(p, m)] += 1
        events = [(0, "clear", True), (100, "clear", False), (150, f"m{m}", True), (350, f"m{m}", False),
                  (150, "learning", True), (450, "learning", False)]
        if r != p:
            events += [(200, f"s{r}", True), (350, f"s{r}", False), (450, f"h{r}", True), (650, f"h{r}", False)]
        bench.play(events, 850.0)
        for label, w in mean_weights(track).items():
            across[label].append(round(w, 2))
        if (done + k + 1) % MAP_EVERY == 0:
            curve.append([done + k + 1, map_now()[0]])
    bench.learning(False)
    bench.recording(True)
    if depress:
        exploring["learn"]["across"] = {"from": done, "series": across,
                                        "visits": {f"{p} {MOVE_NAMES[m]}": [done + k + 1 for k, (pp, mm, _)
                                                                            in enumerate(rest) if (pp, mm) == (p, m)]
                                                   for p, m, _ in shown}}
    mapped, w = map_now()
    learned_map = {"rows": WALL_SIZE, "cols": WALL_SIZE, "walls": WALLS, "curve": curve, "explored": EXPLORE,
                   "pairs": [{"place": p, "move": m, "leads": lead(p, m), "visits": visits[(p, m)],
                              "to": round(float(w[k, lead(p, m)]), 2) if lead(p, m) != p else None,
                              "strongest": int(np.argmax(w[k])), "max": round(float(w[k].max()), 2)}
                             for k, (p, m) in enumerate(pairs)]}
    # the test walk, from a place drawn anew and perceived, then with nothing perceived: the clock of L21
    start = int(rng.integers(places))
    test = [int(rng.integers(len(MOVES))) for _ in range(16)]
    schedule = [(f"here {start}", {f"h{start}": 25.0}, 200), ("rest", {}, 300)]
    for m in test:
        schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50), (MOVE_NAMES[m], {f"m{m}": 25.0}, 200),
                     ("rest", {}, 100), ("copy", {"copy": 25.0}, 200), ("rest", {}, 200)]
    names = (["clear", "copy"] + [f"m{k}" for k in range(len(MOVES))] + [f"pos_next_{q}" for q in range(places)]
             + [f"pos_{q}" for q in range(places)])
    began = bench.t
    data = record(bench, names, schedule, bin_ms)
    moves, held, expected, from_held, place, before = [], [], [], [], start, start
    for k, m in enumerate(test):
        end = began + data["phases"][2 + 6 * k + 5]["end"]
        item = [bench.rate(f"pos_{q}", end - 150, end) for q in range(places)]
        place = lead(place, m)
        moves.append(MOVE_NAMES[m])
        expected.append(place)
        from_held.append(None if before is None else lead(before, m))
        held.append(int(np.argmax(item)) if max(item) > 5 else None)
        before = held[-1]
    expect = (f"after {EXPLORE} moves explored ({mapped:.2f} of the 100 pairs, place and move, learned right, "
              "walls included), the register follows 16 random moves with nothing perceived: clear, the move "
              "(its node writes pos_next), the copy (pos_next into pos)")
    if not depress:
        expect += ("; the lesion: the gates read the places through plain synapses, as in L21, so a place firing "
                   "fast can leak through its nodes into pos_next and back through the copy")
    out.append({"name": f"walk after {EXPLORE} moves" + ("" if depress else ", no depression (lesion)"),
                "group": "L25 learned transitions", "summary": circuit.summary(),
                "inputs": ["clear", "copy"] + [f"m{k}" for k in range(len(MOVES))], "expect": expect,
                "walk": {"rows": WALL_SIZE, "cols": WALL_SIZE, "start": start, "goal": None, "moves": moves,
                         "expected": expected, "held": held, "from_held": from_held, "walls": WALLS,
                         "expected_label": "on the path"}, "map": learned_map, **data})
    return out


def scenario_learned(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L25: the first moves of the exploration, then the walk on the transitions learned."""
    return _learned(seed, bin_ms, depress=True, gpu=gpu)


def scenario_learned_lesion(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L25's lesion: the gates without depressing synapses, explored and walked the same way."""
    return _learned(seed, bin_ms, depress=False, gpu=gpu)


def _l26():
    """Experiment L26's module, for its circuits and settings (run from the project root)."""
    return _experiment("l26_lif_learned_planner")


def _experiment(name: str):
    """An experiment's module of experiments/lif, for its circuits and settings (run from the project root)."""
    import importlib.util

    path = Path("experiments") / "lif" / f"{name}.py"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found: run the viewer from the project root")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _planner(seed: int, bin_ms: float, lesion: bool, gpu: bool = False) -> list[dict]:
    """The planner of L26: the wave's links (place reached to comparator) learned in the exploration that teaches
    L25's register, then a walk planned on them, with L26's own circuits and settings."""
    e = _l26()
    places, group = e.PLACES, "L26 learned planner"
    lesions = e.CONDITIONS["no teacher"][3] if lesion else ()
    c, circuit = e.build_explore(lesions)
    bench = make_bench(circuit, c, seed, gpu)
    bench.learning(False)
    rng = np.random.default_rng((seed, 26))  # as the experiment draws: the first place, the moves, start and goal
    place = first = int(rng.integers(places))
    walk = []
    for _ in range(EXPLORE):
        move = int(rng.integers(len(MOVES)))
        walk.append((place, move, e.lead(place, move)))
        place = e.lead(place, move)
    start = int(rng.integers(places))
    goal = int(rng.choice([q for q in range(places) if e.distances(q)[start] >= 4]))
    dist = e.distances(goal)
    visits = {pair: 0 for pair in e.PAIRS}

    def map_now(b) -> tuple[float, np.ndarray]:
        w = b.weights([f"w{q}" for q in range(places)], [f"wx{p}_{m}" for p, m in e.PAIRS], plastic=True).T
        right = [w[k].max() < 1.0 if e.lead(p, m) == p else (w[k].max() >= 1.0 and int(np.argmax(w[k])) == e.lead(p, m))
                 for k, (p, m) in enumerate(e.PAIRS)]
        return float(np.mean(right)), w

    curve, out = [[0, map_now(bench)[0]]], []
    shown = [] if lesion else list(dict.fromkeys(walk[:SHOWN]))
    # each pair shown: the mean weight onto its comparator from the place its move leads to, and from the others
    track = {}
    for p, m, r in shown:
        if r != p:
            track[f"{p} {MOVE_NAMES[m]}: from {r}"] = synapses_of(bench, f"w{r}", [f"wx{p}_{m}"])
        track[f"{p} {MOVE_NAMES[m]}: elsewhere"] = synapses_of(
            bench, [f"w{q}" for q in range(places) if q != r or r == p], [f"wx{p}_{m}"])
    track = {k: v for k, v in track.items() if v}
    explore = {"explore": 25.0}
    if not lesion:  # the first moves, shown
        schedule = [(f"here {first}", explore | {f"h{first}": 25.0}, 200), ("rest", explore, 300)]
        for p, m, r in walk[:SHOWN]:
            visits[(p, m)] += 1
            move, seen = explore | {f"m{m}": 25.0, "learning": True}, ({f"s{r}": 25.0} if r != p else {})
            schedule += [("clear", explore | {"clear": 25.0}, 100), ("rest", explore, 50), (MOVE_NAMES[m], move, 50),
                         (f"{MOVE_NAMES[m]}, see {r}" if seen else f"{MOVE_NAMES[m]}, a wall", move | seen, 150),
                         ("rest", explore | {"learning": True}, 100),
                         (f"here {r}", explore | {f"h{r}": 25.0}, 200) if seen else ("rest", explore, 200),
                         ("rest", explore, 200)]
        met = sorted({q for p, _, r in walk[:SHOWN] for q in (p, r)})
        names = (["explore", "clear"] + [f"m{k}" for k in range(len(MOVES))] + [f"s{q}" for q in met]
                 + [f"h{q}" for q in met] + [f"pos_t{p}_{m}" for p, m, _ in shown] + [f"pos_{q}" for q in met]
                 + [f"w{q}" for q in met] + [f"wx{p}_{m}" for p, m, _ in shown])
        data = record(bench, names, schedule, bin_ms, track=track)
        pairs = []
        for p, m, r in shown:
            k = next(k for k, step in enumerate(walk[:SHOWN]) if step == (p, m, r))
            rows = [[f"m{m}", "the move (input)", "input"], [f"pos_t{p}_{m}", "the register's node (teacher)", "motif"],
                    [f"wx{p}_{m}", "the comparator (target)", "motif"]]
            if r != p:
                rows += [[f"s{r}", "the place seen (input)", "input"], [f"w{r}", "the wave's place (source)", "motif"]]
            pairs.append({"label": f"{p} {MOVE_NAMES[m]}", "rows": rows, "post": f"wx{p}_{m}" if r != p else None,
                          "to": f"{p} {MOVE_NAMES[m]}: from {r}" if r != p else None,
                          "elsewhere": f"{p} {MOVE_NAMES[m]}: elsewhere", "place": p, "reached": r,
                          "window": [data["phases"][2 + 7 * k]["start"], data["phases"][2 + 7 * k + 6]["end"]]})
        data["learn"] = {
            "pairs": pairs, "legend": ["mean weight from the place the move leads to", "mean weight from every other place"],
            "text": "Below, the one step of the pair chosen, zoomed in. Each comparator (wx, a pair place and move) "
                    "receives plastic synapses from every place of the wave (w), at 0 mV to start; the rule is L25's "
                    "(minimal triplet), 10 times faster. While the move is on, the register's node for the pair "
                    "(pos_t, the teacher) fires the comparator; the place reached is seen and drives its latch in the "
                    "wave, which `explore` keeps from holding or spreading. Both fire together, so the synapses from "
                    "that place grow, and those from the other places, silent, don't. Planning, the wave reaches a "
                    "place and fires the comparators of the pairs that lead there: this is how it spreads backwards "
                    "from the goal."}
        curve.append([SHOWN, map_now(bench)[0]])
        exploring = {"name": f"exploring, the first {SHOWN} moves", "group": group, "summary": circuit.summary(),
                     "inputs": ["explore", "clear"] + [n for n in names if n[0] in "msh" and n[1:].isdigit()],
                     "expect": "the exploration of L25, with `explore` on: while a move is on, its node (pos_t) fires "
                               "the pair's comparator (wx) and the place seen (s) drives its place in the wave (w), "
                               "which binds to the comparator; the place reached is then perceived (h) and set in pos. "
                               "The places of the wave fire only while seen. The card below follows one pair", **data}
        out.append(exploring)
        rest, done = walk[SHOWN:], SHOWN
    else:
        bench.set("explore", True)
        bench.set(f"h{first}", True)
        bench.run(200)
        bench.set(f"h{first}", False)
        bench.run(300)
        rest, done = walk, 0
    across = {label: [] for label in track}
    bench.recording(False)
    for k, (p, m, r) in enumerate(rest):
        visits[(p, m)] += 1
        bench.play(e.explore_events(0.0, m, r if r != p else None, True), e.STEP)
        for label, w in mean_weights(track).items():
            across[label].append(round(w, 2))
        if (done + k + 1) % MAP_EVERY == 0:
            curve.append([done + k + 1, map_now(bench)[0]])
    bench.learning(False)
    if not lesion:
        exploring["learn"]["across"] = {"from": done, "series": across,
                                        "visits": {f"{p} {MOVE_NAMES[m]}": [done + k + 1 for k, (pp, mm, _)
                                                                            in enumerate(rest) if (pp, mm) == (p, m)]
                                                   for p, m, _ in shown}}
    mapped, w = map_now(bench)
    register = e.maps(bench)[1]
    state = bench.plastic_state()
    del bench
    # the planning circuit: the exploring one and the pointers and the chooser, with the weights learned
    c, circuit = e.build_plan(lesions)
    bench = make_bench(circuit, c, seed, gpu)
    bench.learning(False)
    bench.load_plastic(state)
    on = {f"g{goal}": 25.0}
    schedule = [("wave", on, e.WAVE_TIME), (f"here {start}", on | {f"h{start}": 25.0}, 200), ("rest", on, 300)]
    for _ in range(e.STEPS):
        schedule += [("clear", on | {"clear": 25.0}, 100), ("rest", on, 50), ("go", on | {"go": 25.0}, 200),
                     ("rest", on, 100), ("copy", on | {"copy": 25.0}, 200), ("rest", on, 200)]
    names = ([f"g{goal}", "clear", "go", "copy"] + [f"w{q}" for q in range(places)]
             + [f"ch_go_{k}" for k in range(len(MOVES))] + [f"pos_{q}" for q in range(places)])
    data = record(bench, names, schedule, bin_ms)
    begin = data["phases"][2]["end"]
    armed = [[q, m, bool(dist[e.lead(q, m)] < dist[q])] for q in range(places) for m in range(len(MOVES))
             if bench.rate(f"wk{q}_{m}", begin - 300, begin) > 10]
    moves, held, expected, from_held, before = [], [], [], [], start
    for step in range(e.STEPS):
        go = data["phases"][3 + 6 * step + 2]
        rates = [bench.rate(f"ch_go_{k}", go["start"] + 50, go["end"]) for k in range(len(MOVES))]
        move = int(np.argmax(rates)) if max(rates) > 5 else None
        end = data["phases"][3 + 6 * step + 5]["end"]
        item = [bench.rate(f"pos_{q}", end - 150, end) for q in range(places)]
        moves.append("stay" if move is None else MOVE_NAMES[move])
        if before is None:
            expected.append(None)
            from_held.append(None)
        else:
            closer = [e.lead(before, m) for m in range(len(MOVES)) if dist[e.lead(before, m)] < dist[before]]
            chosen = None if move is None else e.lead(before, move)
            expected.append(chosen if chosen in closer else (closer[0] if closer else before))
            from_held.append(before if move is None else chosen)
        held.append(int(np.argmax(item)) if max(item) > 5 else None)
        before = held[-1]
    met = {(p, m) for p, m, _ in walk}
    learned_map = {"rows": e.SIZE, "cols": e.SIZE, "walls": e.WALLS, "curve": curve, "explored": EXPLORE,
                   "from": True,
                   "pairs": [{"place": p, "move": m, "leads": e.lead(p, m), "visits": visits[(p, m)],
                              "to": round(float(w[k, e.lead(p, m)]), 2) if e.lead(p, m) != p else None,
                              "strongest": int(np.argmax(w[k])), "max": round(float(w[k].max()), 2)}
                             for k, (p, m) in enumerate(e.PAIRS)]}
    unmet = [q for q in range(places) if q != goal and not any((q, m) in met for m in range(len(MOVES))
                                                               if dist[e.lead(q, m)] < dist[q])]
    expect = (f"after {EXPLORE} moves explored ({mapped:.2f} of the 100 pairs learned right by the comparators, "
              f"{register:.2f} by the register), the goal ({goal}) given throughout: the wave spreads from it for "
              f"{e.WAVE_TIME:.0f} ms through the links learned, each comparator setting its pair's pointer as the "
              f"wave reaches it (arrows on the grid: green toward the goal, red not); the start ({start}, "
              f"{dist[start]} moves away around the walls) is perceived; then at each step the chooser takes a "
              "move the pointers of the place held allow (go), and the register writes where it leads (copy)")
    if unmet:
        expect += f"; places from which no move toward the goal was taken while exploring: {unmet}"
    if lesion:
        expect += ("; the lesion: the register's nodes don't fire the comparators while exploring (no teacher), so "
                   "the comparators learn nothing and no pointer is set")
    out.append({"name": "walk planned" + (", no teacher (lesion)" if lesion else ""), "group": group,
                "summary": circuit.summary(), "inputs": [f"g{goal}", "clear", "go", "copy"], "expect": expect,
                "walk": {"rows": e.SIZE, "cols": e.SIZE, "start": start, "goal": goal, "moves": moves,
                         "expected": expected, "held": held, "from_held": from_held, "walls": e.WALLS,
                         "expected_label": "toward the goal", "pointers": armed},
                "map": learned_map, **data})
    return out


def scenario_planner(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L26: the first moves of the exploration, the wave's links learning, then a walk planned on them."""
    return _planner(seed, bin_ms, lesion=False, gpu=gpu)


def scenario_planner_lesion(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L26's lesion: no teacher, explored and walked the same way."""
    return _planner(seed, bin_ms, lesion=True, gpu=gpu)


def scenario_roles(seed: int, bin_ms: float) -> list[dict]:
    """L27: facts held as roles, a fact and its reverse, then the same with the role gates lesioned."""
    e = _experiment("l27_lif_roles")
    facts = [(0, 1, 0), (1, 0, 1), (2, 2, 0)]  # (agent, patient, the role presented first)
    out = []
    for condition in ("roles", "no role gates"):
        c, circuit = e.build(condition)
        bench = Bench(circuit, c, seed)
        schedule, asked = [], []
        for n, (a, b, first) in enumerate(facts):
            fact = (a, b)
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50)]
            for role in (first, 1 - first):
                schedule += [(f"{e.ROLES[role]} o{fact[role]}", {e.ROLES[role]: 25.0, f"o{fact[role]}": 25.0}, 200),
                             ("rest", {}, 100)]
            intruder = min(set(range(e.OBJECTS)) - {a, b})
            schedule += [(f"o{intruder}, no cue", {f"o{intruder}": 25.0}, 200), ("rest", {}, 100)]
            for q in ((0, 1) if n % 2 == 0 else (1, 0)):
                schedule += [(f"{e.ASKS[q]}?", {e.ASKS[q]: 25.0}, 200), ("rest", {}, 200)]
                asked.append((n, q, fact[q]))
        names = (list(e.INPUTS) + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        data = record(bench, names, schedule, bin_ms)
        questions = [ph for ph in data["phases"] if ph["label"].endswith("?")]
        told = []
        for ph, (n, q, want) in zip(questions, asked):
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150, ph["end"]) for k in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"fact {n + 1}, {e.ASKS[q]}? o{got} " + ("(right)" if got == want else f"(wrong: o{want})"))
        expect = ("three facts: o0 acts on o1 (agent first), o1 acts on o0 (patient first), o2 acts on itself; "
                  "each object is written into the role whose cue is on (f_0: agent, f_1: patient), an object "
                  "with no cue nowhere; a question (who: the agent, whom: the patient) reads its role into the "
                  "answer (f_ans). Answers: " + "; ".join(told))
        if condition != "roles":
            expect += ("; the lesion: each cue opens the writes of both roles, so the second object replaces the "
                       "first in each, and every answer is the object presented last")
        out.append({"name": "a fact and its reverse" + ("" if condition == "roles" else ", no role gates (lesion)"),
                    "group": "L27 roles", "summary": circuit.summary(), "inputs": list(e.INPUTS),
                    "expect": expect, **data})
    return out


def scenario_facts(seed: int, bin_ms: float) -> list[dict]:
    """L28: six facts stored once each into two associations, then asked by a filler; and without the role gates."""
    e = _experiment("l28_lif_facts")
    out = []
    for condition in ("facts", "no role gates"):
        rng = np.random.default_rng((seed, 28))  # as the experiment draws: the facts, the orders, the questions
        while True:
            patient_of = rng.permutation(e.IN_FACTS)
            if all(patient_of[a] != a for a in range(e.IN_FACTS)):
                break
        facts = [(int(a), int(patient_of[a])) for a in rng.permutation(e.IN_FACTS)]
        c, circuit = e.build(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        questions = []
        for role in range(2):
            for given in sorted({fact[role] for fact in facts}):
                questions.append((given, role, {fact[1 - role] for fact in facts if fact[role] == given}))
            questions.append((e.OBJECTS - 1, role, set()))
        asked = [questions[n] for n in rng.permutation(len(questions))]
        for given, role, _ in asked:
            ask = ("whom did", "who acted on")[role]
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[role]} o{given}", {e.ROLES[role]: 25.0, f"o{given}": 25.0}, 200), ("rest", {}, 100),
                         (f"{ask} o{given}?", {e.ASKS[role]: 25.0}, 200), ("rest", {}, 200)]
        names = (["clear", "agent", "patient", *e.ASKS] + [f"o{k}" for k in range(e.OBJECTS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        data = record(bench, names, schedule, bin_ms)
        told = []
        for ph, (given, role, want) in zip([ph for ph in data["phases"] if ph["label"].endswith("?")], asked):
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150, ph["end"]) for k in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            right = (got is None) if not want else got in want
            told.append(f"{ph['label']} {'nothing' if got is None else f'o{got}'} ({'right' if right else 'wrong'})")
        expect = ("six facts, each presented once with learning on (agent acts on patient: "
                  + ", ".join(f"o{a} on o{b}" for a, b in facts) + "): the agent held (f_0) binds to the patient's "
                  "item in pa, which the patient held (f_1) teaches, and the patient to the agent's in ag. Then "
                  "each object asked in its role: \"whom did\" reads pa, \"who acted on\" reads ag, into the "
                  f"answer (f_ans); o{e.OBJECTS - 1} was never stored and should get nothing. Answers: "
                  + "; ".join(told))
        if condition != "facts":
            expect += ("; the lesion: each cue opens the writes of both roles, so both registers hold the second "
                       "object of a fact while it is stored, and a question writes the object asked about into both roles, where it teaches the association the question reads: every answer is the object given, o6 included")
        out.append({"name": "six facts, asked by a filler" + ("" if condition == "facts" else ", no role gates (lesion)"),
                    "group": "L28 facts", "summary": circuit.summary(), "inputs": names[:5 + e.OBJECTS],
                    "expect": expect, **data})
    return out


def scenario_chains(seed: int, bin_ms: float) -> list[dict]:
    """L29: six facts stored, then recalls chained (an answer kept, copied into a role, asked about again); and
    without the result register."""
    e = _experiment("l29_lif_chains")
    out = []
    for condition in ("chains", "no result"):
        rng = np.random.default_rng((seed, 29))  # as the experiment draws the facts
        while True:
            patient_of = rng.permutation(e.l28.IN_FACTS)
            if all(patient_of[a] != a for a in range(e.l28.IN_FACTS)):
                break
        facts = [(int(a), int(patient_of[a])) for a in rng.permutation(e.l28.IN_FACTS)]
        other = [dict(facts), {b: a for a, b in facts}]
        c, circuit = e.build(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        chains = [("forward 3", 0), ("backward 2", 0), ("there and back", 1)]
        asked = []
        op_name = ("patient of", "agent of")
        for name, start in chains:
            ops = e.CHAINS[name]
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[ops[0]]} o{start}", {e.ROLES[ops[0]]: 25.0, f"o{start}": 25.0}, 200), ("rest", {}, 100)]
            given = start
            for k, op in enumerate(ops):
                given = other[op][given]
                asked.append((name, k, op, given))
                schedule += [("clear res", {"clear_res": 25.0}, 100), ("rest", {}, 50),
                             (f"{op_name[op]}?", {e.ASKS[op]: 25.0}, 100)]
                last = k == len(ops) - 1
                if condition == "no result" and not last:
                    nxt = ops[k + 1]
                    copy = {("copy_agent", "copy_patient")[nxt]: 25.0, ("clear_patient", "clear_agent")[nxt]: 25.0}
                    schedule += [(f"{op_name[op]}? copy", {e.ASKS[op]: 25.0} | copy, 100)]
                else:
                    schedule += [(f"{op_name[op]}? take", {e.ASKS[op]: 25.0, "take": 25.0}, 100)]
                if last:
                    continue
                schedule += [("rest", {}, 100)]
                if condition != "no result":
                    nxt = ops[k + 1]
                    copy = {("copy_agent", "copy_patient")[nxt]: 25.0, ("clear_patient", "clear_agent")[nxt]: 25.0}
                    schedule += [(f"copy to the {e.ROLES[nxt]}", copy, 200), ("rest", {}, 150)]
        names = (["clear", "agent", "patient", *e.ASKS, *e.CONTROL] + [f"o{k}" for k in range(e.OBJECTS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        data = record(bench, names, schedule, bin_ms)
        ends = [ph for ph in data["phases"] if ph["label"].endswith(("? take", "? copy"))]
        told = []
        for ph, (name, k, op, want) in zip(ends, asked):
            rates = [bench.rate(f"f_ans_{j}", ph["end"] - 150, ph["end"]) for j in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"{name} step {k + 1} ({op_name[op]}): {'nothing' if got is None else f'o{got}'} "
                        + ("(right)" if got == want else f"(wrong: o{want})"))
        expect = ("six facts stored once each (" + ", ".join(f"o{a} on o{b}" for a, b in facts) + "), then three "
                  "chains: three steps of \"patient of\" from o0, two of \"agent of\" from o0, and \"patient of\" then "
                  "\"agent of\" from o1 (o1 back). At each step the answer (f_ans) is kept in the result register "
                  "(res, while take is on), then copied into the role the next question gives (the other role "
                  "cleared), and asked about again. Answers: " + "; ".join(told))
        if condition != "chains":
            expect += ("; the lesion: no result register, the copy reads the answer itself while the question is on, "
                       "so the object copied changes the answer while it is copied")
        out.append({"name": "chained recalls" + ("" if condition == "chains" else ", no result register (lesion)"),
                    "group": "L29 chains", "summary": circuit.summary(),
                    "inputs": names[:5 + len(e.CONTROL) + e.OBJECTS], "expect": expect, **data})
    return out


def binding_of(bench, e, facts, conjunctions: bool = True) -> dict:
    """For the card that draws L30's circuit lit by the rates: its sizes, and the links learned (1 mV and
    above) from each source of the associations (the conjunctions, or without them the role and relation
    items) to their items."""
    relations = [f"rel_{r}" for r in range(e.RELATIONS)]
    if conjunctions:
        sources = {layer: [f"{cj}_{r}_{k}" for r in range(e.RELATIONS) for k in range(e.OBJECTS)]
                   for layer, cj in (("pa", "pcj"), ("ag", "acj"))}
    else:
        sources = {"pa": [f"f_0_{k}" for k in range(e.OBJECTS)] + relations,
                   "ag": [f"f_1_{k}" for k in range(e.OBJECTS)] + relations}
    links = []
    for layer, srcs in sources.items():
        for s in srcs:
            w = mean_weights({j: synapses_of(bench, s, [f"{layer}_{j}"]) for j in range(e.OBJECTS)})
            links += [[s, f"{layer}_{j}", v] for j, v in w.items() if v >= 1.0]
    return {"relations": e.RELATIONS, "objects": e.OBJECTS, "conjunctions": conjunctions, "links": links,
            "facts": [list(f) for f in facts]}


FACT_LINKS = {  # the links that hold a fact (r, a, b) on its units: (source, target) by unit j of pu, k of au
    "recall": lambda j, k, a, b: (f"pu_{j}", f"pa_{b}"),  # the patients' pool: a under r recalls b
    "back": lambda j, k, a, b: (f"au_{k}", f"ag_{a}"),  # the agents' pool: b under r recalls a
    "wave_in": lambda j, k, a, b: (f"w{b}", f"wx{j}"),  # the comparator, from the patient's place
    "wave_out": lambda j, k, a, b: (f"wx{j}", f"wu{a}"),  # the comparator, onto the agent's climb
    "wave_self": lambda j, k, a, b: (f"w{a}", f"wh{j}"),  # its inhibition, from the agent's place
}


def fact_track(bench, x) -> dict[str, list[tuple]]:
    """Every link a fact could be held by, for `record`'s `track`: each unit's to each object, by kind."""
    out = {}
    for kind, link in FACT_LINKS.items():
        for j in range(x.UNITS):
            for q in range(x.OBJECTS):
                src, tgt = link(j, j, q, q)
                out[f"{src}>{tgt}"] = synapses_of(bench, src, [tgt])
    return out


def fact_graph(bench, x, facts, shown: dict, data: dict) -> dict:
    """For the card that draws the facts as a graph (objects as nodes, a fact as an arrow from agent to patient):
    each fact's units (the strongest learned from its pair, as L42's `wave_map`), the time it was shown, and its
    links' mean weights (mV) at the end of each phase, from `data["weights"]`, which is dropped."""
    weights = data.pop("weights")
    series = weights["series"]
    objects = range(x.OBJECTS)
    rels = [f"rel_{r}" for r in range(x.STORED)]
    of_pu = bench.weights([f"f_0_{q}" for q in objects] + rels, [f"pu_{j}" for j in range(x.UNITS)], plastic=True)
    of_au = bench.weights([f"f_1_{q}" for q in objects] + rels, [f"au_{j}" for j in range(x.UNITS)], plastic=True)
    out = []
    for r, a, b in facts:
        j = int(np.argmax(of_pu[a] + of_pu[x.OBJECTS + r]))
        k = int(np.argmax(of_au[b] + of_au[x.OBJECTS + r]))
        links = {kind: [round(v, 2) for v in series["{}>{}".format(*link(j, k, a, b))]]
                 for kind, link in FACT_LINKS.items()}
        out.append({"r": r, "a": a, "b": b, "unit": j, "agent_unit": k, "shown": shown.get((r, a, b)),
                    "links": links})
    return {"objects": sorted({q for _, a, b in facts for q in (a, b)}), "relations": x.STORED,
            "times": weights["times"], "facts": out}


def scenario_relations(seed: int, bin_ms: float) -> list[dict]:
    """L30: twelve facts of two relations, bound by conjunctions (relation x object), then asked with a relation;
    and the same with the relation and the object adding up instead (no conjunctions)."""
    e = _experiment("l30_lif_relations")
    out = []
    for condition in ("relations", "additive"):
        rng = np.random.default_rng((seed, 30))  # as the experiment draws the facts and the orders
        facts = e.draw(rng)
        c, net = e.net_of(condition)  # written with proto.lif.net: every population has a kind
        circuit = net.circuit(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for r, a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{r}", {"relation": 25.0, f"r{r}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        answer_of = {(f[0], role, f[1 + role]): f[2 - role] for f in facts for role in range(2)}
        asked = [(r, given, 0) for given in (0, 1, 2) for r in range(e.RELATIONS)] + [(0, 3, 1), (1, 3, 1)]
        for r, given, role in asked:
            ask = ("whom did", "who acted on")[role]
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{r}", {"relation": 25.0, f"r{r}": 25.0}, 200), ("rest", {}, 50),
                         (f"{e.ROLES[role]} o{given}", {e.ROLES[role]: 25.0, f"o{given}": 25.0}, 200), ("rest", {}, 100),
                         (f"r{r}: {ask} o{given}?", {e.ASKS[role]: 25.0}, 200), ("rest", {}, 200)]
        names = (["clear", "relation", *[f"r{r}" for r in range(e.RELATIONS)], "agent", "patient", *e.ASKS]
                 + [f"o{k}" for k in range(e.OBJECTS)] + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + ([f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.RELATIONS) for k in range(e.OBJECTS)]
                    if condition != "additive" else [])
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["binding"] = binding_of(bench, e, facts, conjunctions=condition != "additive")
        data["hide"] = [n for n in names if n.startswith("acj_")]  # in the card only, to keep the trace short
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition  # the blueprint card
        told = []
        for ph, (r, given, role) in zip([ph for ph in data["phases"] if ph["label"].endswith("?")], asked):
            want = answer_of.get((r, role, given))
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150, ph["end"]) for k in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"{ph['label']} {'nothing' if got is None else f'o{got}'} "
                        + ("(right)" if got == want else f"(wrong: {'nothing' if want is None else f'o{want}'})"))
        expect = ("twelve facts, each presented once: the relation held (rel), then its agent and patient ("
                  + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "). Each object acts on another under "
                  "r0 than under r1, so a question needs the relation. A conjunction (pcj_r_k: agent k under "
                  "relation r) fires only for its pair, and binds to the patient's item in pa. Then questions "
                  "with a relation; r2 was never stored and should get nothing. Answers: " + "; ".join(told))
        if condition != "relations":
            expect += ("; the lesion: no conjunctions, the agent's and the relation's items bind to pa apart and "
                       "add up; each relation binds to every patient, each agent to its two, and the answer can't "
                       "follow the relation")
        out.append({"name": "facts of two relations" + ("" if condition == "relations" else ", additive (lesion)"),
                    "group": "L30 relations", "summary": circuit.summary(), "inputs": names[:7 + e.OBJECTS + 2],
                    "expect": expect, **data})
    return out


def scenario_cross_chains(seed: int, bin_ms: float) -> list[dict]:
    """L31: L30's facts, then recalls chained across relations (the relation changed between steps); and the
    same with the relation never changed."""
    e = _experiment("l31_lif_cross_chains")
    e30 = e.l30
    out = []
    for condition in ("chains", "relation kept"):
        rng = np.random.default_rng((seed, 31))  # as the experiment draws the facts and the orders
        facts = e30.draw(rng)
        c, net = e.net_of(condition)  # written with proto.lif.net: every population has a kind
        circuit = net.circuit(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for r, a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{r}", {"relation": 25.0, f"r{r}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        shown = [("mixed 2", 0), ("alternating 3", 1), ("mixed there and back", 2), ("dead end", 3)]
        op_name = ("patient of", "agent of")
        asked = []
        for name, start in shown:
            steps = e.CHAINS[name]
            expected, _ = e.expected_of(facts, steps, start)
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{steps[0][1]}", {"relation": 25.0, f"r{steps[0][1]}": 25.0}, 200), ("rest", {}, 50),
                         (f"{e.ROLES[steps[0][0]]} o{start}", {e.ROLES[steps[0][0]]: 25.0, f"o{start}": 25.0}, 200),
                         ("rest", {}, 100)]
            for k, (op, r) in enumerate(steps):
                asked.append((name, k, op, r, expected[k]))
                q = f"r{r}: {op_name[op]}"
                schedule += [("clear res", {"clear_res": 25.0}, 100), ("rest", {}, 50), (q, {e.ASKS[op]: 25.0}, 100),
                             (f"{q}? take", {e.ASKS[op]: 25.0, "take": 25.0}, 100)]
                if k == len(steps) - 1:
                    continue
                nxt = steps[k + 1]
                copy = {("copy_agent", "copy_patient")[nxt[0]]: 25.0, ("clear_patient", "clear_agent")[nxt[0]]: 25.0}
                switch = condition != "relation kept"
                schedule += [("rest", {}, 100), (f"copy to the {e.ROLES[nxt[0]]}", copy, 200), ("rest", {}, 100),
                             ("clear relation" if switch else "(relation kept)", {"clear_rel": 25.0} if switch else {}, 100),
                             (f"relation r{nxt[1]}" if switch else "(relation kept)",
                              {"relation": 25.0, f"r{nxt[1]}": 25.0} if switch else {}, 200), ("rest", {}, 100)]
        names = (["clear", "relation", *[f"r{r}" for r in range(e.RELATIONS)], "agent", "patient", *e.ASKS,
                  "take", "clear_res", "copy_agent", "copy_patient", "clear_rel"]
                 + [f"o{k}" for k in range(e.OBJECTS)] + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.RELATIONS) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["binding"] = binding_of(bench, e30, facts)
        data["hide"] = [n for n in names if n.startswith(("acj_", "pcj_"))]
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition  # the blueprint card
        told = []
        for ph, (name, k, op, r, want) in zip([ph for ph in data["phases"] if ph["label"].endswith("? take")], asked):
            rates = [bench.rate(f"f_ans_{j}", ph["end"] - 150, ph["end"]) for j in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"{name} step {k + 1} (r{r}: {op_name[op]}): {'nothing' if got is None else f'o{got}'} "
                        + ("(right)" if got == want else f"(wrong: {'nothing' if want is None else f'o{want}'})"))
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then four "
                  "chains whose steps ask under relations of their own: \"patient of\" under r0 then r1 from o0; under "
                  "r0, r1, r0 from o1; \"patient of\" under r0 then \"agent of\" under r1 from o2 (not o2 back); "
                  "and \"patient of\" under r0 then under r2, never stored, from o3 (nothing). At each step the answer "
                  "is kept (res), copied into the role the next question gives, and the relation is cleared and "
                  "changed (clear_rel, then the next relation). Answers: " + "; ".join(told))
        if condition != "chains":
            expect += "; the lesion: the relation is never changed, so each later step is answered under the first relation"
        out.append({"name": "chains across relations" + ("" if condition == "chains" else ", relation kept (lesion)"),
                    "group": "L31 cross chains", "summary": circuit.summary(),
                    "inputs": names[:14 + e.OBJECTS], "expect": expect, **data})
    return out


def scenario_program(seed: int, bin_ms: float, gpu: bool = False, module: str = "l32_lif_program",
                     conditions: tuple = ("program", "no halt")) -> list[dict]:
    """L32: L30's facts, then programs of chains loaded once and run by the network on a clock that carries no
    content (the pointer, the program's buses, the commands they drive, the halt); and the same without the halt.
    With `module` "l35_lif_recruited_chains", L35's: the same programs on facts bound by units recruited by use."""
    x = _experiment(module)  # the experiment run: L32, or L35 (L32's circuit with recruited units)
    e = x.l32 if hasattr(x, "l32") else x
    e30 = e.l30
    shown = [("one step", 0), ("there and back", 1), ("alternating 3", 2), ("dead end", 3)]
    op_name = ("patient of", "agent of")
    out = []
    for condition in conditions:
        facts, phases, asked = x.phases_of(seed, pick=shown)
        c, net = x.net_of(condition)  # written with proto.lif.net: every population has a kind
        circuit = net.circuit(condition)
        pools = "pp_0" in {p.name for p in circuit.populations}  # L35's recruited units, not L30's conjunctions
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning, n_fact = [], False, 0
        for on, ms, learn, read in phases:  # the experiment's phases, labelled
            learning = learning if learn is None else learn
            if "s0" in on or any(f"s{k}" in on for k in range(e.SLOTS)):
                k = next(k for k in range(e.SLOTS) if f"s{k}" in on)
                op = next(o for o in range(2) if f"op{o}" in on)
                r = next(r for r in range(e.RELATIONS) if f"pr{r}" in on)
                label = f"load slot {k}: {op_name[op]} under r{r}"
            elif "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                label = "recruit"
            elif "given" in on:
                label = "given " + next(n for n in on if n.startswith("o"))
            elif "start" in on:
                label = "start (pointer on slot 0)"
            elif "clear_prog" in on:
                label = "clear, a new chain"
            elif on & set(e.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(e.TICKS)))
                if "t_take" in on:
                    label = "ask? take"
                elif on == {"t_ask"}:
                    label = "ask"
            elif "relation" in on and not on & set(e.TICKS):
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = f"store: {role} " + next(n for n in on if n.startswith("o")) + (", learn" if learning else "")
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            inputs = {name: 25.0 for name in on} | ({"learning": True} if learning else {})
            schedule.append((label, inputs, ms))
        names = (["clear", "clear_prog", "start", "given", *[f"s{k}" for k in range(e.SLOTS)], "op0", "op1",
                  *[f"pr{r}" for r in range(e.RELATIONS)], *e.TICKS, "agent", "patient"]
                 + [f"o{k}" for k in range(e.OBJECTS)]
                 + ["run", "halt", "halt_dead", "halt_end"] + [f"ptr_{q}" for q in range(e.SLOTS + 1)]
                 + ["pop_ans_0", "pop_ans_1"] + [f"prl_ans_{r}" for r in range(e.RELATIONS)]
                 + ["ask_pa", "ask_ag", "take", "clear_res", "copy_agent", "copy_patient", "clear_rel", "relation",
                    *[f"r{r}" for r in range(e.RELATIONS)]]
                 + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + ([f"{pool}_{j}" for pool in ("pp", "ap") for j in range(x.UNITS)] if pools else
                    [f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.RELATIONS) for k in range(e.OBJECTS)])
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        if not pools:  # the binding card draws L30's conjunctions
            data["binding"] = binding_of(bench, e30, facts)
            data["hide"] = [n for n in names if n.startswith(("acj_", "pcj_"))]
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition  # the blueprint card
        told, takes = [], [ph for ph in data["phases"] if ph["label"] == "ask? take"]
        for n, (name, start) in enumerate(asked):
            expected, _ = e.l31.expected_of(facts, e.PROGRAMS[name], start)
            got = []
            for ph in takes[n * e.CYCLES:(n + 1) * e.CYCLES]:
                t0, t1 = ph["end"] - 150, ph["end"]
                if max(bench.rate(ask, t0, t1) for ask in e.ASKS) <= 5:
                    got.append("-")
                    continue
                rates = [bench.rate(f"f_ans_{j}", t0, t1) for j in range(e.OBJECTS)]
                got.append(f"o{int(np.argmax(rates))}" if max(rates) > 5 else "nothing")
            want = ", ".join("nothing" if x is None else f"o{x}" for x in expected)
            told.append(f"{name} from o{start} (wanted {want}): " + ", ".join(got))
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then four "
                  "programs, each loaded once (a slot per step: its question and its relation), and run by the network "
                  "on four cycles of a clock that carries no content: the pointer (ptr) points at a slot, whose question "
                  "and relation (the buses pop_ans, prl_ans) drive the commands; the answer is kept (res) and copied "
                  "into the role the next question needs. The chain stops (halt shuts run) when no answer comes (the "
                  "dead end, at its step under r2) or when the slot pointed at is empty (the end). Per cycle, the answer "
                  "or - if nothing was asked: " + "; ".join(told))
        if pools:
            expect += (". The facts are bound by units recruited by use (L34's pools pp and ap): each pair takes the "
                       "first free unit when its fact is stored (recruit, then learning on)")
        if condition == "no halt":
            expect += ("; the lesion: no halt, so the dead end goes on from the object still held and answers its "
                       "third step")
        if condition == "no commitment":
            expect += "; the lesion: no commitment, so a unit taken is taken again"
        lesion = "" if condition in ("program", "recruited", "bound", "twice") else f", {condition} (lesion)"
        title, group = getattr(x, "VIEW", ("program on recruited units", "L35 recruited chains") if pools else
                               ("program in the network", "L32 program"))
        out.append({"name": title + lesion, "group": group, "summary": circuit.summary(),
                    "inputs": names[:14 + len(e.TICKS) + e.OBJECTS], "expect": expect, **data})
    return out


def scenario_bound_commitment(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L36: the same programs on units committed only while bound; and the same with no commitment."""
    return scenario_program(seed, bin_ms, gpu, "l36_lif_bound_commitment", ("bound", "no commitment"))


def scenario_repeated_facts(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L37: the same programs on facts stored twice, the residual recruiting nothing for a pair known; and the
    same without the residual's path from the units."""
    return scenario_program(seed, bin_ms, gpu, "l37_lif_repeated_facts", ("twice", "no residual"))


def scenario_path_search(seed: int, bin_ms: float, gpu: bool = False, module: str = "l39_lif_path_search",
                         conditions: tuple = ("search", "no copy")) -> list[dict]:
    """L39: L30's facts, then the network asked how A is related to C through some B, trying the four programs of
    two relations; three questions (two reached, one not); and the same with no copy, where the second step asks
    about A again. With `module` "l40_lif_recruited_search", L40's: the same search on recruited units."""
    x = _experiment(module)
    e = x.l39 if hasattr(x, "l39") else x
    out = []

    def pick(questions):  # two pairs reached by some program, one by none
        return ([n for n, q in enumerate(questions) if q[2]][:2] + [n for n, q in enumerate(questions) if not q[2]][:1])

    for condition in conditions:
        facts, phases, questions = x.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = x.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, read in phases:
            learning = learning if learn is None else learn
            if "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                label = "recruit"
            elif "bind" in on:
                label = "bind (learning on)"
            elif on & {"origin", "goal"}:
                label = next(n for n in on if n in ("origin", "goal")) + " " + next(n for n in on if n.startswith("o") and n != "origin")
            elif "start" in on:
                label = "start the search (pointer on r0 then r0)"
            elif "clear_prog" in on:
                label = "clear, a new question"
            elif on & set(e.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(e.TICKS)))
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                label = "store: " + next(n for n in on if n in e.ROLES) + " " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        names = (["clear", "clear_prog", "origin", "goal", "start", *e.TICKS] + [f"o{k}" for k in range(e.OBJECTS)]
                 + ["run", "found", "exhausted", "hit_sum", "hit_now"] + [f"pp_{q}" for q in range(e.TRIES)]
                 + [f"orig_{k}" for k in range(e.OBJECTS)] + [f"goal_{k}" for k in range(e.OBJECTS)]
                 + ["relation", "ask_pa", "take", "copy_agent", "clear_agent"] + [f"rel_{r}" for r in range(e.l30.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        per_try = 2650  # a try's phases, in ms (L39's cycle)
        for n, s in zip(asked, starts):
            a, cc, programs = questions[n]
            t1 = s + 250 + e.TRIES * per_try + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"pp_{p}", t1 - 100, t1) for p in range(len(e.PROGRAMS))]
            name = lambda p: "r{}r{}".format(*e.PROGRAMS[p])
            got = name(int(np.argmax(rates))) if found > 20 and max(rates) > 5 else "none"
            want = ", ".join(name(p) for p in sorted(programs)) or "none"
            told.append(f"o{a} ... o{cc}? (wanted {want}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then the "
                  "network asked how A is related to C through some B: A held as origin, C as the goal. On a clock "
                  "from outside, a pointer (pp) steps through the four programs of two relations; under each, A is "
                  "put back as agent, its patient asked under the first relation and kept (res), copied into the "
                  "agent's role, and asked under the second; a hit at the second step (the answer through the goal) "
                  "sets found, which stops the clock and keeps the program. Found: " + "; ".join(told))
        if x is not e:
            expect += (". The facts are bound by units recruited by use (L36's pools pu and au, the commitment only "
                       "while bound) instead of L30's conjunctions")
        if condition == "no copy":
            expect += "; the lesion: no copy, so the second step asks about A again and never reaches C"
        if condition == "no commitment":
            expect += "; the lesion: no commitment, so a unit taken is taken again"
        title, group = getattr(x, "VIEW", ("a path of two steps found by trying", "L39 path search"))
        out.append({"name": title + ("" if condition in ("search", "recruited") else f", {condition} (lesion)"),
                    "group": group, "summary": circuit.summary(),
                    "inputs": names[:5 + len(e.TICKS) + e.OBJECTS], "expect": expect, **data})
    return out


def scenario_recruited_search(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L40: L39's search on facts bound by recruited units; and the same with no commitment."""
    return scenario_path_search(seed, bin_ms, gpu, "l40_lif_recruited_search", ("recruited", "no commitment"))


def scenario_ordered_search(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L41: L30's facts stored while exploring, teaching L26's wave; then the network asked how A is related to C
    through some B, the first try following the pointers the wave from C set, then L39's four programs; three
    questions (two reached, one not); and the same with no teacher, where the wave learns nothing."""
    x = _experiment("l41_lif_ordered_search")
    out = []

    def pick(questions):  # two pairs reached by some program, one by none
        return ([n for n, q in enumerate(questions) if q[2]][:2] + [n for n, q in enumerate(questions) if not q[2]][:1])

    for condition in ("ordered", "no teacher"):
        facts, phases, questions = x.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = x.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, read in phases:
            learning = learning if learn is None else learn
            if on & {"origin", "goal"}:
                which = next(n for n in on if n in ("origin", "goal"))
                label = which + " " + next(n for n in on if n.startswith("o") and n != "origin")
                label += ": the wave starts" if which == "goal" else ""
            elif "start" in on:
                label = "start the search (the guided try)"
            elif "clear_prog" in on:
                label = "clear, a new question (the wave held off)"
            elif on & set(x.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(x.TICKS)))
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(x.ROLES):
                label = "store: " + next(n for n in on if n in x.ROLES) + " " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            elif on == {"explore"}:
                label = "rest, exploring" + (", learn" if learning else "")
            else:
                label = "rest" + (", the wave spreads" if ms == x.WAVE_MS else ", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        pairs = [(q, r) for q in range(x.OBJECTS) for r in range(x.STORED)]
        names = (["clear", "clear_prog", "explore", "origin", "goal", "start", *x.TICKS]
                 + [f"o{k}" for k in range(x.OBJECTS)]
                 + [f"w{q}" for q in range(x.OBJECTS)] + [f"wx{q}_{r}" for q, r in pairs]
                 + [f"wk{q}_{r}" for q, r in pairs] + [f"lead_{r}" for r in range(x.STORED)]
                 + [f"go_{r}" for r in range(x.STORED)]
                 + ["run", "found", "exhausted", "hit_sum", "hit_now"] + [f"pp_{q}" for q in range(x.TRIES)]
                 + [f"orig_{k}" for k in range(x.OBJECTS)] + [f"goal_{k}" for k in range(x.OBJECTS)]
                 + ["relation", "ask_pa", "take", "copy_agent", "clear_agent"] + [f"rel_{r}" for r in range(x.l30.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(x.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(x.OBJECTS)] + [f"res_{k}" for k in range(x.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        per_try = 2650  # a try's phases, in ms (L39's cycle)
        for n, s in zip(asked, starts):
            a, cc, programs = questions[n]
            t1 = s + 250 + x.TRIES * per_try + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"pp_{q}", t1 - 100, t1) for q in range(x.TRIES - 1)]
            name = lambda p: "r{}r{}".format(*x.PROGRAMS[p])
            place = int(np.argmax(rates)) if found > 20 and max(rates) > 5 else None
            got = "none" if place is None else "the guided try" if place == 0 else name(place - 1)
            want = ", ".join(name(p) for p in sorted(programs)) or "none"
            told.append(f"o{a} ... o{cc}? (wanted {want}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), stored while "
                  "exploring: each teaches L26's wave, its patient's place (w) binding to the comparator of the pair "
                  "(agent, relation) (wx). Then the network asked how A is related to C through some B: A held as "
                  "origin, C as the goal, which starts a wave backward through the facts; each object it reaches "
                  "holds a pointer (wk) to the relation one step closer to C. The first try follows the pointers at "
                  "the agent (lead, go); if it doesn't reach C, the pointer pp steps through L39's four programs. "
                  "Found: " + "; ".join(told))
        if condition == "no teacher":
            expect += "; the lesion: no teacher, so the wave learns nothing and the guided try writes no relation"
        title, group = x.VIEW
        out.append({"name": title + ("" if condition == "ordered" else f", {condition} (lesion)"),
                    "group": group, "summary": circuit.summary(),
                    "inputs": names[:6 + len(x.TICKS) + x.OBJECTS], "expect": expect, **data})
    return out



def scenario_recruited_wave(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L42: L41's ordered search on L36's recruited units, each fact's unit taught its comparator, climb and
    inhibition in three times of binding; three questions (two reached, one not); and the same with no teacher."""
    return _wave_scenes(_experiment("l42_lif_recruited_wave"), ("recruited wave", "no teacher"), seed, bin_ms, gpu)


def scenario_held_step(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L43: L42's, each step of the guided try held to its own agent; and the same with the relation held."""
    return _wave_scenes(_experiment("l43_lif_held_step"), ("held step", "relation held"), seed, bin_ms, gpu)


def scenario_held_registers(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L44: L43's, the patient's role emptied at each step and the origin and goal
    held; and the same with the patient held."""
    return _wave_scenes(_experiment("l44_lif_held_registers"), ("held registers", "patient held"), seed, bin_ms, gpu)


def scenario_amplified_steps(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L45: L44's, each step's unit relayed back onto itself while its question is on, outside the guided try;
    and the same with the loop lesioned."""
    return _wave_scenes(_experiment("l45_lif_amplified_steps"), ("amplified", "not amplified"), seed, bin_ms, gpu)


def _wave_scenes(x, conditions: tuple[str, str], seed: int, bin_ms: float, gpu: bool) -> list[dict]:
    """L42's to L45's scenes: the full circuit and one lesion."""
    out = []

    def pick(questions):  # two pairs reached by some program, one by none
        return ([n for n, q in enumerate(questions) if q[2]][:2] + [n for n, q in enumerate(questions) if not q[2]][:1])

    for condition in conditions:
        facts, phases, questions = x.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = x.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        shown, held, t = {}, {}, 0.0  # each fact's time shown: its relation's phase, completed by its store
        for on, ms, learn, read in phases:
            if "relation" in on:
                held = {"r": int(next(n for n in on if n.startswith("r") and n != "relation")[1:]), "t": t}
            for role in on & set(x.ROLES):
                held[role] = int(next(n for n in on if n.startswith("o") and n != "origin")[1:])
            if "store" in on and {"r", *x.ROLES} <= set(held):
                shown.setdefault((held["r"], held[x.ROLES[0]], held[x.ROLES[1]]), held["t"])
            t += ms
            learning = learning if learn is None else learn
            if on & {"origin", "goal"}:
                which = next(n for n in on if n in ("origin", "goal"))
                label = which + " " + next(n for n in on if n.startswith("o") and n != "origin")
                label += ": the wave starts" if which == "goal" else ""
            elif "start" in on:
                label = "start the search (the guided try)"
            elif "clear_prog" in on:
                label = "clear, a new question (the wave held off)"
            elif on & set(x.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(x.TICKS)))
            elif "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                label = "store: a unit recruited for the pair"
            elif "see_patient" in on:
                label = "bind 1: the patient's place to the comparator (learning on)"
            elif "see_agent" in on:
                label = "bind 2: the comparator to the agent's climb"
            elif "see_self" in on:
                label = "bind 3: the agent's place to the inhibition"
            elif "bind" in on:
                label = "the agent shown again (learning off)"
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(x.ROLES):
                label = "store: " + next(n for n in on if n in x.ROLES) + " " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            elif on == {"explore"}:
                label = "rest, exploring" + (", learn" if learning else "")
            else:
                label = "rest" + (", the wave spreads" if ms == x.l41.WAVE_MS else ", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        units = range(x.UNITS)
        names = (["clear", "clear_prog", "explore", "origin", "goal", "start", *x.TICKS]
                 + [f"o{k}" for k in range(x.OBJECTS)]
                 + ["wipe", "store", "bind", "teach", "teach_self", "see_patient", "see_agent", "see_self"]
                 + [f"w{q}" for q in range(x.OBJECTS)] + [f"wu{q}" for q in range(x.OBJECTS)]
                 + [f"wx{j}" for j in units] + [f"wh{j}" for j in units] + [f"wk{j}_0" for j in units]
                 + [f"pu_{j}" for j in units] + [f"pu_fresh{j}" for j in units] + [f"guide_{j}" for j in units]
                 + ([f"amp_{j}" for j in units] if x.VIEW[1] == "L45 amplified steps" else [])
                 + [f"lead_{r}" for r in range(x.STORED)] + [f"go_{r}" for r in range(x.STORED)]
                 + ["run", "found", "exhausted", "hit_sum", "hit_now"] + [f"pp_{q}" for q in range(x.TRIES)]
                 + [f"orig_{k}" for k in range(x.OBJECTS)] + [f"goal_{k}" for k in range(x.OBJECTS)]
                 + ["relation", "ask_pa", "take", "copy_agent", "clear_agent"] + [f"rel_{r}" for r in range(x.STORED)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(x.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(x.OBJECTS)] + [f"res_{k}" for k in range(x.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms, track=fact_track(bench, x), every=1e9)  # read per phase
        data["fact_graph"] = fact_graph(bench, x, facts, shown, data)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        per_try = 2650  # a try's phases, in ms (L39's cycle)
        for n, s in zip(asked, starts):
            a, cc, programs = questions[n]
            t1 = s + 250 + x.TRIES * per_try + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"pp_{q}", t1 - 100, t1) for q in range(x.TRIES - 1)]
            name = lambda p: "r{}r{}".format(*x.PROGRAMS[p])
            place = int(np.argmax(rates)) if found > 20 and max(rates) > 5 else None
            got = "none" if place is None else "the guided try" if place == 0 else name(place - 1)
            want = ", ".join(name(p) for p in sorted(programs)) or "none"
            told.append(f"o{a} ... o{cc}? (wanted {want}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), stored while "
                  "exploring, each on a unit recruited for it (pu, L36's pools). While the pair is bound, the unit's "
                  "fresh latch teaches, in three times, its comparator (wx) from the patient's place (w), the "
                  "comparator onto the agent's climb (wu), and its inhibition (wh) from the agent's place. Then the "
                  "network asked how A is related to C through some B: C as the goal starts a wave backward; a "
                  "comparator fires where its patient's place is lit and its agent's not yet, and sets its unit's "
                  "pointer (wk). The first try excites the units pointed at (guide), the unit of the agent held "
                  "writes its relation (lead, go); if it doesn't reach C, the pointer pp steps through L39's four "
                  "programs. Found: " + "; ".join(told))
        if condition == "no teacher":
            expect += "; the lesion: no teacher, so the wave learns nothing and the guided try writes no relation"
        elif condition == "held step":
            expect += ("; each step of the guided try is held to its own agent: T_clear_agent empties the latches go, "
                       "and the first step's relation is emptied before B is copied")
        elif condition == "relation held":
            expect += ("; the lesion: the first step's relation is held when B is copied, and B's unit for it, "
                       "though not pointed at, can write it again")
        elif condition == "held registers":
            expect += ("; L43's guided steps, and two registers held through the search: T_clear_agent empties the "
                       "patient's role before each step, and the origin and goal registers hold A and C more strongly "
                       "(self-excitation 0.7)")
        elif condition == "patient held":
            expect += ("; the lesion: the patient's role is emptied at each question only, and B, let through at "
                       "each take, can stay in it while it is the agent")
        elif condition == "amplified":
            expect += ("; L44's circuit, and each unit of the patients' pool relayed back onto itself (amp) while "
                       "the patient is asked (ask_pa), in the programs: the guided try's pointer (pp_0) shuts the loop, "
                       "which has its own through guide")
        elif condition == "not amplified":
            expect += "; the lesion: no loop, the unit fires from its pair alone in the programs, as in L44"
        title, group = x.VIEW
        out.append({"name": title + ("" if condition == conditions[0] else f", {condition} (lesion)"),
                    "group": group, "summary": circuit.summary(),
                    "inputs": names[:14 + len(x.TICKS) + x.OBJECTS], "expect": expect, **data})
    return out

def scenario_relation_search(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L38: L30's facts, then the network asked how two objects are related, trying the relations in turn until
    the answer is the goal; four questions (an r0 fact, an r1 fact, two unlinked pairs); and the same with no
    goal, where the first answer stops the search."""
    e = _experiment("l38_lif_relation_search")
    out = []
    def pick(questions):  # an r0 fact, an r1 fact, two unlinked pairs
        linked = [n for n, q in enumerate(questions) if q[2] is not None]
        return ([next(n for n in linked if questions[n][2] == 0), next(n for n in linked if questions[n][2] == 1)]
                + [n for n, q in enumerate(questions) if q[2] is None][:2])

    for condition in ("search", "no goal"):
        facts, phases, questions = e.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, read in phases:
            learning = learning if learn is None else learn
            if "goal" in on:
                label = "goal " + next(n for n in on if n.startswith("o"))
            elif "start" in on:
                label = "start the search (pointer on r0)"
            elif "clear_prog" in on:
                label = "clear, a new question"
            elif on & set(e.TICKS):
                label = next(iter(on))[2:]
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = (f"store: {role} " if learning or "patient" in on else f"{role} ") + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        names = (["clear", "clear_prog", "agent", "patient", "goal", "start", "relation", *e.TICKS]
                 + [f"o{k}" for k in range(e.OBJECTS)] + [f"r{r}" for r in range(e.RELATIONS)]
                 + ["run", "found", "exhausted", "hit_sum"] + [f"rp_{q}" for q in range(e.RELATIONS + 1)]
                 + [f"goal_{k}" for k in range(e.OBJECTS)] + ["ask_pa", "clear_rel"]
                 + [f"rel_{r}" for r in range(e.RELATIONS)] + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        for n, s in zip(asked, starts):
            a, b, want = questions[n]
            t1 = s + 200 + 50 + e.CYCLES * 1400 + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"rel_{r}", t1 - 200, t1) for r in range(e.RELATIONS)]
            got = f"r{int(np.argmax(rates))}" if found > 20 and max(rates) > 5 else "none"
            told.append(f"o{a} ... o{b}? (wanted {'none' if want is None else f'r{want}'}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then the "
                  "network asked how two objects are related: the first held as agent, the second as the goal. On a "
                  "clock from outside, a pointer (rp) steps through the relations; under each the relation register "
                  "is written and the patient asked, and a hit (the answer's item through the goal's) sets found, "
                  "which stops the clock and keeps the relation; the pointer's end sets exhausted. Found: " + "; ".join(told))
        if condition != "search":
            expect += "; the lesion: no goal, so the hit gates are open and the first answer stops the search"
        out.append({"name": "the relation found by trying" + ("" if condition == "search" else ", no goal (lesion)"),
                    "group": "L38 relation search", "summary": circuit.summary(),
                    "inputs": names[:7 + len(e.TICKS) + e.OBJECTS + e.RELATIONS], "expect": expect, **data})
    return out


def scenario_recruited_chains(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L35: L32's programs on facts bound by units recruited by use; and the same with no commitment."""
    return scenario_program(seed, bin_ms, gpu, "l35_lif_recruited_chains", ("recruited", "no commitment"))


def scenario_clock(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L33: L32's programs run on the network's own clock, a ring of phases (`phase_ring`) whose phases drive the
    pulses; and the same with the ring open (one cycle, then the clock stops). The run after `start` is shown as
    the phases the clock gave, read from its dominant phase."""
    e = _experiment("l33_lif_clock")
    shown = [("there and back", 1), ("alternating 3", 2), ("dead end", 3)]
    op_name = ("patient of", "agent of")
    out = []
    for condition in ("clock", "open ring"):
        facts, phases, asked = e.phases_of(seed, pick=shown)
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, chain in phases:
            learning = learning if learn is None else learn
            if any(f"s{k}" in on for k in range(e.SLOTS)):
                k = next(k for k in range(e.SLOTS) if f"s{k}" in on)
                op = next(o for o in range(2) if f"op{o}" in on)
                r = next(r for r in range(e.l32.RELATIONS) if f"pr{r}" in on)
                label = f"load slot {k}: {op_name[op]} under r{r}"
            elif "given" in on:
                label = "given " + next(n for n in on if n.startswith("o"))
            elif "start" in on:
                label = "start (the clock, run, the pointer on slot 0)"
            elif "clear_prog" in on:
                label = "clear, a new chain"
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = f"store: {role} " + next(n for n in on if n.startswith("o")) + (", learn" if learning else "")
            elif "clear" in on:
                label = "clear"
            else:
                label = "the network runs" if chain is None and ms > 1000 else "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        ring = [f"clk_{k}" for k in range(len(e.PHASES))]
        names = (["clear", "clear_prog", "given", *[f"s{k}" for k in range(e.SLOTS)], "op0", "op1",
                  *[f"pr{r}" for r in range(e.l32.RELATIONS)], "start", "agent", "patient"]
                 + [f"o{k}" for k in range(e.OBJECTS)] + ring + list(e.DRIVES)
                 + ["run", "halt", "halt_dead", "halt_end"] + [f"ptr_{q}" for q in range(e.SLOTS + 1)]
                 + ["pop_ans_0", "pop_ans_1"] + [f"prl_ans_{r}" for r in range(e.l32.RELATIONS)]
                 + ["ask_pa", "ask_ag", "take", "clear_res", "copy_agent", "copy_patient", "clear_rel", "relation",
                    *[f"r{r}" for r in range(e.l32.RELATIONS)]]
                 + [f"rel_{r}" for r in range(e.l32.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.l32.RELATIONS) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["binding"] = binding_of(bench, e.l30, facts)
        data["hide"] = [n for n in names if n.startswith(("acj_", "pcj_"))]
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        # the network's run, cut into the phases its clock gave
        split, told = [], []
        for ph in data["phases"]:
            if ph["label"] != "the network runs":
                split.append(ph)
                continue
            t0, t1 = ph["start"] - 200 + since, ph["end"] + since  # from start, which sets the first phase
            seq, _ = e.cycles_of(bench, t0, t1)
            cursor = ph["start"]
            for k, a, b in seq:
                a, b = max(a - since, cursor), min(b - since, ph["end"])
                if b <= a:
                    continue
                if a > cursor:
                    split.append({"label": "clock: silent", "start": cursor, "end": a, "inputs": []})
                split.append({"label": f"clock: {e.LABELS[k].split(' ', 1)[1]}", "start": a, "end": b, "inputs": []})
                cursor = b
            if cursor < ph["end"]:
                split.append({"label": "clock: silent", "start": cursor, "end": ph["end"], "inputs": []})
        data["phases"] = split
        runs = [(ph["start"] + since, ph["start"] + since + e.RUN_MS) for ph in data["phases"]
                if ph["label"].startswith("start")]
        result = e.measure(bench, (facts, asked, runs))
        for name, start, expected, got, res, ok in result["trace"][1]:
            want = ", ".join("nothing" if x is None else f"o{x}" for x in expected)
            told.append(f"{name} from o{start} (wanted {want}): "
                        + ", ".join("-" if g == "-" else "nothing" if g is None else f"o{g}" for g in got))
        expect = ("L32's programs, run on the network's own clock: a ring of fourteen phases (clk_0 to clk_13: a rest, "
                  "copy, a rest, clear the relation, the relation, a rest, clear, a rest, ask, ask and take, a rest, "
                  "next, a rest, settle), each holding by its own self-excitation until its depressing synapses run "
                  "down, then handing over to the next; the pulses t_* are read from the phases. start sets the first "
                  "phase; clear_prog stops the ring. Per cycle, the answer or - if nothing was asked: " + "; ".join(told))
        if condition != "clock":
            expect += ("; the lesion: the ring is open (the last phase doesn't carry the first on), so the clock runs "
                       "one cycle and stops: only the first step is asked")
        out.append({"name": "program on the network's clock" + ("" if condition == "clock" else ", open ring (lesion)"),
                    "group": "L33 clock", "summary": circuit.summary(),
                    "inputs": names[:8 + e.SLOTS + e.l32.RELATIONS + e.OBJECTS], "expect": expect, **data})
    return out


def scenario_recruited(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L34: L30's facts and then a third relation's, each pair (relation, object) taking a unit of a pool when it
    is first stored (`recruited_pool`), then eight questions; and the same with no commitment."""
    e = _experiment("l34_lif_recruited")
    out = []
    for condition in ("recruited", "no commitment"):
        facts, phases, questions = e.phases_of(seed)
        stored = 2 + 11 * len(facts)
        phases = phases[:stored + 8 * 8]  # the storing, then eight questions
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning, fact = [], False, 0
        for k, (on, ms, learn, read) in enumerate(phases):
            learning = learning if learn is None else learn
            if "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                r, a, b = facts[fact]
                label = f"recruit: r{r} o{a} on o{b}"
            elif learn is True:
                label = "bind (learning on)"
                fact += 1
            elif on & set(e.ASKS):
                label = f"ask {next(n for n in on if n in e.ASKS)}"
            elif "relation" in on:
                label = ("store" if k < stored else "ask") + ": relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = ("store: " if k < stored else "ask: ") + f"{role} " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        units = e.UNITS.get(condition, e.PAIRS)
        names = (["clear", "wipe", "store", *e.ROLES, *e.ASKS, "relation"] + [f"o{k}" for k in range(e.OBJECTS)]
                 + [f"r{r}" for r in range(e.RELATIONS)] + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + ["pp_new", "ap_new"] + [f"{pool}_{j}" for pool in ("pp", "ap") for j in range(units)]
                 + [f"{pool}_com{j}" for pool in ("pp", "ap") for j in range(units)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told = []
        for ph, n in zip([ph for ph in data["phases"] if ph["label"].split(" ")[0] == "ask" and ph["label"].count(" ") == 1
                          and ph["label"].split(" ")[1] in e.ASKS], [read for *_, read in phases if read is not None]):
            r, given, role, want, _ = questions[n]
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150 + since, ph["end"] + since) for k in range(e.OBJECTS)]
            got = f"o{int(np.argmax(rates))}" if max(rates) > 5 else "nothing"
            told.append(f"r{r} {e.ROLES[role]} o{given} (wanted {'nothing' if want is None else f'o{want}'}): {got}")
        expect = ("L30's twelve facts (r0, r1), then six of r2, each pair (relation, object) taking a unit of a pool "
                  "(pp for the agents, ap for the patients) when it is first stored: while store is on, the residual "
                  "(pp_new, ap_new) fires if no unit answers the pair, and recruits the first free unit, which is "
                  "committed (pp_com, ap_com) and, with learning on, binds to the pair; the associations learn from "
                  "the units. Then eight questions: " + "; ".join(told))
        if condition != "recruited":
            expect += "; the lesion: no commitment, so the first unit is recruited again for every pair"
        out.append({"name": "units recruited by use" + ("" if condition == "recruited" else ", no commitment (lesion)"),
                    "group": "L34 recruited", "summary": circuit.summary(),
                    "inputs": names[:6 + len(e.ASKS) + e.OBJECTS + e.RELATIONS], "expect": expect, **data})
    return out


def scenario_pulsed_register(seed: int, bin_ms: float) -> list[dict]:
    """L48: a register of four items held in facilitating synapses and read by a pulse every 400 ms, item A
    written, then B over it, then three pulses skipped; the lesion (no facilitation), and L44's register held by
    firing."""
    e = _experiment("l48_lif_pulsed_register")
    out = []
    for condition in ("facilitating", "no facilitation", "self-excitation"):
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        events, end, info = e.schedule((condition, seed))
        a, b = info["a"], info["b"]
        changes = sorted({t for t, _, _ in events} | {0.0, end})
        on, schedule, pending = set(), [], sorted(events)
        for t, t_next in zip(changes, changes[1:]):
            while pending and pending[0][0] <= t:
                _, name, state = pending.pop(0)
                (on.add if state else on.discard)(name)
            label = ("pulse" if "pulse" in on else f"write o{a}" if f"cue_{a}" in on else
                     f"write o{b}" if f"cue_{b}" in on else "gap" if t_next - t > e.PERIOD else "")
            schedule.append((label, {name: 25.0 for name in on}, t_next - t))
        names = ["pulse", *[f"cue_{k}" for k in range(e.ITEMS)], *[f"r_{k}" for k in range(e.ITEMS)], "r_inh"]
        bench = Bench(circuit, c, seed)
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        got = e.measure(bench, info)
        expect = (f"o{a} written, held over {e.HOLD_A} pulses, then o{b} written over it and held over {e.HOLD_B}, "
                  f"then {e.GAP} pulses skipped and {e.AFTER} more. Facilitating: silent between pulses, the item "
                  "written last fires at each pulse; no facilitation: nothing held; self-excitation: the item fires "
                  f"all along. Here: won A {got['won A']:.2f}, won B {got['won B']:.2f}, held after the gap "
                  f"{'yes' if got['after a gap'] else 'no'}, {got['between']:.0f} Hz between pulses")
        out.append({"name": "pulsed register" + {"facilitating": "", "no facilitation": ", no facilitation (lesion)",
                                                 "self-excitation": ", L44's held by firing"}[condition],
                    "group": "L48 pulsed register", "summary": circuit.summary(), "inputs": names[:1 + e.ITEMS],
                    "expect": expect, **data})
    return out


SCENARIOS = (scenario_and, scenario_latch, scenario_selector, scenario_register, scenario_gate, scenario_position,
             scenario_choose, scenario_walls, scenario_learned, scenario_learned_lesion, scenario_planner,
             scenario_planner_lesion, scenario_roles, scenario_facts,
             scenario_chains, scenario_relations, scenario_cross_chains,
             scenario_program, scenario_clock, scenario_recruited, scenario_recruited_chains,
             scenario_bound_commitment, scenario_repeated_facts, scenario_relation_search,
             scenario_path_search, scenario_recruited_search, scenario_ordered_search,
             scenario_recruited_wave, scenario_held_step, scenario_held_registers,
             scenario_amplified_steps, scenario_pulsed_register)
ON_GPU = (scenario_learned, scenario_learned_lesion, scenario_planner, scenario_planner_lesion,  # with --gpu
          scenario_clock, scenario_recruited, scenario_recruited_chains, scenario_bound_commitment,
          scenario_repeated_facts, scenario_relation_search, scenario_path_search,
          scenario_recruited_search, scenario_ordered_search, scenario_recruited_wave, scenario_held_step,
          scenario_held_registers, scenario_amplified_steps)


def _record(args) -> list[dict]:
    scenario, seed, bin_ms, gpu = args
    return scenario(seed, bin_ms, gpu=True) if gpu and scenario in ON_GPU else scenario(seed, bin_ms)


def write_page(data: dict, out: Path) -> None:
    from proto.lif.blueprint import assets

    style, script = assets()  # the blueprint card's component
    template = resources.files("proto.viewers").joinpath("motifs.html").read_text(encoding="utf-8")
    template = template.replace("/*BLUEPRINT_CSS*/", style).replace("/*BLUEPRINT_JS*/", script)
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", payload), encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--bin", type=float, default=10.0, help="ms per bin of the rates")
    parser.add_argument("--out", help="page to write (default under results/traces/)")
    parser.add_argument("--no-l25-lesion", action="store_true",
                        help="leave out L25's lesion, which explores 400 moves of its own")
    parser.add_argument("--no-l26-lesion", action="store_true",
                        help="leave out L26's lesion, which explores 400 moves of its own")
    parser.add_argument("--gpu", action="store_true",
                        help="run L25, L26 (which explore), L33 to L45 on the GPU (proto.lif.gpu; needs CuPy and CUDA)")
    parser.add_argument("--only", help="the scenarios to record, by name, comma-separated (e.g. planner,walls)")
    args = parser.parse_args(argv)
    scenarios = [s for s in SCENARIOS if not (args.no_l25_lesion and s is scenario_learned_lesion)
                 and not (args.no_l26_lesion and s is scenario_planner_lesion)]
    if args.only:
        scenarios = [s for s in scenarios if s.__name__.removeprefix("scenario_") in args.only.split(",")]
    out = Path(args.out or Path("results") / "traces" / f"motifs_s{args.seed}.html")
    began = time.perf_counter()
    print(f"Recording {', '.join(s.__name__.removeprefix('scenario_') for s in scenarios)}, in parallel...", flush=True)
    runs = [run for runs in parallel_map(_record, [(s, args.seed, args.bin, args.gpu) for s in scenarios]) for run in runs]
    write_page({"seed": args.seed, "runs": runs}, out)
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")


if __name__ == "__main__":
    main()
