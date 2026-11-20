"""Experiment L34: units recruited by use for the binding of facts (§3, §9.7, step 3).

L30 bound facts of several relations through a unit per pair (relation, object), wired in advance for every
pair: its units grow as relations times objects, though most pairs are never used. Here a pool of units, none
for a pair in advance, gives each pair a unit when a fact first needs it (`recruited_pool`): the units grow as
the pairs stored, and a relation stored later takes units from the same pool.

The circuit is L30's, with a fourth relation (r3, never stored), and in place of the conjunctions:
  pp, pa_pool   a `recruited_pool` per role: 18 units each (as many as the pairs stored), with plastic synapses
                from the role's items and the relation items. While `store` is on, a residual fires if no unit
                answers the pair held; it recruits the first free unit (a candidate per unit, each holding the
                later ones off), which is marked fresh and committed (two latches). With learning on, the fresh
                unit fires with the pair held and binds to it; the associations (L28's) learn from the units.
  store, wipe   inputs: `store` cues the recruitment; `wipe` empties the committed latches at the start
A fact: clear (100 ms), rest (50), the relation (200), rest (100), the first object with its role's cue
(200), rest (100), the second (200), rest (100); recruit (`store`, 300); bind (learning on, 300); rest (200).

The facts are L30's twelve (r0 and r1 on objects 0 to 5), stored first; then six facts of r2, stored after
in the same pool, each object agent of one and patient of one, never acting on itself nor on what it acts on
under r0 or r1. Then, learning off, 44 questions: each object of a fact in each role under r0 to r2 (36), the
seventh object under r0 both ways (2), objects 0 to 5 under r3 (6). A question and an answer as in L30.

  recruited       as above
  no commitment   a unit taken can be taken again (the committed latches' holds removed)
  no priority     the free candidates all compete (their holds on the later ones removed)
  small pool      12 units per role, as many as the pairs of r0 and r1: none left for r2
  conjunctions    L30's code, a unit per pair wired in advance: 28 per role (4 relations, 7 objects)

Measures:
  by agent, by patient   share of the questions about a fact of r0 or r1 answered right (after r2 is stored)
  new relation           share of the questions about a fact of r2 answered right
  other                  share of the questions about a fact answered with another relation's object
  silent object, silent relation, self   as in L30 (the relation never stored is r3)
  units per pair         committed units at the end, per pair stored (1 is a unit each)
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l34_lif_recruited.py
L34_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L34_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l30_lif_relations as l30  # noqa: E402  (its facts and settings)

from proto import parallel_map  # noqa: E402
from proto.lif import LIFConfig  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.lif.net import Net  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L34_SEEDS", 20)))
OBJECTS, IN_FACTS, ROLES, ASKS = l30.OBJECTS, l30.IN_FACTS, l30.ROLES, l30.ASKS
RELATIONS, FIRST, LATER = 4, 2, 2  # r0 and r1 stored first, r2 after, r3 never
PAIRS = (FIRST + 1) * IN_FACTS  # pairs stored per role: 18
INPUTS = ("clear", "wipe", "store", *ROLES, "who", "whom", *ASKS, "relation", *[f"o{k}" for k in range(OBJECTS)],
          *[f"r{k}" for k in range(RELATIONS)])
CONDITIONS = ("recruited", "no commitment", "no priority", "small pool", "conjunctions")
KEYS = ("by agent", "by patient", "new relation", "other", "silent object", "silent relation", "self",
        "units per pair")
# Settings: the pool's were found on probes of the pool alone (8 seeds, 4 and then 12 pairs, on the GPU), then
# of L34 (3 to 4 seeds): one recruitment per fact needed the fresh latch's hold on every candidate and the
# candidates' holds on the later ones at 60 mV (at 20, two units were often recruited for a pair, one of them
# shared with the next); and a unit answers its pair at about 30 Hz, against the conjunctions' relay, so the
# associations learning from the pools saturate at 28 mV (L28's 16 left most answers silent).
POOL = {"w_max": 3.0, "a_plus": 0.5, "a_minus": 0.1, "w_drive": 35.0, "w_commit": 2.0, "w_match": 20.0,
        "w_ie": 16.0, "w_once": 60.0, "w_first": 60.0} | l28.settings("L34_POOL")
ASSOCIATION = l28.ASSOCIATION | {"w_max": 28.0} | l28.settings("L34_ASSOC")
UNITS = {"small pool": FIRST * IN_FACTS}  # units per role, else PAIRS


def net_of(condition: str):
    """L30's roles, relation register, associations and reads, with a pool per role in place of the
    conjunctions (or, for "conjunctions", L30's units)."""
    c = LIFConfig()
    net = Net(c)
    answer = net.each("f_ans", OBJECTS)

    with net.part("inputs: the cues of the roles and the relation, the objects, the relations, the questions, "
                  "the recruitment"):
        cue = net.sources(*INPUTS)
    objects = [cue[f"o{k}"] for k in range(OBJECTS)]

    with net.part("the roles: an object held as agent and one as patient (L28's register)"):
        roles = net.role_register("f", objects, list(ROLES), [cue.who, cue.whom], cue.clear, **l28.REGISTER)
    agents, patients = roles.items

    with net.part("the relation: one of the relations, held"):
        relation = net.held_register("rel", [cue[f"r{r}"] for r in range(RELATIONS)], cue.relation, cue.clear,
                                     **l30.REL).items

    with net.part("the binding: units for pairs (relation, object), which the associations learn from"):
        if condition == "conjunctions":  # L30's: a unit per pair, wired in advance
            per_agent = net.conjunction("pcj", agents, relation, **l30.CONJ)
            per_patient = net.conjunction("acj", patients, relation, **l30.CONJ)
            sources = {"pa": [u for row in per_agent.units for u in row],
                       "ag": [u for row in per_patient.units for u in row]}
        else:
            units = UNITS.get(condition, PAIRS)
            pools = {"pa": net.recruited_pool("pp", agents, relation, units, cue.store, cue.clear, cue.wipe, **POOL),
                     "ag": net.recruited_pool("ap", patients, relation, units, cue.store, cue.clear, cue.wipe,
                                              **POOL)}
            sources = {layer: pool.units for layer, pool in pools.items()}
            for pool in pools.values():
                net.lesion("no commitment", *pool.commitment)
                net.lesion("no priority", *pool.priority)
        assoc = l28.ASSOCIATION if condition == "conjunctions" else ASSOCIATION
        patient_of = net.association("pa", sources["pa"], patients, **assoc)
        agent_of = net.association("ag", sources["ag"], agents, **assoc)

    with net.part("the reads: an association's items into the answer, while its question is on"):
        for ask, layer in zip(ASKS, (patient_of, agent_of)):
            for k in range(OBJECTS):
                read = net.gate(f"{layer.name}_r{k}_{ask}", layer.items[k], by=cue[ask], **l30.READ)
                read.excites(answer[k], l30.WIRE["read"])
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def draw(rng) -> tuple[list, list]:
    """L30's twelve facts (r0, r1), and six of r2: a permutation of objects 0 to 5 with no fixed point, nowhere
    equal to r0's or r1's."""
    first = l30.draw(rng)
    by = {(r, a): b for r, a, b in first}
    while True:
        perm = rng.permutation(IN_FACTS)
        if all(perm[a] != a and perm[a] != by[(0, a)] and perm[a] != by[(1, a)] for a in range(IN_FACTS)):
            break
    later = [(FIRST, a, int(perm[a])) for a in rng.permutation(IN_FACTS)]
    return first, later


def phases_of(seed: int) -> tuple:
    """The facts, the phases of the whole run (inputs on, ms, learning: True, False or None, a read at its end:
    a question's index or "units") and the questions."""
    rng = np.random.default_rng((seed, 34))
    first, later = draw(rng)
    phases = []

    def phase(on, ms, learn=None, read=None):
        phases.append((set(on), ms, learn, read))

    phase({"clear", "wipe"}, 200, learn=False)
    phase(set(), 100)
    for r, a, b in first + later:
        phase({"clear"}, 100)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200)
        phase(set(), 100)
        phase({"store"}, 300)
        phase(set(), 300, learn=True)
        phase(set(), 200, learn=False)
    facts = first + later
    answer_of = {(f[0], role, f[1 + role]): f[2 - role] for f in facts for role in range(2)}
    questions = [(r, given, role, answer_of[(r, role, given)],
                  [answer_of[(q, role, given)] for q in range(FIRST + 1) if q != r])
                 for r in range(FIRST + 1) for role in range(2) for given in range(IN_FACTS)]
    questions += [(0, OBJECTS - 1, role, None, []) for role in range(2)]
    questions += [(RELATIONS - 1, given, given % 2, None, []) for given in range(IN_FACTS)]
    order = rng.permutation(len(questions))
    for n in order:
        r, given, role, _, _ = questions[n]
        phase({"clear"}, 100)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 50)
        phase({ROLES[role], f"o{given}"}, 200)
        phase(set(), 100)
        phase({ASKS[role]}, 200, read=int(n))
        phase(set(), 200)
    phase(set(), 200, read="units")
    return facts, phases, questions


def schedule(args) -> tuple:
    """The whole run as events, for `Bench.play` and `GpuBatch.play`; spikes are recorded over the windows read."""
    facts, phases, questions = phases_of(args[1])
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, name, True) for name in sorted(on - held)] + [(t, name, False) for name in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read is not None:
            window = 150 if read != "units" else 200
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((read, t - window, t))
    return events, t, (facts, questions, reads)


def measure(bench, info, condition: str) -> dict:
    facts, questions, reads = info
    answers = []
    for read, t0, t1 in reads:
        if read == "units":
            continue
        r, given, role, want, others = questions[read]
        rates = np.array([bench.rate(f"f_ans_{k}", t0, t1) for k in range(OBJECTS)])
        answer = int(np.argmax(rates)) if rates.max() > 5 else None
        answers.append({"relation": r, "given": given, "role": role, "want": want, "answer": answer,
                        "right": want is not None and answer == want,
                        "other": want is not None and answer in others})
    t0, t1 = next((a, b) for read, a, b in reads if read == "units")
    if condition == "conjunctions":
        per_pair = RELATIONS * OBJECTS / PAIRS  # every pair has its unit, wired in advance
    else:
        units = UNITS.get(condition, PAIRS)
        committed = sum(bench.rate(f"{pool}_com{j}", t0, t1) > 20 for pool in ("pp", "ap") for j in range(units))
        per_pair = committed / (2 * PAIRS)
    old = [x for x in answers if x["want"] is not None and x["relation"] < FIRST]
    new = [x for x in answers if x["want"] is not None and x["relation"] == FIRST]

    def share(rows, key):
        return float(np.mean([x[key] for x in rows])) if rows else np.nan
    return {
        "by agent": share([x for x in old if x["role"] == 0], "right"),
        "by patient": share([x for x in old if x["role"] == 1], "right"),
        "new relation": share(new, "right"),
        "other": share(old + new, "other"),
        "silent object": float(np.mean([x["answer"] is None for x in answers if x["given"] == OBJECTS - 1])),
        "silent relation": float(np.mean([x["answer"] is None for x in answers if x["relation"] == RELATIONS - 1])),
        "self": float(np.mean([x["answer"] == x["given"] for x in answers])),
        "units per pair": float(per_pair),
        "trace": (facts, [(x["relation"], x["given"], ROLES[x["role"]], x["want"], x["answer"]) for x in answers]),
    }


def run(args) -> dict:
    """On Brian2: the schedule played on one bench."""
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return measure(bench, info, condition)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    """Every job on the GPU, `L34_GPU` copies at a time (all of them by default), one network per batch."""
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L34_GPU")) if os.environ.get("L34_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("recruited")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info, condition) for copy, (_, _, info), (condition, _) in zip(batch.copies, plans, mine)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {PAIRS} facts on {OBJECTS} objects ({FIRST} relations, then one more), "
          f"44 questions per seed" + (", on the GPU" if os.environ.get("L34_GPU") else "") + ".\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>16}" for k in KEYS))
    names = os.environ.get("L34_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L34_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>16}" for key in KEYS), flush=True)
        if os.environ.get("L34_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
