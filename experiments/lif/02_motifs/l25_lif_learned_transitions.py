"""Experiment L25: the position register's transitions learned by exploring (§9.7, §2, C16).

In L21 to L24 every transition (place, move, place reached) is a node wired by hand to the place it reaches.
Here the node of each pair (place, move) exists, walls included, but its projections to the places of the
next register start at 0, and are learned by the minimal triplet rule (`motifs.plastic`) while the network
explores (`motifs.learning_position_register`). The grid is L24's: 5 by 5, with walls (100 pairs, 80 of
them transitions, 20 into a wall or an edge).

Exploring: the start is perceived (its "here" input for 200 ms, then 300 ms of rest), then a random walk of
moves given from outside, with the clock of L21: clear (100 ms), rest (50 ms), the move (200 ms; the place
reached is seen from 50 ms on: its "see" input drives the next register), rest (100 ms), the place reached
perceived (200 ms: its "here" input sets it in the current register, in place of the copy), rest (200 ms).
Into a wall nothing new is seen: no "see" input, no perception after, and the node has
nothing to bind to, so that it learns no projection (as the wired register has no node there). The plastic synapses learn only while a move is on (and 100 ms after), only while exploring: a
gate on plasticity given by the clock, as the phases are.

Testing: learning off, a start drawn anew and perceived (so that the walk doesn't keep to the places explored
last), then a random walk of 16 moves with no perception: the clock of L21 (clear, move, copy), as in L21
and L24. Measures as in L21 (path, step, lost, walls), and:
  known     step, over the moves whose pair was learned right (in the sense of map) and isn't into a wall
  map      share of the 100 pairs learned right: for a transition, its strongest learned projection goes to
            the place the move leads to (and is above 1 mV); into a wall, every projection stays below 1 mV
  seen      share of the 100 pairs met while exploring

  learned               400 moves of exploration, learning on
  wired                 L21's register with the clear, wired by hand (the reference; nothing explored)
  no learning           the same exploration, learning off: the projections stay at 0
  no clear              the exploration without the clear: the next register still holds the place left
                        when the move starts, and the node can bind to it too
  no depression         the gates read the items through plain synapses, as in L21: a place firing fast
                        leaks through them, and a loop through the next register and the copy runs away
  short exploration     100 moves

Means over 10 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l25_lif_learned_transitions.py
"""

import functools
import os

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, learning_position_register, position_register, source
from proto.report import mean_se

SEEDS = range(int(os.environ.get("L25_SEEDS", 10)))
SIZE = 5
PLACES = SIZE * SIZE
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
WALLS = [(1, 2), (6, 7), (11, 12), (16, 17), (12, 17), (13, 18)]
TEST_STEPS = 16
RULE = {k: float(v) for k, v in (kv.split("=") for kv in os.environ["L25_RULE"].split(","))} \
    if os.environ.get("L25_RULE") else {}


def lead(place: int, move: int) -> int:
    """Where a move leads: the place reached, or the place left into a wall or an edge."""
    r, col = place // SIZE + MOVES[move][0], place % SIZE + MOVES[move][1]
    if not (0 <= r < SIZE and 0 <= col < SIZE) or frozenset((place, r * SIZE + col)) in {frozenset(w) for w in WALLS}:
        return place
    return r * SIZE + col


TRANSITIONS = [(p, m, lead(p, m)) for p in range(PLACES) for m in range(len(MOVES)) if lead(p, m) != p]
# the gates (the nodes and the copy) read the items through depressing synapses, as the chooser reads the
# pointers in L24: an item held long and firing fast can't open them alone, nor run away through them
GATES = {"depress": (0.2, 50.0), "w_relay": 62.0}
CONDITIONS = {  # name: (wired, moves explored, learning, clear while exploring, depressing gates)
    "learned": (False, 400, True, True, True),
    "wired": (True, 0, False, True, False),
    "no learning": (False, 400, False, True, True),
    "no clear": (False, 400, True, False, True),
    "no depression": (False, 400, True, True, False),
    "short exploration": (False, 100, True, True, True),
}
KEYS = ("path", "step", "known", "lost", "walls", "map", "seen")


@functools.lru_cache(maxsize=None)  # a circuit is the same for every seed (and immutable)
def build(wired: bool, depress: bool = True):
    c = LIFConfig()
    circuit = source(c, "copy") + source(c, "clear")
    for k in range(len(MOVES)):
        circuit = circuit + source(c, f"m{k}")
    for q in range(PLACES):
        circuit = circuit + source(c, f"h{q}") + source(c, f"s{q}")
    moves = [f"m{k}" for k in range(len(MOVES))]
    here = [f"h{q}" for q in range(PLACES)]
    if wired:
        circuit = circuit + position_register(c, "pos", PLACES, moves, here, "copy", TRANSITIONS, clear="clear",
                                              disinhibit=True, w_relay=7.0)
    else:
        circuit = circuit + learning_position_register(c, "pos", PLACES, moves, here, [f"s{q}" for q in range(PLACES)],
                                                       "copy", "clear", **(GATES if depress else {}) | RULE)
    return c, circuit


def step(bench: Bench, move: int, clear: bool, seen: int | None = None, learn: bool = False,
         exploring: bool = False) -> None:
    """One step of the clock. While exploring, `seen` (a new place reached, or None into a wall) is seen while
    the move is on and perceived after it, and with `learn` the plastic synapses learn while the move is on
    (and 100 ms after); while testing, the copy carries the next place into the current register."""
    if clear:
        bench.set("clear", True)
    bench.run(100)
    bench.set("clear", False)
    bench.run(50)
    bench.set(f"m{move}", True)
    bench.learning(learn)
    bench.run(50)
    if seen is not None:
        bench.set(f"s{seen}", True)
    bench.run(150)
    bench.set(f"m{move}", False)
    if seen is not None:
        bench.set(f"s{seen}", False)
    bench.run(100)
    bench.learning(False)
    if not exploring:
        bench.set("copy", True)
        bench.run(200)
        bench.set("copy", False)
    elif seen is not None:  # the place reached is perceived, and set in the current register
        bench.set(f"h{seen}", True)
        bench.run(200)
        bench.set(f"h{seen}", False)
    else:
        bench.run(200)
    bench.run(200)


STEP = 850.0  # ms, one step of the clock


def explore_events(at: float, move: int, clear: bool, seen: int | None, learn: bool) -> list:
    """`step` while exploring, as events from `at` (ms) for `Bench.play`."""
    events = [(at, "clear", True), (at + 100, "clear", False)] if clear else []
    events += [(at + 150, f"m{move}", True), (at + 350, f"m{move}", False)]
    if learn:
        events += [(at + 150, "learning", True), (at + 450, "learning", False)]
    if seen is not None:
        events += [(at + 200, f"s{seen}", True), (at + 350, f"s{seen}", False),
                   (at + 450, f"h{seen}", True), (at + 650, f"h{seen}", False)]
    return events


def run(args) -> dict:
    wired, explore, learn, clear, depress, seed = args
    rng = np.random.default_rng((seed, 25))
    c, circuit = build(wired, depress)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    bench.recording(False)
    place = int(rng.integers(PLACES))
    bench.set(f"h{place}", True)
    bench.run(200)
    bench.set(f"h{place}", False)
    bench.run(300)
    met, events = set(), []
    for k in range(explore):
        move = int(rng.integers(len(MOVES)))
        met.add((place, move))
        moved = lead(place, move) != place
        place = lead(place, move)
        events += explore_events(k * STEP, move, clear, place if moved else None, learn)
    if explore:
        bench.play(events, explore * STEP)
    bench.learning(False)
    result = {"seen": len(met) / (PLACES * len(MOVES))}
    pairs = [(p, m) for p in range(PLACES) for m in range(len(MOVES))]
    if wired:
        result["map"] = np.nan
        mapped = {pair: True for pair in pairs}
    else:
        w = bench.weights([f"pos_t{p}_{m}" for p, m in pairs], [f"pos_next_{q}" for q in range(PLACES)])
        # right: a transition's strongest projection goes to the place it leads to (and is above 1 mV);
        # a move into a wall projects nowhere (every projection below 1 mV)
        mapped = {(p, m): bool(w[k].max() < 1.0 if lead(p, m) == p else
                              (w[k].max() >= 1.0 and int(np.argmax(w[k])) == lead(p, m)))
                 for k, (p, m) in enumerate(pairs)}
        result["map"] = float(np.mean(list(mapped.values())))
        result["weights"] = {(p, m): (round(float(w[k, lead(p, m)]), 1), round(float(np.delete(w[k], lead(p, m)).max()), 1))
                             for k, (p, m) in enumerate(pairs) if lead(p, m) != p}
    bench.recording(True)
    # the test walk starts at a place drawn anew, perceived, so that it doesn't keep to the places explored last
    start = int(rng.integers(PLACES))
    bench.set(f"h{start}", True)
    bench.run(200)
    bench.set(f"h{start}", False)
    bench.run(300)
    out = {k: [] for k in ("path", "step", "lost", "walls", "known")}
    place, before, trace = start, start, []
    for _ in range(TEST_STEPS):
        move = int(rng.integers(len(MOVES)))
        step(bench, move, clear=True)
        place = lead(place, move)
        t = bench.t
        rates = [bench.rate(f"pos_{q}", t - 150, t) for q in range(PLACES)]
        held = int(np.argmax(rates)) if max(rates) > 5 else None
        out["path"].append(held == place)
        out["lost"].append(held is None)
        if before is not None:
            right = held == lead(before, move)
            out["step"].append(right)
            if lead(before, move) == before:
                out["walls"].append(right)
            elif mapped[(before, move)]:
                out["known"].append(right)
        trace.append((move, held, mapped.get((before, move)) if before is not None else None))
        before = held
    result |= {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
    result["trace"] = (start, trace)
    return result


def plan(args) -> tuple:
    """`run` as a schedule for the GPU (`proto.lif.sim.gpu.GpuBatch`): the circuit, every event from the start (the
    same as `run` sets and runs, drawn from the same generator in the same order) and what `measure` needs.
    Every event falls on a multiple of 50 ms, so that playing them is running them."""
    wired, explore, learn, clear, depress, seed = args
    rng = np.random.default_rng((seed, 25))
    c, circuit = build(wired, depress)
    place = int(rng.integers(PLACES))
    events = [(0.0, "recording", False), (0.0, f"h{place}", True), (200.0, f"h{place}", False)]
    met = set()
    for k in range(explore):
        move = int(rng.integers(len(MOVES)))
        met.add((place, move))
        moved = lead(place, move) != place
        place = lead(place, move)
        events += [(500.0 + t, name, on) for t, name, on in explore_events(k * STEP, move, clear,
                                                                           place if moved else None, learn)]
    begin = 500.0 + explore * STEP  # the test: its start drawn anew and perceived, then the clock of L21
    start = int(rng.integers(PLACES))
    events += [(begin, "recording", True), (begin, f"h{start}", True), (begin + 200, f"h{start}", False)]
    moves = []
    for k in range(TEST_STEPS):
        move = int(rng.integers(len(MOVES)))
        at = begin + 500 + k * STEP
        events += [(at, "clear", True), (at + 100, "clear", False), (at + 150, f"m{move}", True),
                   (at + 350, f"m{move}", False), (at + 450, "copy", True), (at + 650, "copy", False)]
        moves.append(move)
    return c, circuit, events, begin + 500 + TEST_STEPS * STEP, (wired, explore, met, begin, start, moves)


def measure(bench, info) -> dict:
    """`run`'s measures, read after the whole schedule from a bench (or a copy of a GpuBatch) that played it."""
    wired, explore, met, begin, start, moves = info
    result = {"seen": len(met) / (PLACES * len(MOVES))}
    pairs = [(p, m) for p in range(PLACES) for m in range(len(MOVES))]
    if wired:
        result["map"] = np.nan
        mapped = {pair: True for pair in pairs}
    else:
        w = bench.weights([f"pos_t{p}_{m}" for p, m in pairs], [f"pos_next_{q}" for q in range(PLACES)])
        mapped = {(p, m): bool(w[k].max() < 1.0 if lead(p, m) == p else
                              (w[k].max() >= 1.0 and int(np.argmax(w[k])) == lead(p, m)))
                 for k, (p, m) in enumerate(pairs)}
        result["map"] = float(np.mean(list(mapped.values())))
    out = {k: [] for k in ("path", "step", "lost", "walls", "known")}
    place, before, trace = start, start, []
    for k, move in enumerate(moves):
        place = lead(place, move)
        t = begin + 500 + (k + 1) * STEP
        rates = [bench.rate(f"pos_{q}", t - 150, t) for q in range(PLACES)]
        held = int(np.argmax(rates)) if max(rates) > 5 else None
        out["path"].append(held == place)
        out["lost"].append(held is None)
        if before is not None:
            right = held == lead(before, move)
            out["step"].append(right)
            if lead(before, move) == before:
                out["walls"].append(right)
            elif mapped[(before, move)]:
                out["known"].append(right)
        trace.append((move, held, mapped.get((before, move)) if before is not None else None))
        before = held
    result |= {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
    result["trace"] = (start, trace)
    return result


def run_gpu(jobs: list[tuple]) -> list[dict]:
    """Every job on the GPU, `L25_GPU` copies at a time (all of them by default), one network per batch."""
    from proto.lif.sim.gpu import GpuBatch

    per = int(os.environ.get("L25_GPU")) if os.environ.get("L25_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        plans = [plan(job) for job in jobs[first:first + per]]
        batch = GpuBatch([(circuit, job[-1]) for (_, circuit, _, _, _), job in zip(plans, jobs[first:])],
                         plans[0][0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for _, _, events, _, _ in plans], max(end for _, _, _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, _, _, info) in zip(batch.copies, plans)]
        del batch
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, a grid of {SIZE} by {SIZE} with walls; test walks of {TEST_STEPS} moves.\n")
    print(f"  {'condition':<20}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L25_ONLY", ",".join(CONDITIONS)).split(",")
    if os.environ.get("L25_GPU"):  # on the GPU (proto.lif.sim.gpu): every condition and seed in one network
        jobs = [(*CONDITIONS[name], s) for name in names for s in SEEDS]
        results = run_gpu(jobs)
        for k, name in enumerate(names):
            rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
            print(f"  {name:<20}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)
            if os.environ.get("L25_TRACE"):
                for r in rows:
                    print("    ", r["trace"])
        return
    for name in names:
        rows = parallel_map(run, [(*CONDITIONS[name], s) for s in SEEDS])
        print(f"  {name:<20}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)
        if os.environ.get("L25_TRACE"):
            for r in rows:
                print("    ", r.get("weights"), r["trace"])


if __name__ == "__main__":
    main()
