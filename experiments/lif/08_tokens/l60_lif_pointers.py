"""Experiment L60: pointers instead of wires (§2, §9.7; roadmap item 7, `docs/design/replicated_modules.md`).

The links of L53 to L59 are wired: a latch, a setter and a handover gate per ordered pair of modules and relation, so
K² × R of each. Here each module holds, per relation, the identity of the next module as a code of B = log₂K bits (a
pair of latches per bit, one for 0 and one for 1), written when the next module is recruited; the step reads the
pointer of the current module onto an address bus, and the module whose identity matches the address is reached, as
binding by indirection (Kriete et al. 2013). The cost grows as K × R × log K.

  identity      module k's bits b (k >> b & 1), fixed; while recruited it drives a write bus (`wbus_b_v`)
  the pointer   `ptr_j_r_b_v`, a holding latch, set by the write bus relayed while `set_j_r` (the relation's cue
                relayed while `last_j`: the module written last, as in L54, gets a pointer to the one written now)
  last          L54's `last_j`, dropped when another module is recruited (`leave_j`, from every other recruitment)
  the read      `ptr_j_r_b_v` relayed while `ar_r_j` (L54's ask relayed while module j is matched) onto an address
                bus (`abus_b_v`)
  the address   module k reached (`res_in_k`) when each of its bits is on the address bus, and held off by the other
                value of each bit (a module differing by one bit is vetoed)
  the rest      L54's modules, recruitment, agent, answer; L55's current token and token step; L55's questions on
                L50's clock

Conditions:
  pointers   as above
  no veto    the address checked by excitation alone (no veto by a mismatching bit): the lesion of the address
  wires      L55's token step, its wired links (the reference)

Measures (L55's): one, two, three, four steps along X r1 A r2 B r3 A r2 C, and wrong. Functional markers only (§9.3,
§9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l60_lif_pointers.py
L60_SEEDS=tuning, L60_N, L60_ONLY, L60_TRACE, L60_GPU=n (8 is best). Probes: L60_WIRE.
"""

import os

from proto.experiments import on_path

on_path()
import l28_lif_facts as l28  # noqa: E402
import l55_lif_token_path as l55  # noqa: E402
from l53_lif_tokens import DETECT, GATE, HOLD, LATCH, REGISTER, WIRE as W53, WRITE, detector  # noqa: E402
from l54_lif_token_facts import HELD, MODULES, OBJECTS, RELATIONS, STEP  # noqa: E402

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS, LIFConfig  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402
from proto.lif.net import Net  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L60_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L60_N"])] if os.environ.get("L60_N") else SEEDS
BITS = (MODULES - 1).bit_length()
CONDITIONS = ("pointers", "no veto", "wires")
KEYS = l55.KEYS
WIRE = {"bus": 20.0,  # a recruited module onto its bits on the write bus
        "decode": 10.0,  # a bit on the address bus onto each module that has it
        "veto": 30.0,  # the other value of a bit onto each module that has this one
        "leave": 2.0,
        "ptr_set": 30.0,  # a pointer bit's write onto its latch
        "pair": 30.0,  # a pointer bit's value onto the other value's latch  # another module's recruitment onto `leave_j` (slow), as L54's setters drove it
        } | l28.settings("L60_WIRE")


def bit(k: int, b: int) -> int:
    return (k >> b) & 1


def net_of(condition: str):
    if condition == "wires":
        c, net = l55.net_of("token step")
        net.lesion(condition, *net.lesions("token step"))
        return c, net
    c = LIFConfig()
    net = Net(c)
    with net.part("inputs: objects and relations shown, the origin, the clock's ticks, a tonic drive"):
        tonic, prog = net.source("tonic"), net.source("clear_prog")
        obj = [net.source(f"obj_{i}") for i in range(OBJECTS)]
        rel = [net.source(f"rel_{r}") for r in range(RELATIONS)]
        orig = [net.source(f"orig_{i}") for i in range(OBJECTS)]
        ask = [net.source(f"ask_{r}") for r in range(RELATIONS)]
        clear_x, copy, clear_ans = net.source("clear_x"), net.source("copy"), net.source("clear_ans")
        in_on = detector(net, "in_on", obj, w=DETECT["input"])
        in_off = detector(net, "in_off", obj, tonic=tonic)

    with net.part("writing: L54's recruitment and modules"):
        taken = [net.latch(f"taken_{k}", set=net.population(f"taken_set_{k}"), reset=prog, **LATCH)
                 for k in range(MODULES)]
        free = [detector(net, f"free_{k}", [taken[k]], tonic=tonic) for k in range(MODULES)]
        rec = [net.gate(f"rec_{k}", in_on, by=free[k], **GATE) for k in range(MODULES)]
        for k in range(MODULES):
            for j in range(k):
                free[j].inhibits(rec[k], W53["veto"])
        modules = []
        for k in range(MODULES):
            gates = [net.gate(f"w{k}_{i}", obj[i], by=rec[k], **WRITE) for i in range(OBJECTS)]
            items = net.written_register(f"m{k}", gates, **(REGISTER | {"w_write": W53["write"]})).items
            for item in items:
                prog.inhibits(item, W53["prog"])
            modules.append(items)
            full = detector(net, f"full_{k}", items)
            net.gate(f"taken_by_{k}", full, by=in_off, **GATE).excites(f"taken_set_{k}", W53["want"] * 2)

    with net.part("the pointers: the identity of the module written now, kept by the one written last"):
        wbus = {(b, v): net.population(f"wbus_{b}_{v}") for b in range(BITS) for v in (0, 1)}
        for k in range(MODULES):
            for b in range(BITS):
                rec[k].excites(wbus[b, bit(k, b)], WIRE["bus"])
        last = [net.latch(f"last_{k}", set=rec[k], reset=prog, **LATCH) for k in range(MODULES)]
        ptr = {}
        for j in range(MODULES):
            leave = net.population(f"leave_{j}")
            for k in range(MODULES):
                if k != j:
                    rec[k].excites(leave, WIRE["leave"], slow=True)
            drop = net.gate(f"drop_{j}", in_off, by=leave, **GATE)
            drop.inhibits(last[j], W53["reset"])
            prog.inhibits(leave, W53["prog"])
            for r in range(RELATIONS):
                setter = net.gate(f"set_{j}_{r}", rel[r], by=last[j], **WRITE)
                rec[j].inhibits(setter, W53["veto"])  # not the module's own recruitment: no pointer to itself
                for b in range(BITS):
                    for v in (0, 1):
                        # the setter relayed while the bit is on the write bus: with the bus (260 Hz) as the source,
                        # every module's pointer gates leaked and their holding latches took the leak
                        write = net.gate(f"pw_{j}_{r}_{b}_{v}", setter, by=wbus[b, v], **(GATE | {"w_relay": 20.0}))
                        ptr[j, r, b, v] = net.latch(f"ptr_{j}_{r}_{b}_{v}", set=write, reset=prog,
                                                    **(HOLD | {"w_set": WIRE["ptr_set"]}))
                    # a bit's two values compete: the next recruitment's bits leaked into the pointer just written and
                    # set the other value too, which then vetoed every module at the read
                    ptr[j, r, b, 0].inhibits(ptr[j, r, b, 1], WIRE["pair"])
                    ptr[j, r, b, 1].inhibits(ptr[j, r, b, 0], WIRE["pair"])

    with net.part("the agent, the answer, the current token (L54's and L55's)"):
        x = net.written_register("x", orig, **(STEP | {"w_write": W53["write"]})).items
        ans = net.written_register("ans", [net.population(f"ans_in_{i}") for i in range(OBJECTS)],
                                   **(STEP | {"w_write": W53["want"]})).items
        res = net.written_register("res", [net.population(f"res_in_{k}") for k in range(MODULES)],
                                   **(STEP | {"w_write": W53["want"]})).items
        cur = net.written_register("cur", [net.population(f"cur_in_{k}") for k in range(MODULES)],
                                   **(STEP | {"w_write": W53["want"]})).items
        for i in range(OBJECTS):
            clear_x.inhibits(x[i], W53["prog"])
            clear_ans.inhibits(ans[i], W53["prog"])
            prog.inhibits(x[i], W53["prog"])
        match = [net.population(f"match_{k}") for k in range(MODULES)]
        for k in range(MODULES):
            clear_ans.inhibits(res[k], W53["prog"])
            clear_x.inhibits(cur[k], W53["prog"])
            prog.inhibits(cur[k], W53["prog"])
            net.gate(f"cur_copy_{k}", copy, by=res[k], **WRITE).excites(f"cur_in_{k}", W53["want"] * 2)
            cur[k].excites(match[k], W53["want"] * 2)
            for i in range(OBJECTS):
                net.gate(f"mx_{k}_{i}", modules[k][i], by=x[i], **HELD).excites(match[k], W53["want"])
                net.gate(f"read_{k}_{i}", modules[k][i], by=res[k], **HELD).excites(f"ans_in_{i}", W53["want"] * 2)

    with net.part("the step: the current module's pointer of the relation asked onto the address bus, decoded"):
        abus = {(b, v): net.population(f"abus_{b}_{v}") for b in range(BITS) for v in (0, 1)}
        for r in range(RELATIONS):
            for j in range(MODULES):
                ar = net.gate(f"ar_{r}_{j}", ask[r], by=match[j], **WRITE)
                for b in range(BITS):
                    for v in (0, 1):
                        net.gate(f"pr_{j}_{r}_{b}_{v}", ar, by=ptr[j, r, b, v], **HELD).excites(abus[b, v],
                                                                                            W53["want"] * 2)
        vetoes = []
        for k in range(MODULES):
            for b in range(BITS):
                abus[b, bit(k, b)].excites(f"res_in_{k}", WIRE["decode"])
                vetoes.append(abus[b, 1 - bit(k, b)].inhibits(f"res_in_{k}", WIRE["veto"]))
        if condition == "no veto":
            net.lesion(condition, *vetoes)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


EXPERIMENT = Experiment("L60", build, l55.schedule, l55.measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    from proto.lif.config import LIFConfig as _  # noqa: F401
    sizes = {cond: sum(p.size for p in build(cond)[1].populations) for cond in ("pointers", "wires")}
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), L55's path held by pointers of {BITS} bits ({sizes['pointers']} neurons) "
                    f"against wires ({sizes['wires']})", width=12)


if __name__ == "__main__":
    main()
