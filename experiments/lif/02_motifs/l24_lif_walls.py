"""Experiment L24: walls and a larger grid, with a wave from the goal (§9.7, §2).

The planner of L23 chose moves from a value per place spread backward from the goal. On a grid of 3 by 3 it
reached every goal; but its value falls geometrically with the distance, and on a larger grid far places
are alike. Here the grid is 5 by 5 (25 places, 4 moves), with walls: a wall between columns 1 and 2 on rows 0
to 3 (a gap on row 4), and one between rows 2 and 3 on columns 2 and 3. Shortest paths run up to 14 moves,
and many go around a wall.

- **A wave from the goal** (`motifs.wave_pointers`). Each place is a latch, set by the goal input at its
  place, and by the places it leads to (slow synapses, 0.25 mV): the goal's latch turns on, then its
  neighbours', and so on, a wave that spreads backward along the transitions that exist, without fading.
  Each transition has a comparator, excited by the place reached (12 mV) and inhibited by the place (30 mV),
  that fires only between the wave reaching the one and the other: when the move leads one step closer. It
  sets a pointer (20 mV), a latch of 40 neurons (recurrence 0.7 mV, its own inhibition 4 and 12 mV) that
  holds after the wave has passed.
- **The chooser of L23** (`motifs.move_chooser`) reads the pointers in place of the values: a preview node per
  transition passes its pointer while the place held releases it, through depressing synapses (use 0.3,
  recovery 300 ms, 120 mV), since a pointer holds at anything from 36 to 181 Hz; its input to the selector
  is 12 mV. The stay candidate reads the goal input at the place held (one is at the goal, 10 mV). The go
  gates' hold is 18 mV.
- **The position register** of L21 with gates (relay 7 mV), no clear.

The goal input stays on for the whole walk. The start is set for 200 ms through its "here" input, then the
wave is given 1.2 s; then 16 steps of the clock of L23: go (200 ms), rest (200 ms), copy (200 ms), rest
(300 ms). Each seed draws a start and a goal at least 4 moves apart.

  wave                  as above
  spread field          L23's value field (`motifs.value_field`) in place of the wave and its pointers
  no wave               the lesion of the projections between places: only the goal's neighbours are reached
  no comparison         the lesion of the comparators' inhibition by the place: a pointer is set both ways
  no pointer hold       the lesion of the pointers' recurrence: they fade once the wave has passed

Measures (distances are shortest paths around the walls):
  reached     share of walks whose place held is the goal after some step
  steps       steps to the goal over the shortest distance, over walks that reached it
  toward      share of steps before the goal is reached whose move, judged from the place held before,
              goes one place closer to the goal
  step        share of steps whose place held after is where the chosen move leads from the place held before
  lost        share of steps after which no place is held
  stays       share of the steps after the goal is reached whose place held is still the goal
  guide       share of places from which the guide is right, in the 300 ms before the first step: the pointers
              that hold (above 10 Hz) all lead one place closer and at least one does, and none holds at the
              goal; for the spread field, the most valuable option (a neighbour or the place itself) is one
              place closer, or at the goal the goal
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l24_lif_walls.py
"""

import os
from collections import deque

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, move_chooser, position_register, source, value_field, wave_pointers
from proto.report import mean_se

SEEDS = range(int(os.environ.get("L24_SEEDS", 20)))
SIZE = 5
PLACES = SIZE * SIZE
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
WALLS = [(1, 2), (6, 7), (11, 12), (16, 17), (12, 17), (13, 18)]  # pairs of places a wall separates
STEPS = 16
WAVE_TIME = 1200.0  # ms between the start and the first step


def grid(size: int, walls: list[tuple[int, int]]) -> list[tuple[int, int, int]]:
    blocked = {frozenset(w) for w in walls}
    out = []
    for p in range(size * size):
        for m, (dr, dc) in enumerate(MOVES):
            r, col = p // size + dr, p % size + dc
            if 0 <= r < size and 0 <= col < size and frozenset((p, r * size + col)) not in blocked:
                out.append((p, m, r * size + col))
    return out


TRANSITIONS = grid(SIZE, WALLS)
REGISTER = {"clear": None, "disinhibit": True, "w_relay": 7.0}
CHOOSER = {"w_go_hold": 18.0}
# reading the pointers: through depressing synapses, so that a pointer drives its preview node about as much
# whatever its rate (they hold at 36 to 181 Hz), with a strong relay and a stronger input to the selector
READ_POINTERS = {"depress": (0.3, 300.0), "w_relay": 120.0, "w_value": 12.0, "w_stay": 10.0}
CONDITIONS = {  # name: (guide, changes to the chooser, lesioned projections)
    "wave": ("wave", {}, ()),
    "spread field": ("field", {}, ()),
    "no wave": ("wave", {}, tuple(f"w{p}_from_{r}" for p, _, r in TRANSITIONS)),
    "no comparison": ("wave", {}, tuple(f"wx{p}_{m}_down" for p, m, _ in TRANSITIONS)),
    "no pointer hold": ("wave", {}, tuple(f"wk{p}_{m}_recurrent" for p, m, _ in TRANSITIONS)),
}
KEYS = ("reached", "steps", "toward", "step", "lost", "stays", "guide")


def distances(goal: int) -> list[int]:
    d = {goal: 0}
    queue = deque([goal])
    while queue:
        q = queue.popleft()
        for p, _, r in TRANSITIONS:
            if r == q and p not in d:
                d[p] = d[q] + 1
                queue.append(p)
    return [d[q] for q in range(PLACES)]


def reached(place: int, move: int) -> int:
    return next((q for p, m, q in TRANSITIONS if p == place and m == move), place)


def build(guide: str, changes: dict, lesions: tuple[str, ...]):
    c = LIFConfig()
    circuit = source(c, "copy") + source(c, "go") + source(c, "clear")
    for q in range(PLACES):
        circuit = circuit + source(c, f"h{q}") + source(c, f"g{q}")
    goals = [f"g{q}" for q in range(PLACES)]
    if guide == "wave":
        circuit = circuit + wave_pointers(c, "w", goals, TRANSITIONS, "clear")
        values = {(p, m): f"wk{p}_{m}" for p, m, _ in TRANSITIONS}
        extra = {"stay_values": goals} | READ_POINTERS
    else:
        circuit = circuit + value_field(c, "f", goals, TRANSITIONS)
        values, extra = [f"f{q}" for q in range(PLACES)], {}
    circuit = circuit + position_register(c, "pos", PLACES, [f"ch_go_{k}" for k in range(len(MOVES))],
                                          [f"h{q}" for q in range(PLACES)], "copy", TRANSITIONS, **REGISTER)
    circuit = circuit + move_chooser(c, "ch", [f"pos_{q}" for q in range(PLACES)], values, TRANSITIONS, len(MOVES),
                                     "go", **(CHOOSER | extra | changes))
    if lesions:
        circuit = circuit.without(*lesions)
    return c, circuit


def guide_right(bench: Bench, guide: str, goal: int, dist: list[int], start: float, end: float) -> float:
    right = []
    for q in range(PLACES):
        if guide == "wave":
            armed = [m for p, m, _ in TRANSITIONS if p == q and bench.rate(f"wk{p}_{m}", start, end) > 10]
            right.append(not armed if q == goal else
                         bool(armed) and all(dist[reached(q, m)] < dist[q] for m in armed))
        else:
            values = {r: bench.rate(f"f{r}", start, end) for r in range(PLACES)}
            best = max([(values[r], r) for p, _, r in TRANSITIONS if p == q] + [(values[q], q)])[1]
            right.append(best == goal if q == goal else dist[best] < dist[q])
    return float(np.mean(right))


def run(args) -> dict:
    guide, changes, lesions, seed = args
    rng = np.random.default_rng((seed, 24))
    start = int(rng.integers(PLACES))
    goal = int(rng.choice([q for q in range(PLACES) if distances(q)[start] >= 4]))
    dist = distances(goal)
    c, circuit = build(guide, changes, lesions)
    bench = Bench(circuit, c, seed=seed)
    bench.set(f"g{goal}", True)
    bench.set(f"h{start}", True)
    bench.run(200)
    bench.set(f"h{start}", False)
    bench.run(WAVE_TIME)
    result = {"guide": guide_right(bench, guide, goal, dist, bench.t - 300, bench.t)}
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
            out["toward"].append(move is not None and dist[reached(before, move)] < dist[before])
        if before is not None:
            out["step"].append(held == (before if move is None else reached(before, move)))
        if arrived is not None:
            out["stays"].append(held == goal)
        trace.append((move, held))
        if held == goal and arrived is None:
            arrived = step + 1
        before = held
    result |= {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
    result["reached"] = float(arrived is not None)
    result["steps"] = arrived / dist[start] if arrived else np.nan
    result["trace"] = (start, goal, dist[start], trace)
    return result


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STEPS} steps each on a grid of {SIZE} by {SIZE} with walls.\n")
    print(f"  {'condition':<18}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L24_ONLY", ",".join(CONDITIONS)).split(",")
    for name in names:
        guide, changes, lesions = CONDITIONS[name]
        rows = parallel_map(run, [(guide, changes, lesions, s) for s in SEEDS])
        print(f"  {name:<18}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)
        if os.environ.get("L24_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
