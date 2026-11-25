"""L27 to L31: facts held as roles, learned in one presentation, recalls chained on them, facts of several
relations bound by conjunctions (drawn as a circuit), recalls chained across relations."""

import numpy as np

from ...lif.motifs import Bench
from .common import _experiment, mean_weights, packed_rates, record, scene, synapses_of


@scene(27)
def scenario_roles(seed: int, bin_ms: float) -> list[dict]:
    """L27: facts held as roles, a fact and its reverse, then the same with the role gates lesioned."""
    e = _experiment("l27_lif_roles")
    facts = [(0, 1, 0), (1, 0, 1), (2, 2, 0)]  # (agent, patient, the role presented first)
    out = []
    for condition in ("roles", "no role gates"):
        c, circuit = e.build(condition)
        bench = Bench(circuit, c, seed)
        schedule, asked = [], []
        for n, (a, b, first) in enumerate(facts):
            fact = (a, b)
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50)]
            for role in (first, 1 - first):
                schedule += [(f"{e.ROLES[role]} o{fact[role]}", {e.ROLES[role]: 25.0, f"o{fact[role]}": 25.0}, 200),
                             ("rest", {}, 100)]
            intruder = min(set(range(e.OBJECTS)) - {a, b})
            schedule += [(f"o{intruder}, no cue", {f"o{intruder}": 25.0}, 200), ("rest", {}, 100)]
            for q in ((0, 1) if n % 2 == 0 else (1, 0)):
                schedule += [(f"{e.ASKS[q]}?", {e.ASKS[q]: 25.0}, 200), ("rest", {}, 200)]
                asked.append((n, q, fact[q]))
        names = (list(e.INPUTS) + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        data = record(bench, names, schedule, bin_ms)
        questions = [ph for ph in data["phases"] if ph["label"].endswith("?")]
        told = []
        for ph, (n, q, want) in zip(questions, asked):
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150, ph["end"]) for k in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"fact {n + 1}, {e.ASKS[q]}? o{got} " + ("(right)" if got == want else f"(wrong: o{want})"))
        expect = ("three facts: o0 acts on o1 (agent first), o1 acts on o0 (patient first), o2 acts on itself; "
                  "each object is written into the role whose cue is on (f_0: agent, f_1: patient), an object "
                  "with no cue nowhere; a question (who: the agent, whom: the patient) reads its role into the "
                  "answer (f_ans). Answers: " + "; ".join(told))
        if condition != "roles":
            expect += ("; the lesion: each cue opens the writes of both roles, so the second object replaces the "
                       "first in each, and every answer is the object presented last")
        out.append({"name": "a fact and its reverse" + ("" if condition == "roles" else ", no role gates (lesion)"),
                    "group": "L27 roles", "summary": circuit.summary(), "inputs": list(e.INPUTS),
                    "expect": expect, **data})
    return out


@scene(28)
def scenario_facts(seed: int, bin_ms: float) -> list[dict]:
    """L28: six facts stored once each into two associations, then asked by a filler; and without the role gates."""
    e = _experiment("l28_lif_facts")
    out = []
    for condition in ("facts", "no role gates"):
        rng = np.random.default_rng((seed, 28))  # as the experiment draws: the facts, the orders, the questions
        while True:
            patient_of = rng.permutation(e.IN_FACTS)
            if all(patient_of[a] != a for a in range(e.IN_FACTS)):
                break
        facts = [(int(a), int(patient_of[a])) for a in rng.permutation(e.IN_FACTS)]
        c, circuit = e.build(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        questions = []
        for role in range(2):
            for given in sorted({fact[role] for fact in facts}):
                questions.append((given, role, {fact[1 - role] for fact in facts if fact[role] == given}))
            questions.append((e.OBJECTS - 1, role, set()))
        asked = [questions[n] for n in rng.permutation(len(questions))]
        for given, role, _ in asked:
            ask = ("whom did", "who acted on")[role]
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[role]} o{given}", {e.ROLES[role]: 25.0, f"o{given}": 25.0}, 200), ("rest", {}, 100),
                         (f"{ask} o{given}?", {e.ASKS[role]: 25.0}, 200), ("rest", {}, 200)]
        names = (["clear", "agent", "patient", *e.ASKS] + [f"o{k}" for k in range(e.OBJECTS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        data = record(bench, names, schedule, bin_ms)
        told = []
        for ph, (given, role, want) in zip([ph for ph in data["phases"] if ph["label"].endswith("?")], asked):
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150, ph["end"]) for k in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            right = (got is None) if not want else got in want
            told.append(f"{ph['label']} {'nothing' if got is None else f'o{got}'} ({'right' if right else 'wrong'})")
        expect = ("six facts, each presented once with learning on (agent acts on patient: "
                  + ", ".join(f"o{a} on o{b}" for a, b in facts) + "): the agent held (f_0) binds to the patient's "
                  "item in pa, which the patient held (f_1) teaches, and the patient to the agent's in ag. Then "
                  "each object asked in its role: \"whom did\" reads pa, \"who acted on\" reads ag, into the "
                  f"answer (f_ans); o{e.OBJECTS - 1} was never stored and should get nothing. Answers: "
                  + "; ".join(told))
        if condition != "facts":
            expect += ("; the lesion: each cue opens the writes of both roles, so both registers hold the second "
                       "object of a fact while it is stored, and a question writes the object asked about into both roles, where it teaches the association the question reads: every answer is the object given, o6 included")
        out.append({"name": "six facts, asked by a filler" + ("" if condition == "facts" else ", no role gates (lesion)"),
                    "group": "L28 facts", "summary": circuit.summary(), "inputs": names[:5 + e.OBJECTS],
                    "expect": expect, **data})
    return out


@scene(29)
def scenario_chains(seed: int, bin_ms: float) -> list[dict]:
    """L29: six facts stored, then recalls chained (an answer kept, copied into a role, asked about again); and
    without the result register."""
    e = _experiment("l29_lif_chains")
    out = []
    for condition in ("chains", "no result"):
        rng = np.random.default_rng((seed, 29))  # as the experiment draws the facts
        while True:
            patient_of = rng.permutation(e.l28.IN_FACTS)
            if all(patient_of[a] != a for a in range(e.l28.IN_FACTS)):
                break
        facts = [(int(a), int(patient_of[a])) for a in rng.permutation(e.l28.IN_FACTS)]
        other = [dict(facts), {b: a for a, b in facts}]
        c, circuit = e.build(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        chains = [("forward 3", 0), ("backward 2", 0), ("there and back", 1)]
        asked = []
        op_name = ("patient of", "agent of")
        for name, start in chains:
            ops = e.CHAINS[name]
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"{e.ROLES[ops[0]]} o{start}", {e.ROLES[ops[0]]: 25.0, f"o{start}": 25.0}, 200), ("rest", {}, 100)]
            given = start
            for k, op in enumerate(ops):
                given = other[op][given]
                asked.append((name, k, op, given))
                schedule += [("clear res", {"clear_res": 25.0}, 100), ("rest", {}, 50),
                             (f"{op_name[op]}?", {e.ASKS[op]: 25.0}, 100)]
                last = k == len(ops) - 1
                if condition == "no result" and not last:
                    nxt = ops[k + 1]
                    copy = {("copy_agent", "copy_patient")[nxt]: 25.0, ("clear_patient", "clear_agent")[nxt]: 25.0}
                    schedule += [(f"{op_name[op]}? copy", {e.ASKS[op]: 25.0} | copy, 100)]
                else:
                    schedule += [(f"{op_name[op]}? take", {e.ASKS[op]: 25.0, "take": 25.0}, 100)]
                if last:
                    continue
                schedule += [("rest", {}, 100)]
                if condition != "no result":
                    nxt = ops[k + 1]
                    copy = {("copy_agent", "copy_patient")[nxt]: 25.0, ("clear_patient", "clear_agent")[nxt]: 25.0}
                    schedule += [(f"copy to the {e.ROLES[nxt]}", copy, 200), ("rest", {}, 150)]
        names = (["clear", "agent", "patient", *e.ASKS, *e.CONTROL] + [f"o{k}" for k in range(e.OBJECTS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        data = record(bench, names, schedule, bin_ms)
        ends = [ph for ph in data["phases"] if ph["label"].endswith(("? take", "? copy"))]
        told = []
        for ph, (name, k, op, want) in zip(ends, asked):
            rates = [bench.rate(f"f_ans_{j}", ph["end"] - 150, ph["end"]) for j in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"{name} step {k + 1} ({op_name[op]}): {'nothing' if got is None else f'o{got}'} "
                        + ("(right)" if got == want else f"(wrong: o{want})"))
        expect = ("six facts stored once each (" + ", ".join(f"o{a} on o{b}" for a, b in facts) + "), then three "
                  "chains: three steps of \"patient of\" from o0, two of \"agent of\" from o0, and \"patient of\" then "
                  "\"agent of\" from o1 (o1 back). At each step the answer (f_ans) is kept in the result register "
                  "(res, while take is on), then copied into the role the next question gives (the other role "
                  "cleared), and asked about again. Answers: " + "; ".join(told))
        if condition != "chains":
            expect += ("; the lesion: no result register, the copy reads the answer itself while the question is on, "
                       "so the object copied changes the answer while it is copied")
        out.append({"name": "chained recalls" + ("" if condition == "chains" else ", no result register (lesion)"),
                    "group": "L29 chains", "summary": circuit.summary(),
                    "inputs": names[:5 + len(e.CONTROL) + e.OBJECTS], "expect": expect, **data})
    return out


def binding_of(bench, e, facts, conjunctions: bool = True) -> dict:
    """For the card that draws L30's circuit lit by the rates: its sizes, and the links learned (1 mV and
    above) from each source of the associations (the conjunctions, or without them the role and relation
    items) to their items."""
    relations = [f"rel_{r}" for r in range(e.RELATIONS)]
    if conjunctions:
        sources = {layer: [f"{cj}_{r}_{k}" for r in range(e.RELATIONS) for k in range(e.OBJECTS)]
                   for layer, cj in (("pa", "pcj"), ("ag", "acj"))}
    else:
        sources = {"pa": [f"f_0_{k}" for k in range(e.OBJECTS)] + relations,
                   "ag": [f"f_1_{k}" for k in range(e.OBJECTS)] + relations}
    links = []
    for layer, srcs in sources.items():
        for s in srcs:
            w = mean_weights({j: synapses_of(bench, s, [f"{layer}_{j}"]) for j in range(e.OBJECTS)})
            links += [[s, f"{layer}_{j}", v] for j, v in w.items() if v >= 1.0]
    return {"relations": e.RELATIONS, "objects": e.OBJECTS, "conjunctions": conjunctions, "links": links,
            "facts": [list(f) for f in facts]}


FACT_LINKS = {  # the links that hold a fact (r, a, b) on its units: (source, target) by unit j of pu, k of au
    "recall": lambda j, k, a, b: (f"pu_{j}", f"pa_{b}"),  # the patients' pool: a under r recalls b
    "back": lambda j, k, a, b: (f"au_{k}", f"ag_{a}"),  # the agents' pool: b under r recalls a
    "wave_in": lambda j, k, a, b: (f"w{b}", f"wx{j}"),  # the comparator, from the patient's place
    "wave_out": lambda j, k, a, b: (f"wx{j}", f"wu{a}"),  # the comparator, onto the agent's climb
    "wave_self": lambda j, k, a, b: (f"w{a}", f"wh{j}"),  # its inhibition, from the agent's place
}


def fact_track(bench, x) -> dict[str, list[tuple]]:
    """Every link a fact could be held by, for `record`'s `track`: each unit's to each object, by kind."""
    out = {}
    for kind, link in FACT_LINKS.items():
        for j in range(x.UNITS):
            for q in range(x.OBJECTS):
                src, tgt = link(j, j, q, q)
                out[f"{src}>{tgt}"] = synapses_of(bench, src, [tgt])
    return out


def fact_graph(bench, x, facts, shown: dict, data: dict) -> dict:
    """For the card that draws the facts as a graph (objects as nodes, a fact as an arrow from agent to patient):
    each fact's units (the strongest learned from its pair, as L42's `wave_map`), the time it was shown, and its
    links' mean weights (mV) at the end of each phase, from `data["weights"]`, which is dropped."""
    weights = data.pop("weights")
    series = weights["series"]
    objects = range(x.OBJECTS)
    rels = [f"rel_{r}" for r in range(x.STORED)]
    of_pu = bench.weights([f"f_0_{q}" for q in objects] + rels, [f"pu_{j}" for j in range(x.UNITS)], plastic=True)
    of_au = bench.weights([f"f_1_{q}" for q in objects] + rels, [f"au_{j}" for j in range(x.UNITS)], plastic=True)
    out = []
    for r, a, b in facts:
        j = int(np.argmax(of_pu[a] + of_pu[x.OBJECTS + r]))
        k = int(np.argmax(of_au[b] + of_au[x.OBJECTS + r]))
        links = {kind: [round(v, 2) for v in series["{}>{}".format(*link(j, k, a, b))]]
                 for kind, link in FACT_LINKS.items()}
        out.append({"r": r, "a": a, "b": b, "unit": j, "agent_unit": k, "shown": shown.get((r, a, b)),
                    "links": links})
    return {"objects": sorted({q for _, a, b in facts for q in (a, b)}), "relations": x.STORED,
            "times": weights["times"], "facts": out}


@scene(30)
def scenario_relations(seed: int, bin_ms: float) -> list[dict]:
    """L30: twelve facts of two relations, bound by conjunctions (relation x object), then asked with a relation;
    and the same with the relation and the object adding up instead (no conjunctions)."""
    e = _experiment("l30_lif_relations")
    out = []
    for condition in ("relations", "additive"):
        rng = np.random.default_rng((seed, 30))  # as the experiment draws the facts and the orders
        facts = e.draw(rng)
        c, net = e.net_of(condition)  # written with proto.lif.net: every population has a kind
        circuit = net.circuit(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for r, a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{r}", {"relation": 25.0, f"r{r}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        answer_of = {(f[0], role, f[1 + role]): f[2 - role] for f in facts for role in range(2)}
        asked = [(r, given, 0) for given in (0, 1, 2) for r in range(e.RELATIONS)] + [(0, 3, 1), (1, 3, 1)]
        for r, given, role in asked:
            ask = ("whom did", "who acted on")[role]
            schedule += [("clear", {"clear": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{r}", {"relation": 25.0, f"r{r}": 25.0}, 200), ("rest", {}, 50),
                         (f"{e.ROLES[role]} o{given}", {e.ROLES[role]: 25.0, f"o{given}": 25.0}, 200), ("rest", {}, 100),
                         (f"r{r}: {ask} o{given}?", {e.ASKS[role]: 25.0}, 200), ("rest", {}, 200)]
        names = (["clear", "relation", *[f"r{r}" for r in range(e.RELATIONS)], "agent", "patient", *e.ASKS]
                 + [f"o{k}" for k in range(e.OBJECTS)] + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + ([f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.RELATIONS) for k in range(e.OBJECTS)]
                    if condition != "additive" else [])
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["binding"] = binding_of(bench, e, facts, conjunctions=condition != "additive")
        data["hide"] = [n for n in names if n.startswith("acj_")]  # in the card only, to keep the trace short
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition  # the blueprint card
        told = []
        for ph, (r, given, role) in zip([ph for ph in data["phases"] if ph["label"].endswith("?")], asked):
            want = answer_of.get((r, role, given))
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150, ph["end"]) for k in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"{ph['label']} {'nothing' if got is None else f'o{got}'} "
                        + ("(right)" if got == want else f"(wrong: {'nothing' if want is None else f'o{want}'})"))
        expect = ("twelve facts, each presented once: the relation held (rel), then its agent and patient ("
                  + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "). Each object acts on another under "
                  "r0 than under r1, so a question needs the relation. A conjunction (pcj_r_k: agent k under "
                  "relation r) fires only for its pair, and binds to the patient's item in pa. Then questions "
                  "with a relation; r2 was never stored and should get nothing. Answers: " + "; ".join(told))
        if condition != "relations":
            expect += ("; the lesion: no conjunctions, the agent's and the relation's items bind to pa apart and "
                       "add up; each relation binds to every patient, each agent to its two, and the answer can't "
                       "follow the relation")
        out.append({"name": "facts of two relations" + ("" if condition == "relations" else ", additive (lesion)"),
                    "group": "L30 relations", "summary": circuit.summary(), "inputs": names[:7 + e.OBJECTS + 2],
                    "expect": expect, **data})
    return out


@scene(31)
def scenario_cross_chains(seed: int, bin_ms: float) -> list[dict]:
    """L31: L30's facts, then recalls chained across relations (the relation changed between steps); and the
    same with the relation never changed."""
    e = _experiment("l31_lif_cross_chains")
    e30 = e.l30
    out = []
    for condition in ("chains", "relation kept"):
        rng = np.random.default_rng((seed, 31))  # as the experiment draws the facts and the orders
        facts = e30.draw(rng)
        c, net = e.net_of(condition)  # written with proto.lif.net: every population has a kind
        circuit = net.circuit(condition)
        bench = Bench(circuit, c, seed)
        bench.learning(False)
        schedule = []
        for r, a, b in facts:
            order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
            (r1, o1), (r2, o2) = order
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{r}", {"relation": 25.0, f"r{r}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r1]} o{o1}", {e.ROLES[r1]: 25.0, f"o{o1}": 25.0}, 200), ("rest", {}, 100),
                         (f"{e.ROLES[r2]} o{o2}, learn", {e.ROLES[r2]: 25.0, f"o{o2}": 25.0, "learning": True}, 200),
                         ("hold, learn", {"learning": True}, 300)]
        shown = [("mixed 2", 0), ("alternating 3", 1), ("mixed there and back", 2), ("dead end", 3)]
        op_name = ("patient of", "agent of")
        asked = []
        for name, start in shown:
            steps = e.CHAINS[name]
            expected, _ = e.expected_of(facts, steps, start)
            schedule += [("clear", {"clear": 25.0, "clear_res": 25.0}, 100), ("rest", {}, 50),
                         (f"relation r{steps[0][1]}", {"relation": 25.0, f"r{steps[0][1]}": 25.0}, 200), ("rest", {}, 50),
                         (f"{e.ROLES[steps[0][0]]} o{start}", {e.ROLES[steps[0][0]]: 25.0, f"o{start}": 25.0}, 200),
                         ("rest", {}, 100)]
            for k, (op, r) in enumerate(steps):
                asked.append((name, k, op, r, expected[k]))
                q = f"r{r}: {op_name[op]}"
                schedule += [("clear res", {"clear_res": 25.0}, 100), ("rest", {}, 50), (q, {e.ASKS[op]: 25.0}, 100),
                             (f"{q}? take", {e.ASKS[op]: 25.0, "take": 25.0}, 100)]
                if k == len(steps) - 1:
                    continue
                nxt = steps[k + 1]
                copy = {("copy_agent", "copy_patient")[nxt[0]]: 25.0, ("clear_patient", "clear_agent")[nxt[0]]: 25.0}
                switch = condition != "relation kept"
                schedule += [("rest", {}, 100), (f"copy to the {e.ROLES[nxt[0]]}", copy, 200), ("rest", {}, 100),
                             ("clear relation" if switch else "(relation kept)", {"clear_rel": 25.0} if switch else {}, 100),
                             (f"relation r{nxt[1]}" if switch else "(relation kept)",
                              {"relation": 25.0, f"r{nxt[1]}": 25.0} if switch else {}, 200), ("rest", {}, 100)]
        names = (["clear", "relation", *[f"r{r}" for r in range(e.RELATIONS)], "agent", "patient", *e.ASKS,
                  "take", "clear_res", "copy_agent", "copy_patient", "clear_rel"]
                 + [f"o{k}" for k in range(e.OBJECTS)] + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.RELATIONS) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["binding"] = binding_of(bench, e30, facts)
        data["hide"] = [n for n in names if n.startswith(("acj_", "pcj_"))]
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition  # the blueprint card
        told = []
        for ph, (name, k, op, r, want) in zip([ph for ph in data["phases"] if ph["label"].endswith("? take")], asked):
            rates = [bench.rate(f"f_ans_{j}", ph["end"] - 150, ph["end"]) for j in range(e.OBJECTS)]
            got = int(np.argmax(rates)) if max(rates) > 5 else None
            told.append(f"{name} step {k + 1} (r{r}: {op_name[op]}): {'nothing' if got is None else f'o{got}'} "
                        + ("(right)" if got == want else f"(wrong: {'nothing' if want is None else f'o{want}'})"))
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then four "
                  "chains whose steps ask under relations of their own: \"patient of\" under r0 then r1 from o0; under "
                  "r0, r1, r0 from o1; \"patient of\" under r0 then \"agent of\" under r1 from o2 (not o2 back); "
                  "and \"patient of\" under r0 then under r2, never stored, from o3 (nothing). At each step the answer "
                  "is kept (res), copied into the role the next question gives, and the relation is cleared and "
                  "changed (clear_rel, then the next relation). Answers: " + "; ".join(told))
        if condition != "chains":
            expect += "; the lesion: the relation is never changed, so each later step is answered under the first relation"
        out.append({"name": "chains across relations" + ("" if condition == "chains" else ", relation kept (lesion)"),
                    "group": "L31 cross chains", "summary": circuit.summary(),
                    "inputs": names[:14 + e.OBJECTS], "expect": expect, **data})
    return out
