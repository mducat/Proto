"""Experiment L54: facts held as tokens, links labelled by relation, L50's step run on them (§2, §9.7; roadmap
item 7, `docs/design/replicated_modules.md`).

L53 held a sequence as tokens in identical modules linked in a direction. Here the links carry a relation, and the
modules hold facts: "A r B" is written as two tokens, A into a free module and B into the next, linked by a latch of
relation r. An object met in several facts has a token in each, so a step from an object has to find its tokens by
their content, and keep the one whose link carries the relation asked. That step is L50's, run on L50's clock.

  writing      as L53's: an object shown recruits the first free module (`rec_k`), written through its gates; `last_k`
               marks the module written last. The second object of a fact is shown with its relation's cue (`rel_r`);
               the link `link_r_j_k` is set by `set_j_k` (`rec_k` while `last_j`, L53's, driving `leave` at LEAVE
               2.0, tuned in L55) while `rel_r`. The first
               object of a fact is shown with no cue, so no link joins two facts
  the agent    `x`, a register of the objects, written from the origin (`orig_i`, given) and by the copy
  the match    `match_k`: module k holds the agent's object (a gate per object, `m_k_i` while `x_i`)
  the ask      `ask_r` given from outside (L50's clock): `ar_r_k`, `ask_r` relayed while `match_k`; `via_r_k_j`,
               `ar_r_k` relayed while `link_r_k_j`, onto `res_j`, a register over the modules (the token reached)
  the answer   `ans`, a register of the objects, read from the token reached (`m_j_i` while `res_j`)
  the step     L50's clock: ask (300 ms), clear the agent (250), copy the answer in as agent (200), clear the token
               reached and the answer (250; at 100 the registers came back); the last step's answer is read at the
               end of its ask

Conditions:
  tokens      as above
  no labels   each ask follows the links of every relation (`via` also through `link_r'_k_j`, r' not asked): the
              lesion of the labels
  types       the reference: L53's chain of types with labels, a latch `link_r_a_b` between the objects themselves,
              set by `obj_b` while `last_a` and `rel_r`; the ask `ask_r` relayed while `x_a` and `link_r_a_b` straight
              onto `ans_b`

Facts: three trials a seed, each of four facts on five objects of OBJECTS, in a shuffled order: a path O0 r1 O1 r2
O2 r3 O3 and a branch O1 r' D, r' the other relation than r2 (so at O1 both relations lead somewhere). Questions
after each trial's facts, each from an origin with its relations, one per step:
  one     O1 asked r2 (O2), and O1 asked r' (D)
  two     O0 asked r1 then r2 (O2), through the branch
  three   O0 asked r1, r2, r3 (O3)
  none    O3 asked either relation: no fact (nothing above 20 Hz in the answer)
Measures (shares per seed, means over seeds with standard errors): one, two, three, none; wrong (a question with an
answer answered with the wrong object). Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l54_lif_token_facts.py
L54_SEEDS=tuning, L54_N, L54_ONLY, L54_TRACE, L54_GPU=n (8 is best). Probes: L54_TIMES, and L53's settings.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l28_lif_facts as l28  # noqa: E402
import l53_lif_tokens as l53  # noqa: E402  (its settings: L53_*)
from l53_lif_tokens import DETECT, GATE, HAND, HOLD, LATCH, REGISTER, WIRE, WRITE, detector  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS, LIFConfig  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402
from proto.lif.net import Net  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L54_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L54_N"])] if os.environ.get("L54_N") else SEEDS
OBJECTS, MODULES, RELATIONS, TRIALS = 6, 8, 2, 3
SHOW, GAP = l53.SHOW, l53.GAP
TIMES = {"load": 200.0, "ask": 300.0, "clear": 250.0,  # a clear of 100 ms: the registers came back
         "copy": 200.0, "gap": 50.0} | l28.settings("L54_TIMES")
CONDITIONS = ("tokens", "no labels", "types")
# a gate relaying a register's item: the item's onset burst (150 to 250 Hz) leaked through a hold of 30
HELD = {k: v for k, v in HAND.items() if k not in ("use", "recovery")}
STEP = REGISTER | l28.settings("L54_STEP")  # the agent, the token reached, the answer
# a setter onto its `leave` (slow): at L53's 1.0 a weak setter (65 Hz) left `last` on into the next object, which
# set a link from the token before last (L55's tuning seeds)
LEAVE = float(os.environ.get("L54_LEAVE", "2.0"))
KEYS = ("one", "two", "three", "none", "wrong")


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

    types = condition == "types"
    units = OBJECTS if types else MODULES
    with net.part("writing: the units, the last written, the links labelled by the relation shown"):
        if types:
            writes = obj
        else:
            taken = [net.latch(f"taken_{k}", set=net.population(f"taken_set_{k}"), reset=prog, **LATCH)
                     for k in range(units)]
            free = [detector(net, f"free_{k}", [taken[k]], tonic=tonic) for k in range(units)]
            writes = [net.gate(f"rec_{k}", in_on, by=free[k], **GATE) for k in range(units)]
            for k in range(units):
                for j in range(k):
                    free[j].inhibits(writes[k], WIRE["veto"])
            modules, full = [], []
            for k in range(units):
                gates = [net.gate(f"w{k}_{i}", obj[i], by=writes[k], **WRITE) for i in range(OBJECTS)]
                items = net.written_register(f"m{k}", gates, **(REGISTER | {"w_write": WIRE["write"]})).items
                for item in items:
                    prog.inhibits(item, WIRE["prog"])
                modules.append(items)
                full.append(detector(net, f"full_{k}", items))
                net.gate(f"taken_by_{k}", full[k], by=in_off, **GATE).excites(f"taken_set_{k}", WIRE["want"] * 2)
        relay = WRITE if types else GATE
        last = [net.latch(f"last_{k}", set=writes[k], reset=prog, **LATCH) for k in range(units)]
        leave = [net.population(f"leave_{k}") for k in range(units)]
        links = {}
        for j in range(units):
            for k in range(units):
                if j == k:
                    continue
                setter = net.gate(f"set_{j}_{k}", writes[k], by=last[j], **relay)
                setter.excites(leave[j], LEAVE, slow=True)
                for r in range(RELATIONS):
                    label = net.gate(f"lab_{r}_{j}_{k}", rel[r], by=setter, **WRITE)
                    links[r, j, k] = net.latch(f"link_{r}_{j}_{k}", set=label, reset=prog, **HOLD)
            drop = net.gate(f"drop_{j}", in_off, by=leave[j], **GATE)
            drop.inhibits(last[j], WIRE["reset"])
            prog.inhibits(leave[j], WIRE["prog"])

    with net.part("the agent and the answer: registers of the objects"):
        x = net.written_register("x", orig, **(STEP | {"w_write": WIRE["write"]})).items
        ans_sources = [net.population(f"ans_in_{i}") for i in range(OBJECTS)]
        ans = net.written_register("ans", ans_sources, **(STEP | {"w_write": WIRE["want"]})).items
        for i in range(OBJECTS):
            # the tick relayed while the answer holds: the answer as the source (300 Hz) leaked through a hold of 60
            net.gate(f"copy_{i}", copy, by=ans[i], **WRITE).excites(x[i], WIRE["write"])
            clear_x.inhibits(x[i], WIRE["prog"])
            clear_ans.inhibits(ans[i], WIRE["prog"])
            prog.inhibits(x[i], WIRE["prog"])

    with net.part("the step: the agent's units, the link of the relation asked, the answer"):
        if types:
            match = x
        else:
            match = [net.population(f"match_{k}") for k in range(units)]
            for k in range(units):
                for i in range(OBJECTS):
                    net.gate(f"mx_{k}_{i}", modules[k][i], by=x[i], **HELD).excites(match[k], WIRE["want"])
            res = net.written_register("res", [net.population(f"res_in_{k}") for k in range(units)],
                                       **(STEP | {"w_write": WIRE["want"]})).items
            for k in range(units):
                clear_ans.inhibits(res[k], WIRE["prog"])
                for i in range(OBJECTS):
                    net.gate(f"read_{k}_{i}", modules[k][i], by=res[k], **HELD).excites(f"ans_in_{i}", WIRE["want"] * 2)
        targets = [f"ans_in_{b}" for b in range(units)] if types else [f"res_in_{j}" for j in range(units)]
        for r in range(RELATIONS):
            for k in range(units):
                ar = net.gate(f"ar_{r}_{k}", ask[r], by=match[k], **WRITE)
                for j in range(units):
                    if j == k:
                        continue
                    for r_link in range(RELATIONS):
                        via = net.gate(f"via_{r}_{r_link}_{k}_{j}", ar, by=links[r_link, k, j], **HELD)
                        link = via.excites(targets[j], WIRE["want"] * 2)
                        if r_link != r and condition != "no labels":
                            net.lesion(condition, link)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def facts_of(seed: int, trial: int):
    """A trial's facts (a, r, b) in their shown order, and its questions (origin, relations, answer or None)."""
    rng = np.random.default_rng((seed, 54, trial))
    o0, o1, o2, o3, d = (int(v) for v in rng.choice(OBJECTS, 5, replace=False))
    r1, r2, r3 = (int(v) for v in rng.integers(0, RELATIONS, 3))
    facts = [(o0, r1, o1), (o1, r2, o2), (o2, r3, o3), (o1, 1 - r2, d)]
    facts = [facts[i] for i in rng.permutation(4)]
    questions = [(o1, (r2,), o2, "one"), (o1, (1 - r2,), d, "one"), (o0, (r1, r2), o2, "two"),
                 (o0, (r1, r2, r3), o3, "three"), (o3, (int(rng.integers(0, RELATIONS)),), None, "none")]
    return facts, [questions[i] for i in rng.permutation(len(questions))]


def schedule(job):
    condition, seed = job
    events, t, reads = [(0.0, "tonic", True), (0.0, "recording", False)], 300.0, []
    T = TIMES
    plan = []
    for trial in range(TRIALS):
        facts, questions = facts_of(seed, trial)
        events += [(t, "clear_prog", True), (t + 300, "clear_prog", False)]
        t += 400
        for a, r, b in facts:
            events += [(t, f"obj_{a}", True), (t + SHOW, f"obj_{a}", False)]
            t += SHOW + GAP
            events += [(t, f"obj_{b}", True), (t, f"rel_{r}", True), (t + SHOW, f"obj_{b}", False),
                       (t + SHOW, f"rel_{r}", False)]
            t += SHOW + GAP
        t += 200
        for origin, rels, answer, kind in questions:
            for x in ("clear_x", "clear_ans"):
                events += [(t, x, True), (t + T["clear"], x, False)]
            t += T["clear"] + T["gap"]
            events += [(t, f"orig_{origin}", True), (t + T["load"], f"orig_{origin}", False)]
            t += T["load"] + T["gap"]
            for n, r in enumerate(rels):
                events += [(t, f"ask_{r}", True), (t + T["ask"], f"ask_{r}", False)]
                t += T["ask"]
                if n == len(rels) - 1:
                    events += [(t - 100, "recording", True), (t, "recording", False)]
                    reads.append((t - 100, t))
                    t += T["gap"]
                    break
                t += T["gap"]
                for x, ms in (("clear_x", T["clear"]), ("copy", T["copy"]), ("clear_ans", T["clear"])):
                    events += [(t, x, True), (t + ms, x, False)]
                    t += ms + T["gap"]
            plan.append((origin, rels, answer, kind))
    return events, t, {"plan": plan, "reads": reads}


def measure(bench, info) -> dict:
    out = {k: [] for k in KEYS}
    trace = []
    for (origin, rels, answer, kind), (t0, t1) in zip(info["plan"], info["reads"]):
        rates = [bench.rate(f"ans_{i}", t0, t1) for i in range(OBJECTS)]
        got = int(np.argmax(rates)) if max(rates) > 20 else None
        out[kind].append(got == answer)
        if answer is not None:
            out["wrong"].append(got is not None and got != answer)
        trace.append((origin, "".join(map(str, rels)), answer, got))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L54", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), facts held as tokens in {MODULES} modules, links labelled by relation", width=12)


if __name__ == "__main__":
    main()
