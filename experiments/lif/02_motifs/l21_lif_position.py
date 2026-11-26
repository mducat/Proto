"""Experiment L21: a position register that updates itself from the moves, composed of motifs (§9.7, §2).

Experiment 23 held the place one is at in the rate model with a drive, moved by Python after each step, and
it held nothing. Here the register is a composition of the motifs of L19 and L20, on the grid of experiment
22 (six places, 2 by 3; four moves, up, down, left, right; 14 transitions), in the spiking core:

- the current place and the next place are two registers of one place out of six (self-excitation 0.65 mV,
  each with its own competition, 4 and 8 mV);
- each transition (place, move, place reached) is a node, an AND of the current place and the move
  (2 and 6 mV), that writes the place reached into the next register (24 mV);
- a copy gate writes the next place into the current register, through an AND of each next item and the
  gate (as in L20's register);
- a clear input inhibits the next register (15 mV) before each move, so that a move into a wall leaves it
  empty and the copy writes nothing.

The current place doesn't change while a move is on, so a move can't be taken twice: the two phases, a
move then a copy, are given from outside in a fixed order, as a clock. Nothing reads the network between
steps. A move into a wall has no node: nothing is written, and the place stays.

Each seed starts at a random place (set for 200 ms through its "here" input, then 300 ms of rest) and takes 8
random moves, walls included. A step: the clear for 100 ms, 50 ms of rest, the move for 200 ms, 200 ms of rest,
the copy gate for 200 ms, 300 ms of rest. The register is read in the last 150 ms of each step: the place held is the item firing most, if above
5 Hz.

  register              as above
  no clear              the lesion of the clear's projections
  one phase             the lesion of the next register: the nodes write the current register directly
  no copy gate          the lesion of the copy gate's projections onto the copy ANDs
  no competition        the lesion of the inhibition onto the items of both registers
  no self-excitation    the lesion of the items' self-excitation in both registers

Measures:
  path      share of steps after which the place held is the one the moves lead to from the start
  step      share of steps whose place held after is where the move leads from the place held before (each step
            judged on its own, so that one error doesn't count again at every later step)
  lost      share of steps after which no place is held
  walls     step, over moves into a wall
  held      rate of the item held, when right on the path
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l21_lif_position.py
"""

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, position_register, source
from proto.report import mean_se

SEEDS = range(20)
ROWS, COLS = 2, 3
PLACES = ROWS * COLS
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
STEPS = 8
TRANSITIONS = [(p, m, (p // COLS + dr) * COLS + p % COLS + dc) for p in range(PLACES)
               for m, (dr, dc) in enumerate(MOVES) if 0 <= p // COLS + dr < ROWS and 0 <= p % COLS + dc < COLS]
CONDITIONS = {  # name: (changes to the register, lesioned projections)
    "register": ({}, ()),
    "no clear": ({"clear": None}, ()),
    "one phase": ({"two_phase": False}, ()),
    "no copy gate": ({}, tuple(f"pos_copy_{q}_from_copy" for q in range(PLACES))),
    "no competition": ({"w_ie": 0.0}, ()),
    "no self-excitation": ({"w_self": 0.0}, ()),
}
KEYS = ("path", "step", "lost", "walls", "held")


def reached(place: int, move: int) -> int:
    return next((q for p, m, q in TRANSITIONS if p == place and m == move), place)


def run(args) -> dict:
    changes, lesions, seed = args
    rng = np.random.default_rng((seed, 21))
    start = int(rng.integers(PLACES))
    moves = [int(m) for m in rng.integers(len(MOVES), size=STEPS)]
    c = LIFConfig()
    circuit = source(c, "copy") + source(c, "clear")
    for k in range(len(MOVES)):
        circuit = circuit + source(c, f"m{k}")
    for q in range(PLACES):
        circuit = circuit + source(c, f"h{q}")
    circuit = circuit + position_register(c, "pos", PLACES, [f"m{k}" for k in range(len(MOVES))],
                                          [f"h{q}" for q in range(PLACES)], "copy", TRANSITIONS,
                                          **({"clear": "clear"} | changes))
    if lesions:
        circuit = circuit.without(*lesions)
    bench = Bench(circuit, c, seed=seed)
    bench.set(f"h{start}", True)
    bench.run(200)
    bench.set(f"h{start}", False)
    bench.run(300)
    out = {k: [] for k in KEYS}
    place, before = start, start
    for move in moves:
        bench.set("clear", True)
        bench.run(100)
        bench.set("clear", False)
        bench.run(50)
        bench.set(f"m{move}", True)
        bench.run(200)
        bench.set(f"m{move}", False)
        bench.run(200)
        bench.set("copy", True)
        bench.run(200)
        bench.set("copy", False)
        bench.run(300)
        place = reached(place, move)
        t = bench.t
        rates = [bench.rate(f"pos_{q}", t - 150, t) for q in range(PLACES)]
        held = int(np.argmax(rates)) if max(rates) > 5 else None
        out["path"].append(held == place)
        out["lost"].append(held is None)
        if before is not None:
            right = held == reached(before, move)
            out["step"].append(right)
            if reached(before, move) == before:
                out["walls"].append(right)
        before = held
        if held == place:
            out["held"].append(rates[place])
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STEPS} random moves each on a grid of {ROWS} by {COLS}.\n")
    print(f"  {'condition':<22}" + "".join(f"{k:>14}" for k in KEYS))
    for name, (changes, lesions) in CONDITIONS.items():
        rows = parallel_map(run, [(changes, lesions, s) for s in SEEDS])
        print(f"  {name:<22}" + "".join(f"{mean_se([r[k] for r in rows], 2 if k != 'held' else 1):>14}" for k in KEYS),
              flush=True)


if __name__ == "__main__":
    main()
