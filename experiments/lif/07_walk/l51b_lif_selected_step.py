"""Experiment L51b: L50's repeated step run by control by selection (§3; roadmap item 4,
`docs/design/control_by_selection.md`).

L51a showed, on a bench of one relation, that a loop of selection runs a walk with no times given, as surely as the
clock and faster. Here the loop runs L50's step itself, on L45's circuit with no setting of it changed: each tick of
the clock (`t_clear_agent`, `t_restore`, `t_rel1`, `t_clear`, `t_ask2`, `t_take`, `t_copy`) is an input of L50's
circuit; here the channels drive those inputs from inside, so that every T gate, and all that L42 to L45 wired onto
them, stays as it is. Nothing of the clock is given: after `start`, the network walks on its own until `found` or
`exhausted`.

  channel     wins when                                              done when            drives (ticks)
  clear       (walk or carry), the roles or the relation not empty  roles_off            t_clear_agent, t_clear_rel
  restore     walk, the roles empty                                  ag_on                t_restore
  choose      agent held, relation empty, not fresh, walk, carry     rel_on               t_rel1 (the relation the
                                                                                          pointers at the agent lead to)
  clear_res   agent and relation held, not cleaned, not fresh, ...   its timer (cleaned)  t_clear
  ask         agent and relation held, cleaned, not fresh, ...       res_on (sets fresh)  t_ask2, t_take
  go_on       a fresh result, no hit, depth left, not carry          carry set            carry
  copy        carry, the roles empty                                 ag_on                t_copy
  back        dead, or fresh at the last depth                       walk set             walk
The stop is L39's: the hit read while T_ask2 is on sets `found`, which holds `run` off and so shuts every T gate;
`found` also vetoes every candidate. `choose` stalls when no pointer leads from the agent (no relation written):
`dead`, then `back`, which restores the origin and walks again (with no mark of what failed, as L51a); after BACKS
backs, `exhausted`. The detectors, latches, counters, timers and the idle timer are L51a's (`l51.SEL`, `l51.LATCH`,
...), on L45's role registers: `roles_off` is silenced by every agent, patient and relation item.

Tasks: L50's (the suite's "as tuned", "mirror" and "three steps": `SUITE_STEPS`), the same draws and questions.

  selection      as above
  no teacher     L42's lesion: no pointer is set, `choose` always stalls: every walk ends on nothing
  no completion  the channels done by their timers alone (L51a's)

Measures: L50's (linked, wrong, unlinked, farther, steps, loops, map, crossed, extra), from the relations held during
each `ask` since the last `restore`, and *time* (ms from start to `found`, linked found) and *backs* per question.
Means over the report seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/07_walk/l51b_lif_selected_step.py
L51B_GPU=n on the GPU, n copies at a time; L51B_SEEDS=tuning the tuning seeds; L51B_N the first n seeds.
Through the suite:  .venv\\Scripts\\python -m proto.lif.suite l51b_lif_selected_step --tasks "as tuned,mirror,three steps"
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l28_lif_facts as l28  # noqa: E402  (settings from the environment)
import l30_lif_relations as l30  # noqa: E402
import l41_lif_ordered_search as l41  # noqa: E402  (its loading and wave)
import l42_lif_recruited_wave as l42  # noqa: E402  (its storage and the wave's measures)
import l50_lif_repeated_step as l50  # noqa: E402  (its circuit, questions and walks)
import l51_lif_selection as l51  # noqa: E402  (the loop's settings)

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment, events_of  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L51B_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L51B_N"])] if os.environ.get("L51B_N") else SEEDS
DEPTH, BACKS = 3, 2  # DEPTH copies: walks of up to DEPTH + 1 steps (L50's CYCLES = 4)
PATH_STEPS = DEPTH + 1
STEPS = l50.STEPS
WALK_MS = float(os.environ.get("L51B_WALK_MS", 9000))  # a question's window after start
CONDITIONS = ("selection", "no teacher", "no completion")
CONDITIONS = tuple(os.environ["L51B_ONLY"].split(",")) if os.environ.get("L51B_ONLY") else CONDITIONS
SUITE_CONDITIONS = CONDITIONS
KEYS = (*l50.KEYS, "time", "backs")
OBJECTS, STORED, RELATIONS = l30.OBJECTS, l30.STORED, l30.RELATIONS
CHANNELS = ("clear", "restore", "choose", "clear_res", "ask", "go_on", "copy", "back")
TIMED = ("clear", "restore", "choose", "clear_res", "ask", "copy")
EFFECT = {"clear": "roles_off", "restore": "ag_on", "choose": "rel_on", "clear_res": "res_off", "ask": "res_on",
          "copy": "ag_on"}
TICKS_OF = {"clear": ("t_clear_agent", "t_clear_rel"), "restore": ("t_restore",), "choose": ("t_rel1",),
            "clear_res": ("t_clear",), "ask": ("t_ask2", "t_take"), "copy": ("t_copy",)}
VIEW = ("a path walked by L50's step, its ticks chosen by a loop of selection", "L51b selected step")

TIMER = {"stall": 0.07, "stall_ask": 0.04, "clear_res": 0.25,  # L51a's; the ask on recruited units takes longer
         "idle": 0.6,  # 0.3 (L51a's): after a weak back lost `walk`, every channel quiet and `idle` never fired
         **{f"clock_{x}": w for x, w in (("clear", 0.25), ("restore", 0.12), ("choose", 0.12), ("clear_res", 0.25),
                                          ("ask", 0.08), ("copy", 0.12))},
         } | l28.settings("L51B_TIMER")
WIRE = l51.WIRE | {"stop_run": 30.0, "tick": 8.0,  # a command onto the tick input it drives (20 drove T gates at 270 Hz, L50's 50)
                   } | l28.settings("L51B_WIRE")
DETECT = l51.DETECT | l28.settings("L51B_DETECT")
# the effect seen only while its channel is on: held at 30 mV (L51a's), `ag_on` at 110 to 135 Hz leaked through
# seen_restore and seen_copy while other channels ran, and the leaks reset `carry` and `fresh` and copied the backs
SEEN = l51.GATE | {"w_hold": 50.0} | l28.settings("L51B_SEEN")
# the counters' gates held harder: a next place at 270 Hz leaked through the copy gate before done_restore, and
# the place then reached through the next transition, two steps for one back
CARRY_IE = float(os.environ.get("L51B_CARRY_IE", 8.0))
COUNTER = l51.COUNTER | {"w_hold": 40.0, "w_release": 45.0} | l28.settings("L51B_COUNTER")
# the result's detectors deafer: with the agent and relation held, the patient leaks into the result at 20 to 50 Hz
# with no ask (L50 too), and held `res_on` on, so that clear_res never ended
DETECT_RES = {"on": 3.0, "silence": 2.0} | l28.settings("L51B_DETECT_RES")


def net_of(condition: str):
    """L50's circuit (L45's, the try pointer held on the guided try), its ticks driven by the channels."""
    c, net = l50.net_of(condition)
    roles = {"ag": [f"f_0_{k}" for k in range(OBJECTS)], "pat": [f"f_1_{k}" for k in range(OBJECTS)],
             "rel": [f"rel_{r}" for r in range(RELATIONS)], "res": [f"f_ans_{k}" for k in range(OBJECTS)]}
    prog, start, found = net["clear_prog"], net["start"], net["found"]

    with net.part("L51b: a tonic drive, and detectors of the roles, the relation and the result"):
        tonic = net.source("tonic")
        nowhere = net.source("nowhere")
        det = {}
        for reg in ("ag", "rel", "res"):
            on, off = net.population(f"{reg}_on"), net.population(f"{reg}_off")
            tonic.excites(off, DETECT["tonic"])
            d = DETECT_RES if reg == "res" else DETECT
            for item in roles[reg]:
                net[item].excites(on, d["on"])
                net[item].inhibits(off, d["silence"])
            det[f"{reg}_on"], det[f"{reg}_off"] = on, off
        roles_off = det["roles_off"] = net.population("roles_off")  # the agent, patient and relation all empty
        tonic.excites(roles_off, DETECT["tonic"])
        for item in roles["ag"] + roles["pat"] + roles["rel"]:
            net[item].inhibits(roles_off, DETECT["silence"])
        hit = net["hit_sum"]

    with net.part("L51b: latches and counters (L51a's)"):
        L = l51.LATCH
        walk = net.latch("walk", set=start, reset=prog, **L)
        fresh = net.latch("fresh", set="done_ask", reset=prog, **L)
        # carry's set lasts 20 ms (carry ends go_on at once): at L51a's w_ie its own inhibition killed it
        carry = net.latch("carry", set="ch_go_on", reset=prog, **(L | {"w_ie": CARRY_IE}))
        dead = net.latch("dead", set=nowhere, reset=prog, **L)
        exhausted = net.latch("sel_exhausted", set=f"backs_{BACKS}", reset=prog, **(L | {"w_set": 20.0}))
        # the loop armed by L42's run only (set by start): unarmed, it ran during the wave (the origin held lit
        # `choose`, whose t_rel1 kept the wave from spreading: no pointer learned). A latch of its own ("armed",
        # L51a's settings) faded within a second, and the walks still going stopped dead
        run = net["run"]
        disarmed = net.population("disarmed")
        tonic.excites(disarmed, DETECT["tonic"])
        run.inhibits(disarmed, WIRE["veto"])
        prog.inhibits(run, WIRE["reset"])  # L42's run is reset by its found alone
        # run reset by exhausted held (about 100 Hz), at a weight its remains (2 to 10 Hz at the next start) don't
        # keep run from setting: at 150, run never set after a question ended exhausted
        exhausted.inhibits(net["run"], WIRE["stop_run"])  # L42's run is reset by its found alone
        net.position_register("depth", DEPTH + 1, ["ch_go_on"], ["done_restore", *[nowhere] * DEPTH], "done_copy",
                              [(q, 0, q + 1) for q in range(DEPTH)], clear="done_restore", disinhibit=True,
                              **COUNTER)
        net.position_register("backs", BACKS + 1, ["ch_back"], [start, *[nowhere] * BACKS], "done_restore",
                              [(q, 0, q + 1) for q in range(BACKS)], clear=start, disinhibit=True, **COUNTER)
        for pop in (*[f"depth_{q}" for q in range(DEPTH + 1)], *[f"depth_next_{q}" for q in range(DEPTH + 1)],
                    *[f"backs_{q}" for q in range(BACKS + 1)], *[f"backs_next_{q}" for q in range(BACKS + 1)]):
            prog.inhibits(pop, WIRE["prog"])
        for latch in (fresh, carry, dead, exhausted):
            start.inhibits(latch, WIRE["reset"])
        for q in range(DEPTH + 1):
            net["ch_go_on"].inhibits(f"depth_copy_{q}", WIRE["veto"])
        for q in range(BACKS + 1):
            net["ch_back"].inhibits(f"backs_copy_{q}", WIRE["veto"])
        deep = net[f"depth_{DEPTH}"]
        # the counters' transitions shut while their first place is set: start (backs) and done_restore (depth)
        # drove it hard enough to leak through the transition's hold, and moved the counter with no move
        for q in range(BACKS):
            start.inhibits(f"backs_t{q}_0", WIRE["veto"])
        for q in range(DEPTH):
            net["done_restore"].inhibits(f"depth_t{q}_0", WIRE["veto"])
        cleaned = net.latch("cleaned", set="done_clear_res", reset=prog, **L)
        for reset in (start, "done_copy", "ch_back", "done_restore", "ch_go_on"):
            net[reset].inhibits(cleaned, WIRE["reset"])

    with net.part("L51b: the candidates"):
        G = l51.GATE
        need_clear = net.population("need_clear")
        walk.excites(need_clear, WIRE["want"])
        carry.excites(need_clear, WIRE["want"])
        want = {"clear": net.population("want_clear"),
                "restore": net.gate("want_restore", walk, by=roles_off, **G),
                "choose": net.gate("want_choose", det["ag_on"], by=det["rel_off"], **G),
                # L45's result reads the facts with no ask once the agent is held (the agent itself, from the
                # restore) and once the relation is (its patient), at 40 to 80 Hz: an emptied result is never seen.
                # clear_res runs once between choose and ask, as L50's t_clear, marked by `cleaned`
                "clear_res": net.gate("want_clear_res", det["rel_on"], by=det["ag_on"], **G),
                "ask": net.gate("want_ask", det["rel_on"], by=cleaned, **G),
                "go_on": net.population("want_go_on"),
                "copy": net.gate("want_copy", carry, by=roles_off, **G),
                "back": net.population("want_back")}
        need_clear.excites(want["clear"], WIRE["want"])
        roles_off.inhibits(want["clear"], WIRE["veto"])
        for x in ("choose", "clear_res", "ask"):
            for veto in (fresh, walk, carry):
                veto.inhibits(want[x], WIRE["veto"])
        for x in ("clear_res", "ask"):
            det["ag_off"].inhibits(want[x], WIRE["veto"])
        dead.inhibits(want["ask"], WIRE["veto"])
        dead.inhibits(want["clear_res"], WIRE["veto"])
        cleaned.inhibits(want["clear_res"], WIRE["veto"])
        dead.inhibits(want["choose"], WIRE["veto"])
        fresh_held = net.gate("fresh_held", fresh, by=det["res_on"], **G)
        fresh_held.excites(want["go_on"], WIRE["want"])
        for veto in (hit, carry, deep, dead):
            veto.inhibits(want["go_on"], WIRE["veto"])
        dead.excites(want["back"], WIRE["want"])
        deep_fresh = net.gate("deep_fresh", fresh_held, by=deep, **(G | l51.DEEP))
        deep_fresh.excites(want["back"], WIRE["want"])
        for veto in (carry, "ch_go_on"):
            net[veto].inhibits(deep_fresh, WIRE["veto"])
        hit.inhibits(want["back"], WIRE["veto"])
        walk.inhibits(want["back"], WIRE["veto"])
        for x in CHANNELS:
            disarmed.inhibits(want[x], WIRE["veto"])
            found.inhibits(want[x], WIRE["veto"])
            exhausted.inhibits(want[x], WIRE["veto"])

    with net.part("L51b: the selection, and the ticks it drives"):
        outputs = net.selector("sel", [want[x] for x in CHANNELS], **l51.SEL)
        ch = {}
        for x, out in zip(CHANNELS, outputs):
            ch[x] = net.population(f"ch_{x}")
            out.excites(ch[x], WIRE["want"] * 2)
            prog.inhibits(out, WIRE["prog"])
            disarmed.inhibits(out, WIRE["done"])
            disarmed.inhibits(ch[x], WIRE["done"])
            for stop_ in (found, exhausted):
                stop_.inhibits(out, WIRE["done"])
                stop_.inhibits(ch[x], WIRE["done"])
            # a channel held only while still wanted: a selector output came back after clear ended, and asked
            # with nothing wanting the ask
            unwanted = net.population(f"unwanted_{x}")
            tonic.excites(unwanted, DETECT["tonic"])
            want[x].inhibits(unwanted, DETECT["silence"])
            unwanted.inhibits(ch[x], WIRE["veto"])
            unwanted.inhibits(out, WIRE["done"])  # and its selector output released: the two alternated
            cmd = net.gate(f"cmd_{x}", tonic, by=ch[x], **l51.CMD)
            for tick in TICKS_OF.get(x, ()):
                cmd.excites(tick, WIRE["tick"])
            # every other tick silenced while a channel is on: T_ask2 and T_take outlived the ask by 80 ms, into
            # go_on and clear, and a hit read then reset run with no found held
            for tick in {t for ts in TICKS_OF.values() for t in ts} - set(TICKS_OF.get(x, ())):
                ch[x].inhibits(tick, WIRE["veto"])

    with net.part("L51b: done, each command's effect seen while its channel is on, or its timer"):
        closed = condition != "no completion"
        for x in TIMED:
            done = net.population(f"done_{x}")
            seen = net.gate(f"seen_{x}", det[EFFECT[x]], by=ch[x], **SEEN)
            seen_link = seen.excites(done, WIRE["want"] * 2)
            timer = net.population(f"timer_{x}")
            stall = TIMER["stall_ask"] if x == "ask" else TIMER["stall"]
            # clear_res's effect cannot be seen (above): it ends on its timer, as the clock's tick did
            stall = TIMER["clear_res"] if x == "clear_res" else stall
            ch[x].excites(timer, stall if closed else TIMER[f"clock_{x}"], slow=True)
            timed_link = timer.excites(done, WIRE["want"] * 2)
            stall_link = timer.excites(dead, WIRE["set"])
            done.inhibits(f"sel_{CHANNELS.index(x)}", WIRE["done"])
            timer.inhibits(f"sel_{CHANNELS.index(x)}", WIRE["done"])
            prog.inhibits(timer, WIRE["prog"])
            if closed and x == "clear_res":
                net.lesion(condition, stall_link)
            elif closed and x == "clear":
                # a clear cannot fail, it is slow: with the carry held, the roles took 150 to 180 ms to be seen empty,
                # its timer set `dead`, and a back undid the step about to be copied
                net.lesion(condition, timed_link, stall_link)
            elif closed:
                net.lesion(condition, timed_link)
            else:
                net.lesion(condition, seen_link, stall_link)
        quiet, idle = net.population("quiet"), net.population("idle")
        tonic.excites(quiet, DETECT["tonic"])
        for x in CHANNELS:
            ch[x].inhibits(quiet, WIRE["veto"])
        for stop_ in (found, exhausted, prog):
            stop_.inhibits(quiet, WIRE["veto"])
            stop_.inhibits(idle, WIRE["veto"])
        quiet.excites(idle, TIMER["idle"], slow=True)
        idle.excites(dead, WIRE["set"])
        idle.inhibits(quiet, WIRE["veto"])
        carry.inhibits(f"sel_{CHANNELS.index('go_on')}", WIRE["done"])
        walk.inhibits(f"sel_{CHANNELS.index('back')}", WIRE["done"])

    with net.part("L51b: the latches set and reset by the channels"):
        ch["copy"].inhibits("done_restore", WIRE["veto"])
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


def phases_of(seed: int, pick=None) -> tuple:
    """L50's storage and questions (the same draws); each question loaded as L50's, then `start` and WALK_MS with
    nothing given: the walk recorded whole."""
    rng = np.random.default_rng((seed, 39))  # L41's draws, replayed to reach its questions' state (as L50)
    facts = l30.draw(rng)
    for _ in facts:
        rng.random()
    questions = l50.questions_of(facts, rng)
    order = rng.permutation(len(questions))
    if pick is not None:
        chosen = set(pick(questions))
        order = [n for n in order if n in chosen]
    _, stored, _ = l42.phases_of(seed, pick=lambda qs: [])  # the storage alone
    phases = [(on | {"tonic"}, ms, learn, read) for on, ms, learn, read in stored]

    def phase(on, ms, learn=None, read=None):
        phases.append((set(on) | {"tonic"}, ms, learn, read))

    for n in order:
        a, c, _ = questions[n]
        n = int(n)
        phase({"clear", "clear_res", "clear_prog", "clear_rel", "explore"}, 100, learn=False)
        phase({"explore"}, 50)
        phase({"origin", f"o{a}", "explore"}, 200)
        phase({"explore"}, 50)
        phase({"goal", f"o{c}"}, 200)
        phase(set(), l41.WAVE_MS, read=("wave", n, 0))
        phase({"start"}, 150)
        phase(set(), WALK_MS, read=("walk", n, 0))
    return facts, phases, questions


def schedule(args) -> tuple:
    facts, phases, questions = phases_of(args[1])
    events, end, reads = events_of(phases, lambda read, ms: ms if read[0] == "walk" else 100)
    return events, end, (facts, questions, reads)


def _bins(bench, name: str, t0: float, t1: float) -> np.ndarray:
    edges = np.arange(t0, t1 + 10, 10.0)
    return np.histogram(bench.spike_times(name), edges)[0] / bench.sizes[name] / 0.01


def _onsets(rate: np.ndarray, above: float = 30.0) -> list[int]:
    on = rate > above
    return [i for i in range(len(on)) if on[i] and (i == 0 or not on[i - 1])]


def walk_of(bench, t0: float, t1: float):
    """The relations held at each ask since the last restore, up to `found` held; its onset (ms from t0) or None;
    the backs."""
    f = _bins(bench, "found", t0, t1)
    held = np.convolve(f, np.ones(10) / 10, "valid")
    first = np.flatnonzero(held > 50)
    end = int(first[0] + np.argmax(f[first[0]:first[0] + 10] > 50)) if len(first) else len(f)
    asks = _onsets(_bins(bench, "ch_ask", t0, t1)[:end + 1])
    restores = _onsets(_bins(bench, "ch_restore", t0, t1)[:end + 1])
    last = restores[-1] if restores else 0
    relations = []
    for i in asks:
        if i >= last:
            s = t0 + 10 * i
            relations.append(int(np.argmax([bench.rate(f"rel_{r}", s, s + 100) for r in range(STORED)])))
    backs = len(_onsets(_bins(bench, "ch_back", t0, t1)))
    return relations, (10.0 * end if len(first) else None), backs


def measure(bench, info) -> dict:
    facts, questions, reads = info
    out = {k: [] for k in ("linked", "wrong", "unlinked", "farther", "steps", "loops", "time", "backs")}
    trace = []
    for kind, n, k, t0, t1 in reads:
        if kind != "walk":
            continue
        a, c, walks = questions[n]
        relations, at, backs = walk_of(bench, t0, t1)
        got = tuple(relations) if at is not None else None
        fewest = min((len(w) for w in walks), default=0)
        out["backs"].append(backs)
        if not walks:
            out["unlinked"].append(got is None)
        else:
            right = got in walks
            out["linked" if fewest == STEPS else "farther"].append(right)
            out["wrong"].append(got is not None and not right)
            if right:
                out["steps"].append(len(got) - fewest)
                out["time"].append(at)
            if fewest == STEPS:
                path = l50.walk(facts, a, relations)
                out["loops"].append(len(set(path)) < len(path))
        trace.append((a, c, sorted(walks), backs, got))
    learned, crossed = l42.wave_map(bench, facts)
    return ({k: float(np.mean(v)) if v else np.nan for k, v in out.items()}
            | {"map": learned, "crossed": crossed, "extra": l42.extra_pointers(bench, info), "trace": (facts, trace)})


EXPERIMENT = Experiment("L51B", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds, L42's facts, "
                    f"paths of {STEPS} steps walked by L50's step under control by selection (up to {PATH_STEPS})")


if __name__ == "__main__":
    main()
