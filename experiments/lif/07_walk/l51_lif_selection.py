"""Experiment L51a: control by selection, the loop alone on a bench (§3; roadmap item 4,
`docs/design/control_by_selection.md`).

From L39 to L50 every command of a walk is a gate the clock opens at a fixed time for a fixed time, whatever the
roles hold. L46 traced most of the linked questions ending on nothing to that: a clear that ends before the agent's
role is empty (B left at 28 to 58 Hz), a copy that ends before B is in. Here each command is a *channel*: a
candidate driven by detectors of the state its command needs, the candidates in one winner-take-all
(`motifs.selector`, the striatum's part), the winner releasing its command's gate from a tonic hold
(`motifs.gated`, the pallidum's part). The winner holds by its own excitation until a detector of its command's
effect resets it, or until its timer gives up (a stall, read as a failure: `dead`).

The bench is a walk on a chain of objects, standing for L50's step with one relation:
  the agent    a register of OBJECTS items (L44's registers, held by firing), emptied by `clear`, written from the
               origin by `restore` and from the result by `copy`
  the result   a register written by `ask`: the agent's item k answers k+1 (one fact per object, wired), the last
               object answers nothing (a dead end)
  the origin   and the goal, given from outside while a question is on, as L45's registers would hold them
  the hit      the result's item and the goal's together (L39's), onto `hit`
Detectors read each register whole (L32's detectors of silence): `ag_on`, `res_on` excited by every item; `ag_off`,
`res_off` driven by a tonic input and silenced by every item. Four latches carry what the conditions can't tell:
`walk` (put the origin back), `fresh` (a result just taken), `carry` (copy it in), `dead` (the step failed); and two
counters (L21's position registers, master-slave): the depth (copies since the restore, at most DEPTH) and the backs
(at most BACKS, then `exhausted`).

  channel     wins when                                          done when (resets it)        drives
  clear       (walk or carry) and not ag_off                     ag_off                       the agent's items inhibited
  restore     walk and ag_off                                    ag_on                        the origin written as agent
  clear_res   ag_on and res_on, not fresh, walk, carry           res_off                      the result's items inhibited
  ask         ag_on and res_off, not fresh, walk, carry, dead    res_on (sets fresh)          the recall gates opened
  stop        fresh and hit                                      -                            found (the loop held off)
  go_on       fresh, not hit, depth left, not carry              carry set                    carry
  copy        carry and ag_off                                   ag_on (resets carry, fresh)  the result written as agent
  back        dead, or fresh with no depth left                  walk set                     walk; one more back

A question: clear_prog (100 ms), the origin and goal on, start (100 ms), then WINDOW ms; nothing else from outside.

Conditions:
  selection         as above
  no competition    the winner-take-all's inhibition cut (`w_ie` 0): every candidate whose conditions hold opens
                    its gate at once
  no completion     the channels done after a fixed time, as the clock's ticks are (100 ms for the clears, 200 for
                    restore and copy, 300 for ask), whatever the registers hold; the lesion of the closed loop
  clock             the reference: the commands at L50's times, given by ticks from outside (the relation's left
                    out), DEPTH + 1 asks; the hit still sets `found`, which shuts the ticks
and, with L51_WEAK=1, each with "weak clear": the clear's inhibition of the agent at WEAK of its weight, meant to
leave the old item firing (L46's lingering B; on the bench the copy's write silences it anyway).

Measures, per seed, over its questions:
  linked     share of the questions with a path (C ahead of A by DEPTH + 1 steps at most) that end on `found` held
             (above 50 Hz over 100 ms), the result the goal
  none       share of the questions with none (C behind A, or past the dead end) that end without `found`
  time       ms from start to `found`, for the linked found
  overlap    share of the walk's 10 ms bins in which two commands or more fire above 30 Hz
  stalls     timers that gave up, per question
  backs      backs per question
Means over the seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/07_walk/l51_lif_selection.py
L51_SEEDS=tuning runs the tuning seeds (0 to 19) instead of the report seeds (100 to 139); L51_ONLY the
conditions, L51_TRACE prints each seed's trace, L51_N the first n seeds, L51_WEAK=1 adds the weak clear; L51_GPU=n
runs n copies at a time on the GPU (only each question's window is recorded). Settings for probes: L51_SEL, L51_DETECT, L51_WIRE, L51_TIMER.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l28_lif_facts as l28  # noqa: E402  (settings from the environment)

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS, LIFConfig  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402
from proto.lif.net import Net  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L51_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L51_N"])] if os.environ.get("L51_N") else SEEDS
OBJECTS, DEPTH, BACKS = 6, 3, 2  # DEPTH copies: paths of up to DEPTH + 1 steps
WINDOW = 5000.0  # ms a question is given after its start
WEAK = 0.4  # the weak clear, a share of the clear's weight
CHANNELS = ("clear", "restore", "clear_res", "ask", "stop", "go_on", "copy", "back")
TIMED = ("clear", "restore", "clear_res", "ask", "copy")  # the channels with an effect to wait for
EFFECT = {"clear": "ag_off", "restore": "ag_on", "clear_res": "res_off", "ask": "res_on", "copy": "ag_on"}
CLOCK = {"clear": 100.0, "restore": 200.0, "clear_res": 100.0, "ask": 300.0, "copy": 200.0}  # L50's ticks (ms)
BASES = ("selection", "no competition", "no completion", "clock")
CONDITIONS = BASES + tuple(f"{b} weak clear" for b in BASES if os.environ.get("L51_WEAK"))
KEYS = ("linked", "none", "time", "overlap", "stalls", "backs")

REGISTER = {"w_write": 20.0, "w_self": 0.7, "w_ei": 4.0, "w_ie": 8.0} | l28.settings("L51_REGISTER")
SEL = {"w_in": 10.0, "w_self": 1.0, "w_ei": 4.0, "w_ie": 12.0} | l28.settings("L51_SEL")
GATE = {"w_relay": 8.0, "w_hold": 30.0} | l28.settings("L51_GATE")
DEEP = {"w_hold": 60.0, "w_release": 30.0} | l28.settings("L51_DEEP")  # the gate of the last depth while fresh
COUNTER = {"w_relay": 12.0, "w_hold": 25.0, "w_release": 30.0, "w_self": 0.7} | l28.settings("L51_COUNTER")  # the counters' gates (L32's pointer, 7 mV, moved too weakly)
CMD = {"w_relay": 20.0, "w_hold": 20.0, "w_release": 15.0} | l28.settings("L51_CMD")  # a command: the tonic drive released
LATCH = {"w_recurrent": 0.6, "w_set": 60.0, "w_reset": 150.0, "w_ei": 4.0, "w_ie": 16.0} | l28.settings("L51_LATCH")
DETECT = {"on": 8.0,  # each item onto its register's "on" detector
          "tonic": 12.0,  # the tonic input onto an "off" detector
          "silence": 8.0,  # each item onto its register's "off" detector
          } | l28.settings("L51_DETECT")
TIMER = {"stall": 0.07,
         "idle": 0.3,  # `quiet` onto `idle` (slow): no channel on for about 400 ms  # a timed channel onto its timer (slow): gives up after about 300 to 400 ms
         **{f"clock_{x}": w for x, w in (("clear", 0.25), ("restore", 0.12), ("clear_res", 0.25), ("ask", 0.08),
                                          ("copy", 0.12))},  # the same, timed as the clock's tick
         } | l28.settings("L51_TIMER")
WIRE = {"cmd": 20.0,  # a command's gate onto what it drives (a clear onto each item)
        "write": 32.0,  # a restore's or a copy's gate onto the agent's item
        "recall": 32.0,  # an ask gate onto the result's item
        "want": 10.0,  # a condition onto a candidate (excitatory)
        "veto": 30.0,  # a condition onto a candidate (inhibitory)
        "done": 40.0,  # a done detector, a timer, found or exhausted onto a channel
        "set": 60.0,  # onto a latch's set
        "reset": 150.0,  # onto a latch's reset: the slow recurrence outlasts a weaker one
        "clear": 15.0,  # the clear onto each agent item (weak clear: WEAK of it)
        "clear_res": 15.0,
        "prog": 150.0,  # clear_prog onto every latch and register
        "count": 32.0,  # a counter's reset onto its first place
        } | l28.settings("L51_WIRE")


def parse(condition: str) -> tuple[str, bool]:
    weak = condition.endswith(" weak clear")
    return (condition[:-len(" weak clear")] if weak else condition), weak


def net_of(condition: str):
    base, weak = parse(condition)
    c = LIFConfig()
    net = Net(c)
    with net.part("inputs: the origin and the goal held, start, clear_prog, a tonic drive"):
        tonic, start, prog, nowhere = net.source("tonic"), net.source("start"), net.source("clear_prog"), net.source("nowhere")
        origin = [net.source(f"orig_{k}") for k in range(OBJECTS)]
        goal = [net.source(f"goal_{k}") for k in range(OBJECTS)]
        ticks = {x: net.source(f"tick_{x}") for x in TIMED}  # the clock's, given only in "clock"

    with net.part("the commands: a gate of the tonic drive per channel, released by its channel (the pallidum's part)"):
        cmd = {x: net.gate(f"cmd_{x}", tonic, by=f"ch_{x}", **CMD) for x in CHANNELS}

    with net.part("the agent and the result: registers held by firing (L44's)"):
        restore = [net.gate(f"restore_{k}", origin[k], by=cmd["restore"], **GATE) for k in range(OBJECTS)]
        agent = net.written_register("ag", restore, **REGISTER).items
        ask = [net.gate(f"ask_{k}", agent[k], by=cmd["ask"], **GATE) for k in range(OBJECTS - 1)]
        result = net.written_register("res", [nowhere, *ask], **REGISTER).items
        for k in range(OBJECTS):
            net.gate(f"copy_{k}", result[k], by=cmd["copy"], **GATE).excites(agent[k], WIRE["write"])
            cmd["clear"].inhibits(agent[k], WIRE["clear"] * (WEAK if weak else 1.0))
            cmd["clear_res"].inhibits(result[k], WIRE["clear_res"])
            prog.inhibits(agent[k], WIRE["prog"])
            prog.inhibits(result[k], WIRE["prog"])

    with net.part("detectors of state: each register whole, on and off (L32's detectors of silence)"):
        det = {}
        for reg, items in (("ag", agent), ("res", result)):
            on, off = net.population(f"{reg}_on"), net.population(f"{reg}_off")
            tonic.excites(off, DETECT["tonic"])
            for item in items:
                item.excites(on, DETECT["on"])
                item.inhibits(off, DETECT["silence"])
            det[f"{reg}_on"], det[f"{reg}_off"] = on, off
        hit = net.population("hit")
        for k in range(OBJECTS):
            net.gate(f"hit_{k}", result[k], by=goal[k], **GATE).excites(hit, WIRE["want"])

    with net.part("latches: walk, fresh, carry, dead, found; counters of depth and backs"):
        walk = net.latch("walk", set=start, reset=prog, **LATCH)
        fresh = net.latch("fresh", set="done_ask", reset=prog, **LATCH)
        carry = net.latch("carry", set="ch_go_on", reset=prog, **LATCH)
        dead = net.latch("dead", set=nowhere, reset=prog, **LATCH)
        found = net.latch("found", set="ch_stop", reset=prog, **LATCH)
        depth = net.position_register("depth", DEPTH + 1, ["ch_go_on"], ["done_restore", *[nowhere] * DEPTH],
                                      "done_copy", [(q, 0, q + 1) for q in range(DEPTH)], clear="done_restore",
                                      disinhibit=True, **COUNTER)
        backs = net.position_register("backs", BACKS + 1, ["ch_back"], [start, *[nowhere] * BACKS], "done_restore",
                                      [(q, 0, q + 1) for q in range(BACKS)], clear=start, disinhibit=True, **COUNTER)
        exhausted = net.latch("exhausted", set=f"backs_{BACKS}", reset=prog, **(LATCH | {"w_set": 20.0}))
        for pop in (*[f"depth_{q}" for q in range(DEPTH + 1)], *[f"depth_next_{q}" for q in range(DEPTH + 1)],
                    *[f"backs_{q}" for q in range(BACKS + 1)], *[f"backs_next_{q}" for q in range(BACKS + 1)]):
            prog.inhibits(pop, WIRE["prog"])
        for latch in (fresh, carry, dead, found, exhausted):  # reset by start too: after clear_prog alone, a latch
            start.inhibits(latch, WIRE["reset"])  # held at 220 Hz came back at 30 to 45 Hz and shut the next question
        for q in range(DEPTH + 1):  # master-slave: no copy while a move is on, or one move counts twice
            net["ch_go_on"].inhibits(f"depth_copy_{q}", WIRE["veto"])
        for q in range(BACKS + 1):
            net["ch_back"].inhibits(f"backs_copy_{q}", WIRE["veto"])
        deep = net[f"depth_{DEPTH}"]
        _ = depth, backs

    with net.part("the candidates: each channel's conditions (the striatum's inputs)"):
        need_clear = net.population("need_clear")
        walk.excites(need_clear, WIRE["want"])
        carry.excites(need_clear, WIRE["want"])
        want = {"clear": net.population("want_clear"),
                "restore": net.gate("want_restore", walk, by=det["ag_off"], **GATE),
                "clear_res": net.gate("want_clear_res", det["ag_on"], by=det["res_on"], **GATE),
                "ask": net.gate("want_ask", det["ag_on"], by=det["res_off"], **GATE),
                "stop": net.gate("want_stop", hit, by=fresh, **GATE),
                "go_on": net.population("want_go_on"),
                "copy": net.gate("want_copy", carry, by=det["ag_off"], **GATE),
                "back": net.population("want_back")}
        need_clear.excites(want["clear"], WIRE["want"])
        det["ag_off"].inhibits(want["clear"], WIRE["veto"])
        for x in ("clear_res", "ask"):
            for veto in (fresh, walk, carry):
                veto.inhibits(want[x], WIRE["veto"])
        dead.inhibits(want["ask"], WIRE["veto"])
        fresh_held = net.gate("fresh_held", fresh, by=det["res_on"], **GATE)
        fresh_held.excites(want["go_on"], WIRE["want"])
        for veto in (hit, carry, deep, dead):
            veto.inhibits(want["go_on"], WIRE["veto"])
        dead.excites(want["back"], WIRE["want"])
        # the depth's last place relayed while fresh: read the other way round (fresh released by the depth) the
        # gate leaked fresh's onset burst (400 Hz) with the depth silent, and sent a spurious back at nearly every step
        # fresh (held to a result) relayed while at the last depth: either latch read raw leaked its onset burst
        # (fresh's, 400 Hz; the depth's, 200 Hz) through the gate's hold and sent spurious backs
        deep_fresh = net.gate("deep_fresh", fresh_held, by=deep, **(GATE | DEEP))
        deep_fresh.excites(want["back"], WIRE["want"])
        for veto in (carry, "ch_go_on"):  # while the depth moves on, its next place lights early: not the last depth
            net[veto].inhibits(deep_fresh, WIRE["veto"])
        hit.inhibits(want["back"], WIRE["veto"])  # the goal reached at the last depth is a stop, not a back
        walk.inhibits(want["back"], WIRE["veto"])
        for x in CHANNELS:
            if x != "stop":  # found shut its own setter before its slow recurrence took, and never held
                found.inhibits(want[x], WIRE["veto"])
            exhausted.inhibits(want[x], WIRE["veto"])

    with net.part("the selection: one channel at a time, held until done (a winner-take-all)"):
        sel = SEL | ({"w_ie": 0.0} if base == "no competition" else {})
        outputs = net.selector("sel", [want[x] for x in CHANNELS], **sel)
        ch = {}
        for x, out in zip(CHANNELS, outputs):
            ch[x] = net.population(f"ch_{x}")  # the winner, relayed under its channel's name
            chosen = out.excites(ch[x], WIRE["want"] * 2)
            if base == "clock" and x != "stop":
                net.lesion(condition, chosen)  # the commands at the clock's times; the hit still stops it
            if x in ticks:
                ticks[x].excites(ch[x], WIRE["want"] * 2)
            prog.inhibits(out, WIRE["prog"])  # stop, which found no longer shuts, ends with the question
            for stop_ in (found, exhausted) if x != "stop" else (exhausted,):
                stop_.inhibits(out, WIRE["done"])
                stop_.inhibits(ch[x], WIRE["done"])

    with net.part("done: each command's effect seen while its channel is on, or its timer"):
        for x in TIMED:
            done = net.population(f"done_{x}")
            seen = net.gate(f"seen_{x}", det[EFFECT[x]], by=ch[x], **GATE)
            seen_link = seen.excites(done, WIRE["want"] * 2)
            timer = net.population(f"timer_{x}")
            closed = base != "no completion"
            ch[x].excites(timer, TIMER["stall"] if closed else TIMER[f"clock_{x}"], slow=True)
            timed_link = timer.excites(done, WIRE["want"] * 2)
            stall_link = timer.excites(dead, WIRE["set"])
            done.inhibits(f"sel_{CHANNELS.index(x)}", WIRE["done"])
            timer.inhibits(f"sel_{CHANNELS.index(x)}", WIRE["done"])
            prog.inhibits(timer, WIRE["prog"])
            if base == "clock":
                net.lesion(condition, timed_link, stall_link)  # the clock's times end the commands
            elif closed:
                net.lesion(condition, timed_link)  # a stall is a failure, not an end
            else:
                net.lesion(condition, seen_link, stall_link)  # done after a fixed time, whatever the registers hold
        # a walk stuck with no channel on (the agent empty, no latch to say what's next) times out too: `quiet` fires
        # while no channel does, and a slow input from it sets `dead` after about 400 ms
        quiet, idle = net.population("quiet"), net.population("idle")
        tonic.excites(quiet, DETECT["tonic"])
        for x in CHANNELS:
            ch[x].inhibits(quiet, WIRE["veto"])
        for stop_ in (found, exhausted, prog):
            stop_.inhibits(quiet, WIRE["veto"])
            stop_.inhibits(idle, WIRE["veto"])
        quiet.excites(idle, TIMER["idle"], slow=True)
        net.lesion("no idle", idle.excites(dead, WIRE["set"]))
        idle.inhibits(quiet, WIRE["veto"])
        # the channels done at once: their latch, set, inhibits them
        carry.inhibits(f"sel_{CHANNELS.index('go_on')}", WIRE["done"])
        walk.inhibits(f"sel_{CHANNELS.index('back')}", WIRE["done"])

    with net.part("the latches set and reset by the channels"):
        ch["copy"].inhibits("done_restore", WIRE["veto"])  # a restore seen during a copy is not one: it reset the depth
        for target in (walk, dead):
            net["done_restore"].inhibits(target, WIRE["reset"])
        for target in (carry, fresh):
            net["done_copy"].inhibits(target, WIRE["reset"])
            ch["back"].inhibits(target, WIRE["reset"])
        ch["back"].excites(walk, WIRE["set"])
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def questions_of(seed: int) -> list[tuple[int, int, bool]]:
    """(A, C, linked): four pairs with a path (C ahead of A by DEPTH + 1 steps at most) and two with none (C behind
    A, or further ahead), drawn in a seeded order."""
    rng = np.random.default_rng((seed, 51))
    linked = [(a, c, True) for a in range(OBJECTS) for c in range(a + 1, min(OBJECTS, a + DEPTH + 2))]
    unlinked = [(a, c, False) for a in range(OBJECTS) for c in range(OBJECTS) if c < a or c > a + DEPTH + 1]
    pick = [linked[i] for i in rng.choice(len(linked), 4, replace=False)]
    pick += [unlinked[i] for i in rng.choice(len(unlinked), 2, replace=False)]
    return [pick[i] for i in rng.permutation(len(pick))]


def ticks_of(start: float) -> list:
    """The clock's ticks for a walk (L50's, the relation's ticks left out): the first step clears the agent,
    restores the origin, clears the result and asks; each next one clears the agent, copies the result in, clears
    the result and asks; DEPTH next steps, then nothing."""
    events, t = [], start
    for k in range(DEPTH + 1):
        for x in (("clear", "restore") if k == 0 else ("clear", "copy")) + ("clear_res", "ask"):
            events += [(t, f"tick_{x}", True), (t + CLOCK[x], f"tick_{x}", False)]
            t += CLOCK[x] + 50
        t += 50
    return events


def schedule(job):
    condition, seed = job
    events, t, starts = [(0.0, "tonic", True), (0.0, "recording", False)], 300.0, []
    for a, c, _ in questions_of(seed):
        events += [(t, "clear_prog", True), (t + 100, "clear_prog", False), (t + 100, f"orig_{a}", True),
                   (t + 100, f"goal_{c}", True), (t + 150, "start", True), (t + 300, "start", False)]
        if parse(condition)[0] == "clock":
            events += ticks_of(t + 300)
        starts.append(t + 150)
        events += [(t + 150, "recording", True), (t + 150 + WINDOW, "recording", False)]  # on the GPU: only this
        t += 150 + WINDOW
        events += [(t, f"orig_{a}", False), (t, f"goal_{c}", False)]
        t += 100
    return events, t, {"questions": questions_of(seed), "starts": starts}


def bursts(times: np.ndarray, size: int, t0: float, t1: float, above: float = 30.0) -> np.ndarray:
    """Rate in 10 ms bins (Hz) between t0 and t1."""
    edges = np.arange(t0, t1 + 10, 10.0)
    return np.histogram(times, edges)[0] / size / 0.01


def onsets(rate: np.ndarray, above: float = 30.0) -> int:
    on = rate > above
    return int(np.count_nonzero(on[1:] & ~on[:-1]) + (1 if len(on) and on[0] else 0))


def measure(bench, info) -> dict:
    out = {k: [] for k in KEYS}
    trace = []
    cmd_times = {x: bench.spike_times(f"cmd_{x}") for x in CHANNELS}
    found_t = bench.spike_times("found")
    for (a, c, linked), t0 in zip(info["questions"], info["starts"]):
        t1 = t0 + WINDOW
        f = bursts(found_t, bench.sizes["found"], t0, t1)
        held = np.convolve(f, np.ones(10) / 10, "valid")  # found held: above 50 Hz over 100 ms, not a flicker
        first = np.flatnonzero(held > 50)
        # its onset: the window's first bin above 50 Hz (the window's start is up to 90 ms before it)
        hit_bins = first[:1] + np.argmax(f[first[0]:first[0] + 10] > 50) if len(first) else first
        got = None
        if len(hit_bins):
            at = t0 + 10 * hit_bins[0] + 50  # the result read as found takes, not before it is written
            res = [bench.rate(f"res_{k}", at - 50, at + 20) for k in range(OBJECTS)]
            got = int(np.argmax(res))
        rates = np.array([bursts(cmd_times[x], bench.sizes[f"cmd_{x}"], t0, t1) for x in CHANNELS])
        end = hit_bins[0] if len(hit_bins) else rates.shape[1]
        busy = rates[:, :end] > 30
        out["overlap"].append(float(np.mean(busy.sum(0) >= 2)) if end else 0.0)
        out["stalls"].append(sum(onsets(bursts(bench.spike_times(f"timer_{x}"), bench.sizes[f"timer_{x}"], t0, t1))
                                 for x in TIMED))
        out["backs"].append(onsets(rates[CHANNELS.index("back")]))
        if linked:
            out["linked"].append(got == c)
            if got == c:
                out["time"].append(10.0 * hit_bins[0])
        else:
            out["none"].append(got is None)
        trace.append((a, c, linked, got, None if got is None else float(10 * hit_bins[0])))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L51", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), a walk on a chain of {OBJECTS} objects controlled by selection",
                    width=28, digits={"time": 0})


if __name__ == "__main__":
    main()
