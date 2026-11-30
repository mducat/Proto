"""Experiment L52a: the three times of binding cued by the network (§3, §9.7; roadmap item 5,
`docs/design/binding_by_selection.md`).

L42 stores a fact "A r B" on a schedule given from outside: after the cues, `store` (300 ms), then three times, each
with its own inputs (`bind`, `teach`, `see_patient`; `bind`, `teach`, `see_agent`; `bind`, `teach_self`,
`see_self`), the agent shown again between the first two. Here L51's loop of selection cues them: each time is a
channel whose command drives those inputs from inside, and since a binding changes weights, which no spike shows
while it runs, each time is followed by a check of the link it bound, tried alone with its teacher off:

  channel        wins when                                    drives                       done when
  recruit        storing, no unit fresh                       store                        a fresh latch on
  bind_patient   a unit fresh, not tried_patient               bind, teach, see_patient     its timer (sets tried)
  (bind_agent follows bind_patient at once, `teach` on through both as in L42; then the two checks)
  check_patient  tried_agent, not patient_bound                see_patient                  the fresh unit's comparator
                                                                                           fires (patient_bound)
  bind_agent     tried_patient, not tried_agent                bind, teach, see_agent       its timer (sets tried)
  check_agent    patient_bound, tried_agent, not agent_bound   teach, the places shut        the agent's climb fires
                                                                                           (agent_bound)
  bind_self      agent_bound, not tried_self                   bind, teach_self, see_self   its timer (sets tried)
  check_self     tried_self, not self_bound                    see_self                     the fresh unit's inhibition
                                                                                           fires (self_bound: stored)
A check ended by its timer failed: it resets its time's `tried` (the time is bound again) and moves a counter of
rehearsals; after REHEARSE fails the fact is given up. `storing` is set by the fact present (the agent, relation
and patient held: L51's detectors over L42's role registers), reset by `clear` (the next fact's), stored or given
up. The learning switch is on for the whole of a fact's window (the one context still given, with the facts and
`explore`): the loop, not the schedule, decides when a check runs, so a check runs with learning on (a time of
binding with its teacher off).

  selection      as above
  given times    L42's schedule, the loop never armed (the control)
  no check       every check passes on its timer: one pass a time, as L42, but cued
  no completion  every channel on its timer, never ended by its effect

Measures: L42's map (share of the facts whose unit has its three links right) and crossed, units committed per fact
(`units`, L36: 1 is a unit each, by pool), and per fact *ms* (from the fact present to stored), *rehearsals*,
*given up*. Means over seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/07_walk/l52_lif_selected_binding.py
L52_GPU=n on the GPU, n copies at a time; L52_SEEDS=tuning the tuning seeds; L52_N the first n seeds; L52_ONLY the
conditions. Settings for probes: L52_TIMER, L52_WIRE, L52_DETECT.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l28_lif_facts as l28  # noqa: E402  (settings from the environment)
import l30_lif_relations as l30  # noqa: E402
import l42_lif_recruited_wave as l42  # noqa: E402  (its storage, wave and map)
import l51_lif_selection as l51  # noqa: E402  (the loop's settings)

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment, events_of  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L52_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L52_N"])] if os.environ.get("L52_N") else SEEDS
CONDITIONS = ("selection", "given times", "no check", "no completion")
CONDITIONS = tuple(os.environ["L52_ONLY"].split(",")) if os.environ.get("L52_ONLY") else CONDITIONS
KEYS = ("map", "crossed", "units", "ms", "rehearsals", "given up")
OBJECTS, STORED, RELATIONS = l30.OBJECTS, l30.STORED, l30.RELATIONS
UNITS, POOLS = l42.UNITS, l42.POOLS
REHEARSE = 3
FACT_MS = float(os.environ.get("L52_FACT_MS", 3000))  # a fact's window after its cues, learning on
TIMES = ("patient", "agent", "self")
CHANNELS = ("recruit", *[f"{k}_{t}" for t in TIMES for k in ("bind", "check")])
DRIVES = {"recruit": ("store",),
          "bind_patient": ("bind", "teach", "see_patient"), "check_patient": ("see_patient",),
          "bind_agent": ("bind", "teach", "see_agent"), "check_agent": ("teach",),
          "bind_self": ("bind", "teach_self", "see_self"), "check_self": ("see_self",)}
VIEW = ("a fact's three times of binding cued and checked by a loop of selection", "L52a selected binding")

# the channels here fire at 100 to 250 Hz, not L51a's 300: at L51a's weights (0.08 for 300 ms) no timer charged
TIMER = {"stall": 0.12, "check": 0.08,  # a check's time: at 0.15 (100 ms) it ran out before its cues were up (about
         # 100 ms from a channel's onset): every first check_agent failed and was passed only after a rehearsal
         "bind_patient": 0.07, "bind_agent": 0.075, "bind_self": 0.08,  # for L42's 300, 200 and 200 ms (at 0.2 and
         # 0.25, 120 and 70 ms); bind_agent longer, as its teacher's gate, shut through check_patient, opens 90 ms
         # late (in L42 `teach` stays on from the first time to the second): at 170 ms, the comparator and the
         # agent's climb overlapped 80 ms and the link reached 6 mV. With `teach` kept on (bind_agent right after
         # bind_patient) 0.055 ran 400 to 730 ms, the comparator taught with the places shut, and its link from the
         # patient's place depressed to 0
         "clock_recruit": 0.08, "clock_check": 0.25,  # no completion: the recruit as L42's 300 ms, a check 100 ms
         } | l28.settings("L52_TIMER")
WIRE = l51.WIRE | {"drive": 5.5,  # a command onto the input it drives: the cues at 60 to 85 Hz, near L42's given
                   # 50. At 20 they ran at 250 Hz, `bind` hushed the comparator past its teacher (wx0 silent through
                   # bind_patient, the link from the patient's place never learned); at 8, 120 Hz and wx0 at 30 to 40
                   # (in 2 mV); at 4 the channels chopped
                   "clear_mark": 400.0,  # the next fact's clear onto the marks of the last
                   "shut": l42.WIRE["shut"],  # check_agent onto the places (as see_agent shuts them)
                   } | l28.settings("L52_WIRE")
DETECT = l51.DETECT | {"fresh": 16.0,  # a fresh latch onto fresh_on: at 8 it flickered, and so did bind_patient
                       "seen": 6.0,  # a fresh unit's comparator or inhibition, or a climb, onto its check's detector
                       } | l28.settings("L52_DETECT")
SEEN = l51.GATE | {"w_hold": 50.0}  # L51b's: an effect seen only while its channel is on


def net_of(condition: str):
    """L42's circuit, its storage cues driven by the channels."""
    c, net = l42.net_of(condition)
    return storage(c, net, condition)


def storage(c, net, condition: str, sel: str = "sel", shared: tuple = (), stops: tuple = (), quiet_old: bool = False,
            drive_bind: float | None = None, shut_recruit: bool = False):
    """The loop of storage on a circuit holding L42's (L52b: on L51b's). `sel` names its selector; `shared` the
    registers whose detectors (`{reg}_on`, `{reg}_off`), with `tonic` and `nowhere`, the circuit has already; `stops`
    populations that veto every candidate and channel, as a fact stored does. `quiet_old` (L52b): the units of the
    facts stored before silenced while a fact is stored; `drive_bind` (L52b) the command's weight onto `bind`;
    `shut_recruit` (L52b) the pools' recruitment (their residuals and candidates) shut while `store` runs on
    after the recruit."""
    clear = net["clear"]
    agents = [f"f_0_{k}" for k in range(OBJECTS)]
    patients = [f"f_1_{k}" for k in range(OBJECTS)]
    rels = [f"rel_{r}" for r in range(RELATIONS)]
    fresh = [f"{POOLS[0]}_fresh{j}" for j in range(UNITS)]

    with net.part("L52a: detectors of the fact held, of a unit fresh, of each link tried alone"):
        tonic = net["tonic"] if shared else net.source("tonic")
        nowhere = net["nowhere"] if shared else net.source("nowhere")
        det = {}
        for reg, items in (("ag", agents), ("pat", patients), ("rel", rels), ("fresh", fresh)):
            if reg in shared:  # the same detectors, on the same items at the same weights (L51b's)
                det[f"{reg}_on"], det[f"{reg}_off"] = net[f"{reg}_on"], net[f"{reg}_off"]
                continue
            w_on = DETECT["fresh"] if reg == "fresh" else DETECT["on"]
            on = det[f"{reg}_on"] = net.population(f"{reg}_on")
            off = det[f"{reg}_off"] = net.population(f"{reg}_off")
            tonic.excites(off, DETECT["tonic"])
            for item in items:
                net[item].excites(on, w_on)
                net[item].inhibits(off, DETECT["silence"])
        # the fresh unit's comparator and inhibition, each read through its fresh latch: other units' comparators
        # fire from a place they learned too
        x_seen, h_seen = net.population("x_seen"), net.population("h_seen")
        for j in range(UNITS):
            net.gate(f"x_of_{j}", f"wx{j}", by=fresh[j], **l51.GATE).excites(x_seen, DETECT["seen"])
            net.gate(f"h_of_{j}", f"wh{j}", by=fresh[j], **l51.GATE).excites(h_seen, DETECT["seen"])
        # the agent's own climb: through all of them, a comparator bound to another object's climb passed its check
        climb_on = net.population("climb_on")
        for q in range(OBJECTS):
            net.gate(f"climb_of_{q}", f"wu{q}", by=agents[q], **l51.GATE).excites(climb_on, DETECT["seen"])
        effect = {"recruit": det["fresh_on"], "check_patient": x_seen, "check_agent": climb_on, "check_self": h_seen}

    with net.part("L52a: storing, the times tried and bound, the rehearsals"):
        # a mark set by a done of 10 to 20 ms at 35 Hz: at L51a's w_ie (16) and at 8 its own inhibition put it out
        # within 20 ms, the check was never wanted, and the time was bound again and again
        L = l51.LATCH | {"w_ie": 4.0, "w_set": 90.0} | l28.settings("L52_LATCH")
        present = net.gate("present", det["ag_on"], by=det["pat_on"], **l51.GATE)
        held = net.gate("fact_held", present, by=det["rel_on"], **l51.GATE)
        storing = net.latch("storing", set=held, reset=clear, **L)
        net.lesion("given times", f"{storing}_set")
        tried = {t: net.latch(f"tried_{t}", set=f"done_bind_{t}", reset=clear, **L) for t in TIMES}
        bound = {t: net.latch(f"{t}_bound", set=f"done_check_{t}", reset=clear, **L) for t in TIMES}
        net.position_register("rehearsals", REHEARSE + 1, ["failed"], [clear, *[nowhere] * REHEARSE], "failed_end",
                              [(q, 0, q + 1) for q in range(REHEARSE)], clear=clear, disinhibit=True, **l51.COUNTER)
        for q in range(REHEARSE):  # L51b's: the transitions shut while the first place is set
            clear.inhibits(f"rehearsals_t{q}_0", WIRE["veto"])
        # the marks emptied by the next fact's clear: at w_ie 4 the latches outlived L51a's reset (150 mV)
        # and while the roles are empty: after the clear's 100 ms the latches came back by themselves (their slow
        # recurrence outlasting it), all at once, and the next fact was taken as stored
        empty = net.population("roles_empty")
        tonic.excites(empty, DETECT["tonic"])
        for reg in ("ag", "pat"):
            det[f"{reg}_on"].inhibits(empty, DETECT["silence"])
        for mark in (storing, *tried.values(), *bound.values()):
            clear.inhibits(mark, WIRE["clear_mark"])
            empty.inhibits(mark, WIRE["reset"])
        failed, failed_end = net.population("failed"), net.population("failed_end")
        failed.excites(failed_end, WIRE["want"], slow=True)
        # the move ended by its copy (L51b's counters had moves of 20 ms): `failed` from a check's timer, 50 to 150
        # ms at 2 to 16 Hz, was still on when the copy came, and one fail counted three, straight to given up
        failed_end.inhibits(failed, WIRE["done"])
        given_up = net.latch("given_up", set=f"rehearsals_{REHEARSE}", reset=clear, **(L | {"w_set": 20.0}))
        # the count emptied with the marks: the clear's 100 ms left its last place set, and the next fact was given
        # up 100 ms after its clear
        empty.inhibits(given_up, WIRE["reset"])
        for q in range(1, REHEARSE + 1):
            empty.inhibits(f"rehearsals_{q}", WIRE["reset"])
        # every candidate and channel vetoed while not storing, and once stored or given up: these two onto them
        # directly, as through `stopped` (tonic minus storing, plus the two) storing's veto (30 mV) outweighed them
        # (20 mV), and a fact given up was bound again eight times
        stopped = net.population("stopped")
        tonic.excites(stopped, DETECT["tonic"])
        storing.inhibits(stopped, WIRE["veto"])
        ended = (stopped, bound["self"], given_up, *[net[x] for x in stops])
        for stop_ in stops:  # and no storing at all: its hush of every other unit would hold the wave down
            net[stop_].inhibits(storing, WIRE["clear_mark"])

    with net.part("L52a: the candidates"):
        G = l51.GATE | {"w_relay": 12.0}  # the candidates firmer: at 8, want_bind_patient at 20 to 60 Hz chopped its channel
        want = {"recruit": net.gate("want_recruit", storing, by=det["fresh_off"], **G)}
        # L42's order of the times kept for the teacher: bind_patient, then bind_agent at once (`teach` on through
        # both, as L42's), and only then the two checks. With check_patient between them its teacher's gate shut,
        # opened 90 ms late into bind_agent, and the comparator's link to the agent's climb reached 6 mV
        want["bind_patient"] = net.gate("want_bind_patient", det["fresh_on"], by=storing, **G)
        want["bind_agent"] = net.gate("want_bind_agent", tried["patient"], by=storing, **G)
        # wanted while its own bind's mark holds too: a failed check_patient resets tried_patient, but with
        # tried_agent alone it stayed wanted, held the selection, and bind_patient could not come back
        # these two read a mark held at 280 to 340 Hz, which at G's hold (30 mV) passed alone: a failed
        # check_patient stayed wanted with tried_patient reset, and held the selection to the window's end
        H = G | {"w_hold": 50.0}
        want["check_patient"] = net.gate("want_check_patient", tried["agent"], by=tried["patient"], **H)
        want["check_agent"] = net.gate("want_check_agent", bound["patient"], by=tried["agent"], **H)
        want["bind_self"] = net.gate("want_bind_self", bound["agent"], by=storing, **G)
        want["check_self"] = net.gate("want_check_self", tried["self"], by=storing, **G)
        for t in TIMES:
            for veto in (tried[t], bound[t]):
                veto.inhibits(want[f"bind_{t}"], WIRE["veto"])
            bound[t].inhibits(want[f"check_{t}"], WIRE["veto"])
        det["fresh_on"].inhibits(want["recruit"], WIRE["veto"])
        for x in CHANNELS:
            for stop_ in ended:
                if not (stop_ is bound["self"] and x.endswith("_self")):  # those two vetoed by it already
                    stop_.inhibits(want[x], WIRE["veto"])

    with net.part("L52a: the selection, and the cues it drives"):
        outputs = net.selector(sel, [want[x] for x in CHANNELS], **l51.SEL)
        ch = {}
        for x, out in zip(CHANNELS, outputs):
            ch[x] = net.population(f"ch_{x}")
            out.excites(ch[x], WIRE["want"] * 2)
            unwanted = net.population(f"unwanted_{x}")  # L51b's: a channel held only while wanted
            tonic.excites(unwanted, DETECT["tonic"])
            want[x].inhibits(unwanted, DETECT["silence"])
            unwanted.inhibits(ch[x], WIRE["veto"])
            unwanted.inhibits(out, WIRE["done"])
            for target in (out, ch[x]):
                for stop_ in ended:
                    stop_.inhibits(target, WIRE["done"])
            cmd = net.gate(f"cmd_{x}", tonic, by=ch[x], **l51.CMD)
            for cue in DRIVES[x]:
                cmd.excites(cue, drive_bind if cue == "bind" and drive_bind is not None else WIRE["drive"])
            # check_agent without `bind`: its hush (60 mV at 70 Hz) outweighed the teacher, depressed by the
            # two binds before, and the fresh comparator fired at 1 to 6 Hz (the other units are hushed through the
            # storing anyway)
            if x == "check_agent":  # the places shut, as see_agent shuts them: the agent's climb spreads to its place
                for q in range(OBJECTS):
                    cmd.inhibits(f"w{q}", WIRE["shut"])
        # during a check, every comparator and inhibition hushed but the fresh unit's: with no `bind` (which hushes
        # them all, the fresh one's too, which its teacher passes), the units of earlier facts fired from the place
        # lit and learned the facts after theirs (learning is on through the window)
        checking = net.population("checking")
        # all through the storing, not only the checks: the patient's place, lit in bind_patient and check_patient,
        # woke the unit of an earlier fact with the same patient, whose climb (its agent's) the fresh comparator
        # learned in the next times (crossed 0.15, 4 of 5 crossings made before the fact was stored), and stored
        # units fired in later facts' checks. (While driven by the checks only, the hush passed its fresh latch's
        # veto at 30 mV, silenced the fresh comparator in check_agent, and that check always failed.)
        storing.excites(checking, WIRE["want"])
        for j in range(UNITS):
            hush = net.population(f"hush_{j}")
            checking.excites(hush, WIRE["want"])
            # at 30 mV (fresh at 35 Hz) it leaked through, and at 80 with storing's 450 Hz behind the hush: the
            # fresh comparator silent in check_agent, which looped with bind_agent to the window's end
            net[fresh[j]].inhibits(hush, WIRE["reset"])
            for target in (f"wx{j}", f"wh{j}"):
                hush.inhibits(target, l42.WIRE["hush"])
        # once stored or given up, every comparator and inhibition hushed for the rest of the window, as L42's rest
        # has learning off: with it on, the unit's comparator, fired by its patient's place while the wave ran,
        # bound to other agents' climbs (crossed 0.36 on the out links, against 0.06 with the times given)
        rest = net.population("rest")
        for stop_ in (bound["self"], given_up):
            stop_.excites(rest, WIRE["want"] * 2)
        clear.inhibits(rest, WIRE["prog"])
        for j in range(UNITS):
            for target in (f"wx{j}", f"wh{j}"):
                rest.inhibits(target, l42.WIRE["hush"])
        if quiet_old:
            # every unit but the fresh one silenced through the storing, outside the recruit, and every unit once
            # the fact is stored: with learning on through the window, a stored unit woken by an object it shares
            # with the fact being stored, and the next unit to be recruited, learned that fact's roles on their
            # readouts (ag, pa: 2 to 5 objects a role a unit by the last fact), and in the walk several units
            # answered weakly where one should (L52b, paths 0.57 against L51b's 0.83). Silencing only the committed
            # ones left 7 units of 12 with a readout too many
            for j in range(UNITS):
                quiet = net.population(f"quiet_{j}")
                storing.excites(quiet, WIRE["want"])
                net[fresh[j]].inhibits(quiet, WIRE["reset"])
                ch["recruit"].inhibits(quiet, WIRE["reset"])
                rest.excites(quiet, WIRE["want"] * 2)  # (rest also the fresh one's: it passes the veto)
                for pool in POOLS:
                    quiet.inhibits(f"{pool}_{j}", l42.WIRE["hush"])
        for x in CHANNELS:  # nothing carried into the next fact
            clear.inhibits(ch[x], WIRE["prog"])
            clear.inhibits(f"{sel}_{CHANNELS.index(x)}", WIRE["prog"])
        every = {cue for cues in DRIVES.values() for cue in cues}
        for x in CHANNELS:  # every other cue silenced while a channel is on (L51b's)
            for cue in every - set(DRIVES[x]):
                ch[x].inhibits(cue, WIRE["veto"])
        if shut_recruit:
            # no unit recruited by `store` once the recruit has ended (L52b): `store`, driven by the recruit's
            # command, runs on 50 to 90 ms after the recruit ends, until bind_patient silences it; the fresh latch,
            # set by a burst (300 Hz), sags under its own inhibition meanwhile (to 0 to 20 Hz), its unit falls
            # silent, and the residual, still driven, fired again: the next free unit's candidate and fresh latch lit
            # for 10 to 20 ms, and that unit, learning on through the window, took the fact's patient (or agent)
            # onto its readout at full weight (25 to 28 mV from 5 to 30 spikes), to answer two objects once its own
            # fact was stored. The shut is driven by `store` itself, vetoed by the recruit: driven by `storing`, it
            # held the residual and candidates down from the cues to the recruit, whose release lit two candidates
            # at once (leaks no fewer, extra pointers 0.42 against 0.16, 16 seeds); driven by the channels after
            # the recruit, it came too late: nothing changed
            shut = net.population("recruit_shut")
            net["store"].excites(shut, WIRE["want"])
            ch["recruit"].inhibits(shut, WIRE["reset"])
            for pool in POOLS:
                shut.inhibits(f"{pool}_new", WIRE["reset"])
                for j in range(UNITS):
                    shut.inhibits(f"{pool}_c{j}", WIRE["veto"])

    with net.part("L52a: done: a bind on its timer, a recruit or a check on its effect (a check's timer: failed)"):
        closed = condition not in ("no completion",)
        checked = condition not in ("no check", "no completion")
        for x in CHANNELS:
            done = net.population(f"done_{x}")
            timer = net.population(f"timer_{x}")
            kind = x.split("_")[0]
            weight = (TIMER[x] if kind == "bind" else TIMER["check"] if kind == "check" else TIMER["stall"])
            if not closed:
                weight = TIMER[x] if kind == "bind" else TIMER[f"clock_{kind}"]
            ch[x].excites(timer, weight, slow=True)
            timer.inhibits(f"{sel}_{CHANNELS.index(x)}", WIRE["done"])
            done.inhibits(f"{sel}_{CHANNELS.index(x)}", WIRE["done"])
            clear.inhibits(timer, WIRE["prog"])
            if kind == "bind":
                timer.excites(done, WIRE["want"] * 2)
                continue
            seen = net.gate(f"seen_{x}", effect[x], by=ch[x], **SEEN)
            seen_link = seen.excites(done, WIRE["want"] * 2)
            timed_link = timer.excites(done, WIRE["want"] * 2)
            if kind == "check":
                fail = net.gate(f"fail_{x}", timer, by=ch[x], **l51.GATE)  # the timer while no effect was seen
                done.inhibits(fail, WIRE["veto"])
                fail_link = fail.excites(failed, WIRE["want"] * 2)
                # the time bound again: at L51's reset (150 mV) the mark outlived the fail's brief firing, and
                # the failed check stayed on to the end of the window
                reset_link = fail.inhibits(tried[x.split("_")[1]], WIRE["clear_mark"])
            if checked or kind != "check":
                net.lesion(condition, timed_link) if closed else net.lesion(condition, seen_link)
                if not closed and kind == "check":  # no completion: no fail either (the timer, which ends the
                    # check, also fired the fail and reset the mark: a lesioned check bound its time again)
                    net.lesion(condition, fail_link, reset_link)
            else:  # no check: every check passes on its timer (and resets nothing, as above)
                net.lesion(condition, seen_link, fail_link, reset_link)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def phases_of(seed: int, condition: str) -> tuple:
    """L42's facts (L41's draws); each after its cues given its window with learning on and nothing else (the
    loop's), or L42's schedule (given times). No questions."""
    rng = np.random.default_rng((seed, 39))
    facts = l30.draw(rng)
    phases = [({"clear", "wipe", "explore", "tonic"}, 200, False, None), ({"explore", "tonic"}, 100, None, None)]

    def phase(on, ms, learn=None, read=None):
        phases.append((set(on) | {"tonic", "explore"}, ms, learn, read))

    for i, (r, a, b) in enumerate(facts):
        phase({"clear", "clear_res"}, 100, learn=False)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({l42.ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        if condition == "given times":  # L42's
            agent = {l42.ROLES[0], f"o{a}"}
            phase({l42.ROLES[order[1][0]], f"o{order[1][1]}"}, 200, read=("cue", i, 0))
            phase(set(), 100)
            phase({"store"}, 300)
            phase({"bind", "teach", "see_patient"}, 300, learn=True)
            phase({"bind"} | agent, 100, learn=False)
            phase({"bind", "teach", "see_agent"}, 200, learn=True)
            phase({"bind", "teach_self", "see_self"}, 200)
            phase(set(), FACT_MS - 1200, learn=False, read=("fact", i, 0))
        else:
            phase({l42.ROLES[order[1][0]], f"o{order[1][1]}"}, 200, read=("cue", i, 0))
            phase(set(), FACT_MS, learn=True, read=("fact", i, 0))
            phase(set(), 100, learn=False)
    return facts, phases


def schedule(args) -> tuple:
    condition, seed = args[0], args[1]
    facts, phases = phases_of(seed, condition)
    events, end, reads = events_of(phases, lambda read, ms: ms)
    return events, end, (facts, reads)


def _bins(bench, name: str, t0: float, t1: float) -> np.ndarray:
    edges = np.arange(t0, t1 + 10, 10.0)
    return np.histogram(bench.spike_times(name), edges)[0] / bench.sizes[name] / 0.01


def _onsets(rate: np.ndarray, above: float = 30.0) -> list[int]:
    on = rate > above
    return [i for i in range(len(on)) if on[i] and (i == 0 or not on[i - 1])]


def _sets(rate: np.ndarray, above: float = 30.0, gap: int = 10) -> int:
    """How many times a mark is set: onsets of its rate smoothed over 50 ms, after at least `gap` bins off."""
    on = np.convolve(rate, np.ones(5) / 5, "same") > above
    n, off = 0, gap
    for x in on:
        if x and off >= gap:
            n += 1
        off = 0 if x else off + 1
    return n


def measure(bench, info) -> dict:
    facts, reads = info
    learned, crossed = l42.wave_map(bench, facts)
    committed = sum(bench.rate(f"{pool}_com{j}", reads[-1][-1] - 100, reads[-1][-1]) > 20
                    for pool in POOLS for j in range(UNITS))
    return measure_storage(bench, reads) | {"map": learned, "crossed": crossed,
                                            "units": committed / len(POOLS) / len(facts)}


def measure_storage(bench, reads) -> dict:
    """Per fact, from its cue and window reads: ms to stored, rehearsals, given up (means)."""
    cue = {n: t0 for kind, n, _, t0, _ in reads if kind == "cue"}
    out = {"ms": [], "rehearsals": [], "given up": []}
    for kind, n, _, t0, t1 in reads:
        if kind != "fact":
            continue
        stored = _bins(bench, "self_bound", t0, t1)
        held = np.flatnonzero(np.convolve(stored, np.ones(5) / 5, "valid") > 30)
        present = _onsets(_bins(bench, "storing", cue[n], t1))
        if len(held) and present:
            out["ms"].append(t0 + 10 * held[0] - (cue[n] + 10 * present[0]))
        # a time bound again: its tried mark set more than once (a failed check resets it). Not the counter's
        # `failed`, whose fails at 1 to 5 Hz reset the mark but seldom reach it
        # (smoothed over 50 ms and off for 100 ms between two sets: at 10 ms bins a mark's flicker counted 2.8
        # rehearsals a fact, and as many with no check)
        sets = [_sets(_bins(bench, f"tried_{t}", t0, t1)) for t in TIMES]
        out["rehearsals"].append(sum(max(n - 1, 0) for n in sets))
        out["given up"].append(bench.rate("given_up", t1 - 100, t1) > 30)
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()}


EXPERIMENT = Experiment("L52", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds, L42's "
                    f"{l30.STORED * l30.IN_FACTS} facts, each stored by a loop of selection")


if __name__ == "__main__":
    main()
