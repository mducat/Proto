"""Experiment L55: a path only tokens can hold, walked from the token reached (§2, §9.7; roadmap item 7,
`docs/design/replicated_modules.md`).

In L54 the facts were consistent, so a chain of types did as well as tokens. Here one object comes back in a path
with the same relation out of it, leading elsewhere each time:

    X r1 A r2 B r3 A r2 C

From A, relation r2 leads to B the first time and to C the second. A store of types has both links A r2 B and A r2 C,
and cannot tell which follows; neither can a step that finds the agent's tokens by content (L54's), since both
tokens of A carry an r2 link. A step that goes on from the token it reached can.

  writing      L54's, the path shown as one sequence: the first object with no cue, each next with the cue of the
               relation into it, so each token is linked to the one before by that relation
  the step     L54's on L50's clock (ask, clear, copy, clear), with a register of the current token, `cur`, over the
               modules: written at the copy from the token reached (the tick relayed while `res_k`), cleared with
               the agent; `cur_k` drives `match_k`, so the next ask leaves from the current token

Conditions:
  token step     the copy of the answer into the agent cut: after the first step (found by content, from X, which
                 the path holds once) each step leaves from the current token only
  content step   `cur` cut from `match`: each step finds the agent's tokens by content, L54's step
  types          L54's chain of types with labels

Three trials a seed, each a new path on four of the six objects, the relations drawn; questions after each path, from
X with the relations of the path:
  one     r1 (A)                    two     r1 r2 (B, at the first A)
  three   r1 r2 r3 (A)              four    r1 r2 r3 r2 (C, at the second A)
"two" and "four" leave from A, where the types and the content step have two links of the relation asked; "one" and
"three" do not. Measures: shares right per seed, and wrong (an answer, the wrong object); means over seeds with
standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l55_lif_token_path.py
L55_SEEDS=tuning, L55_N, L55_ONLY, L55_TRACE, L55_GPU=n (8 is best). Settings: L54's and L53's.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l54_lif_token_facts as l54  # noqa: E402
from l53_lif_tokens import WIRE, WRITE  # noqa: E402
from l54_lif_token_facts import OBJECTS, MODULES, RELATIONS, SHOW, GAP, STEP, TIMES  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L55_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L55_N"])] if os.environ.get("L55_N") else SEEDS
TRIALS = 3
CONDITIONS = ("token step", "content step", "types")
KEYS = ("one", "two", "three", "four", "wrong")


def net_of(condition: str):
    c, net = l54.net_of("types" if condition == "types" else "tokens")
    if condition == "types":
        return c, net
    # L54's cuts (each ask through its own relation's links only), declared under "tokens": until L58 they were
    # not carried over, so an ask followed the links of either relation (no question here asked a relation the
    # path's token did not carry, so no answer changed)
    net.lesion(condition, *net.lesions("tokens"))
    with net.part("the current token: written from the token reached at the copy, driving its match"):
        cur = net.written_register("cur", [net.population(f"cur_in_{k}") for k in range(MODULES)],
                                   **(STEP | {"w_write": WIRE["want"]})).items
        for k in range(MODULES):
            net.gate(f"cur_copy_{k}", "copy", by=f"res_{k}", **WRITE).excites(f"cur_in_{k}", WIRE["want"] * 2)
            net["clear_x"].inhibits(cur[k], WIRE["prog"])
            net["clear_prog"].inhibits(cur[k], WIRE["prog"])
            drive = cur[k].excites(f"match_{k}", WIRE["want"] * 2)
            if condition == "content step":
                net.lesion(condition, drive)
        if condition == "token step":
            net.lesion(condition, *[f"copy_{i}_excites_x_{i}" for i in range(OBJECTS)])
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def path_of(seed: int, trial: int):
    """A trial's path [(object, relation into it or None)] and its questions (origin, relations, answer, kind)."""
    rng = np.random.default_rng((seed, 55, trial))
    x, a, b, c = (int(v) for v in rng.choice(OBJECTS, 4, replace=False))
    r1, r2, r3 = (int(v) for v in rng.integers(0, RELATIONS, 3))
    path = [(x, None), (a, r1), (b, r2), (a, r3), (c, r2)]
    questions = [(x, (r1,), a, "one"), (x, (r1, r2), b, "two"), (x, (r1, r2, r3), a, "three"),
                 (x, (r1, r2, r3, r2), c, "four")]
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
            if r is not None:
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


EXPERIMENT = Experiment("L55", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), a path with an object repeated, held as tokens in {MODULES} modules", width=14)


if __name__ == "__main__":
    main()
