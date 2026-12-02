"""Experiment L26: the planner's transitions learned by exploring (§9.7, §2, C16).

L24 planned around walls with a wave from the goal and pointers, and L25 learned the position register's
transitions; the wave's links and its comparators were still wired by hand, one per transition. Of all the
planner's wiring, only what links a pair (place, move) to the place it leads to depends on the world: the
register's node writes the place reached (learned in L25), and the comparator is excited by it. The rest is
the pair's own: its comparator is inhibited by its own place, sets its own pointer, and is read while its own
place is held.

Here the wave spreads through the comparators (`motifs.learning_wave`): a comparator excites its own place
and is excited by the place its move leads to, through plastic synapses from every place, at 0 to start.
While exploring, the pair's node in the register (the teacher: it fires while the move is taken from the
place) fires the comparator, and the place reached, seen, drives its latch: the triplet rule binds the place
reached to the comparator, as in L25 it binds the node to the place reached in the next register. An input
given from outside while exploring (`explore`, a mode, as the clock's phases are) inhibits the places of the
wave, so that seeing a place sets no latch and starts no wave.

Exploring: L25's (L24's grid; 400 random moves given from outside; the clock of L21 with a clear; the place
reached seen while the move is on and perceived after; learning only while a move is on). It runs without
the pointers and the chooser, which are silent while exploring: the planning circuit is the exploring one
plus those parts, built from the same seed, so that it has the same synapses, and the learned weights are
copied into it synapse for synapse.

Planning: learning off, `explore` off. A start and a goal at least 4 moves apart are drawn; the goal input
stays on, the start is perceived (200 ms), the wave is given 1.2 s, then 16 steps of the clock: clear
(100 ms), rest (50 ms), go (200 ms: the chooser's go gates release the register's nodes), rest (100 ms), copy
(200 ms), rest (200 ms). The chooser of L24 reads the pointers (`motifs.pointers`) through depressing
synapses; the register is L25's, with depressing gates.

  learned                 400 moves of exploration, learning on
  wired                   the same circuit, nothing explored: the projections from each place reached set by
                          hand (12 mV) for every transition, to the register's next place and to the comparator
  no learning             the same exploration, learning off
  no teacher              the lesion of the register's node onto the comparator: nothing makes the comparator
                          fire while exploring
  no explore inhibition   the lesion of `explore` onto the places: seeing a place latches it, and once links are
                          learned starts a wave
  short exploration       100 moves

Measures as in L24 (reached, steps, toward, step, lost, stays, guide), and:
  map       share of the 100 pairs whose comparator learned right: for a transition, its strongest projection
            comes from the place it leads to (and is above 1 mV); into a wall, every projection stays below 1 mV
  register  the same for the register's nodes (L25's map)
Means over 10 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l26_lif_learned_planner.py
"""

import functools
import gc
import os
from collections import deque

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.circuit import Circuit
from proto.lif.motifs import (Bench, inhibit, learning_position_register, learning_wave, move_chooser, pointers,
                              source)
from proto.report import mean_se

SEEDS = range(int(os.environ.get("L26_SEEDS", 10)))
SIZE = 5
PLACES = SIZE * SIZE
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
WALLS = [(1, 2), (6, 7), (11, 12), (16, 17), (12, 17), (13, 18)]
STEPS = 16
WAVE_TIME = 1200.0
STEP = 850.0
WIRED = 12.0  # mV, the projections set by hand in "wired"


def settings(name: str) -> dict:
    """Changes from the environment for probes: `k=v,...` (a value with / is a tuple)."""
    text = os.environ.get(name)
    if not text:
        return {}
    out = {}
    for kv in text.split(","):
        k, v = kv.split("=")
        out[k] = tuple(float(x) for x in v.split("/")) if "/" in v else float(v)
    return out


# the places hold by themselves once the wave has passed (no neighbour keeps them on, as in L24)
# the comparators fire slower than the next register while learning: their links potentiate 10 times more;
# while exploring, the places are inhibited more strongly than a comparator excites them, less than the
# place reached seen excites it (no wave starts while exploring)
WAVE = {"w_place_rec": 0.6, "a_plus": 0.5, "w_explore": 30.0, "w_see": 64.0} | settings("L26_WAVE")
GATES = {"depress": (0.2, 50.0), "w_relay": 62.0} | settings("L26_GATES")
CHOOSER = {"w_go_hold": 18.0, "depress": (0.3, 300.0), "w_relay": 120.0, "w_value": 12.0, "w_stay": 10.0}


def lead(place: int, move: int) -> int:
    r, col = place // SIZE + MOVES[move][0], place % SIZE + MOVES[move][1]
    if not (0 <= r < SIZE and 0 <= col < SIZE) or frozenset((place, r * SIZE + col)) in {frozenset(w) for w in WALLS}:
        return place
    return r * SIZE + col


PAIRS = [(p, m) for p in range(PLACES) for m in range(len(MOVES))]
TRANSITIONS = [(p, m, lead(p, m)) for p, m in PAIRS if lead(p, m) != p]
CONDITIONS = {  # name: (moves explored, learning, wired, lesions)
    "learned": (400, True, False, ()),
    "wired": (0, False, True, ()),
    "no learning": (400, False, False, ()),
    "no teacher": (400, True, False, tuple(f"wx{p}_{m}_taught" for p, m in PAIRS)),
    "no explore inhibition": (400, True, False, tuple(f"w{q}_explore" for q in range(PLACES))),
    "short exploration": (100, True, False, ()),
}
KEYS = ("reached", "steps", "toward", "step", "lost", "stays", "guide", "map", "register")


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


@functools.lru_cache(maxsize=None)  # a circuit is the same for every seed (and immutable)
def build_explore(lesions: tuple[str, ...]):
    c = LIFConfig()
    circuit = source(c, "copy") + source(c, "clear") + source(c, "reset") + source(c, "explore")
    for k in range(len(MOVES)):
        circuit = circuit + source(c, f"m{k}")
    for q in range(PLACES):
        circuit = circuit + source(c, f"h{q}") + source(c, f"s{q}") + source(c, f"g{q}")
    see = [f"s{q}" for q in range(PLACES)]
    circuit = circuit + learning_position_register(c, "pos", PLACES, [f"m{k}" for k in range(len(MOVES))],
                                                   [f"h{q}" for q in range(PLACES)], see, "copy", "clear", **GATES)
    circuit = circuit + learning_wave(c, "w", PLACES, len(MOVES), [f"g{q}" for q in range(PLACES)], see,
                                      {(p, m): f"pos_t{p}_{m}" for p, m in PAIRS}, "reset", "explore", **WAVE)
    return c, circuit.without(*lesions) if lesions else circuit


@functools.lru_cache(maxsize=None)
def build_plan(lesions: tuple[str, ...]):
    c, circuit = build_explore(lesions)
    circuit = circuit + source(c, "go")
    circuit = circuit + pointers(c, "wk", {(p, m): f"wx{p}_{m}" for p, m in PAIRS}, "reset")
    circuit = circuit + move_chooser(c, "ch", [f"pos_{q}" for q in range(PLACES)],
                                     {(p, m): f"wk{p}_{m}" for p, m in PAIRS}, [(p, m, p) for p, m in PAIRS],
                                     len(MOVES), "go", stay_values=[f"g{q}" for q in range(PLACES)], **CHOOSER)
    # the chooser's go gates take the moves in the register, as the moves given from outside do while exploring
    circuit = circuit + Circuit((), tuple(inhibit(f"pos_t{p}_{m}_release_go", f"ch_go_{m}", f"pos_t{p}_{m}_hold", 16.0,
                                                  p=0.5) for p, m in PAIRS))
    return c, circuit


def explore_events(at: float, move: int, seen: int | None, learn: bool) -> list:
    events = [(at, "clear", True), (at + 100, "clear", False), (at + 150, f"m{move}", True), (at + 350, f"m{move}", False)]
    if learn:
        events += [(at + 150, "learning", True), (at + 450, "learning", False)]
    if seen is not None:
        events += [(at + 200, f"s{seen}", True), (at + 350, f"s{seen}", False),
                   (at + 450, f"h{seen}", True), (at + 650, f"h{seen}", False)]
    return events


def maps(bench: Bench) -> tuple[float, float]:
    """Share of pairs learned right: the comparators (from the places), the register's nodes (to the next places)."""
    wave = bench.weights([f"w{q}" for q in range(PLACES)], [f"wx{p}_{m}" for p, m in PAIRS], plastic=True).T
    register = bench.weights([f"pos_t{p}_{m}" for p, m in PAIRS], [f"pos_next_{q}" for q in range(PLACES)], plastic=True)

    def right(w):
        return float(np.mean([w[k].max() < 1.0 if lead(p, m) == p else
                              (w[k].max() >= 1.0 and int(np.argmax(w[k])) == lead(p, m))
                              for k, (p, m) in enumerate(PAIRS)]))
    return right(wave), right(register)


def guide_right(bench: Bench, goal: int, dist: list[int], start: float, end: float) -> tuple[float, dict]:
    """Share of places whose pointers are right, and the places wrong: {place: moves armed}."""
    right, wrong = [], {}
    for q in range(PLACES):
        armed = [m for m in range(len(MOVES)) if bench.rate(f"wk{q}_{m}", start, end) > 10]
        right.append(not armed if q == goal else bool(armed) and all(dist[lead(q, m)] < dist[q] for m in armed))
        if not right[-1]:
            wrong[q] = armed
    return float(np.mean(right)), wrong


def run(args) -> dict:
    explore, learn, wired, lesions, seed = args
    rng = np.random.default_rng((seed, 26))
    result = {"map": np.nan, "register": np.nan}
    state, met = None, set()
    if explore:
        c, circuit = build_explore(lesions)
        bench = Bench(circuit, c, seed=seed)
        bench.learning(False)
        bench.recording(False)
        bench.set("explore", True)
        place = int(rng.integers(PLACES))
        bench.set(f"h{place}", True)
        bench.run(200)
        bench.set(f"h{place}", False)
        bench.run(300)
        events = []
        for k in range(explore):
            move = int(rng.integers(len(MOVES)))
            met.add((place, move))
            moved = lead(place, move) != place
            place = lead(place, move)
            events += explore_events(k * STEP, move, place if moved else None, learn)
        bench.play(events, explore * STEP)
        bench.learning(False)
        result["map"], result["register"] = maps(bench)
        state = bench.plastic_state()
        del bench
        gc.collect()
    c, circuit = build_plan(lesions)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    if state is not None:
        bench.load_plastic(state)
    if wired:
        bench.set_weights([(f"pos_t{p}_{m}", f"pos_next_{r}", WIRED) for p, m, r in TRANSITIONS]
                          + [(f"w{r}", f"wx{p}_{m}", WIRED) for p, m, r in TRANSITIONS])
        result["map"], result["register"] = maps(bench)
    start = int(rng.integers(PLACES))
    goal = int(rng.choice([q for q in range(PLACES) if distances(q)[start] >= 4]))
    dist = distances(goal)
    # the wave first, then the start perceived: by then each place inhibits its own comparators, so that the
    # register's nodes, which leak while the start is set, can't fire them
    bench.set(f"g{goal}", True)
    bench.run(WAVE_TIME)
    bench.set(f"h{start}", True)
    bench.run(200)
    bench.set(f"h{start}", False)
    bench.run(300)
    result["guide"], wrong = guide_right(bench, goal, dist, bench.t - 300, bench.t)
    # for the trace: the places with wrong pointers, with the moves toward the goal from them, each marked
    # with whether its pair was met while exploring
    result["wrong"] = {q: (armed, [(m, (q, m) in met) for m in range(len(MOVES)) if dist[lead(q, m)] < dist[q]])
                       for q, armed in wrong.items()}
    out = {k: [] for k in ("toward", "step", "lost", "stays")}
    before, arrived, trace = start, None, []
    for step in range(STEPS):
        bench.set("clear", True)
        bench.run(100)
        bench.set("clear", False)
        bench.run(50)
        bench.set("go", True)
        t0 = bench.t
        bench.run(200)
        bench.set("go", False)
        rates = [bench.rate(f"ch_go_{k}", t0 + 50, t0 + 200) for k in range(len(MOVES))]
        move = int(np.argmax(rates)) if max(rates) > 5 else None
        bench.run(100)
        bench.set("copy", True)
        bench.run(200)
        bench.set("copy", False)
        bench.run(200)
        t = bench.t
        held_rates = [bench.rate(f"pos_{q}", t - 150, t) for q in range(PLACES)]
        held = int(np.argmax(held_rates)) if max(held_rates) > 5 else None
        out["lost"].append(held is None)
        if before is not None and arrived is None:
            out["toward"].append(move is not None and dist[lead(before, move)] < dist[before])
        if before is not None:
            out["step"].append(held == (before if move is None else lead(before, move)))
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


def schedule(args) -> dict:
    """`run` as two schedules for the GPU (`proto.lif.sim.gpu.GpuBatch`), drawn from the same generator in the same
    order: the exploration (if any), every event from its start, and the walk, every event from the start of
    the planning circuit. Every event falls on a multiple of 50 ms, so that playing them is running them. The
    walk's events don't depend on what the network does (the chooser and the register decide): its measures
    are read afterwards (`walked`)."""
    explore, learn, wired, lesions, seed = args
    rng = np.random.default_rng((seed, 26))
    out = {"met": set(), "explore": None}
    if explore:
        place = int(rng.integers(PLACES))
        events = [(0.0, "recording", False), (0.0, "explore", True), (0.0, f"h{place}", True),
                  (200.0, f"h{place}", False)]
        for k in range(explore):
            move = int(rng.integers(len(MOVES)))
            out["met"].add((place, move))
            moved = lead(place, move) != place
            place = lead(place, move)
            events += [(500.0 + t, name, on)
                       for t, name, on in explore_events(k * STEP, move, place if moved else None, learn)]
        out["explore"] = (events, 500.0 + explore * STEP)
    start = int(rng.integers(PLACES))
    goal = int(rng.choice([q for q in range(PLACES) if distances(q)[start] >= 4]))
    events = [(0.0, f"g{goal}", True), (WAVE_TIME, f"h{start}", True), (WAVE_TIME + 200, f"h{start}", False)]
    begin = WAVE_TIME + 500
    for k in range(STEPS):
        at = begin + k * STEP
        events += [(at, "clear", True), (at + 100, "clear", False), (at + 150, "go", True), (at + 350, "go", False),
                   (at + 450, "copy", True), (at + 650, "copy", False)]
    out["walk"] = (events, begin + STEPS * STEP)
    return out | {"start": start, "goal": goal, "begin": begin}


def walked(bench, plan: dict, result: dict) -> dict:
    """`run`'s measures of the walk, read after its whole schedule from a bench (or a copy of a GpuBatch)."""
    start, goal, begin = plan["start"], plan["goal"], plan["begin"]
    dist = distances(goal)
    result["guide"], wrong = guide_right(bench, goal, dist, begin - 300, begin)
    result["wrong"] = {q: (armed, [(m, (q, m) in plan["met"]) for m in range(len(MOVES)) if dist[lead(q, m)] < dist[q]])
                       for q, armed in wrong.items()}
    out = {k: [] for k in ("toward", "step", "lost", "stays")}
    before, arrived, trace = start, None, []
    for step in range(STEPS):
        t0 = begin + step * STEP + 150  # go
        rates = [bench.rate(f"ch_go_{k}", t0 + 50, t0 + 200) for k in range(len(MOVES))]
        move = int(np.argmax(rates)) if max(rates) > 5 else None
        t = begin + (step + 1) * STEP
        held_rates = [bench.rate(f"pos_{q}", t - 150, t) for q in range(PLACES)]
        held = int(np.argmax(held_rates)) if max(held_rates) > 5 else None
        out["lost"].append(held is None)
        if before is not None and arrived is None:
            out["toward"].append(move is not None and dist[lead(before, move)] < dist[before])
        if before is not None:
            out["step"].append(held == (before if move is None else lead(before, move)))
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


def run_gpu(jobs: list[tuple]) -> list[dict]:
    """Every job on the GPU, `L26_GPU` copies at a time (all of them by default): the explorations as one
    network, then the walks as another, each copy's learned weights carried over synapse for synapse."""
    from proto.lif.sim.gpu import GpuBatch

    per = int(os.environ.get("L26_GPU")) if os.environ.get("L26_GPU", "1") != "1" else len(jobs)
    plans = [schedule(job) for job in jobs]
    results = [{"map": np.nan, "register": np.nan} for _ in jobs]
    states = [None] * len(jobs)
    exploring = [k for k, plan in enumerate(plans) if plan["explore"]]
    for first in range(0, len(exploring), per):
        mine = exploring[first:first + per]
        batch = GpuBatch([(build_explore(jobs[k][3])[1], jobs[k][-1]) for k in mine], build_explore(())[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([plans[k]["explore"][0] for k in mine], max(plans[k]["explore"][1] for k in mine))
        for copy, k in zip(batch.copies, mine):
            copy.learning(False)
            results[k]["map"], results[k]["register"] = maps(copy)
            states[k] = copy.plastic_state()
        del batch
        gc.collect()
    for first in range(0, len(jobs), per):
        mine = list(range(first, min(first + per, len(jobs))))
        batch = GpuBatch([(build_plan(jobs[k][3])[1], jobs[k][-1]) for k in mine], build_plan(())[0])
        for copy, k in zip(batch.copies, mine):
            copy.learning(False)
            if states[k] is not None:
                copy.load_plastic(states[k])
            if jobs[k][2]:  # wired
                copy.set_weights([(f"pos_t{p}_{m}", f"pos_next_{r}", WIRED) for p, m, r in TRANSITIONS]
                                 + [(f"w{r}", f"wx{p}_{m}", WIRED) for p, m, r in TRANSITIONS])
                results[k]["map"], results[k]["register"] = maps(copy)
        batch.play([plans[k]["walk"][0] for k in mine], max(plans[k]["walk"][1] for k in mine))
        for copy, k in zip(batch.copies, mine):
            walked(copy, plans[k], results[k])
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STEPS} steps each on a grid of {SIZE} by {SIZE} with walls.\n")
    print(f"  {'condition':<22}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L26_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = []
    for name in names:  # all conditions in one batch, so that the workers stay busy
        moves = int(os.environ.get("L26_MOVES", 0)) or CONDITIONS[name][0]
        jobs += [(moves if CONDITIONS[name][0] else 0, *CONDITIONS[name][1:], s) for s in SEEDS]
    # with L26_GPU, on the GPU (proto.lif.sim.gpu): every condition and seed in one network, or L26_GPU at a time
    results = run_gpu(jobs) if os.environ.get("L26_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<22}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)
        if os.environ.get("L26_TRACE"):
            for r in rows:
                print("    ", r["trace"])
                print("       wrong pointers (place: armed, moves toward the goal and met):", r["wrong"])


if __name__ == "__main__":
    main()
