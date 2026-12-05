"""L62's circuit written as logic (`proto.lif.lang.compiler.logic`), not an experiment of its own: the same circuit as
`l62_lif_bound_links.net_of`, population for population and projection for projection in the same order (one
fingerprint, `tests/test_lang_logic.py`), written in the order of those `Net` calls.

    .venv\\Scripts\\python experiments/lif/08_tokens/l62_logic.py      # the equations, folded (`Logic.view`)
"""

from proto.experiments import on_path

on_path()
import l60_lif_pointers as l60  # noqa: E402
import l62_lif_bound_links as l62  # noqa: E402
from l53_lif_tokens import DETECT, GATE, HOLD, LATCH, WIRE as W53, WRITE  # noqa: E402
from l54_lif_token_facts import HELD, MODULES, RELATIONS, STEP  # noqa: E402
from l62_lif_bound_links import (CODES, ID_UNITS, IDS, OBJECTS, READ, SEL, TIGHT, UNITS, WIRE,  # noqa: E402
                                 perm)

from proto.lif.config import LIFConfig  # noqa: E402
from proto.lif.lang.compiler.logic import Logic, any_of, pair  # noqa: E402
from proto.lif.net import Net  # noqa: E402

VETO, WANT, PROG = W53["veto"], W53["want"] * 2, W53["prog"]
UNIT = HOLD | {"w_set": WIRE["unit_set"], "w_recurrent": WIRE["unit_rec"]}
STORE = HOLD | {"w_set": WIRE["store_set"], "w_recurrent": WIRE["store_rec"]}
ITEM = STEP | {"w_write": W53["want"]}


def net_of(condition: str):
    c = LIFConfig()
    net = Net(c)
    L = Logic(net, detect=DETECT)
    with L.part("inputs: objects and relations shown, the origin, the clock's ticks, a tonic drive"):
        tonic, prog = L.source("tonic"), L.source("clear_prog")
        L.tonic = tonic
        obj, rel = L.sources("obj", OBJECTS), L.sources("rel", RELATIONS)
        orig, ask = L.sources("orig", OBJECTS), L.sources("ask", RELATIONS)
        clear_x, copy, clear_ans = L.source("clear_x"), L.source("copy"), L.source("clear_ans")
        in_on = L.let("in_on", any_of(obj), w=DETECT["input"])
        in_off = L.let("in_off", ~any_of(obj))
        feat = L.relays("f", UNITS)
        L.encode(obj, CODES, feat, WIRE["feature"])

    with L.part("writing: recruitment, and modules of UNITS units holding a pattern"):
        taken_set = []
        taken = []
        for k in range(MODULES):
            taken_set.append(L.relay(f"taken_set_{k}"))
            taken.append(L.hold(f"taken_{k}", set=taken_set[k], reset=prog, **LATCH))
        free = [L.let(f"free_{k}", ~taken[k]) for k in range(MODULES)]
        # the first free module, while something is shown and not in the gap
        rec = [L.let(f"rec_{k}", in_on & free[k] & ~any_of(free[:k]) & ~in_off, veto=VETO, **GATE)
               for k in range(MODULES)]
        units = []
        for k in range(MODULES):
            mu = [L.hold(f"mu_{k}_{u}", set=L.let(f"w{k}_{u}", rec[k] & feat[u], **WRITE), reset=prog, **UNIT)
                  for u in range(UNITS)]
            for unit in mu:  # a silent latch held at 1.0 grew from its noise over seconds
                L.floor(unit, WIRE["floor"])
            units.append(mu)
            full = L.let(f"full_{k}", any_of(mu))
            L.drive(taken_set[k], L.let(f"taken_by_{k}", full & in_off, **GATE), WANT)

    with L.part("the links: one store per module, each link its target's identity permuted by the relation"):
        wbus = L.relays("wbus", ID_UNITS)
        L.encode(rec, IDS, wbus, WIRE["bus"])
        last = [L.hold(f"last_{k}", set=rec[k], reset=prog, **LATCH) for k in range(MODULES)]
        store = []
        for j in range(MODULES):
            leave = L.let(f"leave_{j}", any_of([rec[k] for k in range(MODULES) if k != j], slow=True),
                          w=l60.WIRE["leave"])
            L.until(last[j], in_off & leave, W53["reset"], name=f"drop_{j}", **GATE)
            L.until(leave, prog, PROG)
            st = [L.hold(f"st_{j}_{u}", set=L.relay(f"st_in_{j}_{u}"), reset=prog, **STORE) for u in range(ID_UNITS)]
            for s in st:
                L.floor(s, WIRE["floor"])
            store.append(st)
            st_in = [f"st_in_{j}_{u}" for u in range(ID_UNITS)]
            for r in range(RELATIONS):
                setter = L.let(f"set_{j}_{r}", rel[r] & last[j] & ~rec[j], veto=VETO, **WRITE)
                into = pair(st_in, perm(condition, r))  # the identity on the bus, permuted by the relation
                for u in range(ID_UNITS):
                    L.drive(into[u], L.let(f"sw_{j}_{r}_{u}", setter & wbus[u], **(GATE | {"w_relay": 20.0})), WANT)

    with L.part("the agent, the answer's units and its clean-up, the token reached and the current token"):
        x = []
        for u in range(UNITS):
            x.append(L.hold(f"x_{u}", set=L.relay(f"x_in_{u}"), reset=clear_x, **HOLD))
            L.until(x[u], prog, PROG)
        L.encode(orig, CODES, [f"x_in_{u}" for u in range(UNITS)], WIRE["feature"])
        res, res_in = L.register("res", MODULES, **ITEM)
        cur, cur_in = L.register("cur", MODULES, **ITEM)
        ans, ans_in = L.register("ans", OBJECTS, **ITEM)
        a = L.relays("a", UNITS)  # the answer's units
        for i in range(OBJECTS):
            L.until(ans[i], clear_ans, PROG)
        L.decode(a, CODES, ans_in, WIRE["answer"], WIRE["veto"])
        match = L.relays("match", MODULES)
        for k in range(MODULES):
            L.floor(match[k], WIRE["bias"])  # three coincidences fire it, fewer do not
            L.until(res[k], clear_ans, PROG)
            L.until(cur[k], clear_x, PROG)
            L.until(cur[k], prog, PROG)
            L.drive(cur_in[k], L.let(f"cur_copy_{k}", copy & res[k], **WRITE), WANT)
            L.drive(match[k], cur[k], WANT)
            for u in range(UNITS):
                L.drive(match[k], L.let(f"mx_{k}_{u}", x[u] & units[k][u], **TIGHT), WIRE["match"])
                L.drive(a[u], L.let(f"read_{k}_{u}", res[k] & units[k][u], **READ), WANT)

    with L.part("the step: the current module's store read through the relation's inverse permutation, decoded"):
        abus = L.relays("abus", ID_UNITS)
        chosen = L.wta("msel", match, **SEL)  # one module matched at a time
        for r in range(RELATIONS):
            for j in range(MODULES):
                ar = L.let(f"ar_{r}_{j}", ask[r] & chosen[j], **WRITE)
                held = pair(store[j], perm(condition, r))  # read back through the inverse permutation
                for u in range(ID_UNITS):
                    L.drive(abus[u], L.let(f"sr_{j}_{r}_{u}", ar & held[u], **HELD), WANT)
        vetoes = L.decode(abus, IDS, res_in, WIRE["decode"], WIRE["id_veto"])
        if condition == "no veto":
            net.lesion(condition, *vetoes)
    return c, net, L


def build(condition: str):
    c, net, _ = net_of(condition)
    return c, net.circuit(condition)


if __name__ == "__main__":
    import sys

    L = net_of(l62.CONDITIONS[0])[2]
    print(L.view())
    if "--check" in sys.argv:  # each operator's values tested alone on Brian2 (about a minute)
        print("\noperators alone, on Brian2:")
        print(L.check())
