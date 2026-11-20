"""Experiment L38: the relation found by the network, by trying (§3, §9.7, step 3).

In L32 the program of a chain is given: which question, under which relation, at each step. Here a step is
chosen by its outcome. Asked how two objects are related ("A ... B?"), the network tries the relations one after
another: under each it asks for the patient of A, compares the answer with B, held as a goal, and stops on the
relation that gives B, keeping it in its relation register. If none does, it ends with nothing.

The circuit is L31's (L30's facts, roles, relation register, associations and reads, L31's controls), and:
  goal        a register of one object (`held_register`), written by the cue `goal` from the object given
  rp          a pointer over the relations (L21's `position_register`, four places: r0 to r2 and the end),
              set on r0 by `start`, moved one on by `T_next`, the move copied by `T_settle`
  run         a latch set by `start`, through which every pulse of the clock passes (`T_*`), as in L32
  commands    `T_clear_rel` clears the relation register; `T_rel` writes it (`relation`) with the relation pointed
              at (gates of the pointer's items by `T_rel` onto `r0` to `r2`); `T_ask` asks for the patient
  hit         a gate per object, the answer's item through the goal's (`hit_k`: the answer is the goal), which
              sets a latch, `found`; `found` holds `run` off: the relation tried is kept
  end         the pointer's end place sets a latch, `exhausted`, which holds `run` off as well
The clock comes from outside, as in L32: a cycle is clear the relation (100 ms), the relation (200), rest (100),
ask (300), rest (100), next (200), rest (50), settle (200), rest (150); four cycles a question.

The facts are L30's (twelve, r0 and r1 on objects 0 to 5, each stored once). The questions, learning off: for
each fact (r, A, B), "A ... B?" (12), the answer r; and for each object A, an object B it acts on under no
relation (6), the answer none. A question: clear (100), rest (50), A as agent (200), rest (50), B as goal
(200), rest (100), start (200), rest (50), then four cycles. The relation found: the relation register's item
over the last 200 ms of the question, if `found` fired; none otherwise.

  search          as above
  pointer stuck   the pointer never moves: only r0 is tried
  no goal         the hit gates are open whatever the goal: the first answer stops the search
  no hit          the hit gates don't set `found`: the search never stops on a match

Measures:
  linked        share of the linked pairs whose relation is found right
  wrong         share of the linked pairs given another relation
  unlinked      share of the unlinked pairs answered with none
  cycles        mean cycles asked before the search stopped, for linked pairs found right
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l38_lif_relation_search.py
L38_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L38_GPU=n, n copies at a time.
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
import l32_lif_program as l32  # noqa: E402  (its settings)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.lif.net import Names  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L38_SEEDS", 20)))
OBJECTS, RELATIONS, ROLES, ASKS = l30.OBJECTS, l30.RELATIONS, l30.ROLES, l30.ASKS
CYCLES = RELATIONS + 1
TICKS = ("t_clear_rel", "t_rel", "t_ask", "t_next", "t_settle")
HERE = [f"rp_h{q}" for q in range(1, RELATIONS + 1)]  # the pointer's other places, never perceived
LOAD = ("clear_prog", "start", "goal", *HERE)
CONDITIONS = ("search", "pointer stuck", "no goal", "no hit")
KEYS = ("linked", "wrong", "unlinked", "cycles")
# Settings, as L32's (the pulses through run, the buses, the pointer, run's latch, the stop's latches)
TICK, BUS, PTR, RUN = l32.TICK, l32.BUS, l32.PTR, l32.RUN
STOP = l32.HALT  # `found` and `exhausted`: latches reset by clear_prog, as L32's halt
GOAL = {"w_relay": 10.0, "w_hold": 20.0} | l28.settings("L38_GOAL")  # the goal register (as L30's relation)
HIT = {"w_relay": 10.0, "w_hold": 20.0} | l28.settings("L38_HIT")  # the hit gates
WIRE = {"tick": l32.WIRE["tick"],  # a pulse onto the input it drives
        "bus": 10.0,  # a pointer's gate onto its relation
        "hit": 10.0,  # a hit gate onto found
        "end": 20.0,  # the pointer's end onto exhausted
        "stop": l32.WIRE["halt"],  # found or exhausted onto run
        "clear": 40.0,  # clear_prog onto the pointer's places
        } | l28.settings("L38_WIRE")


def net_of(condition: str):
    c, l31_net = l31.net_of("chains")
    net = l31_net.extend("chains")
    answer = net.each("f_ans", OBJECTS)
    inputs = Names({name: net[name] for name in (*l31.INPUTS,)})

    with net.part("inputs: the clock's pulses and the question's loading"):
        tick = net.sources(*TICKS)
        load = net.sources(*LOAD)

    with net.part("the goal: an object held, written by the cue goal"):
        goal = net.held_register("goal", [inputs[f"o{k}"] for k in range(OBJECTS)], load.goal, load.clear_prog,
                                 **GOAL).items

    with net.part("the pointer: a relation, moved one on by T_next, the move copied by T_settle"):
        steps = [] if condition == "pointer stuck" else [(q, 0, q + 1) for q in range(RELATIONS)]
        net.position_register("rp", RELATIONS + 1, ["T_next"], [load.start, *HERE], "T_settle", steps,
                              clear="T_clear_rel", disinhibit=True, **PTR)
        for q in range(RELATIONS + 1):  # emptied before a question: its end place would hold the search off
            load.clear_prog.inhibits(f"rp_{q}", WIRE["clear"])
            load.clear_prog.inhibits(f"rp_next_{q}", WIRE["clear"])

    with net.part("run, which lets the clock through, and the latches that hold it off"):
        run = net.latch("run", set=load.start, reset="found", **RUN)
        found = net.latch("found", set="hit_sum", reset=load.clear_prog, **STOP)
        exhausted = net.latch("exhausted", set=f"rp_{RELATIONS}", reset=load.clear_prog, **STOP)
        exhausted.inhibits(run, WIRE["stop"])

    with net.part("the clock through run"):
        T = Names({name: net.gate("T" + name[1:], tick[name], by=run, **TICK) for name in TICKS})

    with net.part("commands: the relation pointed at written, then the patient asked"):
        T.t_clear_rel.excites(inputs.clear_rel, WIRE["tick"])
        T.t_rel.excites(inputs.relation, WIRE["tick"])
        T.t_ask.excites(inputs.ask_pa, WIRE["tick"])
        for r in range(RELATIONS):
            net.gate(f"t_rel_r{r}", f"rp_{r}", by=T.t_rel, **BUS).excites(inputs[f"r{r}"], WIRE["bus"])

    with net.part("the hit: the answer is the goal"):
        hits = net.population("hit_sum")
        for k in range(OBJECTS):
            gate = net.gate(f"hit_{k}", answer[k], by=goal[k], **HIT)
            net.lesion("no hit", gate.excites(hits, WIRE["hit"]))
            net.lesion("no goal", f"hit_{k}_held")  # the gate open whatever the goal
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def phases_of(seed: int, pick=None) -> tuple:
    """The facts, the phases of the whole run (inputs on, ms, learning, a read at its end) and the questions;
    `pick(questions)` gives the indices of the questions to ask (all by default; the motif viewer asks a few)."""
    rng = np.random.default_rng((seed, 38))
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
    linked = {(a, b): r for r, a, b in facts}
    questions = [(a, b, r) for (a, b), r in linked.items()]
    for a in range(l30.IN_FACTS):  # an object A acts on under no relation
        others = [b for b in range(l30.IN_FACTS) if b != a and (a, b) not in linked]
        questions.append((a, int(rng.choice(others)), None))
    order = rng.permutation(len(questions))
    if pick is not None:
        chosen = set(pick(questions))
        order = [n for n in order if n in chosen]
    for n in order:
        a, b, _ = questions[n]
        phase({"clear", "clear_res", "clear_prog", "clear_rel"}, 100, learn=False)
        phase(set(), 50)
        phase({"agent", f"o{a}"}, 200)
        phase(set(), 50)
        phase({"goal", f"o{b}"}, 200)
        phase(set(), 100)
        phase({"start"}, 200)
        phase(set(), 50)
        for k in range(CYCLES):
            for ticks, ms in ((("t_clear_rel",), 100), (("t_rel",), 200), ((), 100), (("t_ask",), 300), ((), 100),
                              (("t_next",), 200), ((), 50), (("t_settle",), 200)):
                phase(set(ticks), ms, read=("ask", int(n), k) if ticks == ("t_ask",) else None)
            phase(set(), 150, read=("end", int(n), k) if k == CYCLES - 1 else None)
    return facts, phases, questions


def schedule(args) -> tuple:
    facts, phases, questions = phases_of(args[1])
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, n, True) for n in sorted(on - held)] + [(t, n, False) for n in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            window = 200 if read[0] == "end" else 300  # a question: its whole phase (found can cut it short)
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, questions, reads)


def measure(bench, info) -> dict:
    facts, questions, reads = info
    asked, found = {}, {}
    for kind, n, k, t0, t1 in reads:
        if kind == "ask":  # was a question asked in this cycle (the search still running)?
            asked.setdefault(n, []).append(bench.rate("ask_pa", t0, t1) > 5)
        # did the search stop on a match? `found` fires as it does, then fades over the cycles left
        found[n] = max(found.get(n, 0.0), bench.rate("found", t0, t1))
    out = {k: [] for k in KEYS}
    trace = []
    for kind, n, k, t0, t1 in reads:
        if kind != "end":
            continue
        a, b, want = questions[n]
        hit = found[n] > 20
        rates = [bench.rate(f"rel_{r}", t0, t1) for r in range(RELATIONS)]
        got = int(np.argmax(rates)) if hit and max(rates) > 5 else None
        if want is None:
            out["unlinked"].append(got is None)
        else:
            out["linked"].append(got == want)
            out["wrong"].append(got is not None and got != want)
            if got == want:
                out["cycles"].append(sum(asked.get(n, [])))
        trace.append((a, b, want, got))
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

    per = int(os.environ.get("L38_GPU")) if os.environ.get("L38_GPU", "1") != "1" else len(jobs)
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
    print(f"{len(SEEDS)} seeds, {l30.STORED * l30.IN_FACTS} facts, 18 questions per seed, up to {CYCLES} "
          f"relations tried" + (", on the GPU" if os.environ.get("L38_GPU") else "") + ".\n")
    print(f"  {'condition':<14}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L38_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L38_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<14}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L38_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
