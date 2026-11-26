"""Experiment L23: choosing the move toward a goal, from motifs (§9.7, §2): the value of each place given (A), then built (B).

The position register of L21 (with the gates of L22) follows moves given from outside. Here the network
chooses them: the planner of experiment 22, built from motifs, on a grid of 3 by 3 (nine places, four moves,
24 transitions).

- A **value field**: one population per place, faster the closer the place is to the goal.
  A. Given: driven from outside, 32, 29, 26, 23, 20 mV at distances 0 to 4 (about 72, 62, 51, 40, 29 Hz).
  B. Built (`motifs.value_field`): each place held near threshold by a tonic drive (14 mV), the goal's place
     excited by a goal input (14 mV), and each place excited by the places it leads to (1.3 mV, divided by its
     number of neighbours over 3): the goal's activity spreads backward along the transitions, falling with
     the distance. Only the goal is given, as an input on at its place.
- A **preview node** per transition (place, move, place reached): a gate by disinhibition (L22) through
  which the value of the place reached passes, released only by the current place held in the register.
  From where one is, each move's node fires at the value of where it leads.
- A **selector** (L20) of the four moves, each excited by its preview nodes: the most valuable move wins.
  A fifth candidate, **stay**, is excited by the value of the current place itself (a preview node per
  place, released by it): at the goal no move leads anywhere better, stay wins and nothing moves.
- A **go gate** per move, a gate released by the clock's go input, passes the chosen move to the position
  register only while the clock says to move.
- The **position register** of L21 with gates (L22; relay 7 mV), no clear: the move writes the place reached
  into the next register, and the copy gate writes it into the current one. The go gates' hold is 18 mV, so
  that a move chosen strongly near the goal doesn't leak through them outside the go phase.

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
  B: field built          as above, the field built in the network
  B: no spread            the lesion of the spread between places: only the goal's place stands out
  B: not normalised       the spread not divided by the number of neighbours

Measures:
  reached     share of walks whose place held is the goal after some step
  steps       steps to the goal over the shortest distance, over walks that reached it
  toward      share of steps before the goal is reached whose move, judged from the place held before,
              goes one place closer to the goal
  step        share of steps whose place held after is where the chosen move leads from the place held before
              (the register's work), the move being the selector's output firing most in the go phase
  lost        share of steps after which no place is held
  stays       share of the steps after the goal is reached whose place held is still the goal
  field       share of places from which the most valuable option (a neighbour, or the place itself, at the
              rates of the field in the 300 ms before the first step) is one place closer to the goal, or at
              the goal the goal itself
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l23_lif_choose.py
"""

import os

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, move_chooser, position_register, source, value_field
from proto.report import mean_se

SEEDS = range(int(os.environ.get("L23_SEEDS", 20)))
ROWS, COLS = 3, 3
PLACES = ROWS * COLS
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
STEPS = 8
TRANSITIONS = [(p, m, (p // COLS + dr) * COLS + p % COLS + dc) for p in range(PLACES)
               for m, (dr, dc) in enumerate(MOVES) if 0 <= p // COLS + dr < ROWS and 0 <= p % COLS + dc < COLS]
FIELD = (32.0, 29.0, 26.0, 23.0, 20.0)  # mV by distance to the goal
REGISTER = {"clear": None, "disinhibit": True, "w_relay": 7.0}
CONDITIONS = {  # name: (changes to the chooser, changes to the field built, lesions, field)
    "chooser": ({}, {}, (), "given"),
    "flat field": ({}, {}, (), "flat"),
    "no stay": ({"stay": False}, {}, (), "given"),
    "no hold": ({}, {}, ("held",), "given"),
    "no competition": ({"w_ie": 0.0}, {}, (), "given"),
}
CHOOSER = {"w_go_hold": 18.0}  # the chooser's settings, in every condition
CONDITIONS_B = {
    "field built": ({}, {}, (), "built"),
    "no spread": ({}, {}, ("spread",), "built"),
    "not normalised": ({}, {"normalise": False}, (), "built"),
}
KEYS = ("reached", "steps", "toward", "step", "lost", "stays", "field")


def distance(a: int, b: int) -> int:
    return abs(a // COLS - b // COLS) + abs(a % COLS - b % COLS)


def reached(place: int, move: int) -> int:
    return next((q for p, m, q in TRANSITIONS if p == place and m == move), place)


def build(changes: dict, lesions: tuple[str, ...], field: str = "given", field_changes: dict | None = None):
    c = LIFConfig()
    circuit = source(c, "copy") + source(c, "go")
    for q in range(PLACES):
        circuit = circuit + source(c, f"h{q}")
        circuit = circuit + (source(c, f"g{q}") if field == "built" else source(c, f"f{q}"))
    if field == "built":
        circuit = circuit + value_field(c, "f", [f"g{q}" for q in range(PLACES)], TRANSITIONS, **(field_changes or {}))
    circuit = circuit + position_register(c, "pos", PLACES, [f"ch_go_{k}" for k in range(len(MOVES))],
                                          [f"h{q}" for q in range(PLACES)], "copy", TRANSITIONS, **REGISTER)
    circuit = circuit + move_chooser(c, "ch", [f"pos_{q}" for q in range(PLACES)], [f"f{q}" for q in range(PLACES)],
                                     TRANSITIONS, len(MOVES), "go", **(CHOOSER | changes))
    names = []
    for lesion in lesions:
        if lesion == "held":
            names += [f"ch_v{p}_{m}_held" for p, m, _ in TRANSITIONS]
            if changes.get("stay", True):
                names += [f"ch_v{p}_stay_held" for p in range(PLACES)]
        elif lesion == "spread":
            names += [f"f{p}_from_{r}" for p, _, r in TRANSITIONS]
        else:
            names.append(lesion)
    if names:
        circuit = circuit.without(*names)
    return c, circuit


def field_right(values: list[float], goal: int) -> float:
    """Share of places from which the most valuable option (a neighbour, or the place itself) is one step
    closer to the goal, or, at the goal, the goal itself."""
    right = []
    for q in range(PLACES):
        best = max([(values[r], r) for p, _, r in TRANSITIONS if p == q] + [(values[q], q)])[1]
        right.append(best == goal if q == goal else distance(best, goal) < distance(q, goal))
    return float(np.mean(right))


def run(args) -> dict:
    changes, field_changes, lesions, field, seed = args
    rng = np.random.default_rng((seed, 23))
    start = int(rng.integers(PLACES))
    goal = int(rng.choice([q for q in range(PLACES) if distance(start, q) >= 2]))
    c, circuit = build(changes, lesions, field, field_changes)
    bench = Bench(circuit, c, seed=seed)
    if field == "built":
        bench.set(f"g{goal}", True)
    else:
        for q in range(PLACES):
            bench.set(f"f{q}", True, FIELD[2] if field == "flat" else FIELD[distance(q, goal)])
    bench.set(f"h{start}", True)
    bench.run(200)
    bench.set(f"h{start}", False)
    bench.run(500)
    values = [bench.rate(f"f{q}", bench.t - 300, bench.t) for q in range(PLACES)]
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
    result["field"] = field_right(values, goal)
    result["reached"] = float(arrived is not None)
    result["steps"] = arrived / distance(start, goal) if arrived else np.nan
    result["trace"] = (start, goal, trace)
    return result


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STEPS} steps each on a grid of {ROWS} by {COLS}.")
    parts = (("A. The field given from outside", CONDITIONS), ("B. The field built in the network", CONDITIONS_B))
    if os.environ.get("L23_PART") in ("A", "B"):
        parts = parts[:1] if os.environ["L23_PART"] == "A" else parts[1:]
    for title, conditions in parts:
        print(f"\n{title}")
        print(f"  {'condition':<18}" + "".join(f"{k:>14}" for k in KEYS))
        for name, (changes, field_changes, lesions, field) in conditions.items():
            rows = parallel_map(run, [(changes, field_changes, lesions, field, s) for s in SEEDS])
            print(f"  {name:<18}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)
            if os.environ.get("L23_TRACE"):
                for r in rows:
                    print("    ", r["trace"])


if __name__ == "__main__":
    main()
