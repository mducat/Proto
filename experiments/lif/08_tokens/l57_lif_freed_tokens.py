"""Experiment L57: modules freed and reused (§2, §9.7; roadmap item 7, `docs/design/replicated_modules.md`).

In L53 to L56 the modules fill in a fixed order (the first free one wins), so a structure's links always join
neighbouring modules. Here a structure no longer needed is freed, and the next one is written into the modules it
leaves, wherever they are.

  tags         each module written while a structure's context is on (`ctx_e`, given with its objects) is tagged
               with it (`tag_e_k`, a holding latch set by `rec_k` relayed while `ctx_e`)
  freeing      `forget_e` (given, 400 ms) relayed while `tag_e_k` wipes module k: its items, `taken_k`, `last_k`, and
               every link into or out of it; the tag is left (wiped with the rest, it closed its own gate within
               100 ms, and `taken` came back from its slow recurrence: the module was skipped)
  the walk     L55's token step on L50's clock

A trial: S1, a path of three tokens in context 0, fills modules 0 to 2; S2, three tokens in context 1, fills 3 to 5;
S1 is freed; S3, L55's path X r1 A r2 B r3 A r2 C in context 0, is written into the modules left free: 0, 1, 2 and
then 6, 7, so that its link from the third token to the fourth jumps over S2's modules. Questions after S3, with the
token step: from X with S3's relations (one, two, three, four steps, as L55), and from S2's origin (S2, one and two
steps). X and S2's origin are each held once in S2 and S3, so that the first step, found by content, is not ambiguous.

Conditions:
  freed     as above
  no free   `forget_0` wipes nothing: S3 finds two free modules (6 and 7)
  no wipe   freeing resets `taken`, the tags, `last` and the links but not the items: S3 is written into modules
            still holding S1's objects

Measures (shares right per seed, means over seeds with standard errors): one, two, three, four (S3, as L55), s2 (S2's
questions), wrong (an answer, the wrong object). Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l57_lif_freed_tokens.py
L57_SEEDS=tuning, L57_N, L57_ONLY, L57_TRACE, L57_GPU=n (8 is best). Probes: L57_WIRE.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l28_lif_facts as l28  # noqa: E402
import l55_lif_token_path as l55  # noqa: E402
from l53_lif_tokens import GATE, HOLD, WIRE as W53  # noqa: E402
from l54_lif_token_facts import OBJECTS, MODULES, RELATIONS, SHOW, GAP, TIMES  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L57_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L57_N"])] if os.environ.get("L57_N") else SEEDS
TRIALS, CONTEXTS = 3, 2
CONDITIONS = ("freed", "no free", "no wipe")
KEYS = ("one", "two", "three", "four", "s2", "wrong")
WIRE = {"tag": 20.0,  # a recruitment relayed while a context, onto the tag (the context, an input, ~45 Hz)
        "wipe": 150.0,  # a freed module's wipe onto its items, latches and links
        "tag_set": 20.0,  # a tag's setter onto its latch
        } | l28.settings("L57_WIRE")


def net_of(condition: str):
    c, net = l55.net_of("token step")
    net.lesion(condition, *net.lesions("token step"))  # L55's cuts, declared under its own condition's name
    links = add_contexts(net, wipe_items=condition != "no wipe")
    if condition == "no free":
        net.lesion(condition, *links)
    return c, net


def add_contexts(net, wipe_items: bool = True) -> list[str]:
    """The tags and the wipe on a token circuit (L55's or L56's): returns the wipe's projections (its lesion)."""
    out = []
    with net.part("contexts and freeing: a tag per module and context, a wipe per module"):
        ctx = [net.source(f"ctx_{e}") for e in range(CONTEXTS)]
        free = [net.source(f"forget_{e}") for e in range(CONTEXTS)]
        for k in range(MODULES):
            wipe = net.population(f"wipe_{k}")
            for e in range(CONTEXTS):
                setter = net.gate(f"tag_set_{e}_{k}", ctx[e], by=f"rec_{k}", **(GATE | {"w_relay": WIRE["tag"]}))
                # set at 20, not 60: the context's leak through a closed setter, held by the latch's recurrence, tagged
                # another structure's modules at 45 Hz, which a long freeing (L59) then wiped
                tag = net.latch(f"tag_{e}_{k}", set=setter, reset="clear_prog", **(HOLD | {"w_set": WIRE["tag_set"]}))
                # the free relayed while the tag holds: the tag (a holding latch, 300 Hz) as the source would leak
                net.gate(f"freeing_{e}_{k}", free[e], by=tag, **(GATE | {"w_relay": WIRE["tag"], "w_hold": 60.0,
                                                                         "w_release": 30.0})).excites(
                    wipe, W53["want"] * 2)
            wiped = [f"m{k}_{i}" for i in range(OBJECTS)] if wipe_items else []
            wiped += [f"taken_{k}", f"last_{k}"]
            wiped += [f"link_{r}_{j}_{k}" for r in range(RELATIONS) for j in range(MODULES) if j != k]
            wiped += [f"link_{r}_{k}_{j}" for r in range(RELATIONS) for j in range(MODULES) if j != k]
            out += [wipe.inhibits(target, WIRE["wipe"]) for target in wiped]
    return out


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def trial_of(seed: int, trial: int):
    """S1, S2, S3 as [(object, relation into it or None)] and the questions (origin, relations, answer, kind)."""
    rng = np.random.default_rng((seed, 57, trial))
    objs = [int(v) for v in rng.permutation(OBJECTS)]
    x, a, b, c, y, z = objs  # S3 on x, a, b, c; S2 from y, never x
    rel = [int(v) for v in rng.integers(0, RELATIONS, 7)]
    s1 = [(int(o), None if n == 0 else int(rng.integers(0, RELATIONS))) for n, o in
          enumerate(rng.choice(OBJECTS, 3, replace=False))]
    p, q = (int(v) for v in rng.choice([z, a, b, c], 2, replace=False))
    s2 = [(y, None), (p, rel[3]), (q, rel[4])]
    r1, r2, r3 = rel[:3]
    s3 = [(x, None), (a, r1), (b, r2), (a, r3), (c, r2)]
    questions = [(x, (r1,), a, "one"), (x, (r1, r2), b, "two"), (x, (r1, r2, r3), a, "three"),
                 (x, (r1, r2, r3, r2), c, "four"), (y, (rel[3],), p, "s2"), (y, (rel[3], rel[4]), q, "s2")]
    return s1, s2, s3, [questions[i] for i in rng.permutation(len(questions))]


def write(events, t, path, context):
    events.append((t, f"ctx_{context}", True))
    for o, r in path:
        events += [(t, f"obj_{o}", True), (t + SHOW, f"obj_{o}", False)]
        if r is not None:
            events += [(t, f"rel_{r}", True), (t + SHOW, f"rel_{r}", False)]
        t += SHOW + GAP
    events.append((t, f"ctx_{context}", False))
    return t + 100


def schedule(job):
    condition, seed = job
    events, t, reads, plan = [(0.0, "tonic", True), (0.0, "recording", False)], 300.0, [], []
    T = TIMES
    for trial in range(TRIALS):
        s1, s2, s3, questions = trial_of(seed, trial)
        events += [(t, "clear_prog", True), (t + 300, "clear_prog", False)]
        t += 400
        t = write(events, t, s1, 0)
        t = write(events, t, s2, 1)
        events += [(t, "forget_0", True), (t + 400, "forget_0", False)]
        t += 500
        t = write(events, t, s3, 0)
        t += 100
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


EXPERIMENT = Experiment("L57", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), a path written into modules freed by another", width=10)


if __name__ == "__main__":
    main()
