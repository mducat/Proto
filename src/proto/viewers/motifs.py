"""Record the motifs of the spiking core (experiments L19 to L22) on one seed and write a page to inspect them.

Each scenario is one motif run as its experiment runs it, with its main condition and a lesion: the AND's
truth table, the latch's phases, the selector's trials, the register's writes, the gate by disinhibition against
the AND it replaces, and the position register's walk on the grid (with ANDs and with gates). For each, the page shows the rate of every population over time (in bins of `--bin` ms),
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

from ..lif import LIFConfig
from ..lif.motifs import Bench, and_gate, gated, latch, position_register, register, selector, source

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
        times = np.asarray(bench.objects[f"{name}_spikes"].t / b2.ms)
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


SCENARIOS = (scenario_and, scenario_latch, scenario_selector, scenario_register, scenario_gate, scenario_position)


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
    runs = []
    for scenario in SCENARIOS:
        print(f"Recording {scenario.__name__.removeprefix('scenario_')}...", flush=True)
        runs += scenario(args.seed, args.bin)
    write_page({"seed": args.seed, "runs": runs}, out)
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")


if __name__ == "__main__":
    main()
