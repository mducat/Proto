"""Experiment L39: a path of two steps found by trying (§3, §9.7, step 3).

L38 found the relation linking two objects in one step. Here the network finds a path of two: asked how A is
related to C through some B, it tries the four programs of two relations (r0 then r0, r0 then r1, r1 then r0, r1
then r1). Under each it puts A back as agent, asks for its patient under the first relation, copies the answer
into the agent's role, asks again under the second, and compares that answer with C, held as a goal. It stops on
the program that reaches C, which its pointer holds; if none does, it ends with nothing.

The circuit is L31's (the facts, roles, relation register, associations and reads, the result register and the
copies), and:
  orig        a register of one object, written by the cue `origin`: A, put back as agent at each try
  goal        a register of one object, written by the cue `goal`: C
  pp          a pointer over the programs (L21's `position_register`, five places: the four programs and the end),
              set on the first by `start`, moved one on by `T_next`, the move copied by `T_settle`
  run         a latch set by `start`, through which every pulse of the clock passes (`T_*`), as in L32
  commands    T_clear_agent clears the agent's role (then T_restore writes A into it, through a gate per object
              of `orig`); T_clear_rel clears the relation register, T_rel1 and T_rel2 write the program's first and
              second relation (gates of the pointer's items onto r0 and r1); T_clear clears the result; T_ask asks
              for the patient, T_take keeps the answer; T_clear_agent again, then T_copy writes the result into
              the agent's role (L31's copy); T_ask2 asks the second step
  hit         a gate per object, the answer's item through the goal's, onto `hit_sum`; counted only during the
              second step (a gate of `hit_sum` by T_ask2), it sets `found`, which holds `run` off
  end         the pointer's end place sets `exhausted`, which holds `run` off as well
A try (one program), on a clock from outside: clear the agent (100 ms), A back (200), clear the relation (100),
the first relation (200), clear the result (100), ask (200), ask and take (100), rest (100), clear the agent
(100), copy (200), rest (50), clear the relation (100), the second relation (200), rest (50), ask (300), next
(200), rest (50), settle (200), rest (100). Five tries a question.

The facts are L30's (twelve, r0 and r1 on objects 0 to 5). For each object A and each program whose path from A
ends on an object C that is neither A nor one of A's patients in one step: "A ... C?", the answer the programs
that reach C. For each A, an object C no program reaches (and not one of A's patients): the answer none. A
question: clear (100), rest (50), A as origin (200), rest (50), C as goal (200), rest (100), start (200), rest
(50), then five tries. The program found: the pointer's item over the last 200 ms, if `found` fired.

  search          as above
  pointer stuck   the pointer never moves: only r0 then r0 is tried
  no goal         the hit gates open whatever the goal: the first second step answered stops the search
  no copy         the result isn't copied into the agent's role: the second step asks about A again

Measures: linked (share of the linked questions given a program that reaches C), wrong (given a program that
doesn't), unlinked (share of the unlinked answered none), tries (programs tried, for the linked found right).
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l39_lif_path_search.py
L39_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L39_GPU=n, n copies at a time.
"""

import gc
import itertools
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l30_lif_relations as l30  # noqa: E402  (its facts)
import l31_lif_cross_chains as l31  # noqa: E402  (its circuit)
import l32_lif_program as l32  # noqa: E402  (its settings)
import l38_lif_relation_search as l38  # noqa: E402  (its settings)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.lif.net import Names  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L39_SEEDS", 20)))
OBJECTS, ROLES, STORED, IN_FACTS = l30.OBJECTS, l30.ROLES, l30.STORED, l30.IN_FACTS
PROGRAMS = list(itertools.product(range(STORED), repeat=2))  # (first relation, second relation)
TRIES = len(PROGRAMS) + 1
TICKS = ("t_clear_agent", "t_restore", "t_clear_rel", "t_rel1", "t_rel2", "t_clear", "t_ask", "t_take", "t_copy",
         "t_ask2", "t_next", "t_settle")
HERE = [f"pp_h{q}" for q in range(1, TRIES)]
LOAD = ("clear_prog", "start", "origin", "goal", *HERE)
CONDITIONS = ("search", "pointer stuck", "no goal", "no copy")
KEYS = ("linked", "wrong", "unlinked", "tries")
TICK, BUS, PTR, RUN, STOP, GOAL, HIT = l38.TICK, l38.BUS, l38.PTR, l38.RUN, l38.STOP, l38.GOAL, l38.HIT
RESTORE = {"w_relay": 10.0, "w_hold": 20.0} | l28.settings("L39_RESTORE")  # A put back as agent
WIRE = l38.WIRE | {"restore": 32.0} | l28.settings("L39_WIRE")  # a restore gate onto the agent's item (a copy's)


def net_of(condition: str, binding=None):
    """The circuit as a `Net`; `binding` is passed to L30's (`l30.net_of`): the units the associations learn from
    (L40: recruited by use)."""
    c, l31_net = l31.net_of("chains", binding)
    net = l31_net.extend("chains")
    answer, agents = net.each("f_ans", OBJECTS), net.each("f_0", OBJECTS)
    inputs = Names({name: net[name] for name in l31.INPUTS})
    objects = [inputs[f"o{k}"] for k in range(OBJECTS)]

    with net.part("inputs: the clock's pulses and the question's loading"):
        tick = net.sources(*TICKS)
        load = net.sources(*LOAD)

    with net.part("the origin and the goal: an object each, written by its cue"):
        orig = net.held_register("orig", objects, load.origin, load.clear_prog, **GOAL).items
        goal = net.held_register("goal", objects, load.goal, load.clear_prog, **GOAL).items

    with net.part("the pointer: a program, moved one on by T_next, the move copied by T_settle"):
        steps = [] if condition == "pointer stuck" else [(q, 0, q + 1) for q in range(len(PROGRAMS))]
        net.position_register("pp", TRIES, ["T_next"], [load.start, *HERE], "T_settle", steps,
                              clear="T_clear_rel", disinhibit=True, **PTR)
        for q in range(TRIES):
            load.clear_prog.inhibits(f"pp_{q}", WIRE["clear"])
            load.clear_prog.inhibits(f"pp_next_{q}", WIRE["clear"])

    with net.part("run, which lets the clock through, and the latches that hold it off"):
        run = net.latch("run", set=load.start, reset="found", **RUN)
        net.latch("found", set="hit_now", reset=load.clear_prog, **STOP)
        net.latch("exhausted", set=f"pp_{len(PROGRAMS)}", reset=load.clear_prog, **STOP).inhibits(run, WIRE["stop"])

    with net.part("the clock through run"):
        T = Names({name: net.gate("T" + name[1:], tick[name], by=run, **TICK) for name in TICKS})

    with net.part("commands: A back as agent, the first step, the copy, the second step"):
        T.t_clear_agent.excites(inputs.clear_agent, WIRE["tick"])
        for k in range(OBJECTS):
            net.gate(f"restore_{k}", orig[k], by=T.t_restore, **RESTORE).excites(agents[k], WIRE["restore"])
        T.t_clear_rel.excites(inputs.clear_rel, WIRE["tick"])
        T.t_rel1.excites(inputs.relation, WIRE["tick"])
        T.t_rel2.excites(inputs.relation, WIRE["tick"])
        for p, (first, second) in enumerate(PROGRAMS):
            net.gate(f"rel1_p{p}", f"pp_{p}", by=T.t_rel1, **BUS).excites(inputs[f"r{first}"], WIRE["bus"])
            net.gate(f"rel2_p{p}", f"pp_{p}", by=T.t_rel2, **BUS).excites(inputs[f"r{second}"], WIRE["bus"])
        T.t_clear.excites(inputs.clear_res, WIRE["tick"])
        T.t_ask.excites(inputs.ask_pa, WIRE["tick"])
        T.t_take.excites(inputs.take, WIRE["tick"])
        net.lesion("no copy", T.t_copy.excites(inputs.copy_agent, WIRE["tick"]))
        T.t_ask2.excites(inputs.ask_pa, WIRE["tick"])

    with net.part("the hit: the answer of the second step is the goal"):
        hits = net.population("hit_sum")
        for k in range(OBJECTS):
            net.gate(f"hit_{k}", answer[k], by=goal[k], **HIT).excites(hits, WIRE["hit"])
            net.lesion("no goal", f"hit_{k}_held")
        net.gate("hit_now", hits, by=T.t_ask2, **HIT)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def questions_of(facts, rng) -> list[tuple[int, int, set]]:
    """(A, C, the programs that reach C from A: empty if none)."""
    step = {(r, a): b for r, a, b in facts}
    near = {a: {step[(r, a)] for r in range(STORED)} for a in range(IN_FACTS)}
    out = []
    for a in range(IN_FACTS):
        reach = {}
        for p, (first, second) in enumerate(PROGRAMS):
            reach.setdefault(step[(second, step[(first, a)])], set()).add(p)
        for c, programs in sorted(reach.items()):
            if c != a and c not in near[a]:
                out.append((a, c, programs))
        unreached = [c for c in range(IN_FACTS) if c != a and c not in near[a] and c not in reach]
        if unreached:
            out.append((a, int(rng.choice(unreached)), set()))
    return out


def phases_of(seed: int, pick=None) -> tuple:
    rng = np.random.default_rng((seed, 39))
    facts = l30.draw(rng)
    phases = []

    def phase(on, ms, learn=None, read=None):
        phases.append((set(on), ms, learn, read))

    for r, a, b in facts:  # storing, as in L30
        phase({"clear", "clear_res"}, 100, learn=False)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200, learn=True)
        phase(set(), 300)
    questions = questions_of(facts, rng)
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
        phase({"clear", "clear_res", "clear_prog", "clear_rel"}, 100, learn=False)
        phase(set(), 50)
        phase({"origin", f"o{a}"}, 200)
        phase(set(), 50)
        phase({"goal", f"o{c}"}, 200)
        phase(set(), 100)
        phase({"start"}, 200)
        phase(set(), 50)
        for k in range(TRIES):
            for ticks, ms in try_ticks:
                read = ("try", int(n), k) if ticks == ("t_ask2",) else None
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
            window = ms if read[0] == "try" else 100
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, questions, reads)


def measure(bench, info) -> dict:
    facts, questions, reads = info
    found, tried = {}, {}
    for kind, n, k, t0, t1 in reads:
        found[n] = max(found.get(n, 0.0), bench.rate("found", t0, t1))
        if kind == "try":
            tried.setdefault(n, []).append(bench.rate("ask_pa", t0, t1) > 5)
    out = {k: [] for k in KEYS}
    trace = []
    for kind, n, k, t0, t1 in reads:
        if kind != "end":
            continue
        a, c, programs = questions[n]
        rates = [bench.rate(f"pp_{p}", t0, t1) for p in range(len(PROGRAMS))]
        got = int(np.argmax(rates)) if found[n] > 20 and max(rates) > 5 else None
        if not programs:
            out["unlinked"].append(got is None)
        else:
            out["linked"].append(got in programs)
            out["wrong"].append(got is not None and got not in programs)
            if got in programs:
                out["tries"].append(sum(tried.get(n, [])))
        trace.append((a, c, sorted(programs), got))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": (facts, trace)}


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

    per = int(os.environ.get("L39_GPU")) if os.environ.get("L39_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("search")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STORED * IN_FACTS} facts, programs of two steps tried in turn"
          + (", on the GPU" if os.environ.get("L39_GPU") else "") + ".\n")
    print(f"  {'condition':<14}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L39_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L39_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<14}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L39_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
