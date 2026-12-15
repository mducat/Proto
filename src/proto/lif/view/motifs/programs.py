"""L32 to L37: programs of chains run by the network, on its own clock, on facts bound by units recruited by use,
on units committed only while bound, on facts stored twice."""

from functools import partial

import numpy as np

from .common import _experiment, make_bench, packed_rates, record, scene
from .facts import binding_of


@scene(32)
def scenario_program(seed: int, bin_ms: float, gpu: bool = False, module: str = "l32_lif_program",
                     conditions: tuple = ("program", "no halt")) -> list[dict]:
    """L32: L30's facts, then programs of chains loaded once and run by the network on a clock that carries no
    content (the pointer, the program's buses, the commands they drive, the halt); and the same without the halt.
    With `module` "l35_lif_recruited_chains", L35's: the same programs on facts bound by units recruited by use."""
    x = _experiment(module)  # the experiment run: L32, or L35 (L32's circuit with recruited units)
    e = x.l32 if hasattr(x, "l32") else x
    e30 = e.l30
    shown = [("one step", 0), ("there and back", 1), ("alternating 3", 2), ("dead end", 3)]
    op_name = ("patient of", "agent of")
    out = []
    for condition in conditions:
        facts, phases, asked = x.phases_of(seed, pick=shown)
        c, net = x.net_of(condition)  # written with proto.lif.net: every population has a kind
        circuit = net.circuit(condition)
        pools = "pp_0" in {p.name for p in circuit.populations}  # L35's recruited units, not L30's conjunctions
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning, n_fact = [], False, 0
        for on, ms, learn, read in phases:  # the experiment's phases, labelled
            learning = learning if learn is None else learn
            if "s0" in on or any(f"s{k}" in on for k in range(e.SLOTS)):
                k = next(k for k in range(e.SLOTS) if f"s{k}" in on)
                op = next(o for o in range(2) if f"op{o}" in on)
                r = next(r for r in range(e.RELATIONS) if f"pr{r}" in on)
                label = f"load slot {k}: {op_name[op]} under r{r}"
            elif "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                label = "recruit"
            elif "given" in on:
                label = "given " + next(n for n in on if n.startswith("o"))
            elif "start" in on:
                label = "start (pointer on slot 0)"
            elif "clear_prog" in on:
                label = "clear, a new chain"
            elif on & set(e.TICKS):
                label = " + ".join(sorted(n[2:] for n in on & set(e.TICKS)))
                if "t_take" in on:
                    label = "ask? take"
                elif on == {"t_ask"}:
                    label = "ask"
            elif "relation" in on and not on & set(e.TICKS):
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = f"store: {role} " + next(n for n in on if n.startswith("o")) + (", learn" if learning else "")
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            inputs = {name: 25.0 for name in on} | ({"learning": True} if learning else {})
            schedule.append((label, inputs, ms))
        names = (["clear", "clear_prog", "start", "given", *[f"s{k}" for k in range(e.SLOTS)], "op0", "op1",
                  *[f"pr{r}" for r in range(e.RELATIONS)], *e.TICKS, "agent", "patient"]
                 + [f"o{k}" for k in range(e.OBJECTS)]
                 + ["run", "halt", "halt_dead", "halt_end"] + [f"ptr_{q}" for q in range(e.SLOTS + 1)]
                 + ["pop_ans_0", "pop_ans_1"] + [f"prl_ans_{r}" for r in range(e.RELATIONS)]
                 + ["ask_pa", "ask_ag", "take", "clear_res", "copy_agent", "copy_patient", "clear_rel", "relation",
                    *[f"r{r}" for r in range(e.RELATIONS)]]
                 + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + ([f"{pool}_{j}" for pool in ("pp", "ap") for j in range(x.UNITS)] if pools else
                    [f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.RELATIONS) for k in range(e.OBJECTS)])
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        if not pools:  # the binding card draws L30's conjunctions
            data["binding"] = binding_of(bench, e30, facts)
            data["hide"] = [n for n in names if n.startswith(("acj_", "pcj_"))]
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition  # the blueprint card
        told, takes = [], [ph for ph in data["phases"] if ph["label"] == "ask? take"]
        for n, (name, start) in enumerate(asked):
            expected, _ = e.l31.expected_of(facts, e.PROGRAMS[name], start)
            got = []
            for ph in takes[n * e.CYCLES:(n + 1) * e.CYCLES]:
                t0, t1 = ph["end"] - 150, ph["end"]
                if max(bench.rate(ask, t0, t1) for ask in e.ASKS) <= 5:
                    got.append("-")
                    continue
                rates = [bench.rate(f"f_ans_{j}", t0, t1) for j in range(e.OBJECTS)]
                got.append(f"o{int(np.argmax(rates))}" if max(rates) > 5 else "nothing")
            want = ", ".join("nothing" if x is None else f"o{x}" for x in expected)
            told.append(f"{name} from o{start} (wanted {want}): " + ", ".join(got))
        expect = ("L30's twelve facts (" + ", ".join(f"r{r}: o{a} on o{b}" for r, a, b in facts) + "), then four "
                  "programs, each loaded once (a slot per step: its question and its relation), and run by the network "
                  "on four cycles of a clock that carries no content: the pointer (ptr) points at a slot, whose question "
                  "and relation (the buses pop_ans, prl_ans) drive the commands; the answer is kept (res) and copied "
                  "into the role the next question needs. The chain stops (halt shuts run) when no answer comes (the "
                  "dead end, at its step under r2) or when the slot pointed at is empty (the end). Per cycle, the answer "
                  "or - if nothing was asked: " + "; ".join(told))
        if pools:
            expect += (". The facts are bound by units recruited by use (L34's pools pp and ap): each pair takes the "
                       "first free unit when its fact is stored (recruit, then learning on)")
        if condition == "no halt":
            expect += ("; the lesion: no halt, so the dead end goes on from the object still held and answers its "
                       "third step")
        if condition == "no commitment":
            expect += "; the lesion: no commitment, so a unit taken is taken again"
        lesion = "" if condition in ("program", "recruited", "bound", "twice") else f", {condition} (lesion)"
        title, group = getattr(x, "VIEW", ("program on recruited units", "L35 recruited chains") if pools else
                               ("program in the network", "L32 program"))
        out.append({"name": title + lesion, "group": group, "summary": circuit.summary(),
                    "inputs": names[:14 + len(e.TICKS) + e.OBJECTS], "expect": expect, **data})
    return out


@scene(33, gpu=True)
def scenario_clock(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L33: L32's programs run on the network's own clock, a ring of phases (`phase_ring`) whose phases drive the
    pulses; and the same with the ring open (one cycle, then the clock stops). The run after `start` is shown as
    the phases the clock gave, read from its dominant phase."""
    e = _experiment("l33_lif_clock")
    shown = [("there and back", 1), ("alternating 3", 2), ("dead end", 3)]
    op_name = ("patient of", "agent of")
    out = []
    for condition in ("clock", "open ring"):
        facts, phases, asked = e.phases_of(seed, pick=shown)
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning = [], False
        for on, ms, learn, chain in phases:
            learning = learning if learn is None else learn
            if any(f"s{k}" in on for k in range(e.SLOTS)):
                k = next(k for k in range(e.SLOTS) if f"s{k}" in on)
                op = next(o for o in range(2) if f"op{o}" in on)
                r = next(r for r in range(e.l32.RELATIONS) if f"pr{r}" in on)
                label = f"load slot {k}: {op_name[op]} under r{r}"
            elif "given" in on:
                label = "given " + next(n for n in on if n.startswith("o"))
            elif "start" in on:
                label = "start (the clock, run, the pointer on slot 0)"
            elif "clear_prog" in on:
                label = "clear, a new chain"
            elif "relation" in on:
                label = "store: relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = f"store: {role} " + next(n for n in on if n.startswith("o")) + (", learn" if learning else "")
            elif "clear" in on:
                label = "clear"
            else:
                label = "the network runs" if chain is None and ms > 1000 else "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        ring = [f"clk_{k}" for k in range(len(e.PHASES))]
        names = (["clear", "clear_prog", "given", *[f"s{k}" for k in range(e.SLOTS)], "op0", "op1",
                  *[f"pr{r}" for r in range(e.l32.RELATIONS)], "start", "agent", "patient"]
                 + [f"o{k}" for k in range(e.OBJECTS)] + ring + list(e.DRIVES)
                 + ["run", "halt", "halt_dead", "halt_end"] + [f"ptr_{q}" for q in range(e.SLOTS + 1)]
                 + ["pop_ans_0", "pop_ans_1"] + [f"prl_ans_{r}" for r in range(e.l32.RELATIONS)]
                 + ["ask_pa", "ask_ag", "take", "clear_res", "copy_agent", "copy_patient", "clear_rel", "relation",
                    *[f"r{r}" for r in range(e.l32.RELATIONS)]]
                 + [f"rel_{r}" for r in range(e.l32.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + [f"{cj}_{r}_{k}" for cj in ("pcj", "acj") for r in range(e.l32.RELATIONS) for k in range(e.OBJECTS)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)] + [f"res_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["binding"] = binding_of(bench, e.l30, facts)
        data["hide"] = [n for n in names if n.startswith(("acj_", "pcj_"))]
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        # the network's run, cut into the phases its clock gave
        split, told = [], []
        for ph in data["phases"]:
            if ph["label"] != "the network runs":
                split.append(ph)
                continue
            t0, t1 = ph["start"] - 200 + since, ph["end"] + since  # from start, which sets the first phase
            seq, _ = e.cycles_of(bench, t0, t1)
            cursor = ph["start"]
            for k, a, b in seq:
                a, b = max(a - since, cursor), min(b - since, ph["end"])
                if b <= a:
                    continue
                if a > cursor:
                    split.append({"label": "clock: silent", "start": cursor, "end": a, "inputs": []})
                split.append({"label": f"clock: {e.LABELS[k].split(' ', 1)[1]}", "start": a, "end": b, "inputs": []})
                cursor = b
            if cursor < ph["end"]:
                split.append({"label": "clock: silent", "start": cursor, "end": ph["end"], "inputs": []})
        data["phases"] = split
        runs = [(ph["start"] + since, ph["start"] + since + e.RUN_MS) for ph in data["phases"]
                if ph["label"].startswith("start")]
        result = e.measure(bench, (facts, asked, runs))
        for name, start, expected, got, res, ok in result["trace"][1]:
            want = ", ".join("nothing" if x is None else f"o{x}" for x in expected)
            told.append(f"{name} from o{start} (wanted {want}): "
                        + ", ".join("-" if g == "-" else "nothing" if g is None else f"o{g}" for g in got))
        expect = ("L32's programs, run on the network's own clock: a ring of fourteen phases (clk_0 to clk_13: a rest, "
                  "copy, a rest, clear the relation, the relation, a rest, clear, a rest, ask, ask and take, a rest, "
                  "next, a rest, settle), each holding by its own self-excitation until its depressing synapses run "
                  "down, then handing over to the next; the pulses t_* are read from the phases. start sets the first "
                  "phase; clear_prog stops the ring. Per cycle, the answer or - if nothing was asked: " + "; ".join(told))
        if condition != "clock":
            expect += ("; the lesion: the ring is open (the last phase doesn't carry the first on), so the clock runs "
                       "one cycle and stops: only the first step is asked")
        out.append({"name": "program on the network's clock" + ("" if condition == "clock" else ", open ring (lesion)"),
                    "group": "L33 clock", "summary": circuit.summary(),
                    "inputs": names[:8 + e.SLOTS + e.l32.RELATIONS + e.OBJECTS], "expect": expect, **data})
    return out


@scene(34, gpu=True)
def scenario_recruited(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L34: L30's facts and then a third relation's, each pair (relation, object) taking a unit of a pool when it
    is first stored (`recruited_pool`), then eight questions; and the same with no commitment."""
    e = _experiment("l34_lif_recruited")
    out = []
    for condition in ("recruited", "no commitment"):
        facts, phases, questions = e.phases_of(seed)
        stored = 2 + 11 * len(facts)
        phases = phases[:stored + 8 * 8]  # the storing, then eight questions
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        schedule, learning, fact = [], False, 0
        for k, (on, ms, learn, read) in enumerate(phases):
            learning = learning if learn is None else learn
            if "wipe" in on:
                label = "wipe: the pools empty"
            elif "store" in on:
                r, a, b = facts[fact]
                label = f"recruit: r{r} o{a} on o{b}"
            elif learn is True:
                label = "bind (learning on)"
                fact += 1
            elif on & set(e.ASKS):
                label = f"ask {next(n for n in on if n in e.ASKS)}"
            elif "relation" in on:
                label = ("store" if k < stored else "ask") + ": relation " + next(n for n in on if n.startswith("r") and n != "relation")
            elif on & set(e.ROLES):
                role = next(n for n in on if n in e.ROLES)
                label = ("store: " if k < stored else "ask: ") + f"{role} " + next(n for n in on if n.startswith("o"))
            elif "clear" in on:
                label = "clear"
            else:
                label = "rest" + (", learn" if learning else "")
            schedule.append((label, {name: 25.0 for name in on} | ({"learning": True} if learning else {}), ms))
        units = e.UNITS.get(condition, e.PAIRS)
        names = (["clear", "wipe", "store", *e.ROLES, *e.ASKS, "relation"] + [f"o{k}" for k in range(e.OBJECTS)]
                 + [f"r{r}" for r in range(e.RELATIONS)] + [f"rel_{r}" for r in range(e.RELATIONS)]
                 + [f"f_{r}_{k}" for r in range(2) for k in range(e.OBJECTS)]
                 + ["pp_new", "ap_new"] + [f"{pool}_{j}" for pool in ("pp", "ap") for j in range(units)]
                 + [f"{pool}_com{j}" for pool in ("pp", "ap") for j in range(units)]
                 + [f"{layer}_{k}" for layer in ("pa", "ag") for k in range(e.OBJECTS)]
                 + [f"f_ans_{k}" for k in range(e.OBJECTS)])
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        told = []
        for ph, n in zip([ph for ph in data["phases"] if ph["label"].split(" ")[0] == "ask" and ph["label"].count(" ") == 1
                          and ph["label"].split(" ")[1] in e.ASKS], [read for *_, read in phases if read is not None]):
            r, given, role, want, _ = questions[n]
            rates = [bench.rate(f"f_ans_{k}", ph["end"] - 150 + since, ph["end"] + since) for k in range(e.OBJECTS)]
            got = f"o{int(np.argmax(rates))}" if max(rates) > 5 else "nothing"
            told.append(f"r{r} {e.ROLES[role]} o{given} (wanted {'nothing' if want is None else f'o{want}'}): {got}")
        expect = ("L30's twelve facts (r0, r1), then six of r2, each pair (relation, object) taking a unit of a pool "
                  "(pp for the agents, ap for the patients) when it is first stored: while store is on, the residual "
                  "(pp_new, ap_new) fires if no unit answers the pair, and recruits the first free unit, which is "
                  "committed (pp_com, ap_com) and, with learning on, binds to the pair; the associations learn from "
                  "the units. Then eight questions: " + "; ".join(told))
        if condition != "recruited":
            expect += "; the lesion: no commitment, so the first unit is recruited again for every pair"
        out.append({"name": "units recruited by use" + ("" if condition == "recruited" else ", no commitment (lesion)"),
                    "group": "L34 recruited", "summary": circuit.summary(),
                    "inputs": names[:6 + len(e.ASKS) + e.OBJECTS + e.RELATIONS], "expect": expect, **data})
    return out


# L32's scene on later circuits: name, experiment, module, its condition and lesion
for _name, _experiment_number, _module, _conditions in (
        ("recruited_chains", 35, "l35_lif_recruited_chains", ("recruited", "no commitment")),  # units recruited by use
        ("bound_commitment", 36, "l36_lif_bound_commitment", ("bound", "no commitment")),  # committed only while bound
        ("repeated_facts", 37, "l37_lif_repeated_facts", ("twice", "no residual"))):  # facts stored twice
    scene(_experiment_number, gpu=True, name=_name)(partial(scenario_program, module=_module, conditions=_conditions))
