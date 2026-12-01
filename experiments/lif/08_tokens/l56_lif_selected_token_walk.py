"""Experiment L56: L55's token step driven by L51's loop of selection, a walk to a goal (§3, §9.7; roadmap item 7,
`docs/design/replicated_modules.md`).

L55 walked a path held as tokens on L50's clock, the relations asked given from outside. Here nothing is timed from
outside but the question: an origin and a goal. The step's commands are channels chosen by a winner-take-all, each
held until a detector sees its effect (L51a's loop), and the walk goes on from the token reached until the answer is
the goal, along whatever link leaves the current token.

  the path     L55's, written by L54's writing: X r1 A r2 B r3 A r2 C; from A a link leads to B, and from the second
               A to C
  the step     L55's circuit; its inputs, the clock's ticks before, now driven by the channels
  channels     ask        wins when an agent is held (`ag_on`: `x` or `cur`) and no token is reached (`res_off`),
                          not fresh; drives every relation's ask (`ask_0`, `ask_1`); done when `res_on` (sets fresh)
               clear      fresh and an agent held, no hit; drives `clear_x` (the agent and `cur`); done at `ag_off`
               copy       fresh, the agent empty; drives `copy` (the token reached into `cur`); done at `ag_on`,
                          which sets moved; moved holds fresh off
               clear_res  moved (a latch set by copy done) and a token still reached; drives `clear_ans`; done at
                          `res_off`, which holds moved off; the ask waits while moved
               stop       fresh and the answer the goal (`hit`, `goal_i` while `ans_i`); sets `found`
  failures     each timed channel's timer (slow, about 300 ms) gives up and sets `dead`, which ends the walk: an ask
               that reaches nothing (no link out of the current token) ends it there

Conditions:
  selection       the token step (L55's, the copy of the answer into the agent cut) driven by the loop
  content step    L55's content step driven by the same loop: each step finds the agent's tokens by content
  no competition  the winner-take-all's inhibition cut (L51a's lesion)
The reference on the clock is L55 itself (the same circuit, the relations asked given at L55's times).

Three trials a seed, each a new path; four questions after each, from X: goal A (one step), B (two, through the
first A), C (four, through both A), and an object not on the path (none).
Measures (shares per seed, means over seeds with standard errors):
  one, two, four   the question ends on `found` held (above 50 Hz over 100 ms), the answer at its onset the goal
  followed         of those found right, the answers' bursts along the walk the path's objects in order (a shortcut
                   from the first A to C counts found, not followed)
  none             no `found` for the goal off the path
  time             ms from start to `found`, on the questions found right
Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l56_lif_selected_token_walk.py
L56_SEEDS=tuning, L56_N, L56_ONLY, L56_TRACE, L56_GPU=n (8 is best). Probes: L56_SEL, L56_WIRE, L56_TIMER.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l28_lif_facts as l28  # noqa: E402
import l55_lif_token_path as l55  # noqa: E402
from l54_lif_token_facts import OBJECTS, MODULES, SHOW, GAP  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L56_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L56_N"])] if os.environ.get("L56_N") else SEEDS
TRIALS, WINDOW = 3, 4000.0
CONDITIONS = ("selection", "content step", "no competition")
KEYS = ("one", "two", "four", "followed", "none", "time")
CHANNELS = ("ask", "clear", "copy", "clear_res", "stop")
TIMED = ("ask", "clear", "copy", "clear_res")
DRIVES = {"ask": ("ask_0", "ask_1"), "clear": ("clear_x",), "copy": ("copy",), "clear_res": ("clear_ans",)}

SEL = {"w_in": 10.0, "w_self": 1.0, "w_ei": 4.0, "w_ie": 12.0} | l28.settings("L56_SEL")  # L51a's
GATE = {"w_relay": 8.0, "w_hold": 30.0}
LATCH = {"w_recurrent": 0.6, "w_set": 60.0, "w_reset": 150.0, "w_ei": 4.0, "w_ie": 16.0}  # L51a's
HOLD = LATCH | {"w_recurrent": 1.0}  # L53's: holds for a question
DETECT = {"on": 8.0, "tonic": 12.0, "silence": 8.0}
TIMER = {"stall": 0.07} | l28.settings("L56_TIMER")  # L51a's: gives up after about 300 to 400 ms
WIRE = {"want": 10.0, "veto": 30.0, "done": 40.0, "set": 60.0, "reset": 150.0,
        "drive": 20.0,  # a channel onto the input it drives
        "drive_ask": 3.0,  # onto the asks and the copy: driven harder than the clock's inputs (~45 Hz), they leaked
                           # through every gate they feed (every ar gate, every module's copy into `cur`)
        "self": 0.3,  # more slow self-excitation onto the token reached and the current token: at L54's 0.7 they
                      # faded within 300 ms of the ask, before the loop's copy
        } | l28.settings("L56_WIRE")


def net_of(condition: str):
    c, net = l55.net_of("content step" if condition == "content step" else "token step")
    tonic = net["tonic"]
    with net.part("the question: the goal held, start, a reset of the loop"):
        goal = [net.source(f"goal_{i}") for i in range(OBJECTS)]
        start, again = net.source("start"), net.source("again")

    def detector(name, items, silent=False):
        pop = net.population(name)
        if silent:
            tonic.excites(pop, DETECT["tonic"])
        for item in items:
            item.excites(pop, DETECT["on"]) if not silent else net[item].inhibits(pop, DETECT["silence"])
        return pop

    with net.part("the token reached and the current token held until cleared"):
        for k in range(MODULES):
            for reg in ("res", "cur"):
                net[f"{reg}_{k}"].excites(f"{reg}_{k}", WIRE["self"], slow=True, name=f"{reg}_{k}_held")

    with net.part("detectors of state: the token reached, the agent (x or cur), the hit"):
        res = [net[f"res_{k}"] for k in range(MODULES)]
        agent = [net[f"x_{i}"] for i in range(OBJECTS)] + [net[f"cur_{k}"] for k in range(MODULES)]
        det = {"res_on": detector("res_on", res), "res_off": detector("res_off", res, silent=True),
               "ag_on": detector("ag_on", agent), "ag_off": detector("ag_off", agent, silent=True),
               "ans_on": detector("ans_on", [net[f"ans_{i}"] for i in range(OBJECTS)])}
        hit = net.population("hit")
        for i in range(OBJECTS):
            # the goal relayed while the answer holds: the answer (300 Hz) as the source leaked through the hold
            net.gate(f"hit_{i}", goal[i], by=f"ans_{i}", **(GATE | {"w_relay": 20.0})).excites(hit, WIRE["want"])

    with net.part("latches: run, fresh, dead, found"):
        run = net.latch("run", set=start, reset=again, **HOLD)
        fresh = net.latch("fresh", set="done_ask", reset=again, **LATCH)
        dead = net.latch("dead", set=net.population("dead_in"), reset=again, **HOLD)
        found = net.latch("found", set="ch_stop", reset=again, **HOLD)
        # moved: the token reached copied in as the current one, its old trace still to clear (read from
        # `res_on` and `ag_on` alone, clear_res won against the ask before the answer was read)
        moved = net.latch("moved", set="done_copy", reset=again, **LATCH)
        idle = detector("idle", [run], silent=True)
        # walked: the first step taken; in the token step it holds the agent `x` empty for the rest of the question
        # (cleared for as long as the clear channel, `x` came back from its slow recurrence and was matched by content)
        walked = net.latch("walked", set="done_copy", reset=again, **HOLD)
        if condition != "content step":
            for i in range(OBJECTS):
                walked.inhibits(f"x_{i}", WIRE["reset"])
        for latch in (fresh, dead, found, moved, walked):  # reset by start too: a latch held at 470 Hz came back after `again`
            start.inhibits(latch, WIRE["reset"])

    with net.part("the candidates: each channel's conditions"):
        want = {"ask": net.gate("want_ask", det["ag_on"], by=det["res_off"], **GATE),
                "clear": net.gate("want_clear", fresh, by=det["ag_on"], **GATE),
                "copy": net.gate("want_copy", fresh, by=det["ag_off"], **GATE),
                "clear_res": net.gate("want_clear_res", det["res_on"], by=moved, **GATE),
                "stop": net.gate("want_stop", hit, by=fresh, **GATE)}
        for x in ("ask", "clear_res"):
            fresh.inhibits(want[x], WIRE["veto"])
        moved.inhibits(want["ask"], WIRE["veto"])
        hit.inhibits(want["clear"], WIRE["veto"])
        for x in CHANNELS:
            for veto in (idle, dead) + ((found,) if x != "stop" else ()):
                veto.inhibits(want[x], WIRE["veto"])

    with net.part("the selection: one channel at a time, held until done"):
        sel = SEL | ({"w_ie": 0.0} if condition == "no competition" else {})
        outputs = net.selector("sel", [want[x] for x in CHANNELS], **sel)
        ch = {}
        for x, out in zip(CHANNELS, outputs):
            ch[x] = net.population(f"ch_{x}")
            out.excites(ch[x], WIRE["want"] * 2)
            again.inhibits(out, WIRE["reset"])
            for stop_ in (found, dead) if x != "stop" else (dead,):
                stop_.inhibits(out, WIRE["done"])
                stop_.inhibits(ch[x], WIRE["done"])
            for target in DRIVES.get(x, ()):
                ch[x].excites(target, WIRE["drive_ask" if x in ("ask", "copy") else "drive"])

    with net.part("done: each command's effect seen while its channel is on, or its timer"):
        effect = {"ask": "ans_on",  # the answer read, so that the hit is known when fresh sets
                   "clear": "ag_off", "copy": "ag_on", "clear_res": "res_off"}
        for x in TIMED:
            done = net.population(f"done_{x}")
            net.gate(f"seen_{x}", det[effect[x]], by=ch[x], **GATE).excites(done, WIRE["want"] * 2)
            timer = net.population(f"timer_{x}")
            ch[x].excites(timer, TIMER["stall"], slow=True)
            timer.excites("dead_in", WIRE["want"] * 2)
            done.inhibits(f"sel_{CHANNELS.index(x)}", WIRE["done"])
            timer.inhibits(f"sel_{CHANNELS.index(x)}", WIRE["done"])
            again.inhibits(timer, WIRE["reset"])
        # resets by levels, not by the done pulses: a latch reset by a pulse of 100 ms came back from its slow
        # recurrence (fresh at 30 to 45 Hz after the copy, which sent a second clear and stalled the walk)
        moved.inhibits(fresh, WIRE["reset"])  # the token reached is now the current one
        det["res_off"].inhibits(moved, WIRE["reset"])  # its trace cleared
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def path_of(seed: int, trial: int):
    """A trial's path [(object, relation into it or None)] and its questions (origin, goal, path to it or None)."""
    rng = np.random.default_rng((seed, 56, trial))
    x, a, b, c, d = (int(v) for v in rng.choice(OBJECTS, 5, replace=False))
    r1, r2, r3 = (int(v) for v in rng.integers(0, 2, 3))
    path = [(x, None), (a, r1), (b, r2), (a, r3), (c, r2)]
    questions = [(x, a, (a,), "one"), (x, b, (a, b), "two"), (x, c, (a, b, a, c), "four"), (x, d, None, "none")]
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
        for origin, goal, route, kind in questions:
            for x in ("again", "clear_x", "clear_ans"):
                events += [(t, x, True), (t + 400, x, False)]
            t += 450
            events += [(t, f"orig_{origin}", True), (t + 200, f"orig_{origin}", False), (t, f"goal_{goal}", True)]
            t += 250
            events += [(t, "start", True), (t + 100, "start", False), (t, "recording", True),
                       (t + WINDOW, "recording", False)]
            plan.append((origin, goal, route, kind, t))
            t += WINDOW
            events.append((t, f"goal_{goal}", False))
            t += 50
    return events, t, {"plan": plan}


def bins(bench, name: str, t0: float, t1: float) -> np.ndarray:
    edges = np.arange(t0, t1 + 10, 10.0)
    return np.histogram(bench.spike_times(name), edges)[0] / bench.sizes[name] / 0.01


def answers(bench, t0: float, t1: float) -> list[int]:
    """The answers' bursts in order (L53's reading): the strongest above 30 Hz per 10 ms bin, runs of 5 bins or more,
    the same object twice in a row merged."""
    if t1 - t0 < 50:
        return []
    rates = np.array([bins(bench, f"ans_{i}", t0, t1) for i in range(OBJECTS)])
    win = np.where(rates.max(0) > 30, rates.argmax(0), -1)
    runs, k = [], 0
    while k < len(win):
        j = k
        while j < len(win) and win[j] == win[k]:
            j += 1
        if win[k] >= 0 and j - k >= 5 and (not runs or runs[-1] != win[k]):
            runs.append(int(win[k]))
        k = j
    return runs


def measure(bench, info) -> dict:
    out = {k: [] for k in KEYS}
    trace = []
    for origin, goal, route, kind, t0 in info["plan"]:
        f = bins(bench, "found", t0, t0 + WINDOW)
        held = np.convolve(f, np.ones(10) / 10, "valid")
        first = np.flatnonzero(held > 50)
        got, at = None, None
        if len(first):
            onset = first[0] + int(np.argmax(f[first[0]:first[0] + 10] > 50))
            at = t0 + 10 * onset
            got = int(np.argmax([bench.rate(f"ans_{i}", at - 50, at + 20) for i in range(OBJECTS)]))
        walk = answers(bench, t0, at + 20 if at else t0 + WINDOW)
        if route is None:
            out["none"].append(got is None)
        else:
            right = got == goal
            out[kind].append(right)
            if right:
                out["followed"].append(tuple(walk) == route)
                out["time"].append(at - t0)
        trace.append((kind, goal, got, "".join(map(str, walk)), None if at is None else int(at - t0)))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L56", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), a walk to a goal on tokens driven by selection", width=16, digits={"time": 0})


if __name__ == "__main__":
    main()
