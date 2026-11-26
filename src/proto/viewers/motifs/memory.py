"""L48 on: working memory held in the synapses."""

from functools import partial

from ...lif.motifs import Bench
from .common import _experiment, packed_rates, record, scene
from .search import _wave_scenes


@scene(48)
def scenario_pulsed_register(seed: int, bin_ms: float) -> list[dict]:
    """L48: a register of four items held in facilitating synapses and read by a pulse every 400 ms, item A
    written, then B over it, then three pulses skipped; the lesion (no facilitation), and L44's register held by
    firing."""
    e = _experiment("l48_lif_pulsed_register")
    out = []
    for condition in ("facilitating", "no facilitation", "self-excitation"):
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        events, end, info = e.schedule((condition, seed))
        a, b = info["a"], info["b"]
        changes = sorted({t for t, _, _ in events} | {0.0, end})
        on, schedule, pending = set(), [], sorted(events)
        for t, t_next in zip(changes, changes[1:]):
            while pending and pending[0][0] <= t:
                _, name, state = pending.pop(0)
                (on.add if state else on.discard)(name)
            label = ("pulse" if "pulse" in on else f"write o{a}" if f"cue_{a}" in on else
                     f"write o{b}" if f"cue_{b}" in on else "gap" if t_next - t > e.PERIOD else "")
            schedule.append((label, {name: 25.0 for name in on}, t_next - t))
        names = ["pulse", *[f"cue_{k}" for k in range(e.ITEMS)], *[f"r_{k}" for k in range(e.ITEMS)], "r_inh"]
        bench = Bench(circuit, c, seed)
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in names}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        got = e.measure(bench, info)
        expect = (f"o{a} written, held over {e.HOLD_A} pulses, then o{b} written over it and held over {e.HOLD_B}, "
                  f"then {e.GAP} pulses skipped and {e.AFTER} more. Facilitating: silent between pulses, the item "
                  "written last fires at each pulse; no facilitation: nothing held; self-excitation: the item fires "
                  f"all along. Here: won A {got['won A']:.2f}, won B {got['won B']:.2f}, held after the gap "
                  f"{'yes' if got['after a gap'] else 'no'}, {got['between']:.0f} Hz between pulses")
        out.append({"name": "pulsed register" + {"facilitating": "", "no facilitation": ", no facilitation (lesion)",
                                                 "self-excitation": ", L44's held by firing"}[condition],
                    "group": "L48 pulsed register", "summary": circuit.summary(), "inputs": names[:1 + e.ITEMS],
                    "expect": expect, **data})
    return out


# L45's circuit, its origin and goal held in facilitating synapses and read by pulses; the lesion, no facilitation
scene(49, gpu=True, name="pulsed_registers")(partial(_wave_scenes, module="l49_lif_pulsed_registers",
                                                      conditions=("pulsed", "no facilitation")))
