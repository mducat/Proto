"""Experiment L63: two links superposed in one store (§2, §9.7; roadmap item 7, `docs/design/replicated_modules.md`).

In L62 each module's link store held one link: its target's identity permuted by the relation. Here a token gets
a second link, of the other relation, so that its store holds both at once, and a read with either relation brings
the other link's scrambled units onto the address with the right identity.

  coming back   an object shown with the cue `back` recruits no module (`back` vetoes every `rec_k`); the module
                whose units match the features shown (`fmatch_k`, a coincidence per unit, biased, lifted by `back`;
                one kept by a winner-take-all, `bsel`) becomes the last written (`last_k` set, the others dropped), so
                that the next object shown with a relation's cue is linked from it
  the rest      L62's circuit

The path: X r1 A r2 B, then A again with `back`, then D with r', the other relation than r2. A's store then holds B's
identity permuted by r2 and D's permuted by r'. Each permuted identity, read back with the other relation, overlaps
every identity by one unit at most (L62's choice of permutation), so the scrambled units weigh against the right
identity only through the decode's veto.

Conditions:
  strict      L62's decode: each identity vetoed by any address unit outside it (30 mV)
  soft        the veto at SOFT mV: a few scrambled units no longer silence the right identity, which wins the
              register of the token reached on its three coincidences
  no veto     the decode by excitation alone

Questions from X, three trials a seed: one (r1: A), first (r1 r2: B, through the superposed store), second (r1 r':
D, through it too), and none (the other relation than r1). Measures: one, first, second, none, wrong. Functional
markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\\\Scripts\\\\python experiments/lif/08_tokens/l63_lif_superposed_links.py
L63_SEEDS=tuning, L63_N, L63_ONLY, L63_TRACE, L63_GPU=n (8 is best). Probes: L63_SOFT, L63_WIRE.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l28_lif_facts as l28  # noqa: E402
import l55_lif_token_path as l55  # noqa: E402
import l62_lif_bound_links as l62  # noqa: E402
from l53_lif_tokens import WIRE as W53  # noqa: E402
from l54_lif_token_facts import MODULES, SHOW, GAP, TIMES  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L63_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L63_N"])] if os.environ.get("L63_N") else SEEDS
OBJECTS, UNITS, RELATIONS, TRIALS = l62.OBJECTS, l62.UNITS, l62.RELATIONS, 3
SOFT = float(os.environ.get("L63_SOFT", "5"))  # at 10 both superposed reads failed; at 2 a wrong relation passed
CONDITIONS = ("strict", "soft", "no veto")
KEYS = ("one", "first", "second", "none", "wrong")
WIRE = {"match": 10.0,  # a coincidence of a feature and a module's unit onto the module's match (the features fire
                       # at ~50 Hz, against L61's agent at 340 Hz: its 3 mV did not reach the bias)
        "bias": 30.0,  # the tonic input against each module's match
        "back": 15.0,  # `back` onto each module's match: without it, the objects written matched too
        "last": 40.0,  # the kept module, while `back`, onto its `last`
        } | l28.settings("L63_WIRE")


def net_of(condition: str):
    saved = l62.WIRE["id_veto"]
    if condition == "soft":
        l62.WIRE["id_veto"] = SOFT
    try:
        c, net = l62.net_of("no veto" if condition == "no veto" else "bound")
    finally:
        l62.WIRE["id_veto"] = saved
    net.lesion(condition, *net.lesions("no veto" if condition == "no veto" else "bound"))
    tonic = net["tonic"]
    with net.part("coming back: an object shown with `back` makes its module the last written, recruiting none"):
        back = net.source("back")
        fmatch = [net.population(f"fmatch_{k}") for k in range(MODULES)]
        for k in range(MODULES):
            back.inhibits(f"rec_{k}", W53["veto"])
            tonic.inhibits(fmatch[k], WIRE["bias"])
            for u in range(UNITS):
                net.gate(f"fm_{k}_{u}", f"f_{u}", by=f"mu_{k}_{u}", **l62.TIGHT).excites(fmatch[k], WIRE["match"])
        for k in range(MODULES):
            back.excites(fmatch[k], WIRE["back"])  # the match counts only while `back` is shown
        kept = net.selector("bsel", fmatch, **l62.SEL)
        for k in range(MODULES):
            net["in_off"].inhibits(kept[k], W53["veto"])  # let go between objects (the selector holds by itself)
            kept[k].excites(f"last_{k}", WIRE["last"])
            for j in range(MODULES):
                if j != k:
                    kept[k].excites(f"leave_{j}", l62.l60.WIRE["leave"], slow=True)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def path_of(seed: int, trial: int):
    """The path, an element (object, relation into it, None, or "back"), and its questions."""
    rng = np.random.default_rng((seed, 63, trial))
    x, a, b, d = (int(v) for v in rng.choice(OBJECTS, 4, replace=False))
    r1, r2 = (int(v) for v in rng.integers(0, RELATIONS, 2))
    path = [(x, None), (a, r1), (b, r2), (a, "back"), (d, 1 - r2)]
    questions = [(x, (r1,), a, "one"), (x, (r1, r2), b, "first"), (x, (r1, 1 - r2), d, "second"),
                 (x, (1 - r1,), None, "none")]
    return path, [questions[i] for i in rng.permutation(len(questions))]


def schedule(job):
    condition, seed = job
    events, t, reads, plan = [(0.0, "tonic", True), (0.0, "recording", False)], 300.0, [], []
    T = TIMES
    for trial in range(TRIALS):
        path, questions = path_of(seed, trial)
        events += [(t, "clear_prog", True), (t + 300, "clear_prog", False)]
        t += 400
        for o, r in path:
            events += [(t, f"obj_{o}", True), (t + SHOW, f"obj_{o}", False)]
            if r == "back":
                events += [(t, "back", True), (t + SHOW, "back", False)]
            elif r is not None:
                events += [(t, f"rel_{r}", True), (t + SHOW, f"rel_{r}", False)]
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
        out["wrong"].append(got is not None and got != answer)
        trace.append((kind, "".join(map(str, rels)), answer, got))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L63", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), two links superposed in one store (soft veto {SOFT:g} mV)", width=10)


if __name__ == "__main__":
    main()
