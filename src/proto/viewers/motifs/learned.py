"""L25 and L26: the position register's transitions learned by exploring, then walked on; the planner's wave
links learned in the same exploration, then a walk planned on them."""

import numpy as np

from ...lif import LIFConfig
from ...lif.motifs import learning_position_register, register, source
from .basic import MOVE_NAMES, MOVES, WALL_MOVES, WALL_SIZE, WALLS
from .common import _experiment, make_bench, mean_weights, record, scene, synapses_of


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


@scene(25, gpu=True)
def scenario_learned(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L25: the first moves of the exploration, then the walk on the transitions learned."""
    return _learned(seed, bin_ms, depress=True, gpu=gpu)


@scene(25, gpu=True)
def scenario_learned_lesion(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L25's lesion: the gates without depressing synapses, explored and walked the same way."""
    return _learned(seed, bin_ms, depress=False, gpu=gpu)


def _l26():
    """Experiment L26's module, for its circuits and settings (run from the project root)."""
    return _experiment("l26_lif_learned_planner")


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


@scene(26, gpu=True)
def scenario_planner(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L26: the first moves of the exploration, the wave's links learning, then a walk planned on them."""
    return _planner(seed, bin_ms, lesion=False, gpu=gpu)


@scene(26, gpu=True)
def scenario_planner_lesion(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L26's lesion: no teacher, explored and walked the same way."""
    return _planner(seed, bin_ms, lesion=True, gpu=gpu)
