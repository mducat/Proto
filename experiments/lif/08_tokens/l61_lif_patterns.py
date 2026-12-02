"""Experiment L61: distributed codes inside the modules (§2, §9.7; roadmap item 7, `docs/design/replicated_modules.md`).

In L53 to L60 a module holds an object as one population per object: its size grows with the number of objects.
Here an object is a pattern of K_ON = 3 units active out of UNITS = 8, the same code in every module and on every
bus, and more objects (11) than units share the space. A module holds a pattern on its UNITS units, whatever the
number of objects; the answer is read out by a clean-up memory outside the modules (a population per object, which
fires when its pattern is on the answer's units and is held off by any unit outside it).

  the input      an object shown drives its code's units on a feature layer (`f_u`)
  a module       UNITS holding latches (`mu_k_u`), written from the feature layer while recruited (L54's
                 recruitment, `taken` once any unit holds)
  the links      L60's pointers of log₂K bits
  the agent      a pattern on UNITS latches (`x_u`), loaded from the origin's code; the first step finds the modules
                 whose pattern matches it (`match_k`, a coincidence per unit, MATCH set so that three coincidences fire
                 it and two do not)
  the answer     the token reached (`res_k`) puts its module's pattern on the answer units (`a_u`); the clean-up
                 (`ans_i`, a register of the objects) takes the object whose code is on them
  the step       L55's token step on L50's clock

Codes: the 7 triples of 8 units that overlap by one unit at most, and 4 more that overlap some of them by two.

Conditions:
  patterns      as above
  no clean-up   the answer's clean-up without its veto by units outside a code: an object sharing two units with
                the answer competes with it

L55's path X r1 A r2 B r3 A r2 C on four of the 11 objects, its questions (one to four steps), wrong; and confused:
of the wrong answers, the share that share two units with the right one. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l61_lif_patterns.py
L61_SEEDS=tuning, L61_N, L61_ONLY, L61_TRACE, L61_GPU=n (8 is best). Probes: L61_WIRE.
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

SEEDS = TUNING_SEEDS if os.environ.get("L61_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L61_N"])] if os.environ.get("L61_N") else SEEDS
UNITS, K_ON = 8, 3
CODES = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5),
         (0, 1, 3), (0, 2, 4), (0, 5, 7), (1, 2, 5)]
OBJECTS = len(CODES)
TRIALS = 3
BITS = l60.BITS
CONDITIONS = ("patterns", "no clean-up")
SEL = {"w_in": 10.0, "w_self": 1.0, "w_ei": 4.0, "w_ie": 12.0} | l28.settings("L61_SEL")  # L51a's
TIGHT = GATE | {"w_relay": 20.0, "w_hold": 90.0, "w_release": 45.0}  # the agent's units (340 Hz) as a source
KEYS = ("one", "two", "three", "four", "wrong", "confused")
WIRE = {"feature": 10.0,  # an object's input onto each unit of its code
        "match": float(os.environ.get("L61_MATCH", "3")),  # a coincidence of the agent's unit and a module's onto
                                                           # the module's match
        "answer": 12.0,  # an answer unit onto each object whose code has it
        "veto": 30.0,  # an answer unit onto each object whose code has it not
        "unit_set": 20.0,  # a module unit's write onto its latch
        "bias": float(os.environ.get("L61_BIAS", "17")),  # the tonic input against each module's match
        } | l28.settings("L61_WIRE")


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
                mu.append(net.latch(f"mu_{k}_{u}", set=write, reset=prog, **(HOLD | {"w_set": WIRE["unit_set"]})))
            units.append(mu)
            full = detector(net, f"full_{k}", mu)
            net.gate(f"taken_by_{k}", full, by=in_off, **GATE).excites(f"taken_set_{k}", W53["want"] * 2)

    with net.part("the pointers (L60's)"):
        wbus = {(b, v): net.population(f"wbus_{b}_{v}") for b in range(BITS) for v in (0, 1)}
        for k in range(MODULES):
            for b in range(BITS):
                rec[k].excites(wbus[b, l60.bit(k, b)], l60.WIRE["bus"])
        last = [net.latch(f"last_{k}", set=rec[k], reset=prog, **LATCH) for k in range(MODULES)]
        ptr = {}
        for j in range(MODULES):
            leave = net.population(f"leave_{j}")
            for k in range(MODULES):
                if k != j:
                    rec[k].excites(leave, l60.WIRE["leave"], slow=True)
            net.gate(f"drop_{j}", in_off, by=leave, **GATE).inhibits(last[j], W53["reset"])
            prog.inhibits(leave, W53["prog"])
            for r in range(RELATIONS):
                setter = net.gate(f"set_{j}_{r}", rel[r], by=last[j], **WRITE)
                rec[j].inhibits(setter, W53["veto"])
                for b in range(BITS):
                    for v in (0, 1):
                        write = net.gate(f"pw_{j}_{r}_{b}_{v}", setter, by=wbus[b, v], **(GATE | {"w_relay": 20.0}))
                        ptr[j, r, b, v] = net.latch(f"ptr_{j}_{r}_{b}_{v}", set=write, reset=prog,
                                                    **(HOLD | {"w_set": l60.WIRE["ptr_set"]}))
                    ptr[j, r, b, 0].inhibits(ptr[j, r, b, 1], l60.WIRE["pair"])
                    ptr[j, r, b, 1].inhibits(ptr[j, r, b, 0], l60.WIRE["pair"])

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
        if condition == "no clean-up":
            net.lesion(condition, *vetoes)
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
                net.gate(f"read_{k}_{u}", res[k], by=units[k][u], **TIGHT).excites(answer_units[u], W53["want"] * 2)

    with net.part("the step: the current module's pointer onto the address bus, decoded (L60's)"):
        abus = {(b, v): net.population(f"abus_{b}_{v}") for b in range(BITS) for v in (0, 1)}
        # one module matched at a time (a winner-take-all): a module sharing two units with the agent matched at 50
        # to 70 Hz beside the right one, both pointers were read, and the mixed address was vetoed everywhere
        chosen = net.selector("msel", match, **SEL)
        for r in range(RELATIONS):
            for j in range(MODULES):
                ar = net.gate(f"ar_{r}_{j}", ask[r], by=chosen[j], **WRITE)
                for b in range(BITS):
                    for v in (0, 1):
                        net.gate(f"pr_{j}_{r}_{b}_{v}", ar, by=ptr[j, r, b, v], **HELD).excites(abus[b, v],
                                                                                            W53["want"] * 2)
        for k in range(MODULES):
            for b in range(BITS):
                abus[b, l60.bit(k, b)].excites(f"res_in_{k}", l60.WIRE["decode"])
                abus[b, 1 - l60.bit(k, b)].inhibits(f"res_in_{k}", l60.WIRE["veto"])
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def path_of(seed: int, trial: int):
    """L55's path on four of the OBJECTS objects, and its questions."""
    rng = np.random.default_rng((seed, 61, trial))
    x, a, b, c = (int(v) for v in rng.choice(OBJECTS, 4, replace=False))
    r1, r2, r3 = (int(v) for v in rng.integers(0, RELATIONS, 3))
    path = [(x, None), (a, r1), (b, r2), (a, r3), (c, r2)]
    questions = [(x, (r1,), a, "one"), (x, (r1, r2), b, "two"), (x, (r1, r2, r3), a, "three"),
                 (x, (r1, r2, r3, r2), c, "four")]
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
        wrong = got is not None and got != answer
        out["wrong"].append(wrong)
        if wrong:
            out["confused"].append(len(set(CODES[got]) & set(CODES[answer])) == 2)
        trace.append((kind, "".join(map(str, rels)), answer, got))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L61", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    size = sum(p.size for p in build("patterns")[1].populations)
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), {OBJECTS} objects as {K_ON} of {UNITS} units in each module ({size} neurons)",
                    width=12)


if __name__ == "__main__":
    main()
