"""Experiment L41: the path search ordered by a wave over the facts (§3, §9.7, step 3; L26's planner).

L39 found paths of two steps by trying the four programs of two relations in a fixed order: 2.30 tries on average
for the paths it found. What it had learned played no part in the order. Here the facts, as they are stored, also
teach L26's wave: objects are its places and relations its moves, a fact "x r y" a transition from x to y. Asked
"A ... C?", the goal C starts a wave backward through what was learned, and each object it reaches holds a pointer
to the relation that leads one step closer to C. The first try follows the pointers: the relation of the pointer
at A, the answer B carried into the agent's role, then the relation of the pointer at B. If it doesn't reach C, the
search goes on through L39's four programs.

The circuit is L39's (L31's facts, roles, relation register, associations and reads, result and copies; the origin
and goal registers; run, found, exhausted; the commands; the hit), and:
  w           L26's learning wave (`motifs.learning_wave`): a place latch per object, set by the goal's item; a
              comparator per pair (object, relation), taught by L30's conjunction for the pair (`pcj`, it fires
              while the agent and the relation are held), excited through plastic synapses by every place; the
              patient's item is seen by its place, and `explore`, on while facts are stored, inhibits the places so
              that seeing one sets nothing: storing "x r y", y's place binds to the comparator (x, r)
  wk          a pointer per pair, set by its comparator (`motifs.pointers`); `clear_prog` empties the wave and them
  guide       a gate per pair, the pointer through the agent's item, onto `lead_r`; the relation the pointers at the
              agent lead to is written by T_rel1 and T_rel2 while the try pointer is on its first place
  pp          L39's pointer over the tries, with six places: the guided try, the four programs, the end
Storing is L39's with `explore` on. A question is L39's with 600 ms for the wave after the goal is written, and six
tries.

  ordered                  as above
  no teacher               the lesion of the conjunctions onto the comparators: the wave learns nothing, no
                           pointer is set, the guided try writes no relation, and L39's search follows
  no own-place inhibition  the lesion of each place onto its comparators: a comparator fires whenever the place it
                           leads to is on, so every learned pair sets its pointer, toward the goal or not

Measures: linked, wrong, unlinked (as L39's), tries (tries made, for the linked found right), first (share of the
linked questions found by the guided try), map (share of the 12 stored pairs whose comparator's strongest learned
weight comes from the patient's place, above 1 mV). Means over 20 seeds with standard errors. Functional markers
only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l41_lif_ordered_search.py
L41_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L41_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l30_lif_relations as l30  # noqa: E402  (its facts)
import l31_lif_cross_chains as l31  # noqa: E402  (its circuit)
import l39_lif_path_search as l39  # noqa: E402  (its settings, questions and clock)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.lif.net import Names  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L41_SEEDS", 20)))
OBJECTS, ROLES, STORED, IN_FACTS = l30.OBJECTS, l30.ROLES, l30.STORED, l30.IN_FACTS
PROGRAMS = l39.PROGRAMS
TRIES = 1 + len(PROGRAMS) + 1  # the guided try, the four programs, the end
TICKS = l39.TICKS
HERE = [f"pp_h{q}" for q in range(1, TRIES)]
LOAD = ("clear_prog", "start", "origin", "goal", "explore", *HERE)
CONDITIONS = ("ordered", "no teacher", "no own-place inhibition")
KEYS = ("linked", "wrong", "unlinked", "tries", "first", "map", "crossed")
WAVE_MS = float(os.environ.get("L41_WAVE_MS", 600))
TICK, BUS, RUN, STOP, GOAL, HIT = l39.TICK, l39.BUS, l39.RUN, l39.STOP, l39.GOAL, l39.HIT
PTR = l39.PTR | {"w_self": 0.7} | l28.settings("L41_PTR")  # the try pointer: L32's, its places held a little
# more (0.7, not 0.65): a guided try found leaves five tries of silence, and on some draws a place faded within a try
RESTORE, WIRE = l39.RESTORE, l39.WIRE | l28.settings("L41_WIRE")
# L26's wave, as it set it, but for the explore inhibition (60 mV, not 30): at 30 the places a stored fact's
# comparators reach fire while exploring, and the teacher binds them too; the pointers are L26's (defaults)
WAVE = {"w_place_rec": 0.6, "a_plus": 0.5, "w_explore": 60.0, "w_see": 64.0} | l28.settings("L41_WAVE")
POINT = {} | l28.settings("L41_POINT")
_GUIDE = {"w_relay": 62.0, "w_hold": 20.0, "w_release": 10.0, "use": 0.2, "recovery": 50.0} | l28.settings("L41_GUIDE")
GUIDE = {"w_relay": _GUIDE["w_relay"], "w_hold": _GUIDE["w_hold"], "w_release": _GUIDE["w_release"],
         "depress": (_GUIDE["use"], _GUIDE["recovery"]) if _GUIDE["use"] else None}  # the pointers read at the agent,
# through depressing synapses as L30's conjunctions read the roles: a pointer drives its gate about as much whatever
# its rate, which runs from 50 to 300 Hz
SEEN = {"w_relay": 10.0, "w_hold": 20.0} | l28.settings("L41_SEEN")  # the patient seen while exploring
VIEW = ("a path of two steps, the first try guided by a wave over the facts", "L41 ordered search")


def net_of(condition: str, binding=None):
    """The circuit as a `Net` (L39's, with the wave, its pointers and the guided try)."""
    c, l31_net = l31.net_of("chains", binding)
    net = l31_net.extend("chains")
    answer, agents, patients = net.each("f_ans", OBJECTS), net.each("f_0", OBJECTS), net.each("f_1", OBJECTS)
    inputs = Names({name: net[name] for name in l31.INPUTS})
    objects = [inputs[f"o{k}"] for k in range(OBJECTS)]

    with net.part("inputs: the clock's pulses and the question's loading"):
        tick = net.sources(*TICKS)
        load = net.sources(*LOAD)

    with net.part("the origin and the goal: an object each, written by its cue"):
        orig = net.held_register("orig", objects, load.origin, load.clear_prog, **GOAL).items
        goal = net.held_register("goal", objects, load.goal, load.clear_prog, **GOAL).items

    with net.part("the wave: from the goal backward through the facts, learned as they are stored (L26's)"):
        pairs = [(x, r) for x in range(OBJECTS) for r in range(STORED)]
        # the patient is seen only while exploring: after a fact it stays held, and would start a wave of its own
        seen = [net.gate(f"seen_{y}", patients[y], by=load.explore, **SEEN) for y in range(OBJECTS)]
        wave = net.learning_wave("w", OBJECTS, STORED, goal, seen, {(x, r): f"pcj_{r}_{x}" for x, r in pairs},
                                 load.clear_prog, load.explore, **WAVE)
        net.lesion("no teacher", *[f"wx{x}_{r}_taught" for x, r in pairs])
        net.lesion("no own-place inhibition", *[f"wx{x}_{r}_down" for x, r in pairs])
        pointer = net.pointers("wk", {(x, r): wave.comparators[x][r] for x, r in pairs}, load.clear_prog, **POINT)
        for q in range(OBJECTS):  # the wave cleared whole: a place left at a few hertz starts it again
            load.clear_prog.inhibits(wave.places[q], WIRE["clear"])
            for r in range(STORED):
                load.clear_prog.inhibits(wave.comparators[q][r], WIRE["clear"])
        for x, r in pairs:  # nothing is pointed while exploring (the teacher fires the comparators then) or loading
            load.clear_prog.inhibits(pointer[(x, r)], WIRE["clear"])
            load.explore.inhibits(pointer[(x, r)], WAVE["w_explore"])

    with net.part("the tries: the guided one, the four programs, the end; moved by T_next, the move copied by T_settle"):
        steps = [(q, 0, q + 1) for q in range(TRIES - 1)]
        net.position_register("pp", TRIES, ["T_next"], [load.start, *HERE], "T_settle", steps,
                              clear="T_clear_rel", disinhibit=True, **PTR)
        for q in range(TRIES):
            load.clear_prog.inhibits(f"pp_{q}", WIRE["clear"])
            load.clear_prog.inhibits(f"pp_next_{q}", WIRE["clear"])

    with net.part("run, which lets the clock through, and the latches that hold it off"):
        run = net.latch("run", set=load.start, reset="found", **RUN)
        net.latch("found", set="hit_now", reset=load.clear_prog, **STOP)
        net.latch("exhausted", set=f"pp_{TRIES - 1}", reset=load.clear_prog, **STOP).inhibits(run, WIRE["stop"])

    with net.part("the clock through run"):
        T = Names({name: net.gate("T" + name[1:], tick[name], by=run, **TICK) for name in TICKS})

    with net.part("the guide: the relation the pointers at the agent lead to, while the guided try is on"):
        for x, r in pairs:
            net.gate(f"guide_{x}_{r}", pointer[(x, r)], by=agents[x], **GUIDE).excites(f"lead_{r}", WIRE["bus"])
        for r in range(STORED):
            net.population(f"lead_{r}")
            net.gate(f"lead_on_{r}", f"lead_{r}", by="pp_0", **BUS).excites(f"go_{r}", WIRE["bus"])
            net.population(f"go_{r}")
            for step in (1, 2):
                net.gate(f"rel{step}_g{r}", f"go_{r}", by=T[f"t_rel{step}"], **BUS).excites(inputs[f"r{r}"], WIRE["bus"])

    with net.part("commands: A back as agent, the first step, the copy, the second step (L39's)"):
        T.t_clear_agent.excites(inputs.clear_agent, WIRE["tick"])
        for k in range(OBJECTS):
            net.gate(f"restore_{k}", orig[k], by=T.t_restore, **RESTORE).excites(agents[k], WIRE["restore"])
        T.t_clear_rel.excites(inputs.clear_rel, WIRE["tick"])
        T.t_rel1.excites(inputs.relation, WIRE["tick"])
        T.t_rel2.excites(inputs.relation, WIRE["tick"])
        for p, (first, second) in enumerate(PROGRAMS):
            net.gate(f"rel1_p{p}", f"pp_{p + 1}", by=T.t_rel1, **BUS).excites(inputs[f"r{first}"], WIRE["bus"])
            net.gate(f"rel2_p{p}", f"pp_{p + 1}", by=T.t_rel2, **BUS).excites(inputs[f"r{second}"], WIRE["bus"])
        T.t_clear.excites(inputs.clear_res, WIRE["tick"])
        T.t_ask.excites(inputs.ask_pa, WIRE["tick"])
        T.t_take.excites(inputs.take, WIRE["tick"])
        T.t_copy.excites(inputs.copy_agent, WIRE["tick"])
        T.t_ask2.excites(inputs.ask_pa, WIRE["tick"])

    with net.part("the hit: the answer of the second step is the goal"):
        hits = net.population("hit_sum")
        for k in range(OBJECTS):
            net.gate(f"hit_{k}", answer[k], by=goal[k], **HIT).excites(hits, WIRE["hit"])
        net.gate("hit_now", hits, by=T.t_ask2, **HIT)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def phases_of(seed: int, pick=None) -> tuple:
    """L39's facts and questions (the same draws), facts stored with `explore` on, the wave given its time."""
    rng = np.random.default_rng((seed, 39))
    facts = l30.draw(rng)
    phases = []

    def phase(on, ms, learn=None, read=None):
        phases.append((set(on), ms, learn, read))

    for r, a, b in facts:  # storing, as in L39, exploring
        phase({"clear", "clear_res", "explore"}, 100, learn=False)
        phase({"explore"}, 50)
        phase({"relation", f"r{r}", "explore"}, 200)
        phase({"explore"}, 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}", "explore"}, 200)
        phase({"explore"}, 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}", "explore"}, 200, learn=True)
        phase({"explore"}, 300)
    questions = l39.questions_of(facts, rng)
    order = rng.permutation(len(questions))
    if pick is not None:
        chosen = set(pick(questions))
        order = [n for n in order if n in chosen]
    try_ticks = ((("t_clear_agent",), 100), (("t_restore",), 200), (("t_clear_rel",), 100), (("t_rel1",), 200),
                 (("t_clear",), 100), (("t_ask",), 200), (("t_ask", "t_take"), 100), ((), 100),
                 (("t_clear_agent",), 100), (("t_copy",), 200), ((), 50), (("t_clear_rel",), 100),
                 (("t_rel2",), 200), ((), 50), (("t_ask2",), 300), (("t_next",), 200), ((), 50),
                 (("t_settle",), 200), ((), 100))
    for n in order:
        a, c, _ = questions[n]
        # `explore` holds the wave off through the clear and the origin: a place or a pointer left at a few hertz
        # by the question before would start it again before the goal is given
        phase({"clear", "clear_res", "clear_prog", "clear_rel", "explore"}, 100, learn=False)
        phase({"explore"}, 50)
        phase({"origin", f"o{a}", "explore"}, 200)
        phase({"explore"}, 50)
        phase({"goal", f"o{c}"}, 200)
        phase(set(), WAVE_MS)
        phase({"start"}, 200)
        phase(set(), 50)
        for k in range(TRIES):
            for ticks, ms in try_ticks:  # the relation held is read at each step of the guided try
                read = (("try", int(n), k) if ticks == ("t_ask2",)
                        else ("rel1", int(n), k) if ticks == ("t_ask",) and k == 0 else None)
                phase(set(ticks), ms, read=read)
        phases[-1] = (*phases[-1][:3], ("end", int(n), 0))
    return facts, phases, questions


def schedule(args) -> tuple:
    facts, phases, questions = phases_of(args[1])
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, x, True) for x in sorted(on - held)] + [(t, x, False) for x in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            window = ms if read[0] in ("try", "rel1") else 100
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, questions, reads)


def wave_map(bench, facts) -> tuple[float, float]:
    """Share of the stored pairs whose comparator's strongest learned weight comes from the patient's place; and
    share of them that learned another place too (above a fifth of the patient's weight)."""
    w = bench.weights([f"w{q}" for q in range(OBJECTS)],
                      [f"wx{x}_{r}" for x in range(OBJECTS) for r in range(STORED)], plastic=True)
    right = [w[b, a * STORED + r] > 1 and int(np.argmax(w[:, a * STORED + r])) == b for r, a, b in facts]
    crossed = [any(w[q, a * STORED + r] > w[b, a * STORED + r] / 5 for q in range(OBJECTS) if q != b)
               for r, a, b in facts]
    return float(np.mean(right)), float(np.mean(crossed))


def measure(bench, info, mapping=None) -> dict:
    """L39's measures, the guided try's, and the wave's map (`mapping(bench, facts)`, by default L41's)."""
    facts, questions, reads = info
    # the program found: the try pointer's place in the window where `found` first fires (above 20 Hz), the goal
    # reached; after a guided try found, five tries of silence follow, in which `found` and the pointer fade
    found, tried, guided = {}, {}, {}  # guided: the relations held at the guided try's two steps

    def held(t0, t1) -> int:
        return int(np.argmax([bench.rate(f"rel_{r}", t0, t1) for r in range(STORED)]))
    for kind, n, k, t0, t1 in reads:  # in the order of time: a question's rel1 comes before its first try
        if n not in found and bench.rate("found", t0, t1) > 20:
            rates = [bench.rate(f"pp_{q}", t0, t1) for q in range(TRIES - 1)]
            found[n] = int(np.argmax(rates)) if max(rates) > 5 else None
        if kind == "try":
            tried.setdefault(n, []).append(bench.rate("ask_pa", t0, t1) > 5)
        if kind in ("rel1", "try") and k == 0:
            guided.setdefault(n, []).append(held(t0, t1))
    out = {k: [] for k in KEYS}
    trace = []
    for kind, n, k, t0, t1 in reads:
        if kind != "end":
            continue
        a, c, programs = questions[n]
        place = found.get(n)
        first, second = guided.get(n, [0, 0])
        got = None if place is None else PROGRAMS.index((first, second)) if place == 0 else place - 1
        if not programs:
            out["unlinked"].append(got is None)
        else:
            out["linked"].append(got in programs)
            out["wrong"].append(got is not None and got not in programs)
            out["first"].append(place == 0 and got in programs)
            if got in programs:
                out["tries"].append(sum(tried.get(n, [])))
        trace.append((a, c, sorted(programs), place, got))
    learned, crossed = (mapping or wave_map)(bench, facts)
    return ({k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
            | {"map": learned, "crossed": crossed, "trace": (facts, trace)})


def run(args) -> dict:
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return measure(bench, info)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L41_GPU")) if os.environ.get("L41_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("ordered")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STORED * IN_FACTS} facts, a try guided by a wave over the facts, then programs of "
          f"two steps in turn" + (", on the GPU" if os.environ.get("L41_GPU") else "") + ".\n")
    print(f"  {'condition':<24}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L41_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L41_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<24}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L41_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
