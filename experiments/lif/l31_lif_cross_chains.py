"""Experiment L31: recalls chained across relations (§3, §9.7, step 3).

L29 chained recalls on facts of one relation; L30 bound facts of several relations by conjunctions. Here a
chain asks each step under a relation of its own: "who hit the one A helped?" needs the patient of A under
"helps" recalled, put in the patient's place, the relation held changed to "hits", and the agent asked for.
The circuit is L30's with L29's result register and copies, and one more input:
  clear_rel   empties the relation register alone (L30's `clear` empties the roles too), so that the relation
              can be changed while the object stays held in its role
A step, on a clock given from outside: clear the result (100 ms), rest (50), the question (200, `take` on for
its last 100), rest (100), copy into the role the next question gives (200, the other role cleared), rest
(100), clear the relation (100), the next relation with its cue (200), rest (100).

The facts are L30's: twelve facts of two relations on objects 0 to 5, each object acting on another object
under each; the third relation is never stored. For each of the six objects, six chains (36 per seed, in a
random order), each started by clearing, then its first relation (200 ms), rest (50), the object with its
role's cue (200), rest (100):
  same 2                patient of under r0, patient of under r0 (L29's, on L30's circuit)
  mixed 2               patient of under r0, then under r1
  mixed back 2          agent of under r1, then under r0
  mixed there and back  patient of under r0, agent of under r1 (never gives A back)
  alternating 3         patient of under r0, r1, r0
  dead end              patient of under r0, then under r2, never stored: the second step should give nothing
An answer: the object whose answer population fires most over the last 150 ms of the question, above 5 Hz.

  chains            as above
  relation kept     the relation is never changed: the first is held through the chain (same clock, no inputs)
  relation ignored  L30's lesion: the conjunctions open whatever the relation
  no result         L29's lesion: the copy reads the answer itself while the question is on

Measures:
  same 2, ..., alternating 3   share of chains whose every step is right
  dead end          share of dead ends whose second step gets no answer (their first is counted in step 1)
  step 1            share of first steps right
  later             share of later steps right (those with an answer to give)
  after a switch    share of later steps right whose relation differs from the step before
  after the same    share of later steps right under the same relation as the step before
  old relation      share of the later steps after a switch answered as the relation before would answer
  nothing           share of later steps that get no answer (those with an answer to give)
  stuck             share of later steps that give the previous step's answer again
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l31_lif_cross_chains.py
"""

import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l29_lif_chains as l29  # noqa: E402  (its result register and copies)
import l30_lif_relations as l30  # noqa: E402  (its circuit and facts)

from proto import parallel_map  # noqa: E402
from proto.lif.circuit import Circuit  # noqa: E402
from proto.lif.motifs import Bench, excite, gated, held_register, inhibit, source  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L31_SEEDS", 20)))
OBJECTS, RELATIONS, ROLES, ASKS = l30.OBJECTS, l30.RELATIONS, l30.ROLES, l30.ASKS
CONTROL = (*l29.CONTROL, "clear_rel")
INPUTS = (*l30.INPUTS, *CONTROL)
# a step: (k, r), the object given in role k (0: patient of, 1: agent of), under relation r
CHAINS = {"same 2": ((0, 0), (0, 0)), "mixed 2": ((0, 0), (0, 1)), "mixed back 2": ((1, 1), (1, 0)),
          "mixed there and back": ((0, 0), (1, 1)), "alternating 3": ((0, 0), (0, 1), (0, 0)),
          "dead end": ((0, 0), (0, 2))}
WHOLE = [name for name in CHAINS if name != "dead end"]
CONDITIONS = ("chains", "relation kept", "relation ignored", "no result")
KEYS = (*WHOLE, "dead end", "step 1", "later", "after a switch", "after the same", "old relation", "nothing", "stuck")
W_CLEAR_REL = 15.0


def build(condition: str):
    c, circuit = l30.build("relation ignored" if condition == "relation ignored" else "relations")
    for name in CONTROL:
        circuit = circuit + source(c, name)
    answers = [f"f_ans_{k}" for k in range(OBJECTS)]
    R = l29.RESULT
    circuit = circuit + held_register(c, "res", answers, "take", "clear_res", R["w_relay"], R["w_hold"],
                                      w_write=R["w_write"], depress=(R["use"], R["recovery"]))
    held = answers if condition == "no result" else [f"res_{k}" for k in range(OBJECTS)]
    C = l29.COPY
    extra = [inhibit(f"rel_{r}_clear_rel", "clear_rel", f"rel_{r}", W_CLEAR_REL, p=0.5) for r in range(RELATIONS)]
    for role, (copy, clear) in enumerate(zip(("copy_agent", "copy_patient"), ("clear_agent", "clear_patient"))):
        for k in range(OBJECTS):
            gate = f"cp{role}_{k}"
            circuit = circuit + gated(c, gate, held[k], copy, C["w_relay"], C["w_hold"], p=0.5,
                                      depress=(C["use"], C["recovery"]))
            extra += [excite(f"{gate}_writes", gate, f"f_{role}_{k}", C["w_write"], p=0.5),
                      inhibit(f"f_{role}_{k}_{clear}", clear, f"f_{role}_{k}", C["w_clear"], p=0.5)]
    return c, circuit + Circuit((), tuple(extra))


def expected_of(facts, steps, start):
    """The answer of each step, and the object given at each (None past a relation never stored)."""
    answer_of = {(f[0], role, f[1 + role]): f[2 - role] for f in facts for role in range(2)}
    given, out = start, []
    for op, r in steps:
        given = None if given is None else answer_of.get((r, op, given))
        out.append(given)
    return out, answer_of


def run(args) -> dict:
    condition, seed = args
    rng = np.random.default_rng((seed, 31))
    facts = l30.draw(rng)
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)

    def phase(on: set[str], ms: float, learn: bool | None = None) -> tuple[float, float]:
        for name in INPUTS:
            bench.set(name, name in on)
        if learn is not None:
            bench.learning(learn)
        t = bench.t
        bench.run(ms)
        return t, bench.t

    for r, a, b in facts:  # storing, as in L30
        phase({"clear", "clear_res"}, 100)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200, learn=True)
        phase(set(), 300)
        bench.learning(False)
    chains = [(name, start) for name in CHAINS for start in range(l30.IN_FACTS)]
    out = {k: [] for k in KEYS}
    trace = []
    for n in rng.permutation(len(chains)):
        name, start = chains[n]
        steps = CHAINS[name]
        expected, answer_of = expected_of(facts, steps, start)
        phase({"clear", "clear_res"}, 100)
        phase(set(), 50)
        phase({"relation", f"r{steps[0][1]}"}, 200)
        phase(set(), 50)
        phase({ROLES[steps[0][0]], f"o{start}"}, 200)
        phase(set(), 100)
        got = []
        for k, (op, r) in enumerate(steps):
            last = k == len(steps) - 1
            phase({"clear_res"}, 100)
            phase(set(), 50)
            phase({ASKS[op]}, 100)
            nxt = None if last else steps[k + 1]
            copy = set() if last else {("copy_agent", "copy_patient")[nxt[0]], ("clear_patient", "clear_agent")[nxt[0]]}
            if condition == "no result" and not last:  # the copy reads the answer while the question is on
                _, t1 = phase({ASKS[op]} | copy, 100)
            else:
                _, t1 = phase({ASKS[op], "take"}, 100)
            rates = np.array([bench.rate(f"f_ans_{j}", t1 - 150, t1) for j in range(OBJECTS)])
            got.append(int(np.argmax(rates)) if rates.max() > 5 else None)
            if last:
                break
            phase(set(), 100)
            phase(copy if condition != "no result" else set(), 200)
            phase(set(), 100)
            switch = condition != "relation kept"
            phase({"clear_rel"} if switch else set(), 100)
            phase({"relation", f"r{nxt[1]}"} if switch else set(), 200)
            phase(set(), 100)
        tally(out, name, steps, expected, answer_of, got)
        trace.append((name, start, expected, got))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": (facts, trace)}


def tally(out: dict, name: str, steps, expected, answer_of, got) -> None:
    """A chain's answers into the measures."""
    if name == "dead end":
        out["dead end"].append(got[1] is None)
    else:
        out[name].append(all(g == e for g, e in zip(got, expected)))
    out["step 1"].append(got[0] == expected[0])
    for k in range(1, len(steps)):
        if expected[k] is None:
            continue
        right = got[k] == expected[k]
        out["later"].append(right)
        out["nothing"].append(got[k] is None)
        out["stuck"].append(got[k] is not None and got[k] == got[k - 1])
        (op, r), prev = steps[k], steps[k - 1][1]
        if r != prev:
            out["after a switch"].append(right)
            out["old relation"].append(got[k] is not None and got[k] == answer_of.get((prev, op, expected[k - 1])))
        else:
            out["after the same"].append(right)


def schedule(args) -> tuple:
    """`run` as a schedule for the GPU (`proto.lif.gpu.GpuBatch`): every event from the start, drawn from the
    same generator in the same order, and what `measure` needs. Every phase lasts a multiple of 50 ms, so that
    playing the events is running the phases. Spikes are recorded only over the windows the answers are read in."""
    condition, seed = args
    rng = np.random.default_rng((seed, 31))
    facts = l30.draw(rng)
    phases = []  # (inputs on, ms, learning: True, False or None for unchanged, the answer read at its end)

    def phase(on, ms, learn=None, read=False):
        phases.append((set(on), ms, learn, read))

    for r, a, b in facts:
        phase({"clear", "clear_res"}, 100, learn=False)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200, learn=True)
        phase(set(), 300)
    chains = [(name, start) for name in CHAINS for start in range(l30.IN_FACTS)]
    asked = []
    for n in rng.permutation(len(chains)):
        name, start = chains[n]
        steps = CHAINS[name]
        phase({"clear", "clear_res"}, 100, learn=False)
        phase(set(), 50)
        phase({"relation", f"r{steps[0][1]}"}, 200)
        phase(set(), 50)
        phase({ROLES[steps[0][0]], f"o{start}"}, 200)
        phase(set(), 100)
        for k, (op, r) in enumerate(steps):
            last = k == len(steps) - 1
            phase({"clear_res"}, 100)
            phase(set(), 50)
            phase({ASKS[op]}, 100)
            nxt = None if last else steps[k + 1]
            copy = set() if last else {("copy_agent", "copy_patient")[nxt[0]], ("clear_patient", "clear_agent")[nxt[0]]}
            if condition == "no result" and not last:
                phase({ASKS[op]} | copy, 100, read=True)
            else:
                phase({ASKS[op], "take"}, 100, read=True)
            if last:
                break
            phase(set(), 100)
            phase(copy if condition != "no result" else set(), 200)
            phase(set(), 100)
            switch = condition != "relation kept"
            phase({"clear_rel"} if switch else set(), 100)
            phase({"relation", f"r{nxt[1]}"} if switch else set(), 200)
            phase(set(), 100)
        asked.append((name, start))
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, name, True) for name in sorted(on - held)] + [(t, name, False) for name in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            events += [(t - 150, "recording", True), (t, "recording", False)]
            reads.append(t)
    return events, t, (facts, asked, reads)


def measure(bench, info) -> dict:
    """`run`'s measures, read after the whole schedule from a copy of a GpuBatch that played it."""
    facts, asked, reads = info
    out = {k: [] for k in KEYS}
    trace, at = [], iter(reads)
    for name, start in asked:
        steps = CHAINS[name]
        expected, answer_of = expected_of(facts, steps, start)
        got = []
        for _ in steps:
            t1 = next(at)
            rates = np.array([bench.rate(f"f_ans_{j}", t1 - 150, t1) for j in range(OBJECTS)])
            got.append(int(np.argmax(rates)) if rates.max() > 5 else None)
        tally(out, name, steps, expected, answer_of, got)
        trace.append((name, start, expected, got))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": (facts, trace)}


def run_gpu(jobs: list[tuple]) -> list[dict]:
    """Every job on the GPU, `L31_GPU` copies at a time (all of them by default), one network per batch."""
    import gc

    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L31_GPU")) if os.environ.get("L31_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("chains")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {l30.STORED * l30.IN_FACTS} facts of {l30.STORED} relations, "
          f"{len(CHAINS) * l30.IN_FACTS} chains per seed" + (", on the GPU" if os.environ.get("L31_GPU") else "")
          + ".\n")
    print(f"  {'condition':<18}" + "".join(f"{k:>22}" for k in KEYS))
    names = os.environ.get("L31_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    # with L31_GPU, on the GPU (proto.lif.gpu): every condition and seed in one network, or L31_GPU at a time
    results = run_gpu(jobs) if os.environ.get("L31_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<18}" + "".join(f"{mean_se([r[key] for r in rows], 2):>22}" for key in KEYS), flush=True)
        if os.environ.get("L31_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
