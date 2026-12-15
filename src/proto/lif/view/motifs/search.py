"""L38 to L45: the relation found by trying, a path of two steps (on recruited units), the first try guided by a
wave over the facts, the wave learned per recruited unit, and L42's circuit with its later changes."""

from functools import partial

import numpy as np

from .common import _experiment, make_bench, packed_rates, record, scene
from .facts import fact_graph, fact_track


@scene(38, gpu=True)
def scenario_relation_search(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L38: L30's facts, then the network asked how two objects are related, trying the relations in turn until
    the answer is the goal; four questions (an r0 fact, an r1 fact, two unlinked pairs); and the same with no
    goal, where the first answer stops the search."""
    e = _experiment("l38_lif_relation_search")
    out = []
    def pick(questions):  # an r0 fact, an r1 fact, two unlinked pairs
        linked = [n for n, q in enumerate(questions) if q[2] is not None]
        return ([next(n for n in linked if questions[n][2] == 0), next(n for n in linked if questions[n][2] == 1)]
                + [n for n, q in enumerate(questions) if q[2] is None][:2])

    for condition in ("search", "no goal"):
        facts, phases, questions = e.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, read in phases:
            learning = learning if learn is None else learn
            if "goal" in on:
                label = "goal " + next(n for n in on if n.startswith("o"))
            elif "start" in on:
                label = "start the search (pointer on r0)"
            elif "clear_prog" in on:
                label = "clear, a new question"
            elif on & set(e.TICKS):
                label = next(iter(on))[2:]
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = (f"store: {role} " if learning or "patient" in on else f"{role} ") + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        names = (["clear", "clear_prog", "agent", "patient", "goal", "start", "relation", *e.TICKS]
                 + [f"o{k}" for k in range(e.OBJECTS)] + [f"r{r}" for r in range(e.RELATIONS)]
                 + ["run", "found", "exhausted", "hit_sum"] + [f"rp_{q}" for q in range(e.RELATIONS + 1)]
                 + [f"goal_{k}" for k in range(e.OBJECTS)] + ["ask_pa", "clear_rel"]
                 + [f"rel_{r}" for r in range(e.RELATIONS)] + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        for n, s in zip(asked, starts):
            a, b, want = questions[n]
            t1 = s + 200 + 50 + e.CYCLES * 1400 + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"rel_{r}", t1 - 200, t1) for r in range(e.RELATIONS)]
            got = f"r{int(np.argmax(rates))}" if found > 20 and max(rates) > 5 else "none"
            told.append(f"o{a} ... o{b}? (wanted {'none' if want is None else f'r{want}'}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then the "
                  "network asked how two objects are related: the first held as agent, the second as the goal. On a "
                  "clock from outside, a pointer (rp) steps through the relations; under each the relation register "
                  "is written and the patient asked, and a hit (the answer's item through the goal's) sets found, "
                  "which stops the clock and keeps the relation; the pointer's end sets exhausted. Found: " + "; ".join(told))
        if condition != "search":
            expect += "; the lesion: no goal, so the hit gates are open and the first answer stops the search"
        out.append({"name": "the relation found by trying" + ("" if condition == "search" else ", no goal (lesion)"),
                    "group": "L38 relation search", "summary": circuit.summary(),
                    "inputs": names[:7 + len(e.TICKS) + e.OBJECTS + e.RELATIONS], "expect": expect, **data})
    return out


@scene(39, gpu=True)
def scenario_path_search(seed: int, bin_ms: float, gpu: bool = False, module: str = "l39_lif_path_search",
                         conditions: tuple = ("search", "no copy")) -> list[dict]:
    """L39: L30's facts, then the network asked how A is related to C through some B, trying the four programs of
    two relations; three questions (two reached, one not); and the same with no copy, where the second step asks
    about A again. With `module` "l40_lif_recruited_search", L40's: the same search on recruited units."""
    x = _experiment(module)
    e = x.l39 if hasattr(x, "l39") else x
    out = []

    def pick(questions):  # two pairs reached by some program, one by none
        return ([n for n, q in enumerate(questions) if q[2]][:2] + [n for n, q in enumerate(questions) if not q[2]][:1])

    for condition in conditions:
        facts, phases, questions = x.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = x.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, read in phases:
            learning = learning if learn is None else learn
            if "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                label = "recruit"
            elif "bind" in on:
                label = "bind (learning on)"
            elif on & {"origin", "goal"}:
                label = next(n for n in on if n in ("origin", "goal")) + " " + next(n for n in on if n.startswith("o") and n != "origin")
            elif "start" in on:
                label = "start the search (pointer on r0 then r0)"
            elif "clear_prog" in on:
                label = "clear, a new question"
            elif on & set(e.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(e.TICKS)))
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                label = "store: " + next(n for n in on if n in e.ROLES) + " " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        names = (["clear", "clear_prog", "origin", "goal", "start", *e.TICKS] + [f"o{k}" for k in range(e.OBJECTS)]
                 + ["run", "found", "exhausted", "hit_sum", "hit_now"] + [f"pp_{q}" for q in range(e.TRIES)]
                 + [f"orig_{k}" for k in range(e.OBJECTS)] + [f"goal_{k}" for k in range(e.OBJECTS)]
                 + ["relation", "ask_pa", "take", "copy_agent", "clear_agent"] + [f"rel_{r}" for r in range(e.l30.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        per_try = 2650  # a try's phases, in ms (L39's cycle)
        for n, s in zip(asked, starts):
            a, cc, programs = questions[n]
            t1 = s + 250 + e.TRIES * per_try + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"pp_{p}", t1 - 100, t1) for p in range(len(e.PROGRAMS))]
            name = lambda p: "r{}r{}".format(*e.PROGRAMS[p])
            got = name(int(np.argmax(rates))) if found > 20 and max(rates) > 5 else "none"
            want = ", ".join(name(p) for p in sorted(programs)) or "none"
            told.append(f"o{a} ... o{cc}? (wanted {want}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then the "
                  "network asked how A is related to C through some B: A held as origin, C as the goal. On a clock "
                  "from outside, a pointer (pp) steps through the four programs of two relations; under each, A is "
                  "put back as agent, its patient asked under the first relation and kept (res), copied into the "
                  "agent's role, and asked under the second; a hit at the second step (the answer through the goal) "
                  "sets found, which stops the clock and keeps the program. Found: " + "; ".join(told))
        if x is not e:
            expect += (". The facts are bound by units recruited by use (L36's pools pu and au, the commitment only "
                       "while bound) instead of L30's conjunctions")
        if condition == "no copy":
            expect += "; the lesion: no copy, so the second step asks about A again and never reaches C"
        if condition == "no commitment":
            expect += "; the lesion: no commitment, so a unit taken is taken again"
        title, group = getattr(x, "VIEW", ("a path of two steps found by trying", "L39 path search"))
        out.append({"name": title + ("" if condition in ("search", "recruited") else f", {condition} (lesion)"),
                    "group": group, "summary": circuit.summary(),
                    "inputs": names[:5 + len(e.TICKS) + e.OBJECTS], "expect": expect, **data})
    return out


@scene(41, gpu=True)
def scenario_ordered_search(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L41: L30's facts stored while exploring, teaching L26's wave; then the network asked how A is related to C
    through some B, the first try following the pointers the wave from C set, then L39's four programs; three
    questions (two reached, one not); and the same with no teacher, where the wave learns nothing."""
    x = _experiment("l41_lif_ordered_search")
    out = []

    def pick(questions):  # two pairs reached by some program, one by none
        return ([n for n, q in enumerate(questions) if q[2]][:2] + [n for n, q in enumerate(questions) if not q[2]][:1])

    for condition in ("ordered", "no teacher"):
        facts, phases, questions = x.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = x.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, read in phases:
            learning = learning if learn is None else learn
            if on & {"origin", "goal"}:
                which = next(n for n in on if n in ("origin", "goal"))
                label = which + " " + next(n for n in on if n.startswith("o") and n != "origin")
                label += ": the wave starts" if which == "goal" else ""
            elif "start" in on:
                label = "start the search (the guided try)"
            elif "clear_prog" in on:
                label = "clear, a new question (the wave held off)"
            elif on & set(x.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(x.TICKS)))
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(x.ROLES):
                label = "store: " + next(n for n in on if n in x.ROLES) + " " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            elif on == {"explore"}:
                label = "rest, exploring" + (", learn" if learning else "")
            else:
                label = "rest" + (", the wave spreads" if ms == x.WAVE_MS else ", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        pairs = [(q, r) for q in range(x.OBJECTS) for r in range(x.STORED)]
        names = (["clear", "clear_prog", "explore", "origin", "goal", "start", *x.TICKS]
                 + [f"o{k}" for k in range(x.OBJECTS)]
                 + [f"w{q}" for q in range(x.OBJECTS)] + [f"wx{q}_{r}" for q, r in pairs]
                 + [f"wk{q}_{r}" for q, r in pairs] + [f"lead_{r}" for r in range(x.STORED)]
                 + [f"go_{r}" for r in range(x.STORED)]
                 + ["run", "found", "exhausted", "hit_sum", "hit_now"] + [f"pp_{q}" for q in range(x.TRIES)]
                 + [f"orig_{k}" for k in range(x.OBJECTS)] + [f"goal_{k}" for k in range(x.OBJECTS)]
                 + ["relation", "ask_pa", "take", "copy_agent", "clear_agent"] + [f"rel_{r}" for r in range(x.l30.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(x.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(x.OBJECTS)] + [f"res_{k}" for k in range(x.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        per_try = 2650  # a try's phases, in ms (L39's cycle)
        for n, s in zip(asked, starts):
            a, cc, programs = questions[n]
            t1 = s + 250 + x.TRIES * per_try + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"pp_{q}", t1 - 100, t1) for q in range(x.TRIES - 1)]
            name = lambda p: "r{}r{}".format(*x.PROGRAMS[p])
            place = int(np.argmax(rates)) if found > 20 and max(rates) > 5 else None
            got = "none" if place is None else "the guided try" if place == 0 else name(place - 1)
            want = ", ".join(name(p) for p in sorted(programs)) or "none"
            told.append(f"o{a} ... o{cc}? (wanted {want}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), stored while "
                  "exploring: each teaches L26's wave, its patient's place (w) binding to the comparator of the pair "
                  "(agent, relation) (wx). Then the network asked how A is related to C through some B: A held as "
                  "origin, C as the goal, which starts a wave backward through the facts; each object it reaches "
                  "holds a pointer (wk) to the relation one step closer to C. The first try follows the pointers at "
                  "the agent (lead, go); if it doesn't reach C, the pointer pp steps through L39's four programs. "
                  "Found: " + "; ".join(told))
        if condition == "no teacher":
            expect += "; the lesion: no teacher, so the wave learns nothing and the guided try writes no relation"
        title, group = x.VIEW
        out.append({"name": title + ("" if condition == "ordered" else f", {condition} (lesion)"),
                    "group": group, "summary": circuit.summary(),
                    "inputs": names[:6 + len(x.TICKS) + x.OBJECTS], "expect": expect, **data})
    return out


def _pulsed(schedule: list, events: list) -> list:
    """`schedule`'s phases cut where a pulse of `events` starts or ends, the pulses on in theirs; a cut phase keeps
    its label in its first piece, the others say which pulses are on."""
    cuts = sorted({t for t, _, _ in events})
    out, t = [], 0.0
    for label, inputs, ms in schedule:
        edges = [t] + [c for c in cuts if t < c < t + ms] + [t + ms]
        for k, (a, b) in enumerate(zip(edges, edges[1:])):
            on = {name for name in ("refresh_orig", "refresh_goal")
                  if any(s <= a < s2 for s, s2 in _spans(events, name))}
            piece = label if k == 0 else ("pulse " + " + ".join(n[8:] for n in sorted(on)) if on else "after a pulse")
            if k == 0 and on:
                piece += " (pulse " + " + ".join(n[8:] for n in sorted(on)) + ")"
            out.append((piece, inputs | {n: 25.0 for n in on}, b - a))
        t += ms
    return out


def _spans(events: list, name: str) -> list[tuple[float, float]]:
    ons = sorted(t for t, n, on in events if n == name and on)
    offs = sorted(t for t, n, on in events if n == name and not on)
    return list(zip(ons, offs))


def _wave_scenes(seed: int, bin_ms: float, gpu: bool = False, module: str = "l42_lif_recruited_wave",
                 conditions: tuple[str, str] = ("recruited wave", "no teacher")) -> list[dict]:
    """L42's to L45's scenes, and L49's: the full circuit and one lesion. A module with `pulses_of(phases, end)`
    refreshes its registers by pulses: each phase is cut where a pulse starts or ends."""
    x = _experiment(module)
    out = []

    def pick(questions):  # two pairs reached by some program, one by none
        return ([n for n, q in enumerate(questions) if q[2]][:2] + [n for n, q in enumerate(questions) if not q[2]][:1])

    for condition in conditions:
        facts, phases, questions = x.phases_of(seed, pick)
        asked = [read[1] for *_, read in phases if read and read[0] == "end"]
        c, net = x.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        shown, held, t = {}, {}, 0.0  # each fact's time shown: its relation's phase, completed by its store
        for on, ms, learn, read in phases:
            if "relation" in on:
                held = {"r": int(next(n for n in on if n.startswith("r") and n != "relation")[1:]), "t": t}
            for role in on & set(x.ROLES):
                held[role] = int(next(n for n in on if n.startswith("o") and n != "origin")[1:])
            if "store" in on and {"r", *x.ROLES} <= set(held):
                shown.setdefault((held["r"], held[x.ROLES[0]], held[x.ROLES[1]]), held["t"])
            t += ms
            learning = learning if learn is None else learn
            if on & {"origin", "goal"}:
                which = next(n for n in on if n in ("origin", "goal"))
                label = which + " " + next(n for n in on if n.startswith("o") and n != "origin")
                label += ": the wave starts" if which == "goal" else ""
            elif "start" in on:
                label = "start the search (the guided try)"
            elif "clear_prog" in on:
                label = "clear, a new question (the wave held off)"
            elif on & set(x.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(x.TICKS)))
            elif "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                label = "store: a unit recruited for the pair"
            elif "see_patient" in on:
                label = "bind 1: the patient's place to the comparator (learning on)"
            elif "see_agent" in on:
                label = "bind 2: the comparator to the agent's climb"
            elif "see_self" in on:
                label = "bind 3: the agent's place to the inhibition"
            elif "bind" in on:
                label = "the agent shown again (learning off)"
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(x.ROLES):
                label = "store: " + next(n for n in on if n in x.ROLES) + " " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            elif on == {"explore"}:
                label = "rest, exploring" + (", learn" if learning else "")
            else:
                label = "rest" + (", the wave spreads" if ms == x.l41.WAVE_MS else ", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        if hasattr(x, "pulses_of") and condition not in ("held by firing", "L45"):
            schedule = _pulsed(schedule, x.pulses_of(phases, t))
        units = range(x.UNITS)
        names = (["clear", "clear_prog", "explore", "origin", "goal", "start", *x.TICKS]
                 + [f"o{k}" for k in range(x.OBJECTS)]
                 + ["wipe", "store", "bind", "teach", "teach_self", "see_patient", "see_agent", "see_self"]
                 + [f"w{q}" for q in range(x.OBJECTS)] + [f"wu{q}" for q in range(x.OBJECTS)]
                 + [f"wx{j}" for j in units] + [f"wh{j}" for j in units] + [f"wk{j}_0" for j in units]
                 + [f"pu_{j}" for j in units] + [f"pu_fresh{j}" for j in units] + [f"guide_{j}" for j in units]
                 + [f"amp_{j}" for j in units if f"amp_{j}" in {p.name for p in circuit.populations}]
                 + [n for n in ("refresh_orig", "refresh_goal") if n in net.kinds]
                 + [f"lead_{r}" for r in range(x.STORED)] + [f"go_{r}" for r in range(x.STORED)]
                 + ["run", "found", "exhausted", "hit_sum", "hit_now"] + [f"pp_{q}" for q in range(x.TRIES)]
                 + [f"orig_{k}" for k in range(x.OBJECTS)] + [f"goal_{k}" for k in range(x.OBJECTS)]
                 + ["relation", "ask_pa", "take", "copy_agent", "clear_agent"] + [f"rel_{r}" for r in range(x.STORED)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(x.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(x.OBJECTS)] + [f"res_{k}" for k in range(x.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms, track=fact_track(bench, x), every=1e9)  # read per phase
        data["fact_graph"] = fact_graph(bench, x, facts, shown, data)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told, starts = [], [ph["start"] for ph in data["phases"] if ph["label"].startswith("start the search")]
        per_try = 2650  # a try's phases, in ms (L39's cycle)
        for n, s in zip(asked, starts):
            a, cc, programs = questions[n]
            t1 = s + 250 + x.TRIES * per_try + since
            found = max(bench.rate("found", t, t + 100) for t in np.arange(s + since, t1, 100))
            rates = [bench.rate(f"pp_{q}", t1 - 100, t1) for q in range(x.TRIES - 1)]
            name = lambda p: "r{}r{}".format(*x.PROGRAMS[p])
            place = int(np.argmax(rates)) if found > 20 and max(rates) > 5 else None
            got = "none" if place is None else "the guided try" if place == 0 else name(place - 1)
            want = ", ".join(name(p) for p in sorted(programs)) or "none"
            told.append(f"o{a} ... o{cc}? (wanted {want}): {got}")
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), stored while "
                  "exploring, each on a unit recruited for it (pu, L36's pools). While the pair is bound, the unit's "
                  "fresh latch teaches, in three times, its comparator (wx) from the patient's place (w), the "
                  "comparator onto the agent's climb (wu), and its inhibition (wh) from the agent's place. Then the "
                  "network asked how A is related to C through some B: C as the goal starts a wave backward; a "
                  "comparator fires where its patient's place is lit and its agent's not yet, and sets its unit's "
                  "pointer (wk). The first try excites the units pointed at (guide), the unit of the agent held "
                  "writes its relation (lead, go); if it doesn't reach C, the pointer pp steps through L39's four "
                  "programs. Found: " + "; ".join(told))
        if condition == "no teacher":
            expect += "; the lesion: no teacher, so the wave learns nothing and the guided try writes no relation"
        elif condition == "held step":
            expect += ("; each step of the guided try is held to its own agent: T_clear_agent empties the latches go, "
                       "and the first step's relation is emptied before B is copied")
        elif condition == "relation held":
            expect += ("; the lesion: the first step's relation is held when B is copied, and B's unit for it, "
                       "though not pointed at, can write it again")
        elif condition == "held registers":
            expect += ("; L43's guided steps, and two registers held through the search: T_clear_agent empties the "
                       "patient's role before each step, and the origin and goal registers hold A and C more strongly "
                       "(self-excitation 0.7)")
        elif condition == "patient held":
            expect += ("; the lesion: the patient's role is emptied at each question only, and B, let through at "
                       "each take, can stay in it while it is the agent")
        elif condition == "amplified":
            expect += ("; L44's circuit, and each unit of the patients' pool relayed back onto itself (amp) while "
                       "the patient is asked (ask_pa), in the programs: the guided try's pointer (pp_0) shuts the loop, "
                       "which has its own through guide")
        elif condition == "not amplified":
            expect += "; the lesion: no loop, the unit fires from its pair alone in the programs, as in L44"
        title, group = x.VIEW
        out.append({"name": title + ("" if condition == conditions[0] else f", {condition} (lesion)"),
                    "group": group, "summary": circuit.summary(),
                    "inputs": names[:14 + len(x.TICKS) + x.OBJECTS], "expect": expect, **data})
    return out


# the scenes of later circuits: name, experiment, module, its condition and lesion
scene(40, gpu=True, name="recruited_search")(partial(  # L39's search on facts bound by recruited units
    scenario_path_search, module="l40_lif_recruited_search", conditions=("recruited", "no commitment")))
for _name, _experiment_number, _module, _conditions in (
        # L41's ordered search on recruited units, each unit taught its comparator, climb and inhibition
        ("recruited_wave", 42, "l42_lif_recruited_wave", ("recruited wave", "no teacher")),
        # each step of the guided try held to its own agent; the lesion holds the relation
        ("held_step", 43, "l43_lif_held_step", ("held step", "relation held")),
        # the patient emptied at each step and the origin and goal held; the lesion holds the patient
        ("held_registers", 44, "l44_lif_held_registers", ("held registers", "patient held")),
        # each step's unit relayed back onto itself while its question is on; the lesion cuts the loop
        ("amplified_steps", 45, "l45_lif_amplified_steps", ("amplified", "not amplified"))):
    scene(_experiment_number, gpu=True, name=_name)(partial(_wave_scenes, module=_module, conditions=_conditions))
