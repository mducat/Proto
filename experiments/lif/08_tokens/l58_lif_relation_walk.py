"""Experiment L58: the relation chosen on the loop, L50's step on tokens with nothing timed from outside but the
question (§3, §9.7; roadmap item 7, `docs/design/replicated_modules.md`).

L56's walk took whatever link left the current token, until the answer was the goal. Here the question gives an
origin and a relation per step, as L50's questions do, and the walk follows the asked relation from the token reached
at each step, then stops after the last; the answer is its result.

  the question   the origin, and the relations held in STEPS slots (`prog_n_r`, a holding latch per step and
                 relation, set with the origin by `q_n_r`)
  the position   L51a's counter (`pos`): at the first step at start, moved by the copy, copied when the token
                 reached is cleared
  the ask        L56's channel, its drive of `ask_r` released by the relation of the step (`rel_now_r`: `prog_n_r`
                 while `pos_n`)
  the stop       wins when fresh and the next slot is empty (`end`); sets `found`, the answer read at its onset
  the rest       L56's loop (clear, copy, clear_res, the timers and `dead`)

Conditions:
  selection      as above
  any relation   the ask drives both relations' asks too (L56's walk): the lesion of the choice
  content step   L56's content step under the same loop: each step finds the agent's tokens by content
  no competition the winner-take-all's inhibition cut

L55's path X r1 A r2 B r3 A r2 C, three trials a seed, five questions after each, from X: one (r1: A), two (r1 r2:
B), four (r1 r2 r3 r2: C), and two with a relation that leads nowhere: r1' (the other relation than r1) and r1 r2',
whose answer is none. Measures (shares per seed, means over seeds with standard errors): one, two, four (`found` held,
the answer at its onset right), none (the two questions with no answer end without `found`), time (ms from start to
`found` on the questions found right). Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l58_lif_relation_walk.py
L58_SEEDS=tuning, L58_N, L58_ONLY, L58_TRACE, L58_GPU=n (8 is best). Settings: L56's.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l56_lif_selected_token_walk as l56  # noqa: E402
from l54_lif_token_facts import OBJECTS, SHOW, GAP  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L58_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L58_N"])] if os.environ.get("L58_N") else SEEDS
TRIALS, STEPS, WINDOW = 3, 4, 5000.0
CONDITIONS = ("selection", "any relation", "content step", "no competition")
KEYS = ("one", "two", "four", "none", "time")


def net_of(condition: str):
    base = condition if condition in ("content step", "no competition") else "selection"
    c, net = l56.net_of(base, program=STEPS, any_relation=condition == "any relation")
    if condition != base:
        net.lesion(condition, *net.lesions(base))
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def path_of(seed: int, trial: int):
    """A trial's path and its questions (origin, relations, answer or None, kind)."""
    rng = np.random.default_rng((seed, 58, trial))
    x, a, b, c = (int(v) for v in rng.choice(OBJECTS, 4, replace=False))
    r1, r2, r3 = (int(v) for v in rng.integers(0, 2, 3))
    path = [(x, None), (a, r1), (b, r2), (a, r3), (c, r2)]
    questions = [(x, (r1,), a, "one"), (x, (r1, r2), b, "two"), (x, (r1, r2, r3, r2), c, "four"),
                 (x, (1 - r1,), None, "none"), (x, (r1, 1 - r2), None, "none")]
    return path, [questions[i] for i in rng.permutation(len(questions))]


def schedule(job):
    condition, seed = job
    events, t, plan = [(0.0, "tonic", True), (0.0, "recording", False)], 300.0, []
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
            for x in ("again", "clear_x", "clear_ans"):
                events += [(t, x, True), (t + 400, x, False)]
            t += 450
            load = [f"orig_{origin}"] + [f"q_{n}_{r}" for n, r in enumerate(rels)]
            events += [(t, x, True) for x in load] + [(t + 200, x, False) for x in load]
            t += 250
            events += [(t, "start", True), (t + 100, "start", False), (t, "recording", True),
                       (t + WINDOW, "recording", False)]
            plan.append((origin, rels, answer, kind, t))
            t += WINDOW + 50
    return events, t, {"plan": plan}


def measure(bench, info) -> dict:
    out = {k: [] for k in KEYS}
    trace = []
    for origin, rels, answer, kind, t0 in info["plan"]:
        f = l56.bins(bench, "found", t0, t0 + WINDOW)
        held = np.convolve(f, np.ones(10) / 10, "valid")
        first = np.flatnonzero(held > 50)
        got, at = None, None
        if len(first):
            onset = first[0] + int(np.argmax(f[first[0]:first[0] + 10] > 50))
            at = t0 + 10 * onset
            got = int(np.argmax([bench.rate(f"ans_{i}", at - 50, at + 20) for i in range(OBJECTS)]))
        walk = l56.answers(bench, t0, at + 20 if at else t0 + WINDOW)
        if answer is None:
            out["none"].append(got is None)
        else:
            out[kind].append(got == answer)
            if got == answer:
                out["time"].append(at - t0)
        trace.append((kind, "".join(map(str, rels)), answer, got, "".join(map(str, walk))))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L58", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), L50's step on tokens, the relation of each step chosen on the loop", width=16,
                    digits={"time": 0})


if __name__ == "__main__":
    main()
