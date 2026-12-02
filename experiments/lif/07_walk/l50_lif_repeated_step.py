"""Experiment L50: one step repeated in place of the programs listed (§3, §9.7, step 3; `docs/design/one_step_repeated.md`).

From L39 to L49 a path is found by trying programs wired in advance, pairs of relations on the try pointer `pp`, with
two steps per try: they grow as R^k, and a path of three steps cannot be asked (L46). But L41's wave already sets, at
every object it reaches, a pointer to the relation that leads one step closer to the goal, and L42's guided try
follows them. Here the guided try's step is the only one, applied again and again: the length of a path is not
wired, the walk follows the pointers until the goal, and the clock stops on `found` (L32's halt).

The circuit is L45's (`l45.net_of`, the registers as L45's: item 2 of the roadmap), with no change of settings and two
of wiring:
  the hit       read at every step after the first, not at the second only: the steps after the first ask through
                T_ask2, whose gate counts the hit (L39's), and take their answer (T_take) to be copied
  no programs   the try pointer is set on its first place by `start` and never moved (no T_next, no T_settle): the
                programs' gates and the end place stay shut, and every step is the guided try's. L45's loop on the
                step's unit, shut by that place in L45 (the guided step has its own loop, the pointer's relay), stays
                shut here: the step amplified is the guide's
A question: L41's loading and wave (600 ms after the goal), start, then up to CYCLES steps:
  the first   clear the agent (100 ms), the origin back as agent (200), clear the relation (100), the relation the
              pointers at the agent lead to (T_rel1, 200), clear the result (100), ask (200), ask and take (100), rest
              (100)
  each next   clear the agent (100), copy the result in as agent (200), rest (50), clear the relation (100), the
              relation (T_rel2, 200), rest (50), clear the result (100), ask with the hit counted (300), ask and take
              (100), rest (100)
A walk ends on `found` (the clock held off) or after CYCLES steps; one with no pointer at its agent writes no relation,
asks nothing and ends on nothing (L32's dead end). The way back is item 4's.

Tasks: the facts are L42's (`L30_IN_FACTS`, `L30_STORED`, `L30_REVERSED`, through the suite) and the questions L39's
for paths of two steps (the same draws, so that a run pairs with L45's question by question); `SUITE_STEPS=3` asks
instead the pairs at a distance of exactly three, and for each origin one object reached by no walk of up to CYCLES
steps, if there is one. A question's walks are every sequence of relations that first reaches C at its last step,
of up to CYCLES steps: an object L39 counts unlinked (no program of two reaches it) but three steps away is linked
here, and counted apart (`farther`).

  repeated step   as above
  no teacher      L42's lesion: the wave learns nothing, no pointer is set, no relation is written: every walk ends
                  on nothing at its first step. The walk is the pointers', not the clock's
  no copy         the result isn't copied into the agent's role: the walk can't pass its first step, which says that
                  a path found is compounded from steps

Measures: linked (share of the questions at the task's distance given a walk that reaches C), wrong (given one that
doesn't, `found` firing), unlinked (share of the questions no walk reaches answered none), farther (share of those
further than the task's distance, up to CYCLES, found), steps (steps taken less the fewest, for the walks found right),
loops (share of the linked walks whose relations held lead back to an object already walked), and L42's map, crossed
and extra. Means over the report seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/07_walk/l50_lif_repeated_step.py
L50_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.sim.gpu); L50_GPU=n, n copies at a time.
Through the suite:  .venv\\Scripts\\python -m proto.lif.suite l50_lif_repeated_step --tasks "as tuned,mirror,three steps"
"""

import itertools
import os

import numpy as np

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l30_lif_relations as l30  # noqa: E402  (its facts)
import l39_lif_path_search as l39  # noqa: E402  (its questions)
import l41_lif_ordered_search as l41  # noqa: E402  (its loading and wave)
import l42_lif_recruited_wave as l42  # noqa: E402  (its storage and the wave's measures)
import l45_lif_amplified_steps as l45  # noqa: E402  (its circuit)

from proto.lif.config import REPORT_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment, events_of  # noqa: E402

SEEDS = REPORT_SEEDS[:int(os.environ["L50_SEEDS"])] if os.environ.get("L50_SEEDS") else REPORT_SEEDS
CYCLES = int(os.environ.get("L50_CYCLES", 4))  # steps a walk may take: the schedule's, not the circuit's
PATH_STEPS = CYCLES  # the longest path the suite may ask
STEPS = int(os.environ.get("SUITE_STEPS", 2))  # the task's distance (the suite's)
CONDITIONS = ("repeated step", "no teacher", "no copy")
SUITE_CONDITIONS = CONDITIONS
KEYS = ("linked", "wrong", "unlinked", "farther", "steps", "loops", "map", "crossed", "extra")
STORED, IN_FACTS = l30.STORED, l30.IN_FACTS
VIEW = ("a path walked one step at a time, the guided step repeated until the goal", "L50 repeated step")

FIRST = ((("t_clear_agent",), 100), (("t_restore",), 200), (("t_clear_rel",), 100), (("t_rel1",), 200),
         (("t_clear",), 100), (("t_ask",), 200), (("t_ask", "t_take"), 100), ((), 100))
NEXT = ((("t_clear_agent",), 100), (("t_copy",), 200), ((), 50), (("t_clear_rel",), 100), (("t_rel2",), 200),
        ((), 50), (("t_clear",), 100), (("t_ask2",), 300), (("t_ask2", "t_take"), 100), ((), 100))


def net_of(condition: str):
    """L45's circuit; its programs' gates stay shut, since the try pointer never leaves its first place."""
    c, net = l45.net_of(condition)
    net.lesion("no copy", "T_copy_excites_copy_agent")
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def step_of(facts) -> dict:
    return {(r, a): b for r, a, b in facts}


def walks_of(facts, a: int, c: int, cycles: int = CYCLES) -> list[tuple[int, ...]]:
    """Every sequence of relations of up to `cycles` steps whose walk from A first reaches C at its last step."""
    step, out = step_of(facts), []
    for k in range(1, cycles + 1):
        for seq in itertools.product(range(STORED), repeat=k):
            x, seen = a, [a]
            for r in seq:
                x = step[(r, x)]
                seen.append(x)
            if x == c and c not in seen[:-1]:
                out.append(seq)
    return out


def distances_from(facts, a: int) -> dict[int, int]:
    """The fewest steps from A to each object it reaches."""
    step, dist, frontier, k = step_of(facts), {a: 0}, [a], 0
    while frontier:
        k += 1
        frontier = list(dict.fromkeys(step[(r, x)] for x in frontier for r in range(STORED)
                                      if step[(r, x)] not in dist))
        dist |= {x: k for x in frontier}
    return dist


def questions_of(facts, rng, steps: int = STEPS) -> list[tuple[int, int, list]]:
    """(A, C, the walks that reach C: empty if none). Paths of two steps: L39's questions, the same draws."""
    if steps == 2:
        base = [(a, c) for a, c, _ in l39.questions_of(facts, rng)]
    else:
        base = []
        for a in range(IN_FACTS):
            dist = distances_from(facts, a)
            base += [(a, c) for c in sorted(dist) if dist[c] == steps]
            unreached = [c for c in range(IN_FACTS) if c != a and dist.get(c, CYCLES + 1) > CYCLES]
            if unreached:
                base.append((a, int(rng.choice(unreached))))
    return [(a, c, walks_of(facts, a, c)) for a, c in base]


def phases_of(seed: int, pick=None) -> tuple:
    """L42's storage (the same draws), then each question: L41's loading and wave, start, and the step repeated."""
    rng = np.random.default_rng((seed, 39))  # L41's draws, replayed to reach its questions' state
    facts = l30.draw(rng)
    for _ in facts:
        rng.random()
    questions = questions_of(facts, rng)
    order = rng.permutation(len(questions))
    if pick is not None:
        chosen = set(pick(questions))
        order = [n for n in order if n in chosen]
    _, stored, _ = l42.phases_of(seed, pick=lambda qs: [])  # the storage alone
    phases = list(stored)

    def phase(on, ms, learn=None, read=None):
        phases.append((set(on), ms, learn, read))

    for n in order:
        a, c, _ = questions[n]
        n = int(n)
        phase({"clear", "clear_res", "clear_prog", "clear_rel", "explore"}, 100, learn=False)
        phase({"explore"}, 50)
        phase({"origin", f"o{a}", "explore"}, 200)
        phase({"explore"}, 50)
        phase({"goal", f"o{c}"}, 200)
        phase(set(), l41.WAVE_MS, read=("wave", n, 0))
        phase({"start"}, 200)
        phase(set(), 50)
        for k in range(1, CYCLES + 1):
            for ticks, ms in (FIRST if k == 1 else NEXT):
                read = (("ask", n, k) if ticks in (("t_ask",), ("t_ask2",))
                        else ("after", n, k) if not ticks and ms == 100 else None)
                phase(set(ticks), ms, read=read)
        phase(set(), 100, read=("end", n, CYCLES))
    return facts, phases, questions


def schedule(args) -> tuple:
    facts, phases, questions = phases_of(args[1])
    events, end, reads = events_of(phases, lambda read, ms: ms if read[0] == "ask" else 100)
    return events, end, (facts, questions, reads)


def walk(facts, a: int, relations) -> list[int]:
    step, out = step_of(facts), [a]
    for r in relations:
        out.append(step[(r, out[-1])])
    return out


def measure(bench, info) -> dict:
    facts, questions, reads = info
    held, found = {}, {}  # held: the relation held at each step the clock let through; found: the step it fired at
    for kind, n, k, t0, t1 in reads:
        if kind == "ask" and n not in found and bench.rate("ask_pa", t0, t1) > 5:
            held.setdefault(n, []).append(int(np.argmax([bench.rate(f"rel_{r}", t0, t1) for r in range(STORED)])))
        if kind in ("ask", "after", "end") and n not in found and bench.rate("found", t0, t1) > 20:
            found[n] = min(k, len(held.get(n, [])))
    out = {k: [] for k in KEYS[:6]}
    trace = []
    for kind, n, k, t0, t1 in reads:
        if kind != "end":
            continue
        a, c, walks = questions[n]
        got = tuple(held.get(n, [])[:found[n]]) if n in found else None
        fewest = min((len(w) for w in walks), default=0)
        if not walks:
            out["unlinked"].append(got is None)
        else:
            right = got in walks
            out["linked" if fewest == STEPS else "farther"].append(right)
            out["wrong"].append(got is not None and not right)
            if right:
                out["steps"].append(len(got) - fewest)
            if fewest == STEPS:
                path = walk(facts, a, held.get(n, [])[:found.get(n, CYCLES)])
                out["loops"].append(len(set(path)) < len(path))
        trace.append((a, c, sorted(walks), None, got))
    learned, crossed = l42.wave_map(bench, facts)
    return ({k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
            | {"map": learned, "crossed": crossed, "extra": l42.extra_pointers(bench, info), "trace": (facts, trace)})


EXPERIMENT = Experiment("L50", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} report seeds, L42's facts, paths of {STEPS} steps walked by one step repeated "
                    f"(up to {CYCLES})")


if __name__ == "__main__":
    main()
