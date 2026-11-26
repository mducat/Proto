"""The layer over circuits of motifs (`proto.lif.net`): what it writes, and that L32's circuit written with it
is the one written by hand before (the same populations and projections in the same order, so the same
synapses drawn; only the names of the wiring's projections differ)."""

import dataclasses
import hashlib
import sys
from pathlib import Path

from proto.lif.config import LIFConfig
from proto.lif.net import Net

# L32's circuits as written by hand (commit 884633b), projections' names left out
L32 = {"program": "63a5d287800b0582", "pointer stuck": "67989f4c3ba42298", "no pointer": "1354287c8fd93108",
       "no halt": "73df1772cd4f4d45"}


# L30's, the same way (commit 869ba99)
L30 = {"relations": "65dbf94affcf0a40", "relation ignored": "f192d2605ee3c0aa", "additive": "7b6e82d03697d03a",
       "no relation register": "c5266ec8afd968a5"}
# L31's, the same way (commit a8548c4)
L31 = {"chains": "42963af1159db147", "relation kept": "42963af1159db147", "relation ignored": "dabac29bcfe35330",
       "no result": "eb429f2b505046dd"}


def fingerprint(circuit) -> str:
    populations = [dataclasses.astuple(p) for p in circuit.populations]
    projections = [dataclasses.astuple(dataclasses.replace(p, name="")) for p in circuit.projections]
    return hashlib.sha256(repr((populations, projections)).encode()).hexdigest()[:16]


def test_l30_to_l32_are_the_circuits_written_by_hand():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l30_lif_relations as l30
    import l31_lif_cross_chains as l31
    import l32_lif_program as l32

    for experiment, prints in ((l30, L30), (l31, L31), (l32, L32)):
        for condition, want in prints.items():
            _, circuit = experiment.build(condition)
            assert fingerprint(circuit) == want, (experiment.__name__, condition)


def test_wiring_comes_after_the_motifs_and_holds_plain_names():
    net = Net(LIFConfig())
    with net.part("inputs"):
        a, b = net.source("a"), net.source("b")
    with net.part("gate"):
        g = net.gate("g", a, by=b, w_relay=10.0, w_hold=20.0)
        link = g.excites(a, 5.0)
        net.population("x").inhibits(g, 3.0)
    circuit = net.circuit()
    names = [p.name for p in circuit.projections]
    assert names[-2:] == [link, "x_inhibits_g"]  # the wiring last, in its own order
    assert names.index("g_held") < names.index(link)
    assert [p.name for p in circuit.populations] == ["a", "b", "g", "g_hold", "x"]
    wire = circuit.projections[-2]
    assert (wire.source, wire.target, wire.weight) == ("g", "a", 5.0)
    assert all(type(v) is str for p in circuit.projections for v in (p.source, p.target))
    assert "gate g = a while b" in net.describe() and "x (population) -| g (gate)  3 mV" in net.describe()


def test_names_shadow_nothing():
    net = Net(LIFConfig())
    cue = net.sources("clear", "copy", "items", "o1")
    assert (cue.clear, cue.copy, cue.items, cue["o1"]) == ("clear", "copy", "items", "o1")
    assert all(isinstance(p, str) for p in (cue.clear, cue.copy)) and list(cue) == ["clear", "copy", "items", "o1"]


def test_a_lesion_removes_what_it_declares_and_only_for_its_condition():
    net = Net(LIFConfig())
    a = net.source("a")
    latch = net.latch("m", set=a, reset="r", w_recurrent=0.6, w_ei=4.0, w_ie=8.0)
    net.source("r")
    link = a.excites("r", 2.0)
    net.lesion("cut", latch.set_link, link)
    whole, cut = net.circuit(), net.circuit("cut")
    assert {p.name for p in whole.projections} - {p.name for p in cut.projections} == {"m_set", link}
    assert net.circuit("another") == whole


def test_every_population_has_a_kind_its_motif_gives():
    net = Net(LIFConfig())
    cue, ask = net.sources("cue", "ask")
    net.source("clear")
    reg = net.role_register("reg", [net.source("x"), net.source("y")], [cue], [ask], "clear")
    gate = net.gate("g", reg.answer[0], by=ask)
    target = net.source("t")
    gate.excites(target, 5.0)
    kinds = net.kinds
    assert kinds["reg_0_1"] == "register item" and kinds["reg_ans_0"] == "register answer"
    assert kinds["reg_0_w1"] == "register write gate" and kinds["reg_0_r0_hold"] == "gate's hold"
    assert kinds["reg_0_inh"] == kinds["reg_ans_inh"] == "competition"
    assert (kinds["g"], kinds["g_hold"], kinds["cue"]) == ("gate", "gate's hold", "input")
    assert target.kind == "input, driven from inside"  # an input the wiring drives
    assert "?" not in kinds.values() and set(kinds) == {p.name for p in net.circuit().populations}
    assert "g (gate) -> t (input, driven from inside)  5 mV" in net.describe()


def test_l32_every_population_typed():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l32_lif_program as l32

    _, net = l32.net_of("program")
    assert "?" not in net.kinds.values()
    assert net["ptr_t0_0"].kind == "transition gate" and net["take"].kind == "input, driven from inside"
    assert net["res_0"].kind == "register item" and net["cp1_3"].kind == "gate"  # L31's, kept by extend
    assert net["pcj_1_4"].kind == "conjunction unit" and net["pa_2"].kind == "association item"  # L30's
    assert "written by hand" not in net.kinds.values()
    assert "the copies: the result written into a role, the other role cleared" in net.parts


def test_the_graph_counts_every_projection_once():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l32_lif_program as l32

    _, net = l32.net_of("program")
    graph, circuit = net.graph(), net.circuit()
    counted = [name for node in graph["nodes"] for name in node["internal"]]
    counted += [name for link in graph["links"] for name in link["projections"]]
    assert sorted(counted) == sorted(p.name for p in circuit.projections)
    pops = [pop for node in graph["nodes"] for pop in node["pops"]]
    assert sorted(pops) == sorted(p.name for p in circuit.populations)  # each population in one node
    by_name = {node["name"]: node for node in graph["nodes"]}
    assert by_name["give_3"]["group"] == "give_#" and by_name["T_ask"]["group"] is None
    assert set(graph["lesions"]) == {"no pointer", "no halt"}


def test_inside_a_node_every_projection_has_its_ends_and_each_hold_its_gate():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l32_lif_program as l32

    _, net = l32.net_of("program")
    graph = net.graph()
    projections = {p.name: p for p in net.circuit().projections}
    for node in graph["nodes"]:
        assert [x["name"] for x in node["inner"]] == node["internal"]
        for x in node["inner"]:
            p = projections[x["name"]]
            assert (x["source"], x["target"]) == (p.source, p.target) and {x["source"], x["target"]} <= set(node["pops"])
        holds = [pop for pop in node["pops"] if net.kinds[pop] == "gate's hold"]
        assert sorted(node["holds"]) == sorted(holds)  # every hold, with the gate it holds
        assert all(gate == hold[: -len("_hold")] for hold, gate in node["holds"].items())
    for link in graph["links"]:
        assert [list((projections[n].source, projections[n].target)) for n in link["projections"]] == link["ends"]


def test_l33_clock_in_l32s_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l32_lif_program as l32
    import l33_lif_clock as l33

    _, net = l33.net_of("clock")
    assert "?" not in net.kinds.values()
    assert net["clk_3"].kind == "clock phase" and net["clk_3_inh"].kind == "clock phase's inhibition"
    assert net["t_ask"].kind == "population" and net["T_ask"].kind == "gate"  # a pulse, no longer an input
    assert "t_ask" not in [p for p in net.kinds if net.kinds[p] == "input"]
    # L32's circuit apart from the clock: the same populations once the pulses' inputs are taken out
    l32_pops = {p.name for p in l32.build("program")[1].populations}
    l33_pops = {p.name for p in net.circuit().populations}
    assert l32_pops - l33_pops == set() and all(p.startswith(("clk_", "t_")) for p in l33_pops - l32_pops)
    circuit = net.circuit("clock")
    assert len(net.circuit("open ring").projections) == len(circuit.projections) - 1
    assert {p.name for p in circuit.projections} - {p.name for p in net.circuit("no carry-on").projections} ==         {f"clk_{k}_forward" for k in range(len(l33.PHASES))}


def test_l34_pools_in_l30s_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l34_lif_recruited as l34

    _, net = l34.net_of("recruited")
    assert "?" not in net.kinds.values()
    assert net["pp_3"].kind == "pool unit" and net["pp_c3"].kind == "candidate" and net["pp_new"].kind == "residual"
    assert net["pp_fresh3"].kind == net["ap_com3"].kind == "latch"
    circuit = net.circuit("recruited")
    gone = {p.name for p in circuit.projections} - {p.name for p in net.circuit("no commitment").projections}
    assert gone == {f"{pool}_com{j}_holds_{pool}_c{j}" for pool in ("pp", "ap") for j in range(l34.PAIRS)}
    small = l34.net_of("small pool")[1].circuit("small pool")
    assert "pp_11" in {p.name for p in small.populations} and "pp_12" not in {p.name for p in small.populations}
    assert "pcj_3_6" in {p.name for p in l34.build("conjunctions")[1].populations}


def test_l35_l32s_circuit_with_recruited_units():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l32_lif_program as l32
    import l35_lif_recruited_chains as l35

    _, net = l35.net_of("recruited")
    assert "?" not in net.kinds.values()
    pops = {p.name for p in net.circuit("recruited").populations}
    assert {"pp_0", "ap_11", "store", "wipe", "ptr_0", "run"} <= pops and "pcj_0_0" not in pops
    gone = {p.name for p in net.circuit("recruited").projections} - {p.name for p in net.circuit("no commitment").projections}
    assert gone == {f"{pool}_com{j}_holds_{pool}_c{j}" for pool in ("pp", "ap") for j in range(l35.UNITS)}
    # the reference: L32's circuit, its conjunctions and the two inputs that cue nothing
    assert {p.name for p in l35.build("conjunctions")[1].populations} == \
        {p.name for p in l32.build("program")[1].populations} | {"store", "wipe"}


def test_l36_commitment_gated_by_bind():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l35_lif_recruited_chains as l35
    import l36_lif_bound_commitment as l36

    _, net = l36.net_of("bound")
    assert "?" not in net.kinds.values()
    assert net["pp_k0"].kind == "gate" and net["pp_k0_hold"].kind == "gate's hold" and net["bind"].kind == "input"
    bound = {p.name for p in l36.build("bound")[1].populations}
    storing = {p.name for p in l36.build("storing")[1].populations}
    assert storing == {p.name for p in l35.build("recruited")[1].populations}  # L35's circuit
    assert bound - storing == {"bind"} | {f"{pool}_k{j}{x}" for pool in ("pp", "ap") for j in range(l35.UNITS)
                                          for x in ("", "_hold")}
    assert sum(1 for ev in l36.schedule(("bound", 0))[0] if ev[1] == "bind") == 2 * 12  # on and off per fact


def test_l37_known_detector_and_facts_stored_twice():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l37_lif_repeated_facts as l37

    _, net = l37.net_of("twice")
    assert "?" not in net.kinds.values() and net["pp_known"].kind == "detector"
    assert "pp_17" in {p.name for p in l37.build("twice")[1].populations}  # 18 units by pool
    circuit = l37.build("twice")[1]
    gone = {p.name for p in circuit.projections} - {p.name for p in l37.build("no residual")[1].projections}
    assert gone == {f"{pool}_{j}_matches" for pool in ("pp", "ap") for j in range(l37.UNITS)}
    stores = lambda c: sum(1 for ev in l37.schedule((c, 0))[0] if ev[1] == "store" and ev[2])
    assert stores("twice") == 2 * stores("once") == 2 * 12


def test_l38_relation_search_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l38_lif_relation_search as l38

    _, net = l38.net_of("search")
    assert "?" not in net.kinds.values()
    pops = {p.name for p in l38.build("search")[1].populations}
    assert {"goal_0", "rp_3", "found", "exhausted", "hit_sum", "T_rel", "t_rel_r2"} <= pops
    search = {p.name for p in l38.build("search")[1].projections}
    assert search - {p.name for p in l38.build("no goal")[1].projections} == {f"hit_{k}_held" for k in range(l38.OBJECTS)}
    assert len(search - {p.name for p in l38.build("no hit")[1].projections}) == l38.OBJECTS
    facts, phases, questions = l38.phases_of(0)
    assert len(questions) == 18 and sum(q[2] is None for q in questions) == 6
    assert len([r for *_, r in phases if r and r[0] == "end"]) == 18


def test_l39_path_search_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l39_lif_path_search as l39

    _, net = l39.net_of("search")
    assert "?" not in net.kinds.values()
    pops = {p.name for p in l39.build("search")[1].populations}
    assert {"orig_0", "goal_0", "pp_4", "found", "exhausted", "hit_now", "restore_3", "rel2_p3"} <= pops
    search = {p.name for p in l39.build("search")[1].projections}
    assert len(search - {p.name for p in l39.build("no copy")[1].projections}) == 1
    facts, phases, questions = l39.phases_of(0)
    step = {(r, a): b for r, a, b in facts}
    for a, c, programs in questions:  # every program listed reaches C; none reaches an unlinked C
        assert all(step[(l39.PROGRAMS[p][1], step[(l39.PROGRAMS[p][0], a)])] == c for p in programs)
        assert programs or all(step[(s, step[(f, a)])] != c for f, s in l39.PROGRAMS)


def test_l40_l39s_search_on_recruited_units():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l39_lif_path_search as l39
    import l40_lif_recruited_search as l40

    _, net = l40.net_of("recruited")
    assert "?" not in net.kinds.values()
    pops = {p.name for p in l40.build("recruited")[1].populations}
    assert {"pu_0", "au_11", "pu_k3", "pp_4", "found", "store", "bind", "wipe"} <= pops and "pcj_0_0" not in pops
    conj = {p.name for p in l40.build("conjunctions")[1].populations}
    assert conj == {p.name for p in l39.build("search")[1].populations} | {"store", "wipe", "bind"}
    events = l40.schedule(("recruited", 0))[0]
    assert sum(1 for ev in events if ev[1] == "bind" and ev[2]) == 12


def test_l41_ordered_search_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l39_lif_path_search as l39
    import l41_lif_ordered_search as l41

    _, net = l41.net_of("ordered")
    assert "?" not in net.kinds.values()
    pops = {p.name for p in l41.build("ordered")[1].populations}
    assert {"w0", "wx5_1", "wk3_0", "guide_2_1", "lead_0", "go_1", "seen_4", "pp_5", "explore", "found"} <= pops
    ordered = {p.name for p in l41.build("ordered")[1].projections}
    for lesion in ("no teacher", "no own-place inhibition"):  # a projection per pair (object, relation)
        assert len(ordered - {p.name for p in l41.build(lesion)[1].projections}) == l41.OBJECTS * l41.STORED
    facts, phases, questions = l41.phases_of(0)  # L39's draws: the same facts and questions
    assert (facts, questions) == l39.phases_of(0)[::2]
    assert all("explore" in on for on, ms, learn, read in phases[:8 * len(facts)])


def test_l42_recruited_wave_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l41_lif_ordered_search as l41
    import l42_lif_recruited_wave as l42

    _, net = l42.net_of("recruited wave")
    assert "?" not in net.kinds.values()
    pops = {p.name for p in l42.build("recruited wave")[1].populations}
    assert {"w0", "wu3", "wx5", "wh2", "wk4_0", "pu_fresh1", "pointed_3", "guide_6", "lead_t1", "go_0",
            "seen_s4", "pp_5", "found"} <= pops
    full = {p.name for p in l42.build("recruited wave")[1].projections}
    for lesion, cut in (("no teacher", l42.UNITS), ("no climb", l42.OBJECTS), ("no inhibition", l42.UNITS)):
        assert len(full - {p.name for p in l42.build(lesion)[1].projections}) == cut
    facts, phases, questions = l42.phases_of(0)  # L41's draws: the same facts and questions
    assert (facts, questions) == l41.phases_of(0)[::2]
    times = [on for on, ms, learn, read in phases if "bind" in on]
    assert len(times) == 4 * len(facts)  # the three times, and the agent shown again before the second
    assert all("explore" in on for on in times)


def test_l43_held_step_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l42_lif_recruited_wave as l42
    import l43_lif_held_step as l43

    _, net = l43.net_of("held step")
    assert "?" not in net.kinds.values()
    base = {p.name for p in l42.build("recruited wave")[1].projections}
    full = {p.name for p in l43.build("held step")[1].projections}
    assert base - full == {f"T_copy_inhibits_lead_on_{r}" for r in range(l42.STORED)}  # taken while B is copied
    assert {"cut_rel_t_copy_1", "T_clear_agent_inhibits_go_0"} <= full - base
    for lesion, cut in (("relation held", 2 * l42.STORED), ("no teacher", l42.UNITS)):
        assert len(full - {p.name for p in l43.build(lesion)[1].projections}) == cut
    assert l43.phases_of(0) == l42.phases_of(0)  # L42's facts, storage and questions


def test_l44_held_registers_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l43_lif_held_step as l43
    import l44_lif_held_registers as l44

    _, net = l44.net_of("held registers")
    assert "?" not in net.kinds.values()

    def weights(condition, x=l44):
        return {p.name: p.weight for p in x.build(condition)[1].projections}
    base, full = weights("held step", l43), weights("held registers")
    assert set(full) - set(base) == {"T_clear_agent_excites_clear_patient"}  # the patient emptied at each step
    changed = {name for name in base if full[name] != base[name]}
    assert changed == {f"{r}_{k}_self" for r in ("orig", "goal") for k in range(l44.OBJECTS)}  # both held
    assert set(full) - set(weights("patient held")) == {"T_clear_agent_excites_clear_patient"}
    before = weights("registers as before")
    assert all(before[name] == base[name] for name in base)
    assert len(set(full) - set(weights("no teacher"))) == l44.UNITS
    assert l44.phases_of(0) == l43.phases_of(0)


def test_l45_amplified_steps_circuit():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l44_lif_held_registers as l44
    import l45_lif_amplified_steps as l45

    _, net = l45.net_of("amplified")
    assert "?" not in net.kinds.values()

    def weights(condition, x=l45):
        return {p.name: p.weight for p in x.build(condition)[1].projections}
    base, full = weights("held registers", l44), weights("amplified")
    assert set(base) <= set(full) and all(full[name] == base[name] for name in base)  # L44's, unchanged
    loops = {f"amp_{j}_excites_pu_{j}" for j in range(l45.UNITS)}
    assert loops <= set(full) - set(base)
    assert set(full) - set(weights("not amplified")) == loops  # the lesion takes the loop only
    untaught = set(full) - set(weights("no teacher"))
    assert len(untaught) == l45.UNITS and not untaught & loops
    assert set(full) - set(weights("neither")) == untaught | loops  # both lesions
    assert all(f"pp_0_inhibits_amp_{j}" in full for j in range(l45.UNITS))  # shut in the guided try
    assert l45.phases_of(0) == l44.phases_of(0)


def test_l46_tasks_draw_the_circuit_from_their_sizes():
    """Each task in a process of its own (L30's sizes are read when its module is imported): its facts, units and
    programs grow with it, and "as tuned" is L45's task."""
    import json
    import os
    import subprocess

    probe = ("import sys; sys.path.insert(0, 'experiments/lif'); import json, l46_lif_generalization as x; "
             "facts, _, questions = x.l45.phases_of(100); circuit = x.build('amplified')[1]; "
             "print(json.dumps([len(facts), x.l45.UNITS, len(x.l45.l44.l43.PROGRAMS), "
             "len({a for _, a, _ in facts}), len(circuit.populations), any(not q[2] for q in questions)]))")
    root = Path(__file__).parents[1]
    sizes = {}
    for task in ("as tuned", "more objects", "more relations"):
        done = subprocess.run([sys.executable, "-c", probe], cwd=root, capture_output=True, text=True,
                              env=os.environ | {"L46_TASK": task}, check=True)
        sizes[task] = json.loads(done.stdout.strip().splitlines()[-1])
    assert sizes["as tuned"][:4] == [12, 12, 4, 6]
    assert sizes["more objects"][:4] == [18, 18, 4, 9]
    assert sizes["more relations"][:4] == [18, 18, 9, 6] and not sizes["more relations"][5]
    assert sizes["as tuned"][4] < min(sizes["more objects"][4], sizes["more relations"][4])


def test_l47_margins_scale_one_setting_and_put_it_back():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l45_lif_amplified_steps as l45
    import l47_lif_margins as l47

    def weights(x, condition):
        return {p.name: p.weight for p in x.build(condition)[1].projections}
    base = weights(l45, "amplified")
    assert weights(l47, l47.BASE) == base
    for name in l47.SETTINGS:
        before = l47.get(name)
        changed = {n for n, w in weights(l47, f"{name} x1.2").items() if w != base[n]}
        assert changed, name  # each setting reaches the circuit
        assert l47.get(name) == before  # and is put back
    assert weights(l47, l47.BASE) == base


def test_l48_writes_two_items_over_each_other_and_scales_one_setting():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l48_lif_pulsed_register as l48

    events, end, info = l48.schedule(("facilitating", 101))
    a, b = info["a"], info["b"]
    assert a != b
    pulses = [t for t, name, on in events if name == "pulse" and on]
    assert len(pulses) == l48.HOLD_A + l48.HOLD_B + l48.AFTER
    write_b = next(t for t, name, on in events if name == f"cue_{b}" and on)
    assert info["phases"]["A"][-1] < write_b < info["phases"]["B"][0]
    assert info["phases"]["gap"][0] - info["phases"]["B"][-1] == l48.PERIOD * (l48.GAP + 1)

    def weights(condition):
        return {p.name: p.weight for p in l48.build(condition)[1].projections}
    base, scaled = weights("facilitating"), weights("facilitating w_self x1.25")
    assert {n for n in base if base[n] != scaled[n]} == {f"r_{k}_self" for k in range(l48.ITEMS)}
    assert "r_0_pulsed" not in weights("self-excitation") and "r_0_pulsed" in weights("self-excitation pulsed")
    lesion = {p.name: p.model for p in l48.build("no facilitation")[1].projections}
    assert "dz/dt" not in lesion["r_0_self"] and "dz/dt" in {p.name: p.model for p in
                                                             l48.build("facilitating")[1].projections}["r_0_self"]


def test_l49_holds_the_origin_and_goal_in_pulsed_registers_written_long_and_read_by_their_ticks():
    sys.path.insert(0, str(Path(__file__).parents[1] / "experiments" / "lif"))
    import l45_lif_amplified_steps as l45
    import l49_lif_pulsed_registers as l49

    _, phases, _ = l49.phases_of(0)
    assert all(ms == l49.WRITE for on, ms, _, _ in phases if on & {"origin", "goal"})
    pulsed = {cond: l49.schedule((cond, 0))[0] for cond in ("pulsed", "held by firing")}
    t, writes = 0.0, []
    for on, ms, _, _ in phases:
        if on & {"origin", "goal"}:  # the goal unpulsed while either register is written
            writes.append((t, t + ms))
        t += ms
    refresh = [t for t, name, on in pulsed["pulsed"] if name == "refresh_goal" and on]
    assert refresh and all((b - a) % l49.PERIOD == 0 for a, b in zip(refresh, refresh[1:]))
    assert not any(t0 < t + l49.PULSE and t < t1 for t in refresh for t0, t1 in writes)  # none while written
    assert any(t0 < t < t1 for t, name, on in pulsed["pulsed"] if name == "refresh_orig" for t0, t1 in writes)
    assert l49.PULSED["facilitate"] == (0.03, 1500.0, 60.0)  # resources back in 60 ms: a long read fires through
    lesion = {p.name: p for p in l49.build("no facilitation")[1].projections}
    assert "dz/dt" not in lesion["goal_0_self"].model  # the lesion only depresses
    assert not any(name.startswith("refresh") for _, name, _ in pulsed["held by firing"])
    names = {p.name: p for p in l49.build("pulsed")[1].projections}
    assert "goal_0_write" in names and "goal_w0_from_o0" in names  # written through its gate
    assert "T_restore_excites_orig_0" in names and "T_ask2_excites_goal_0" in names  # read by its ticks
    assert "dz/dt" in names["goal_0_self"].model
    assert "dz/dt" not in {p.name: p for p in l49.build("no facilitation")[1].projections}["goal_0_self"].model
    assert l49.build("held by firing")[1] == l45.build("amplified")[1]
