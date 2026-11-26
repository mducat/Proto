"""Experiment L29: recalls chained, an inference composed from facts learned (§3, §9.7, step 3).

L28 kept facts in two associations and answered a question one fact settles ("whom did A act on?"). Here an
answer is fed back to ask again: "whom did the one A acted on act on?" needs the patient of A recalled, put
in the agent's place, and asked about. Copying the answer straight into the agent register would not hold
still: the answer exists only while A is held (A fires pa_B), and once B replaces A the answer moves on to
the patient of B, and so on, as a move in L21 was taken twice with one register. So, as there, two phases:
  res_k           a result register (`motifs.held_register`): written from the answer while `take` is on,
                  it keeps the answer after the question is over; `clear_res` empties it
  copy_agent      gates by disinhibition from the result into the agent register (and `copy_patient` into
                  the patient register), whose competition replaces the object held; the other role is
                  cleared meanwhile (`clear_agent`, `clear_patient`), so that the object of the last step
                  can't teach the association read next
A step of a chain, on a clock given from outside: clear the result (100 ms), rest (50), the question (200, the
last 100 with `take` on), rest (100), copy into the role the next question gives (200), rest (150).

The facts are L28's (six facts on objects 0 to 5, a permutation, each stored once). For each of the six
objects, four chains, each started by clearing, then the object with its role's cue (200 ms), rest (100):
  forward 2       whom did the one A acted on act on?           patient of, patient of
  backward 2      who acted on the one who acted on A?          agent of, agent of
  forward 3       three steps of "patient of"
  there and back  whom did A act on, then who acted on that one  patient of, agent of (gives A back)
An answer: the object whose answer population fires most over the last 150 ms of the question, above 5 Hz.

  chains              as above
  no result           the copy reads the answer itself, while the question is on (its last 100 ms), with no
                      result register between
  no competition      the lesion of the role registers' inhibition: an object copied is added to the one held
  no take             the lesion of `take`: the result register is never written

Measures:
  forward 2, backward 2, forward 3, there and back    share of chains whose every step is right
  step 1        share of first steps right (a question one fact settles, as in L28)
  later         share of the later steps right
  nothing       share of the later steps that get no answer
  stuck         share of later steps that give the previous step's answer again
  skip          share of steps that give the answer of the step after
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/03_facts/l29_lif_chains.py
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l28_lif_facts as l28  # noqa: E402  (its circuit, settings and facts)

from proto import parallel_map  # noqa: E402
from proto.lif.circuit import Circuit  # noqa: E402
from proto.lif.motifs import Bench, excite, gated, held_register, inhibit, source  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L29_SEEDS", 20)))
OBJECTS, ROLES, ASKS = l28.OBJECTS, l28.ROLES, l28.ASKS
CONTROL = ("take", "clear_res", "copy_agent", "copy_patient", "clear_agent", "clear_patient")
INPUTS = (*l28.INPUTS, *CONTROL)
CHAINS = {"forward 2": (0, 0), "backward 2": (1, 1), "forward 3": (0, 0, 0), "there and back": (0, 1)}
# an operation k: the object given in role k, asked for the other role (0: patient of, 1: agent of)
CONDITIONS = ("chains", "no result", "no competition", "no take")
KEYS = (*CHAINS, "step 1", "later", "nothing", "stuck", "skip")
COPY = {"w_relay": 62.0, "w_hold": 20.0, "w_write": 32.0, "w_clear": 15.0, "use": 0.2, "recovery": 50.0}     | l28.settings("L29_COPY")  # the gates read through depressing synapses, as L25's and L26's
RESULT = {"w_relay": 62.0, "w_hold": 20.0, "w_write": 32.0, "use": 0.2, "recovery": 50.0} | l28.settings("L29_RESULT")


def build(condition: str):
    c, circuit = l28.build("facts")
    for name in CONTROL:
        circuit = circuit + source(c, name)
    answers = [f"f_ans_{k}" for k in range(OBJECTS)]
    circuit = circuit + held_register(c, "res", answers, "take", "clear_res", RESULT["w_relay"], RESULT["w_hold"],
                                      w_write=RESULT["w_write"], depress=(RESULT["use"], RESULT["recovery"]))
    held = answers if condition == "no result" else [f"res_{k}" for k in range(OBJECTS)]
    extra = []
    for role, (copy, clear) in enumerate(zip(("copy_agent", "copy_patient"), ("clear_agent", "clear_patient"))):
        for k in range(OBJECTS):
            gate = f"cp{role}_{k}"
            circuit = circuit + gated(c, gate, held[k], copy, COPY["w_relay"], COPY["w_hold"], p=0.5,
                                      depress=(COPY["use"], COPY["recovery"]))
            extra += [excite(f"{gate}_writes", gate, f"f_{role}_{k}", COPY["w_write"], p=0.5),
                      inhibit(f"f_{role}_{k}_{clear}", clear, f"f_{role}_{k}", COPY["w_clear"], p=0.5)]
    circuit = circuit + Circuit((), tuple(extra))
    if condition == "no competition":
        circuit = circuit.without(*[f"f_{role}_{k}_inhibited" for role in range(2) for k in range(OBJECTS)])
    if condition == "no take":
        circuit = circuit.without(*[f"res_w{k}_release" for k in range(OBJECTS)])
    return c, circuit


def run(args) -> dict:
    condition, seed = args
    rng = np.random.default_rng((seed, 29))
    while True:  # L28's facts: a permutation of objects 0 to 5, none acting on itself
        patient_of = rng.permutation(l28.IN_FACTS)
        if all(patient_of[a] != a for a in range(l28.IN_FACTS)):
            break
    facts = [(int(a), int(patient_of[a])) for a in rng.permutation(l28.IN_FACTS)]
    other = [dict(facts), {b: a for a, b in facts}]  # other[0][a]: the patient of a; other[1][b]: the agent of b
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

    for a, b in facts:  # storing, as in L28
        phase({"clear", "clear_res"}, 100)
        phase(set(), 50)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200, learn=True)
        phase(set(), 300)
        bench.learning(False)
    chains = [(name, start) for name in CHAINS for start in range(l28.IN_FACTS)]
    out = {name: [] for name in CHAINS} | {"step 1": [], "later": [], "nothing": [], "stuck": [], "skip": []}
    trace = []
    for n in rng.permutation(len(chains)):
        name, start = chains[n]
        ops = CHAINS[name]
        expected, given = [], start
        for op in ops + (ops[-1],):  # one more, for "skip"
            given = other[op][given]
            expected.append(given)
        phase({"clear", "clear_res"}, 100)
        phase(set(), 50)
        phase({ROLES[ops[0]], f"o{start}"}, 200)
        phase(set(), 100)
        got = []
        for k, op in enumerate(ops):
            phase({"clear_res"}, 100)
            phase(set(), 50)
            phase({ASKS[op]}, 100)
            last = k == len(ops) - 1
            if condition == "no result" and not last:  # the copy reads the answer while the question is on
                nxt = ops[k + 1]
                _, t1 = phase({ASKS[op], ("copy_agent", "copy_patient")[nxt], ("clear_patient", "clear_agent")[nxt]}, 100)
            else:
                _, t1 = phase({ASKS[op], "take"}, 100)
            rates = np.array([bench.rate(f"f_ans_{j}", t1 - 150, t1) for j in range(OBJECTS)])
            got.append(int(np.argmax(rates)) if rates.max() > 5 else None)
            if last:
                break
            phase(set(), 100)
            if condition != "no result":
                nxt = ops[k + 1]  # the answer goes into the role the next question gives; the other is cleared
                phase({("copy_agent", "copy_patient")[nxt], ("clear_patient", "clear_agent")[nxt]}, 200)
                phase(set(), 150)
        out[name].append(all(g == e for g, e in zip(got, expected)))
        out["step 1"].append(got[0] == expected[0])
        for k in range(1, len(ops)):
            out["later"].append(got[k] == expected[k])
            out["nothing"].append(got[k] is None)
            out["stuck"].append(got[k] is not None and got[k] == got[k - 1])
        for k in range(len(ops)):
            out["skip"].append(expected[k + 1] != expected[k] and got[k] == expected[k + 1])
        trace.append((name, start, expected[:len(ops)], got))
    return {k: float(np.mean(v)) for k, v in out.items()} | {"trace": (facts, trace)}


def main() -> None:
    print(f"{len(SEEDS)} seeds, {l28.IN_FACTS} facts, 24 chains per seed.\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>16}" for k in KEYS))
    names = os.environ.get("L29_ONLY", ",".join(CONDITIONS)).split(",")
    results = parallel_map(run, [(name, s) for name in names for s in SEEDS])
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>16}" for key in KEYS), flush=True)
        if os.environ.get("L29_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
