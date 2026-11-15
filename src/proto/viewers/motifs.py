"""Record the motifs of the spiking core (experiments L19 to L24) on one seed and write a page to inspect them.

Each scenario is one motif run as its experiment runs it, with its main condition and a lesion: the AND's
truth table, the latch's phases, the selector's trials, the register's writes, the gate by disinhibition against
the AND it replaces, the position register's walk on the grid (with ANDs and with gates),
the walk toward a goal of the move chooser, and its walk around walls guided by a wave (L24). For each, the page shows the rate of every population over time (in bins of `--bin` ms),
the phases (which inputs were on), and what the motif was supposed to do. For the walk, it also shows the
place held after each step against the place expected.

Run from the project root (in PowerShell, for Cython):

    .venv\\Scripts\\python -m proto.viewers.motifs --seed 0

and open the page it writes (in results/traces/).
"""

import argparse
import json
import time
from importlib import resources
from pathlib import Path

import brian2 as b2
import numpy as np

from .. import parallel_map
from ..lif import LIFConfig
from ..lif.motifs import Bench, and_gate, gated, latch, move_chooser, position_register, value_field, wave_pointers, register, selector, source

ROWS, COLS = 2, 3
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))
MOVE_NAMES = ("up", "down", "left", "right")
TRANSITIONS = [(p, m, (p // COLS + dr) * COLS + p % COLS + dc) for p in range(ROWS * COLS)
               for m, (dr, dc) in enumerate(MOVES) if 0 <= p // COLS + dr < ROWS and 0 <= p % COLS + dc < COLS]


def record(bench: Bench, populations: list[str], schedule: list[tuple[str, dict, float]], bin_ms: float) -> dict:
    """Run a schedule of (label, inputs on with their drive, duration) and bin every population's spikes."""
    phases = []
    on: set[str] = set()
    for label, inputs, duration in schedule:
        for name in on - set(inputs):
            bench.set(name, False)
        for name, drive in inputs.items():
            bench.set(name, True, drive)
        on = set(inputs)
        start = bench.t
        bench.run(duration)
        phases.append({"label": label, "start": start, "end": bench.t, "inputs": sorted(inputs)})
    end = bench.t
    edges = np.arange(0.0, end + bin_ms, bin_ms)
    rates = {}
    for name in populations:
        times = bench.spike_times(name)
        counts, _ = np.histogram(times, edges)
        rates[name] = np.round(counts / bench.sizes[name] / (bin_ms / 1000.0), 1).tolist()
    return {"bin": bin_ms, "end": end, "phases": phases, "rates": rates}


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


SCENARIOS = (scenario_and, scenario_latch, scenario_selector, scenario_register, scenario_gate, scenario_position,
             scenario_choose, scenario_walls)


def _record(args) -> list[dict]:
    scenario, seed, bin_ms = args
    return scenario(seed, bin_ms)


def write_page(data: dict, out: Path) -> None:
    template = resources.files("proto.viewers").joinpath("motifs.html").read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", payload), encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--bin", type=float, default=10.0, help="ms per bin of the rates")
    parser.add_argument("--out", help="page to write (default under results/traces/)")
    args = parser.parse_args(argv)
    out = Path(args.out or Path("results") / "traces" / f"motifs_s{args.seed}.html")
    began = time.perf_counter()
    print(f"Recording {', '.join(s.__name__.removeprefix('scenario_') for s in SCENARIOS)}, in parallel...", flush=True)
    runs = [run for runs in parallel_map(_record, [(s, args.seed, args.bin) for s in SCENARIOS]) for run in runs]
    write_page({"seed": args.seed, "runs": runs}, out)
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")


if __name__ == "__main__":
    main()
