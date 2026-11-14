"""Experiment L23: choosing the move toward a goal, from motifs (§9.7, §2), with a value field given from outside.

The position register of L21 (with the gates of L22) follows moves given from outside. Here the network
chooses them: the planner of experiment 22, built from motifs, on a grid of 3 by 3 (nine places, four moves,
24 transitions).

- A **value field**: one population per place, driven from outside, faster the closer the place is to the
  goal (32, 29, 26, 23, 20 mV at distances 0 to 4: about 72, 62, 51, 40 and 29 Hz). In this part (A) the field
  is given; building it in the network from the goal is part B, later.
- A **preview node** per transition (place, move, place reached): a gate by disinhibition (L22) through
  which the value of the place reached passes, released only by the current place held in the register.
  From where one is, each move's node fires at the value of where it leads.
- A **selector** (L20) of the four moves, each excited by its preview nodes: the most valuable move wins.
  A fifth candidate, **stay**, is excited by the value of the current place itself (a preview node per
  place, released by it): at the goal no move leads anywhere better, stay wins and nothing moves.
- A **go gate** per move, a gate released by the clock's go input, passes the chosen move to the position
  register only while the clock says to move.
- The **position register** of L21 with gates (L22), no clear: the move writes the place reached into the
  next register, and the copy gate writes it into the current one.

The clock gives the phases: go (200 ms), rest (200 ms), copy (200 ms), rest (300 ms, in which the selector
settles on the next move). Nothing in Python reads the network between steps.

Each seed starts at a random place, with a random goal at least 2 moves away (Manhattan distance), set for
200 ms through its "here" input then 500 ms of rest, and takes 8 steps.

  chooser               as above
  flat field            every place at the same value (26 mV): the choice no longer knows the goal
  no stay               the selector without its stay candidate
  no hold               the lesion of the preview nodes' holds: every node passes its value, wherever one is,
                        and each move sums the values of all its targets
  no competition        the lesion of the selector's inhibition: every move with value goes at once

Measures:
  reached     share of walks whose place held is the goal after some step
  steps       steps to the goal over the shortest distance, over walks that reached it
  toward      share of steps before the goal is reached whose move, judged from the place held before,
              goes one place closer to the goal
  step        share of steps whose place held after is where the chosen move leads from the place held before
              (the register's work), the move being the selector's output firing most in the go phase
  lost        share of steps after which no place is held
  stays       share of the steps after the goal is reached whose place held is still the goal
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l23_lif_choose.py
"""

import os

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, move_chooser, position_register, source
from proto.report import mean_se

SEEDS = range(int(os.environ.get("L23_SEEDS", 20)))
ROWS, COLS = 3, 3
PLACES = ROWS * COLS
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
STEPS = 8
TRANSITIONS = [(p, m, (p // COLS + dr) * COLS + p % COLS + dc) for p in range(PLACES)
               for m, (dr, dc) in enumerate(MOVES) if 0 <= p // COLS + dr < ROWS and 0 <= p % COLS + dc < COLS]
FIELD = (32.0, 29.0, 26.0, 23.0, 20.0)  # mV by distance to the goal
REGISTER = {"clear": None, "disinhibit": True, "w_relay": 6.0}
CONDITIONS = {  # name: (changes to the chooser, lesions, flat field)
    "chooser": ({}, (), False),
    "flat field": ({}, (), True),
    "no stay": ({"stay": False}, (), False),
    "no hold": ({}, ("held",), False),
    "no competition": ({"w_ie": 0.0}, (), False),
}
KEYS = ("reached", "steps", "toward", "step", "lost", "stays")


def distance(a: int, b: int) -> int:
    return abs(a // COLS - b // COLS) + abs(a % COLS - b % COLS)


def reached(place: int, move: int) -> int:
    return next((q for p, m, q in TRANSITIONS if p == place and m == move), place)


def build(changes: dict, lesions: tuple[str, ...]):
    c = LIFConfig()
    circuit = source(c, "copy") + source(c, "go")
    for q in range(PLACES):
        circuit = circuit + source(c, f"h{q}") + source(c, f"f{q}")
    circuit = circuit + position_register(c, "pos", PLACES, [f"ch_go_{k}" for k in range(len(MOVES))],
                                          [f"h{q}" for q in range(PLACES)], "copy", TRANSITIONS, **REGISTER)
    circuit = circuit + move_chooser(c, "ch", [f"pos_{q}" for q in range(PLACES)], [f"f{q}" for q in range(PLACES)],
                                     TRANSITIONS, len(MOVES), "go", **changes)
    names = []
    for lesion in lesions:
        if lesion == "held":
            names += [f"ch_v{p}_{m}_held" for p, m, _ in TRANSITIONS]
            if changes.get("stay", True):
                names += [f"ch_v{p}_stay_held" for p in range(PLACES)]
        else:
            names.append(lesion)
    if names:
        circuit = circuit.without(*names)
    return c, circuit


def run(args) -> dict:
    changes, lesions, flat, seed = args
    rng = np.random.default_rng((seed, 23))
    start = int(rng.integers(PLACES))
    goal = int(rng.choice([q for q in range(PLACES) if distance(start, q) >= 2]))
    c, circuit = build(changes, lesions)
    bench = Bench(circuit, c, seed=seed)
    for q in range(PLACES):
        bench.set(f"f{q}", True, FIELD[2] if flat else FIELD[distance(q, goal)])
    bench.set(f"h{start}", True)
    bench.run(200)
    bench.set(f"h{start}", False)
    bench.run(500)
    out = {k: [] for k in ("toward", "step", "lost", "stays")}
    before, arrived, trace = start, None, []
    for step in range(STEPS):
        bench.set("go", True)
        t0 = bench.t
        bench.run(200)
        bench.set("go", False)
        rates = [bench.rate(f"ch_go_{k}", t0 + 50, t0 + 200) for k in range(len(MOVES))]
        move = int(np.argmax(rates)) if max(rates) > 5 else None
        bench.run(200)
        bench.set("copy", True)
        bench.run(200)
        bench.set("copy", False)
        bench.run(300)
        t = bench.t
        held_rates = [bench.rate(f"pos_{q}", t - 150, t) for q in range(PLACES)]
        held = int(np.argmax(held_rates)) if max(held_rates) > 5 else None
        out["lost"].append(held is None)
        if before is not None and arrived is None:
            out["toward"].append(move is not None and distance(reached(before, move), goal) < distance(before, goal))
        if before is not None:
            out["step"].append(held == (before if move is None else reached(before, move)))
        if arrived is not None:
            out["stays"].append(held == goal)
        trace.append((move, held))
        if held == goal and arrived is None:
            arrived = step + 1
        before = held
    result = {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
    result["reached"] = float(arrived is not None)
    result["steps"] = arrived / distance(start, goal) if arrived else np.nan
    result["trace"] = (start, goal, trace)
    return result


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STEPS} steps each on a grid of {ROWS} by {COLS}, field given from outside.\n")
    print(f"  {'condition':<18}" + "".join(f"{k:>14}" for k in KEYS))
    for name, (changes, lesions, flat) in CONDITIONS.items():
        rows = parallel_map(run, [(changes, lesions, flat, s) for s in SEEDS])
        print(f"  {name:<18}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)
        if os.environ.get("L23_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
