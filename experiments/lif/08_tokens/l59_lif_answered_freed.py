"""Experiment L59: freeing decided by the network, a structure freed once its question is answered (§2, §9.7; roadmap
item 7, `docs/design/replicated_modules.md`).

L57 freed a structure by a forget input given from outside. Here the network frees it itself: a question is asked
in the context of the structure it is about (`ctx_e`, given with the origin and the goal), and when the walk stops on
the goal (`found`, L56's loop), the context relayed while `found` drives that context's forget: the modules tagged
with it are wiped (L57's wipe) and free for the next structure.

  the walk      L56's walk to a goal on L55's tokens, driven by the loop of selection
  contexts      L57's tags and wipe (`add_contexts`)
  the freeing   `ctx_e` relayed while `found` (`answered_e`) drives `forget_e`

A trial: S1 (three tokens, context 0) fills modules 0 to 2, S2 (three, context 1) 3 to 5; a question on S1 (from its
origin to its last object, two steps), which frees S1 once answered; S3, L55's path X r1 A r2 B r3 A r2 C, written in
context 0 into the modules left free (0, 1, 2, then 6, 7); a question on S3 to C (four steps, through both A), which
frees S3; a question on S2 to its last object (two steps). Origins are held once in the structures present.

Conditions:
  answered freed   as above
  no freeing       `answered_e` cut: S1 is never freed, S3 finds two modules

Measures (shares per seed over three trials, means over seeds with standard errors): s1, s3, s2 (the question ends
on `found` held, the answer the goal), followed (S3 found along its tokens in order), time (ms to `found` on S3).
Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l59_lif_answered_freed.py
L59_SEEDS=tuning, L59_N, L59_ONLY, L59_TRACE, L59_GPU=n (8 is best). Probes: L59_DRIVE.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l56_lif_selected_token_walk as l56  # noqa: E402
import l57_lif_freed_tokens as l57  # noqa: E402
from l54_lif_token_facts import OBJECTS, SHOW, GAP  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L59_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L59_N"])] if os.environ.get("L59_N") else SEEDS
TRIALS, WINDOW = 3, 5000.0
CONDITIONS = ("answered freed", "no freeing")
KEYS = ("s1", "s3", "followed", "s2", "time")
DRIVE = float(os.environ.get("L59_DRIVE", "4"))  # the context relayed while found, onto its forget input: at 20
# the input fired at 250 Hz (45 when given from outside) and leaked through every freeing gate, wiping a kept structure


def net_of(condition: str):
    c, net = l56.net_of("selection")
    net.lesion(condition, *net.lesions("selection"))  # L55's cuts, carried through L56 under its condition's name
    l57.add_contexts(net)
    with net.part("the freeing: a structure's context, relayed once its question is answered, drives its forget"):
        for e in range(l57.CONTEXTS):
            answered = net.gate(f"answered_{e}", f"ctx_{e}", by="found", **(l56.GATE | {"w_relay": 20.0}))
            link = answered.excites(f"forget_{e}", DRIVE)
            if condition == "no freeing":
                net.lesion(condition, link)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def trial_of(seed: int, trial: int):
    """S1, S2, S3 and the questions (origin, goal, route, context, kind), in their order."""
    rng = np.random.default_rng((seed, 59, trial))
    x, a, b, c, y, z = (int(v) for v in rng.permutation(OBJECTS))
    r = [int(v) for v in rng.integers(0, 2, 7)]
    s3 = [(x, None), (a, r[0]), (b, r[1]), (a, r[2]), (c, r[1])]
    p, q = (int(v) for v in rng.choice([z, a, b, c], 2, replace=False))
    s2 = [(y, None), (p, r[3]), (q, r[4])]
    w, u, v = (int(o) for o in rng.choice([o for o in range(OBJECTS) if o not in (y, p, q)], 3, replace=False))
    s1 = [(w, None), (u, r[5]), (v, r[6])]
    questions = [(w, v, (u, v), 0, "s1"), (x, c, (a, b, a, c), 0, "s3"), (y, q, (p, q), 1, "s2")]
    return s1, s2, s3, questions


def write(events, t, path, context):
    events.append((t, f"ctx_{context}", True))
    for o, r in path:
        events += [(t, f"obj_{o}", True), (t + SHOW, f"obj_{o}", False)]
        if r is not None:
            events += [(t, f"rel_{r}", True), (t + SHOW, f"rel_{r}", False)]
        t += SHOW + GAP
    events.append((t, f"ctx_{context}", False))
    return t + 100


def ask(events, t, plan, question):
    origin, goal, route, context, kind = question
    for x in ("again", "clear_x", "clear_ans"):
        events += [(t, x, True), (t + 400, x, False)]
    t += 450
    events += [(t, f"orig_{origin}", True), (t + 200, f"orig_{origin}", False), (t, f"goal_{goal}", True),
               (t, f"ctx_{context}", True)]
    t += 250
    events += [(t, "start", True), (t + 100, "start", False), (t, "recording", True), (t + WINDOW, "recording", False)]
    plan.append((origin, goal, route, kind, t))
    t += WINDOW
    events += [(t, f"goal_{goal}", False), (t, f"ctx_{context}", False), (t, "again", True), (t + 400, "again", False)]
    # the loop reset after the question too: `found` held into the next writing, whose context (the same) it then
    # wiped as it was written
    return t + 450


def schedule(job):
    condition, seed = job
    events, t, plan = [(0.0, "tonic", True), (0.0, "recording", False)], 300.0, []
    for trial in range(TRIALS):
        s1, s2, s3, (q1, q3, q2) = trial_of(seed, trial)
        events += [(t, "clear_prog", True), (t + 300, "clear_prog", False)]
        t += 400
        t = write(events, t, s1, 0)
        t = write(events, t, s2, 1)
        t = ask(events, t + 200, plan, q1)
        t = write(events, t, s3, 0)
        t = ask(events, t + 200, plan, q3)
        t = ask(events, t, plan, q2)
    return events, t, {"plan": plan}


def measure(bench, info) -> dict:
    out = {k: [] for k in KEYS}
    trace = []
    for origin, goal, route, kind, t0 in info["plan"]:
        f = l56.bins(bench, "found", t0, t0 + WINDOW)
        held = np.convolve(f, np.ones(10) / 10, "valid")
        first = np.flatnonzero(held > 50)
        got, at = None, None
        if len(first):
            onset = first[0] + int(np.argmax(f[first[0]:first[0] + 10] > 50))
            at = t0 + 10 * onset
            got = int(np.argmax([bench.rate(f"ans_{i}", at - 50, at + 20) for i in range(OBJECTS)]))
        walk = l56.answers(bench, t0, at + 20 if at else t0 + WINDOW)
        out[kind].append(got == goal)
        if kind == "s3" and got == goal:
            out["followed"].append(tuple(walk) == route)
            out["time"].append(at - t0)
        trace.append((kind, goal, got, "".join(map(str, walk))))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L59", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), a structure freed once its question is answered", width=16, digits={"time": 0})


if __name__ == "__main__":
    main()
