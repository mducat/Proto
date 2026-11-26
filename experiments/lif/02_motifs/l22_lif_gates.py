"""Experiment L22: the leak of the AND, and a gate by disinhibition (proto.lif.motifs).

In L21, the nodes of the position register (ANDs of a place held and a move) sometimes fired on one input:
on the place alone when it fired fast just after being written, or on the move alone. An AND made of a sum
under a threshold leaks whenever one input gets strong enough. Two remedies are compared to it:

- depressing synapses on the input held (the place): each spike uses a share of a resource that recovers
  slowly (use 0.3, recovery 300 ms), so a held input's drive levels off as its rate rises;
- a gate by disinhibition (`motifs.gated`): the place excites the node, a population of the node's own (the
  hold, driven tonically) inhibits it, and the move inhibits the hold. The move brings no excitation, and
  while it is off the hold stands against the place, however fast it fires.

A. On a bench, in the regime of a node: a place of 40 neurons and a move of 20. Rates of the node over 200 ms:
   place 47           the place alone, on at 25 mV (about 47 Hz) for 1 s before
   place 83           the same at 35 mV (about 83 Hz)
   place onset 83     the place alone at 83 Hz, read in its first 200 ms
   move               the move alone
   both 47, both 83   the move on while the place has been on for 1 s
   Conditions: threshold (fast synapses, 2 and 6 mV, as in L21); depressing (the place's synapses
   depressing, 30 mV, the move's fast, 4 mV); gate (6 mV from the place, hold 10 mV, release 10 mV);
   gate, no hold (the lesion of the hold's inhibition); gate, no release (the lesion of the move's
   inhibition of the hold).

B. In the position register of L21 (two phases, no clear), on random walks of 8 moves, with the same
   measures (path, step, lost, walls, held): its nodes and copies as threshold ANDs (L21's), depressing
   ANDs (and a write of 40 mV), gates by disinhibition, and the gates without their hold or their release.

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l22_lif_gates.py
"""

import numpy as np
from l21_lif_position import KEYS, PLACES, TRANSITIONS, run as walk

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, and_gate, gated, source
from proto.report import mean_se

SEEDS = range(20)
CASES = ("place 47", "place 83", "place onset 83", "move", "both 47", "both 83")
NODES = {  # name: (kind, parameters, lesioned projections)
    "threshold": ("and", dict(w=2.0, w_b=6.0), ()),
    "depressing": ("and", dict(w=30.0, w_b=4.0, depress=(0.3, 300.0), depress_b=None), ()),
    "gate": ("gate", dict(w=6.0, w_hold=10.0, w_release=10.0), ()),
    "gate, no hold": ("gate", dict(w=6.0, w_hold=10.0, w_release=10.0), ("y_held",)),
    "gate, no release": ("gate", dict(w=6.0, w_hold=10.0, w_release=10.0), ("y_release",)),
}
REGISTERS = {  # name: (changes to the register, lesioned projection suffixes)
    "threshold": ({}, ()),
    "depressing": ({"w_item": 30.0, "w_input": 4.0, "w_write": 40.0, "depress": (0.3, 300.0)}, ()),
    "gate": ({"disinhibit": True, "w_relay": 6.0}, ()),
    "gate, no hold": ({"disinhibit": True, "w_relay": 6.0}, ("_held",)),
    "gate, no release": ({"disinhibit": True, "w_relay": 6.0}, ("_release",)),
}


def node(args) -> dict:
    kind, params, lesions, seed = args
    c = LIFConfig()
    circuit = source(c, "place", size=40) + source(c, "move")
    if kind == "and":
        circuit = circuit + and_gate(c, "y", "place", "move", params["w"], False, w_b=params["w_b"],
                                     depress=params.get("depress"), depress_b=params.get("depress_b", "same"))
    else:
        circuit = circuit + gated(c, "y", "place", "move", params["w"], params["w_hold"], params["w_release"])
    if lesions:
        circuit = circuit.without(*lesions)
    bench = Bench(circuit, c, seed=seed)
    out = {}

    def trial(label, place, move, held_before):
        if place:
            bench.set("place", True, place)
            if held_before:
                bench.run(1000)
        if move:
            bench.set("move", True)
        start = bench.t
        bench.run(200)
        out[label] = bench.rate("y", start, start + 200)
        bench.set("place", False)
        bench.set("move", False)
        bench.run(500)

    bench.run(300)
    trial("place 47", 25.0, False, True)
    trial("place 83", 35.0, False, True)
    trial("place onset 83", 35.0, False, False)
    trial("move", None, True, False)
    trial("both 47", 25.0, True, True)
    trial("both 83", 35.0, True, True)
    return out


def register_lesions(suffixes: tuple[str, ...]) -> tuple[str, ...]:
    """The projections of every gate of the register that end with the given suffixes."""
    if not suffixes:
        return ()
    names = [f"pos_copy_{q}" for q in range(PLACES)] + [f"pos_t{p}_{m}" for p, m, _ in TRANSITIONS]
    return tuple(f"{n}{s}" for n in names for s in suffixes)


def main() -> None:
    print(f"{len(SEEDS)} seeds.\n\nA. A node on a bench: its rate (Hz) over 200 ms")
    print(f"  {'condition':<20}" + "".join(f"{c:>16}" for c in CASES))
    for name, (kind, params, lesions) in NODES.items():
        runs = parallel_map(node, [(kind, params, lesions, s) for s in SEEDS])
        print(f"  {name:<20}" + "".join(f"{mean_se([r[c] for r in runs], 1):>16}" for c in CASES), flush=True)
    print("\nB. The position register on random walks of 8 moves")
    print(f"  {'condition':<20}" + "".join(f"{k:>14}" for k in KEYS))
    for name, (changes, suffixes) in REGISTERS.items():
        changes = {"clear": None} | changes
        rows = parallel_map(walk, [(changes, register_lesions(suffixes), s) for s in SEEDS])
        print(f"  {name:<20}" + "".join(f"{mean_se([r[k] for r in rows], 2 if k != 'held' else 1):>14}" for k in KEYS),
              flush=True)


if __name__ == "__main__":
    main()
