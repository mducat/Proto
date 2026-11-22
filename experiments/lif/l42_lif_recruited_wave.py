"""Experiment L42: the ordered search on recruited units, the wave learned per unit (§3, §9.7, step 3).

L41 ordered L39's search with L26's wave over the facts: storing a fact taught the comparator of its pair
(object, relation), wired in advance and taught by the pair's conjunction; a goal then set pointers, and the first
try followed them. L40 ran L39's search on L36's units recruited by use, where no unit belongs to a pair in advance.
Here the wave runs on them: each recruited unit has a comparator, an inhibition and a pointer of its own, wired to
it alone, and every link that depends on its pair is learned while the pair is bound.

The circuit is L41's (L39's search with a guided try first), with L36's pools in place of L30's conjunctions (L40's
binding: `pu` for the agents, `au` for the patients, 12 units each), and in place of L41's wave
(`motifs.recruited_wave`, `w`):
  places, climbs  a place latch per object, set by the goal's item, and a climb per object that excites it: the
                  wave reaches a place through its climb
  per unit j      a comparator `wx{j}`, excited through plastic synapses by every place and exciting every climb
                  through plastic synapses; an inhibition `wh{j}`, excited through plastic synapses by every place,
                  that inhibits the comparator; a pointer `wk{j}_0`, set by the comparator
  the guide       the unit, a little active when its agent is held, relayed back onto itself while its pointer is on
                  and the try pointer on its first place (through depressing synapses): only a unit pointed at and of
                  the agent held fires; `lead_r`, an association learned from the units while the relation r is
                  bound, sets a latch `go_r` in the guided try (emptied by T_clear_agent, set by nothing while
                  T_clear_agent and T_copy are on), which L41's gates write as the relation
The binding (L36's phase, `bind` and learning on) is in three times, each with the agent, the relation and the
patient held and the recruited unit firing, `explore` inhibiting the places and the climbs:
  teach, see_patient   the unit fires its comparator; the patient's place is seen: it binds to the comparator
  teach, see_agent     the agent is seen by its climb: the comparator binds to it (the places silent)
  teach_self, see_self the unit fires its inhibition; the agent's place is seen: it binds to the inhibition (the
                       comparator silent)
Each link binds when its two ends fire together, which happens in its time only. A fact: after the second object,
rest (100 ms), recruit (`store`, 300), the three times (300, 200, 200), rest (200); the questions are L41's.

  recruited wave  as above
  no teacher      the lesion of the units onto the comparators: the comparators learn nothing
  no climb        the lesion of the agent seen by its climb: the comparators never learn where their wave climbs
  no inhibition   the lesion of the units onto their inhibitions: no comparator is stopped by its agent's place

Measures: L41's (linked, wrong, unlinked, tries, first), and map (share of the stored facts whose unit, the one
learned most strongly from the agent and the relation, has its three links right: the comparator's strongest input
from the patient's place, its strongest output onto the agent's climb, the inhibition's strongest input from the
agent's place, each above 1 mV), crossed (share of them with a second place or climb above a fifth of the right
one's weight in any of the three), extra (pointers set at the end of the wave on units whose pair doesn't lead one
step closer to the goal, by question). Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l42_lif_recruited_wave.py
L42_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L42_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l31_lif_cross_chains as l31  # noqa: E402  (its circuit)
import l35_lif_recruited_chains as l35  # noqa: E402  (its binding)
import l40_lif_recruited_search as l40  # noqa: E402  (its pools)
import l41_lif_ordered_search as l41  # noqa: E402  (its search, trials and measures)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.lif.net import Names  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L42_SEEDS", 20)))
OBJECTS, ROLES, STORED = l41.OBJECTS, l41.ROLES, l41.STORED
PROGRAMS, TRIES, TICKS, HERE = l41.PROGRAMS, l41.TRIES, l41.TICKS, l41.HERE
TIMES = ("teach", "teach_self", "see_patient", "see_agent", "see_self")
LOAD = (*l41.LOAD, *TIMES)
CONDITIONS = ("recruited wave", "no teacher", "no climb", "no inhibition")
KEYS = (*l41.KEYS, "extra")
UNITS = l35.UNITS
POOLS = l40.POOLS
TICK, BUS, RUN, STOP, GOAL, HIT, PTR, RESTORE = (l41.TICK, l41.BUS, l41.RUN, l41.STOP, l41.GOAL, l41.HIT, l41.PTR,
                                                 l41.RESTORE)
WIRE = l41.WIRE | {"guide": 30.0, "shut": 80.0, "hush": 60.0, "stop_take": 40.0, "unguide": 40.0} | l28.settings("L42_WIRE")  # a pointer onto its unit;
# see_agent onto the places, see_patient and see_self onto the climbs; bind onto the comparators

WAVE = {"w_explore": 60.0, "w_see": 64.0, "w_teach": 120.0, "w_down": 60.0} | l28.settings("L42_WAVE")  # L41's
# wave's settings, the teacher stronger (120 mV, not 10) to pass the hush, the inhibition onto its comparator too
# (60 mV, not 30): when the patient's place and the agent's lit together, the comparator fired before it was held
POINT = l41.POINT | {"w_point": 8.0} | l28.settings("L42_POINT")  # a pointer set by a comparator held (8 mV, not
# 20): at 20, the few spikes a comparator fired before its inhibition set it, on a unit not leading closer
SEEN = l41.SEEN | l28.settings("L42_SEEN")
LEAD = l28.ASSOCIATION | {"w_max": 8.0} | l28.settings("L42_LEAD")  # the relation a unit was bound under: at
# L28's 16 mV the units of the agent held, firing a little for half their pair, set both relations; at 5 nothing
VIEW = ("a path of two steps, the first try guided by a wave learned per recruited unit", "L42 recruited wave")


def net_of(condition: str, held: dict | None = None, registers: dict | None = None):
    """The circuit as a `Net` (L41's, on L36's pools, the wave per unit); `held`, L43's settings for a guided
    step held to its own agent (`l43_lif_held_step`); `registers`, L44's changes to the settings of the origin and goal registers
    (`l44_lif_held_registers`)."""
    c, l31_net = l31.net_of("chains", l35.binding_of("recruited", l40.POOL, bind=True, names=POOLS))
    net = l31_net.extend("chains")
    answer, agents, patients = net.each("f_ans", OBJECTS), net.each("f_0", OBJECTS), net.each("f_1", OBJECTS)
    inputs = Names({name: net[name] for name in l31.INPUTS})
    objects = [inputs[f"o{k}"] for k in range(OBJECTS)]
    units = [net[f"{POOLS[0]}_{j}"] for j in range(UNITS)]
    relation = net.each("rel", l41.l30.RELATIONS)

    with net.part("inputs: the clock's pulses, the question's loading, the three times of binding"):
        tick = net.sources(*TICKS)
        load = net.sources(*LOAD)

    with net.part("the origin and the goal: an object each, written by its cue"):
        orig = net.held_register("orig", objects, load.origin, load.clear_prog, **(GOAL | (registers or {}))).items
        goal = net.held_register("goal", objects, load.goal, load.clear_prog, **(GOAL | (registers or {}))).items

    with net.part("the wave: a comparator per recruited unit, its links learned in the three times of binding"):
        seen_patient = [net.gate(f"seen_p{q}", patients[q], by=load.see_patient, **SEEN) for q in range(OBJECTS)]
        seen_agent = [net.gate(f"seen_a{q}", agents[q], by=load.see_agent, **SEEN) for q in range(OBJECTS)]
        seen_self = [net.gate(f"seen_s{q}", agents[q], by=load.see_self, **SEEN) for q in range(OBJECTS)]
        # taught by each unit's fresh latch, on only for the unit recruited for the pair being bound: the units
        # themselves fire a little for half their pair, enough through the teacher's gate to bind a climb
        fresh = [net[f"{POOLS[0]}_fresh{j}"] for j in range(UNITS)]
        wave = net.recruited_wave("w", fresh, OBJECTS, goal, seen_patient, seen_agent, seen_self, load.teach,
                                  load.teach_self, load.clear_prog, load.explore, **WAVE)
        net.lesion("no teacher", *[f"wx{j}_taught" for j in range(UNITS)])
        net.lesion("no climb", *[f"wu{q}_sees_agent" for q in range(OBJECTS)])
        net.lesion("no inhibition", *[f"wh{j}_taught" for j in range(UNITS)])
        pointer = net.pointers("wk", {(j, 0): wave.comparators[j] for j in range(UNITS)}, load.clear_prog, **POINT)
        for q in range(OBJECTS):  # the wave cleared whole (L41's)
            load.clear_prog.inhibits(wave.places[q], WIRE["clear"])
            # while the agent is seen by its climb, the places are shut: the patient's, seen just before, would fire
            # the comparators of the units it is the patient of, which would bind to the agent's climb too
            load.see_agent.inhibits(wave.places[q], WIRE["shut"])
            # while a place is seen (the patient, or the agent by its place), the climbs are shut: the comparators of
            # the units the place is the patient of fire, and their climbs would bind to the comparator being taught or
            # to each other; `explore` leaves them free otherwise, so that the agent seen by its climb fires it well (at
            # 60 mV, its climb fired at 11 Hz)
            load.see_patient.inhibits(wave.climbs[q], WIRE["shut"])
            load.see_self.inhibits(wave.climbs[q], WIRE["shut"])
            load.clear_prog.inhibits(wave.climbs[q], WIRE["clear"])
        for j in range(UNITS):
            # while a pair is bound, the comparators are hushed, but the one its unit teaches: those of the units whose
            # patient is seen fired, and bound to the climbs active; the teacher's drive passes the hush
            net["bind"].inhibits(wave.comparators[j], WIRE["hush"])
        for j in range(UNITS):  # nothing pointed while exploring or loading (L41's)
            load.clear_prog.inhibits(wave.comparators[j], WIRE["clear"])
            load.clear_prog.inhibits(pointer[(j, 0)], WIRE["clear"])
            load.explore.inhibits(pointer[(j, 0)], WAVE["w_explore"])

    with net.part("the tries: the guided one, the four programs, the end (L41's)"):
        steps = [(q, 0, q + 1) for q in range(TRIES - 1)]
        net.position_register("pp", TRIES, ["T_next"], [load.start, *HERE], "T_settle", steps,
                              clear="T_clear_rel", disinhibit=True, **PTR)
        for q in range(TRIES):
            load.clear_prog.inhibits(f"pp_{q}", WIRE["clear"])
            load.clear_prog.inhibits(f"pp_next_{q}", WIRE["clear"])

    with net.part("run, which lets the clock through, and the latches that hold it off"):
        run = net.latch("run", set=load.start, reset="found", **RUN)
        net.latch("found", set="hit_now", reset=load.clear_prog, **STOP)
        net.latch("exhausted", set=f"pp_{TRIES - 1}", reset=load.clear_prog, **STOP).inhibits(run, WIRE["stop"])

    with net.part("the clock through run"):
        T = Names({name: net.gate("T" + name[1:], tick[name], by=run, **TICK) for name in TICKS})

    with net.part("the guide: a pointer excites its unit in the guided try; the unit, with its agent, writes its relation"):
        for j in range(UNITS):
            # the unit, a little active when its agent is held (half its pair), relayed while its pointer is on in the
            # guided try (through depressing synapses, L41's guide), back onto itself: only a unit both pointed at and
            # of the agent held fires; through the pointer alone, every unit pointed at fired a little, and together
            # they drove both relations
            pointed = net.gate(f"pointed_{j}", pointer[(j, 0)], by="pp_0", **BUS)
            # shut once the try pointer moves on: the gate holds itself, and stayed open through the first program's
            # try, where a unit pointed at fired with its relation alone (half its pair) and wrote its patient
            for k in range(1, TRIES):
                net[f"pp_{k}"].inhibits(pointed, WIRE["unguide"])
            net.gate(f"guide_{j}", units[j], by=pointed, **l41.GUIDE).excites(units[j], WIRE["guide"])
        # the relation held, while bound, teaches `lead` through depressing synapses: through plain ones, the relation
        # register at 300 Hz leaked through the closed gate, and the relation written kept itself on through `lead`
        teachers = [net.gate(f"lead_t{r}", relation[r], by="bind", **l41.GUIDE) for r in range(STORED)]
        net.association("lead", units, teachers, **LEAD)
        # the relation led to is held until written: the unit lit when its agent is put in the role fades (its relay
        # depressing, its half pair running down) before T_rel. T_clear_agent, before each step, empties it; while it
        # and T_copy are on, nothing is taken: the first step's unit, held on by its pointer until the copy, set its
        # relation again after T_clear_agent
        for r in range(STORED):
            net.gate(f"lead_on_{r}", f"lead_{r}", by="pp_0", **BUS)
            # L43: taken while B is copied too, as A while restored: the first step's relation is gone by then
            for t in ((T.t_clear_agent,) if held else (T.t_clear_agent, T.t_copy)):
                t.inhibits(f"lead_on_{r}", WIRE["stop_take"])
            net.latch(f"go_{r}", set=f"lead_on_{r}", reset=T.t_clear_agent, **STOP)
            if held:  # L43: the latches emptied between the steps and between questions, never set while binding
                T.t_clear_agent.inhibits(f"go_{r}", held["cut_go"])
                load.clear_prog.inhibits(f"go_{r}", WIRE["clear"])
                net["bind"].inhibits(f"lead_on_{r}", WIRE["stop_take"])
            for step in (1, 2):
                net.gate(f"rel{step}_g{r}", f"go_{r}", by=T[f"t_rel{step}"], **BUS).excites(inputs[f"r{r}"], WIRE["bus"])

    with net.part("commands: A back as agent, the first step, the copy, the second step (L39's)"):
        T.t_clear_agent.excites(inputs.clear_agent, WIRE["tick"])
        for k in range(OBJECTS):
            net.gate(f"restore_{k}", orig[k], by=T.t_restore, **RESTORE).excites(agents[k], WIRE["restore"])
        T.t_clear_rel.excites(inputs.clear_rel, WIRE["tick"])
        if held:  # L43: in the guided try, the first step's relation emptied before B is put in the role
            for name in ("t_clear_agent", "t_copy"):
                cut = net.gate(f"cut_rel_{name}", T[name], by="pp_0", **BUS)
                for r in range(STORED):
                    cut.inhibits(relation[r], held["cut_rel"], name=f"cut_rel_{name}_{r}")
        T.t_rel1.excites(inputs.relation, WIRE["tick"])
        T.t_rel2.excites(inputs.relation, WIRE["tick"])
        for p, (first, second) in enumerate(PROGRAMS):
            net.gate(f"rel1_p{p}", f"pp_{p + 1}", by=T.t_rel1, **BUS).excites(inputs[f"r{first}"], WIRE["bus"])
            net.gate(f"rel2_p{p}", f"pp_{p + 1}", by=T.t_rel2, **BUS).excites(inputs[f"r{second}"], WIRE["bus"])
        T.t_clear.excites(inputs.clear_res, WIRE["tick"])
        T.t_ask.excites(inputs.ask_pa, WIRE["tick"])
        T.t_take.excites(inputs.take, WIRE["tick"])
        T.t_copy.excites(inputs.copy_agent, WIRE["tick"])
        T.t_ask2.excites(inputs.ask_pa, WIRE["tick"])

    with net.part("the hit: the answer of the second step is the goal"):
        hits = net.population("hit_sum")
        for k in range(OBJECTS):
            net.gate(f"hit_{k}", answer[k], by=goal[k], **HIT).excites(hits, WIRE["hit"])
        net.gate("hit_now", hits, by=T.t_ask2, **HIT)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def phases_of(seed: int, pick=None) -> tuple:
    """L41's run, each fact stored in L36's two phases after `wipe`, the binding in three times, exploring; the
    pointers read at the end of the wave."""
    facts, phases, questions = l41.phases_of(seed, pick)
    ends = iter([read[1] for *_, read in phases if read and read[0] == "end"])
    marked, n = [], None
    for on, ms, learn, read in phases:
        if not on and ms == l41.WAVE_MS and read is None:  # the pointers at the end of the wave
            n = next(ends)
            read = ("wave", n, 0)
        elif on == {"t_next"} and read is None:  # `found` read after the second step too: on recruited units the
            read = ("after", n, 0)  # answer rises more slowly, and `found` crossed 20 Hz only after T_ask2
        marked.append((on, ms, learn, read))
    phases = marked
    ex = {"explore"}
    out = [({"clear", "wipe"} | ex, 200, False, None), (set(ex), 100, None, None)]
    k, agent = 0, set()
    refresh = os.environ.get("L42_REFRESH", "1") == "1"  # 0 for the probe without it
    while k < len(phases):
        on, ms, learn, read = phases[k]
        if ROLES[0] in on:
            agent = on - ex
        if learn is True and on & set(ROLES):  # the second object, then the hold
            # the agent shown again (100 ms, learning off, still bound) before the second and third times: held
            # since its cue, a second earlier, it had faded on some draws (from 49 to 14 Hz), its place went unseen
            # in the third time, and its unit's inhibition was never bound: its comparator fired whatever the goal.
            # Shown within the times, learning on, it bound the climbs and the pool across (crossed 0.71, not 0.06)
            again = [({"bind"} | agent | ex, 100, False, None)] if refresh else []
            out += [(on, ms, None, read), (set(ex), 100, None, None), ({"store"} | ex, 300, None, None),
                    ({"bind", "teach", "see_patient"} | ex, 300, True, None), *again,
                    ({"bind", "teach", "see_agent"} | ex, 200, True if again else None, None),
                    ({"bind", "teach_self", "see_self"} | ex, 200, None, None),
                    (set(ex), 200, False, None)]
            k += 2
            continue
        out.append(phases[k])
        k += 1
    return facts, out, questions


def schedule(args) -> tuple:
    facts, phases, questions = phases_of(args[1])
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, x, True) for x in sorted(on - held)] + [(t, x, False) for x in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            window = ms if read[0] in ("try", "rel1", "after") else 100
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, questions, reads)


def wave_map(bench, facts) -> tuple[float, float]:
    """Share of the stored facts whose unit has its three links right; share of them with a second one."""
    unit_of = bench.weights([f"f_0_{q}" for q in range(OBJECTS)] + [f"rel_{r}" for r in range(STORED)],
                            [f"{POOLS[0]}_{j}" for j in range(UNITS)], plastic=True)
    places, climbs = [f"w{q}" for q in range(OBJECTS)], [f"wu{q}" for q in range(OBJECTS)]
    comparators, inhibitions = [f"wx{j}" for j in range(UNITS)], [f"wh{j}" for j in range(UNITS)]
    w_in = bench.weights(places, comparators, plastic=True)  # place by unit
    w_out = bench.weights(comparators, climbs, plastic=True).T  # climb by unit
    w_self = bench.weights(places, inhibitions, plastic=True)  # place by unit
    right, crossed = [], []
    for r, a, b in facts:
        j = int(np.argmax(unit_of[a] + unit_of[OBJECTS + r]))
        links = [(w_in[:, j], b), (w_out[:, j], a), (w_self[:, j], a)]
        right.append(all(w[want] > 1 and int(np.argmax(w)) == want for w, want in links))
        crossed.append(any(w[q] > w[want] / 5 for w, want in links for q in range(OBJECTS) if q != want))
    return float(np.mean(right)), float(np.mean(crossed))


def extra_pointers(bench, info) -> float:
    """Pointers set at the end of the wave on units whose pair doesn't lead one step closer to the goal, by
    question (the unit's pair: the one it learned most strongly)."""
    facts, questions, reads = info
    step = {(r, a): b for r, a, b in facts}
    unit_of = bench.weights([f"f_0_{q}" for q in range(OBJECTS)] + [f"rel_{r}" for r in range(STORED)],
                            [f"{POOLS[0]}_{j}" for j in range(UNITS)], plastic=True)
    pair_of = {}
    for r, a, b in facts:
        pair_of.setdefault(int(np.argmax(unit_of[a] + unit_of[OBJECTS + r])), (a, r))
    out = []
    for kind, n, k, t0, t1 in reads:
        if kind != "wave":
            continue
        goal = questions[n][1]
        dist, frontier = {goal: 0}, [goal]
        while frontier:  # distances to the goal, backward through the facts
            frontier = [a for (r, a), b in step.items() if b in frontier and a not in dist]
            for a in frontier:
                dist[a] = 1 + min(dist[step[(r, a)]] for r in range(STORED) if step[(r, a)] in dist)
        wrong = 0
        for j in range(UNITS):
            if bench.rate(f"wk{j}_0", t0, t1) > 20:
                a, r = pair_of.get(j, (None, None))
                b = step.get((r, a))
                wrong += not (a in dist and b in dist and dist[b] == dist[a] - 1)
        out.append(wrong)
    return float(np.mean(out)) if out else np.nan


def measure(bench, info) -> dict:
    return l41.measure(bench, info, wave_map) | {"extra": extra_pointers(bench, info)}


def run(args) -> dict:
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return measure(bench, info)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L42_GPU")) if os.environ.get("L42_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("recruited wave")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STORED * l41.IN_FACTS} facts on recruited units, a try guided by a wave learned per "
          f"unit, then programs of two steps in turn" + (", on the GPU" if os.environ.get("L42_GPU") else "") + ".\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L42_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L42_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L42_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
