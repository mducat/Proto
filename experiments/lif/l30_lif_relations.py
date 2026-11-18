"""Experiment L30: facts of several relations, bound by conjunctions (§3, §9.7, step 3).

L28 bound an agent to a patient with no relation between them: with "A helps B" and "A hits C" stored, the
question "whom did A help?" could not choose between B and C. What is learned must depend on the relation and
the agent together, a binding of three. Here, on L28's circuit:
  rel_r       a relation register (`motifs.held_register`): written from the relation given while the cue
              `relation` is on, it holds the relation through the fact or the question; `clear` empties it
  pcj_r_k     conjunctions (`motifs.conjunction`): agent item k relayed through a gate by disinhibition that
              relation item r opens; it fires only for agent k under relation r (`acj_r_k`: the same from the
              patient items)
  pa_k, ag_k  L28's associations, which learn from the conjunctions instead of the items: storing "A r B", the
              conjunction (r, A) fires with pa_B, and binds to it
The questions are L28's (`ask_pa`, `ask_ag`), asked with an object in its role and a relation held.

Seven objects, three relations. Two relations are stored, each a permutation of objects 0 to 5 with no object
acting on itself, and no object acting on the same object under both: 12 facts per seed, each stored once, so
that every question depends on the relation. The third relation is never stored, nor the seventh object.
Storing a fact: clear (100 ms), rest (50), the relation with its cue (200), rest (100), then L28's: the first
object with its role's cue (200), rest (100), the second (200), hold (300), learning on from the second object
to the end of the hold. Questions, learning off, in a random order: each object of a fact in its role under
each stored relation (24), the seventh object under the first relation both ways (2), and each object of a fact
under the third relation (6, roles alternating). A question: clear (100), rest (50), the relation (200), rest
(50), the object with its cue (200), rest (100), the question (200), rest (200). An answer: the object whose
answer population fires most over the last 150 ms of the question, above 5 Hz.

  relations             as above
  relation ignored      the lesion of the conjunctions' holds: each is open whatever the relation, as in L28
  additive              no conjunctions: the associations learn from the items of the role and of the relation
                        apart, which add up
  no relation register  the lesion of the relation items onto the conjunctions: none opens

Measures:
  by agent, by patient  share of the questions about a fact, by its agent or its patient, answered right
  other                 share of them answered with the object of the other relation
  both                  share of them where both the answer and the other relation's object fire above 5 Hz
  silent object         share of the questions about the seventh object that get no answer
  silent relation       share of the questions under the third relation that get no answer
  self                  share of all answers that give the object given
  decided               share of the answers about a fact whose winner fires at least twice the next
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l30_lif_relations.py
"""

import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)

from proto import parallel_map  # noqa: E402
from proto.lif import LIFConfig  # noqa: E402
from proto.lif.circuit import Circuit  # noqa: E402
from proto.lif.motifs import (Bench, association, conjunction, excite, gated, held_register,  # noqa: E402
                              role_register, source)
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L30_SEEDS", 20)))
OBJECTS, IN_FACTS, RELATIONS, STORED = 7, 6, 3, 2
ROLES, ASKS = l28.ROLES, l28.ASKS
INPUTS = ("clear", *ROLES, "who", "whom", *ASKS, "relation", *[f"o{k}" for k in range(OBJECTS)],
          *[f"r{k}" for k in range(RELATIONS)])
CONDITIONS = ("relations", "relation ignored", "additive", "no relation register")
KEYS = ("by agent", "by patient", "other", "both", "silent object", "silent relation", "self", "decided")
CONJ = {"w_relay": 62.0, "w_hold": 20.0, "w_release": 10.0, "use": 0.2, "recovery": 50.0} | l28.settings("L30_CONJ")
REL = {"w_relay": 10.0, "w_hold": 20.0} | l28.settings("L30_REL")


def build(condition: str):
    c = LIFConfig()
    circuit = Circuit((), ())
    for name in INPUTS:
        circuit = circuit + source(c, name)
    objects = [f"o{k}" for k in range(OBJECTS)]
    circuit = circuit + role_register(c, "f", objects, list(ROLES), ["who", "whom"], "clear", **l28.REGISTER)
    relations = [f"rel_{r}" for r in range(RELATIONS)]
    circuit = circuit + held_register(c, "rel", [f"r{r}" for r in range(RELATIONS)], "relation", "clear",
                                      REL["w_relay"], REL["w_hold"])
    agents, patients = [f"f_0_{k}" for k in range(OBJECTS)], [f"f_1_{k}" for k in range(OBJECTS)]
    if condition == "additive":
        sources = {"pa": agents + relations, "ag": patients + relations}
    else:
        depress = (CONJ["use"], CONJ["recovery"]) if CONJ["use"] else None
        circuit = circuit + conjunction(c, "pcj", agents, relations, CONJ["w_relay"], CONJ["w_hold"], CONJ["w_release"], depress=depress)
        circuit = circuit + conjunction(c, "acj", patients, relations, CONJ["w_relay"], CONJ["w_hold"], CONJ["w_release"], depress=depress)
        sources = {layer: [f"{cj}_{r}_{k}" for r in range(RELATIONS) for k in range(OBJECTS)]
                   for layer, cj in (("pa", "pcj"), ("ag", "acj"))}
    circuit = circuit + association(c, "pa", sources["pa"], patients, **l28.ASSOCIATION)
    circuit = circuit + association(c, "ag", sources["ag"], agents, **l28.ASSOCIATION)
    extra = []
    for ask, layer in zip(ASKS, ("pa", "ag")):
        for k in range(OBJECTS):
            read = f"{layer}_r{k}_{ask}"
            circuit = circuit + gated(c, read, f"{layer}_{k}", ask, l28.READ["w_relay"], l28.READ["w_hold"], p=0.5)
            extra.append(excite(f"{read}_answers", read, f"f_ans_{k}", l28.READ["w_read"], p=0.5))
    circuit = circuit + Circuit((), tuple(extra))
    units = [f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(RELATIONS) for k in range(OBJECTS)]
    if condition == "relation ignored":
        circuit = circuit.without(*[f"{u}_held" for u in units])
    if condition == "no relation register":
        circuit = circuit.without(*[f"{u}_release" for u in units])
    return c, circuit


def draw(rng) -> list[tuple[int, int, int]]:
    """Two relations, each a permutation of objects 0 to 5 with no fixed point, the two nowhere equal."""
    while True:
        perms = [rng.permutation(IN_FACTS) for _ in range(STORED)]
        if all(p[a] != a for p in perms for a in range(IN_FACTS)) and all(perms[0] != perms[1]):
            break
    facts = [(r, a, int(perms[r][a])) for r in range(STORED) for a in range(IN_FACTS)]
    return [facts[k] for k in rng.permutation(len(facts))]


def run(args) -> dict:
    condition, seed = args
    rng = np.random.default_rng((seed, 30))
    facts = draw(rng)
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

    for r, a, b in facts:
        phase({"clear"}, 100)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200, learn=True)
        phase(set(), 300)
        bench.learning(False)
    # questions: (relation, object given, role given, the answer, the other relation's answer)
    answer_of = {(f[0], role, f[1 + role]): f[2 - role] for f in facts for role in range(2)}
    questions = [(r, given, role, answer_of[(r, role, given)], answer_of[(1 - r, role, given)])
                 for r in range(STORED) for role in range(2) for given in range(IN_FACTS)]
    questions += [(0, OBJECTS - 1, role, None, None) for role in range(2)]
    questions += [(STORED, given, given % 2, None, None) for given in range(IN_FACTS)]
    answers = []
    for n in rng.permutation(len(questions)):
        r, given, role, want, other = questions[n]
        phase({"clear"}, 100)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 50)
        phase({ROLES[role], f"o{given}"}, 200)
        phase(set(), 100)
        _, t1 = phase({ASKS[role]}, 200)
        rates = np.array([bench.rate(f"f_ans_{k}", t1 - 150, t1) for k in range(OBJECTS)])
        top = np.argsort(rates)[::-1]
        answer = int(top[0]) if rates[top[0]] > 5 else None
        answers.append({"relation": r, "given": given, "role": role, "want": want, "answer": answer,
                        "right": want is not None and answer == want,
                        "other": other is not None and answer == other,
                        "both": want is not None and bool(rates[want] > 5 and rates[other] > 5),
                        "decided": bool(rates[top[0]] > 5 and rates[top[0]] >= 2 * rates[top[1]])})
        phase(set(), 200)
    stored = [x for x in answers if x["want"] is not None]

    def share(rows, key):
        return float(np.mean([x[key] for x in rows]))
    return {
        "by agent": share([x for x in stored if x["role"] == 0], "right"),
        "by patient": share([x for x in stored if x["role"] == 1], "right"),
        "other": share(stored, "other"),
        "both": share(stored, "both"),
        "silent object": float(np.mean([x["answer"] is None for x in answers
                                        if x["given"] == OBJECTS - 1])),
        "silent relation": float(np.mean([x["answer"] is None for x in answers if x["relation"] == STORED])),
        "self": float(np.mean([x["answer"] == x["given"] for x in answers])),
        "decided": share(stored, "decided"),
        "trace": (facts, [(x["relation"], x["given"], ROLES[x["role"]], x["want"], x["answer"]) for x in answers]),
    }


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STORED * IN_FACTS} facts on {OBJECTS} objects and {STORED} of {RELATIONS} "
          f"relations, 32 questions per seed.\n")
    print(f"  {'condition':<22}" + "".join(f"{k:>17}" for k in KEYS))
    names = os.environ.get("L30_ONLY", ",".join(CONDITIONS)).split(",")
    results = parallel_map(run, [(name, s) for name in names for s in SEEDS])
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<22}" + "".join(f"{mean_se([r[key] for r in rows], 2):>17}" for key in KEYS), flush=True)
        if os.environ.get("L30_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
