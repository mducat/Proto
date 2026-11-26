"""Experiment L28: several facts, learned in one presentation each and recalled by a filler (§3, §9.7, step 3).

L27 held one fact as roles, in registers: the next fact replaced it. Here the registers of L27 are the working
memory, which holds the fact being stored or the question being asked, and the facts are kept in synapses.
Two associations (`motifs.association`), one per direction of a question:
  pa_k  "the patient of": excited by every agent item through plastic synapses (from 0), fired while storing
        by the patient item k (its teacher). Storing "A acts on B", the agent A held binds to pa_B.
  ag_k  "the agent of": the same from the patient items, taught by the agent items.
The answer (L27's selector) reads them through gates by disinhibition that two questions open:
  "whom did A act on?"   A given with the agent cue, then `ask_pa` reads pa
  "who acted on B?"      B given with the patient cue, then `ask_ag` reads ag

Seven objects. Six facts per seed, a random permutation of objects 0 to 5 with no object acting on itself:
each of them is the agent of one fact and the patient of one (the reverse of a fact may be stored too); the
seventh is never in a fact. Storing a fact: clear (100 ms), rest (50), the first object with its role's cue
(200), rest (100), the second with its cue (200), hold (300); learning on from the second object to the end of
the hold. Then, learning off, the questions in a random order: each object of a fact asked in its role (whom it
acted on, or who acted on it), and the seventh object asked both ways (it should get no answer). A question: clear (100), rest (50), the object with its
cue (200), rest (100), the question (200), rest (200). An answer: the object whose answer population fires
most over the last 150 ms of the question, above 5 Hz.

  facts               as above
  two patients        a seventh fact, stored last: the agent of the first fact acts on another object too, so
                      that two questions have two answers ("whom did A act on?", and "who acted on C?")
  no teacher          the lesion of the teachers onto the associations: nothing makes them fire while storing
  no learning         learning never on
  no role gates       L27's lesion: each cue opens the writes of both roles, so both registers hold the second
                      object of a fact when it is stored
  one association     one association for both directions, taught by the items of both roles and excited by
                      both: a fact binds its two objects both ways, and to themselves

Measures:
  by agent      share of "whom did A act on?" answered with the patient of A's fact
  by patient    share of "who acted on B?" answered with the agent of B's fact
  reverse       for the facts whose reverse is stored too (and whose questions have one answer each), share of
                both answered right both ways
  early, late   right, for the two facts stored first, and the two stored last
  silent        share of the questions about the seventh object that get no answer
  self          share of all answers that give the object given
  decided       share of answers whose winner fires at least twice the next
  one of two    for the questions with two answers (two patients), share answered with one of them
  both          for those, share where the answer populations of both fire above 5 Hz
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/03_facts/l28_lif_facts.py
"""

import os

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.circuit import Circuit
from proto.lif.motifs import Bench, association, excite, gated, inhibit, role_register, source
from proto.report import mean_se

SEEDS = range(int(os.environ.get("L28_SEEDS", 20)))
OBJECTS = 7
IN_FACTS = 6
ROLES = ("agent", "patient")
ASKS = ("ask_pa", "ask_ag")  # the patient of the agent given; the agent of the patient given
INPUTS = ("clear", *ROLES, "who", "whom", *ASKS, *[f"o{k}" for k in range(OBJECTS)])
CONDITIONS = ("facts", "two patients", "no teacher", "no learning", "no role gates", "one association")
KEYS = ("by agent", "by patient", "reverse", "early", "late", "silent", "self", "decided", "one of two", "both")


def settings(name: str) -> dict:
    """Changes from the environment for probes: `k=v,...`."""
    text = os.environ.get(name)
    return {kv.split("=")[0]: float(kv.split("=")[1]) for kv in text.split(",")} if text else {}


ASSOCIATION = {"w_teach": 10.0, "w_max": 16.0, "a_plus": 0.5, "a_minus": 0.1} | settings("L28_ASSOC")
READ = {"w_relay": 10.0, "w_hold": 20.0, "w_read": 6.0} | settings("L28_READ")
REGISTER = {"w_read_hold": 20.0} | settings("L28_REGISTER")


def build(condition: str):
    c = LIFConfig()
    circuit = Circuit((), ())
    for name in INPUTS:
        circuit = circuit + source(c, name)
    objects = [f"o{k}" for k in range(OBJECTS)]
    circuit = circuit + role_register(c, "f", objects, list(ROLES), ["who", "whom"], "clear", **REGISTER)
    agents, patients = [f"f_0_{k}" for k in range(OBJECTS)], [f"f_1_{k}" for k in range(OBJECTS)]
    extra = []
    if condition == "one association":  # one layer, from and taught by both roles, read by both questions
        circuit = circuit + association(c, "as", agents + patients, patients, **ASSOCIATION)
        extra += [excite(f"as_{k}_taught_x", agents[k], f"as_{k}", ASSOCIATION["w_teach"], p=0.5) for k in range(OBJECTS)]
        layers = {"ask_pa": "as", "ask_ag": "as"}
    else:
        circuit = circuit + association(c, "pa", agents, patients, **ASSOCIATION)
        circuit = circuit + association(c, "ag", patients, agents, **ASSOCIATION)
        layers = {"ask_pa": "pa", "ask_ag": "ag"}
    for ask, layer in layers.items():
        for k in range(OBJECTS):
            read = f"{layer}_r{k}_{ask}"
            circuit = circuit + gated(c, read, f"{layer}_{k}", ask, READ["w_relay"], READ["w_hold"], p=0.5)
            extra.append(excite(f"{read}_answers", read, f"f_ans_{k}", READ["w_read"], p=0.5))
    if condition == "no role gates":  # L27's lesion
        for role in range(len(ROLES)):
            for k in range(OBJECTS):
                extra.append(inhibit(f"f_{role}_w{k}_release_x", ROLES[1 - role], f"f_{role}_w{k}_hold", 10.0, p=0.5))
    circuit = circuit + Circuit((), tuple(extra))
    if condition == "no teacher":
        circuit = circuit.without(*[f"{layer}_{k}_taught" for layer in ("pa", "ag") for k in range(OBJECTS)])
    return c, circuit


def run(args) -> dict:
    condition, seed = args
    rng = np.random.default_rng((seed, 28))
    while True:  # a permutation of the objects in facts, none acting on itself
        patient_of = rng.permutation(IN_FACTS)
        if all(patient_of[a] != a for a in range(IN_FACTS)):
            break
    facts = [(int(a), int(patient_of[a])) for a in rng.permutation(IN_FACTS)]  # in the order stored
    if condition == "two patients":  # one more fact, last: the agent of the first fact acts on another object too
        a, b = facts[0]
        facts.append((a, int(rng.choice([q for q in range(IN_FACTS) if q not in (a, b)]))))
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

    learn = condition != "no learning"
    for a, b in facts:
        phase({"clear"}, 100)
        phase(set(), 50)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200, learn=learn)
        phase(set(), 300)
        bench.learning(False)
    # questions: (object given, role given, the objects that answer it, the fact stored first among them), each
    # object of a fact asked in its role, and the seventh object asked in both
    questions = []
    for role in range(len(ROLES)):
        for given in sorted({fact[role] for fact in facts}):
            mine = [k for k, fact in enumerate(facts) if fact[role] == given]
            questions.append((given, role, {facts[k][1 - role] for k in mine}, min(mine)))
        questions.append((OBJECTS - 1, role, set(), None))
    answers = []
    for n in rng.permutation(len(questions)):
        given, role, want, stored = questions[n]
        phase({"clear"}, 100)
        phase(set(), 50)
        phase({ROLES[role], f"o{given}"}, 200)
        phase(set(), 100)
        _, t1 = phase({ASKS[role]}, 200)
        rates = np.array([bench.rate(f"f_ans_{k}", t1 - 150, t1) for k in range(OBJECTS)])
        top = np.argsort(rates)[::-1]
        answer = int(top[0]) if rates[top[0]] > 5 else None
        answers.append({"given": given, "role": role, "want": want, "stored": stored, "answer": answer,
                        "decided": bool(rates[top[0]] > 5 and rates[top[0]] >= 2 * rates[top[1]]),
                        "both": bool(len(want) == 2 and all(rates[k] > 5 for k in want)),
                        "right": answer in want})
        phase(set(), 200)
    single = [x for x in answers if len(x["want"]) == 1]
    shared = [x for x in answers if len(x["want"]) == 2]
    right = {(x["given"], x["role"]): x["right"] for x in single}
    pairs = set(facts)
    asked = [((a, 0), (b, 1), (b, 0), (a, 1)) for a, b in pairs if (b, a) in pairs]  # each with one answer
    reverse = [all(right[k] for k in keys) for keys in asked if all(k in right for k in keys)]

    def share(rows, key="right"):
        return float(np.mean([x[key] for x in rows])) if rows else np.nan
    return {
        "by agent": share([x for x in single if x["role"] == 0]),
        "by patient": share([x for x in single if x["role"] == 1]),
        "reverse": float(np.mean(reverse)) if reverse else np.nan,
        "early": share([x for x in single if x["stored"] < 2]),
        "late": share([x for x in single if x["stored"] >= len(facts) - 2]),
        "silent": float(np.mean([x["answer"] is None for x in answers if not x["want"]])),
        "self": float(np.mean([x["answer"] == x["given"] for x in answers])),
        "decided": share(single, "decided"),
        "one of two": share(shared),
        "both": share(shared, "both"),
        "trace": (facts, [(x["given"], ROLES[x["role"]], sorted(x["want"]), x["answer"]) for x in answers]),
    }


def main() -> None:
    print(f"{len(SEEDS)} seeds, {IN_FACTS} facts on {OBJECTS} objects, 14 questions per seed.\n")
    print(f"  {'condition':<18}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L28_ONLY", ",".join(CONDITIONS)).split(",")
    results = parallel_map(run, [(name, s) for name in names for s in SEEDS])
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<18}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L28_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
