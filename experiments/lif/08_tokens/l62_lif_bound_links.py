"""Experiment L62: relations and pointers as bound patterns (§2, §9.7; roadmap item 7,
`docs/design/replicated_modules.md`).

L61 held the objects as patterns inside the modules, but kept L60's pointers: per module, a pointer of log₂K bits
for each relation, so their latches grow with the number of relations. Here a module's identity is a pattern too
(3 units out of ID_UNITS = 12), and each module has one link store of ID_UNITS latches for every relation: the link
of relation r to module k is stored as k's identity permuted by r's permutation (binding by permutation, as in
holographic and vector-symbolic codes). Asking r applies r's inverse permutation to the store of the current module
onto the address units, and the address is decoded by each module's identity with a veto by units outside it, so
that a store read with the wrong relation (a scrambled pattern, overlapping any identity by one unit at most) reaches
nothing.

  identity     module k's code (IDS[k]), on a write bus (`wbus_u`) while recruited
  the store    `st_j_u`, ID_UNITS holding latches per module: set by `set_j_r` (the relation's cue while `last_j`)
               relayed while `wbus_u`, onto `st_j_{PERM[r][u]}`
  the read     `ar_r_j` relayed while `st_j_{PERM[r][u]}` onto the address unit `abus_u` (the inverse permutation)
  the decode   `res_in_k` excited by its identity's units on the address, vetoed by any other unit
  the rest     L61's patterns for the objects, clean-up and first step; L55's token step on L50's clock

Relation 0 is stored unpermuted, relation 1 by PERM[1], chosen so that a permuted identity, or one read back with
the wrong relation, overlaps every identity by one unit at most.

Conditions:
  bound          as above
  one key        both relations stored and read with the same permutation: the relation is not bound to the link
  no veto        the address decoded by excitation alone

L61's path and questions (one to four steps), and two with a relation that leads nowhere (r1' from X, and r1 then r2'),
whose answer is none. Measures: one, two, three, four, none, wrong. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l62_lif_bound_links.py
L62_SEEDS=tuning, L62_N, L62_ONLY, L62_TRACE, L62_GPU=n (8 is best). Probes: L61's, L62_WIRE.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l28_lif_facts as l28  # noqa: E402
import l55_lif_token_path as l55  # noqa: E402
import l60_lif_pointers as l60  # noqa: E402
from l53_lif_tokens import DETECT, GATE, HOLD, LATCH, REGISTER, WIRE as W53, WRITE, detector  # noqa: E402
from l54_lif_token_facts import HELD, MODULES, RELATIONS, SHOW, GAP, STEP, TIMES  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS, LIFConfig  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402
from proto.lif.net import Net  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L62_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L62_N"])] if os.environ.get("L62_N") else SEEDS
UNITS, K_ON = 8, 3
CODES = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5),
         (0, 1, 3), (0, 2, 4), (0, 5, 7), (1, 2, 5)]
OBJECTS = len(CODES)
TRIALS = 3
CONDITIONS = ("bound", "one key", "no veto")
ID_UNITS = 12
IDS = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (0, 7, 8), (0, 9, 10), (1, 3, 5), (1, 4, 6), (1, 7, 9)]  # overlap one at most
# relation 1's permutation: a permuted identity, or one read back with the wrong relation, overlaps every identity
# by one unit at most (searched among random permutations)
PERM = [list(range(ID_UNITS)), [11, 8, 1, 5, 4, 10, 2, 3, 7, 9, 6, 0]]


def perm(condition: str, r: int) -> list[int]:
    """Relation r's permutation; with one key, every relation's is the identity."""
    return PERM[0] if condition == "one key" else PERM[r]
SEL = {"w_in": 10.0, "w_self": 1.0, "w_ei": 4.0, "w_ie": 12.0} | l28.settings("L61_SEL")  # L51a's
# the token reached (350 Hz) leaked through a hold of 90 onto the answer units its module does not hold, and the
# clean-up vetoed every object
READ = GATE | {"w_relay": 20.0, "w_hold": float(os.environ.get("L62_READ_HOLD", "150")), "w_release": 75.0}
TIGHT = GATE | {"w_relay": 20.0, "w_hold": 90.0, "w_release": 45.0}  # the agent's units (340 Hz) as a source
KEYS = ("one", "two", "three", "four", "none", "wrong")
WIRE = {"feature": 10.0,  # an object's input onto each unit of its code
        "match": float(os.environ.get("L61_MATCH", "3")),  # a coincidence of the agent's unit and a module's onto
                                                           # the module's match
        "answer": 12.0,  # an answer unit onto each object whose code has it
        "veto": 30.0,  # an answer unit onto each object whose code has it not
        "unit_set": 20.0,  # a module unit's write onto its latch
        "unit_rec": 1.0,  # a module unit's recurrence
        "floor": 2.0,  # the tonic input against each unit and store latch: without it a silent latch held at 1.0 grew
                       # from its noise over the seconds of a trial, a module took a fourth unit and the clean-up or the
                       # decode rejected it (two steps 0.50, four 0.29 on 8 tuning seeds; at 4 every latch was held off)
        "bus": 20.0,  # a recruited module onto its identity's units on the write bus
        "store_set": 20.0,  # a store unit's write onto its latch
        "store_rec": 1.0,  # a store unit's recurrence
        "decode": 10.0,  # an address unit onto each module whose identity has it
        "id_veto": 30.0,  # an address unit onto each module whose identity has it not
        "bias": float(os.environ.get("L61_BIAS", "17")),  # the tonic input against each module's match
        } | l28.settings("L62_WIRE")


def net_of(condition: str):
    c = LIFConfig()
    net = Net(c)
    with net.part("inputs: objects and relations shown, the origin, the clock's ticks, a tonic drive"):
        tonic, prog = net.source("tonic"), net.source("clear_prog")
        obj = [net.source(f"obj_{i}") for i in range(OBJECTS)]
        rel = [net.source(f"rel_{r}") for r in range(RELATIONS)]
        orig = [net.source(f"orig_{i}") for i in range(OBJECTS)]
        ask = [net.source(f"ask_{r}") for r in range(RELATIONS)]
        clear_x, copy, clear_ans = net.source("clear_x"), net.source("copy"), net.source("clear_ans")
        in_on = detector(net, "in_on", obj, w=DETECT["input"])
        in_off = detector(net, "in_off", obj, tonic=tonic)
        feat = [net.population(f"f_{u}") for u in range(UNITS)]
        for i, code in enumerate(CODES):
            for u in code:
                obj[i].excites(feat[u], WIRE["feature"])

    with net.part("writing: recruitment, and modules of UNITS units holding a pattern"):
        taken = [net.latch(f"taken_{k}", set=net.population(f"taken_set_{k}"), reset=prog, **LATCH)
                 for k in range(MODULES)]
        free = [detector(net, f"free_{k}", [taken[k]], tonic=tonic) for k in range(MODULES)]
        rec = [net.gate(f"rec_{k}", in_on, by=free[k], **GATE) for k in range(MODULES)]
        for k in range(MODULES):
            for j in range(k):
                free[j].inhibits(rec[k], W53["veto"])
            # no recruitment in the gap: the next free module, recruited weakly by the input's tail, took the
            # fading features and its holding units kept them
            in_off.inhibits(rec[k], W53["veto"])
        units = []
        for k in range(MODULES):
            mu = []
            for u in range(UNITS):
                # the recruitment relayed while the unit is on the feature layer: with the features (400 Hz) as the
                # source every module took units, and the holding latches kept the leak
                write = net.gate(f"w{k}_{u}", rec[k], by=feat[u], **WRITE)
                mu.append(net.latch(f"mu_{k}_{u}", set=write, reset=prog,
                                    **(HOLD | {"w_set": WIRE["unit_set"], "w_recurrent": WIRE["unit_rec"]})))
            for unit in mu:  # a small steady inhibition: a silent unit held at 1.0 grew from its noise over seconds
                tonic.inhibits(unit, WIRE["floor"])
            units.append(mu)
            full = detector(net, f"full_{k}", mu)
            net.gate(f"taken_by_{k}", full, by=in_off, **GATE).excites(f"taken_set_{k}", W53["want"] * 2)

    with net.part("the links: one store per module, each link its target's identity permuted by the relation"):
        wbus = [net.population(f"wbus_{u}") for u in range(ID_UNITS)]
        for k in range(MODULES):
            for u in IDS[k]:
                rec[k].excites(wbus[u], WIRE["bus"])
        last = [net.latch(f"last_{k}", set=rec[k], reset=prog, **LATCH) for k in range(MODULES)]
        store = {}
        for j in range(MODULES):
            leave = net.population(f"leave_{j}")
            for k in range(MODULES):
                if k != j:
                    rec[k].excites(leave, l60.WIRE["leave"], slow=True)
            net.gate(f"drop_{j}", in_off, by=leave, **GATE).inhibits(last[j], W53["reset"])
            prog.inhibits(leave, W53["prog"])
            for u in range(ID_UNITS):
                store[j, u] = net.latch(f"st_{j}_{u}", set=net.population(f"st_in_{j}_{u}"), reset=prog,
                                        **(HOLD | {"w_set": WIRE["store_set"], "w_recurrent": WIRE["store_rec"]}))
            for u in range(ID_UNITS):
                tonic.inhibits(store[j, u], WIRE["floor"])
            for r in range(RELATIONS):
                setter = net.gate(f"set_{j}_{r}", rel[r], by=last[j], **WRITE)
                rec[j].inhibits(setter, W53["veto"])
                for u in range(ID_UNITS):
                    net.gate(f"sw_{j}_{r}_{u}", setter, by=wbus[u], **(GATE | {"w_relay": 20.0})).excites(
                        f"st_in_{j}_{perm(condition, r)[u]}", W53["want"] * 2)

    with net.part("the agent, the answer's units and its clean-up, the token reached and the current token"):
        x = []
        for u in range(UNITS):
            load = net.population(f"x_in_{u}")
            x.append(net.latch(f"x_{u}", set=load, reset=clear_x, **HOLD))
            prog.inhibits(x[u], W53["prog"])
        for i, code in enumerate(CODES):
            for u in code:
                orig[i].excites(f"x_in_{u}", WIRE["feature"])
        res = net.written_register("res", [net.population(f"res_in_{k}") for k in range(MODULES)],
                                   **(STEP | {"w_write": W53["want"]})).items
        cur = net.written_register("cur", [net.population(f"cur_in_{k}") for k in range(MODULES)],
                                   **(STEP | {"w_write": W53["want"]})).items
        ans = net.written_register("ans", [net.population(f"ans_in_{i}") for i in range(OBJECTS)],
                                   **(STEP | {"w_write": W53["want"]})).items
        answer_units = [net.population(f"a_{u}") for u in range(UNITS)]
        for i in range(OBJECTS):
            clear_ans.inhibits(ans[i], W53["prog"])
        vetoes = []
        for i, code in enumerate(CODES):
            for u in range(UNITS):
                if u in code:
                    answer_units[u].excites(f"ans_in_{i}", WIRE["answer"])
                else:
                    vetoes.append(answer_units[u].inhibits(f"ans_in_{i}", WIRE["veto"]))
        match = [net.population(f"match_{k}") for k in range(MODULES)]
        for k in range(MODULES):
            # a bias against the match, so that the three coincidences of the agent's code fire it and fewer do not
            tonic.inhibits(match[k], WIRE["bias"])
            clear_ans.inhibits(res[k], W53["prog"])
            clear_x.inhibits(cur[k], W53["prog"])
            prog.inhibits(cur[k], W53["prog"])
            net.gate(f"cur_copy_{k}", copy, by=res[k], **WRITE).excites(f"cur_in_{k}", W53["want"] * 2)
            cur[k].excites(match[k], W53["want"] * 2)
            for u in range(UNITS):
                # the agent's unit relayed while the module's: the module's latch as the source would leak
                net.gate(f"mx_{k}_{u}", x[u], by=units[k][u], **TIGHT).excites(match[k], WIRE["match"])
                # the token reached relayed while the module's unit holds: with the units as the source, every
                # module's pattern leaked onto the answer's units
                net.gate(f"read_{k}_{u}", res[k], by=units[k][u], **READ).excites(answer_units[u], W53["want"] * 2)

    with net.part("the step: the current module's store read through the relation's inverse permutation, decoded"):
        abus = [net.population(f"abus_{u}") for u in range(ID_UNITS)]
        # one module matched at a time (a winner-take-all): a module sharing two units with the agent matched at 50
        # to 70 Hz beside the right one, both pointers were read, and the mixed address was vetoed everywhere
        chosen = net.selector("msel", match, **SEL)
        for r in range(RELATIONS):
            for j in range(MODULES):
                ar = net.gate(f"ar_{r}_{j}", ask[r], by=chosen[j], **WRITE)
                for u in range(ID_UNITS):  # the inverse permutation: stored at PERM[r][u], read onto u
                    net.gate(f"sr_{j}_{r}_{u}", ar, by=store[j, perm(condition, r)[u]], **HELD).excites(
                        abus[u], W53["want"] * 2)
        vetoes = []
        for k in range(MODULES):
            for u in range(ID_UNITS):
                if u in IDS[k]:
                    abus[u].excites(f"res_in_{k}", WIRE["decode"])
                else:
                    vetoes.append(abus[u].inhibits(f"res_in_{k}", WIRE["id_veto"]))
        if condition == "no veto":
            net.lesion(condition, *vetoes)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def path_of(seed: int, trial: int):
    """L55's path on four of the OBJECTS objects, and its questions."""
    rng = np.random.default_rng((seed, 62, trial))
    x, a, b, c = (int(v) for v in rng.choice(OBJECTS, 4, replace=False))
    r1, r2, r3 = (int(v) for v in rng.integers(0, RELATIONS, 3))
    path = [(x, None), (a, r1), (b, r2), (a, r3), (c, r2)]
    questions = [(x, (r1,), a, "one"), (x, (r1, r2), b, "two"), (x, (r1, r2, r3), a, "three"),
                 (x, (r1, r2, r3, r2), c, "four"), (x, (1 - r1,), None, "none"), (x, (r1, 1 - r2), None, "none")]
    return path, [questions[i] for i in rng.permutation(len(questions))]


def schedule(job):
    original = l55.path_of
    l55.path_of = path_of  # L55's schedule, on this experiment's paths
    try:
        return l55.schedule(job)
    finally:
        l55.path_of = original


def measure(bench, info) -> dict:
    out = {k: [] for k in KEYS}
    trace = []
    for (origin, rels, answer, kind), (t0, t1) in zip(info["plan"], info["reads"]):
        rates = [bench.rate(f"ans_{i}", t0, t1) for i in range(OBJECTS)]
        got = int(np.argmax(rates)) if max(rates) > 20 else None
        out[kind].append(got == answer)
        out["wrong"].append(got is not None and got != answer)
        trace.append((kind, "".join(map(str, rels)), answer, got))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L62", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    size = sum(p.size for p in build("bound")[1].populations)
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), links bound by permutation in one store of {ID_UNITS} units per module "
                    f"({size} neurons)",
                    width=12)


if __name__ == "__main__":
    main()
