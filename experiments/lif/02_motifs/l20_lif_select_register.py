"""Experiment L20: two more motifs, a selector and a gated register (proto.lif.motifs).

After the AND and the latch of L19. Inputs are populations of 20 neurons driven from outside (25 mV is about
47 Hz); every pair of neurons between two populations is joined with probability 0.5.

A. Selector: three inputs, an output of 40 neurons for each, excited by its input (6 mV) and by itself
   (slow), all exciting one inhibitory population (20 neurons) that inhibits them all.
   selector                   self-excitation 0.4 mV, inhibition 4 and 8 mV
   no competition             the lesion of the inhibition onto the outputs
   sticky                     self-excitation 0.6 mV: an output that has won keeps winning
   Each trial drives the inputs for 500 ms (rates read after 100 ms), then 500 ms without input. Trials,
   in this order: one input (25 mV); two (25, 22); three (25, 22, 20); three, the second strongest
   (22, 25, 20); three equal (25, 25, 25). Winner: the rate of the output of the strongest input over the
   sum of the three. Decided, for equal inputs: share of seeds whose strongest output fires at least 3
   times the next.

B. Register: three sources and a gate. Each source has a gated write, an AND of the source and the gate
   (4 mV, fast); the writes set three items (self-excitation 0.6 mV, a write 32 mV) that compete as in the
   selector (4 and 8 mV). Phases: idle (300 ms); write item 0 (gate and source 0 on, 200 ms); hold (500 ms);
   source 1 with the gate off (300 ms); hold (300 ms); write item 1 (gate and source 1, 200 ms); hold
   (500 ms). Rates after the first 100 ms of each phase:
     0 held          item 0 in the first hold
     1, gate off     item 1 while source 1 is on and the gate off
     0 kept          item 0 in the hold after that
     1 written       item 1 in the last hold
     0 erased        item 0 in the last hold
   register                   as above
   no self-excitation         the lesion of the items' self-excitation
   no competition             the lesion of the inhibition onto the items
   no gate                    the lesion of the gate's projections onto the writes

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l20_lif_select_register.py
"""

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, register, selector, source
from proto.report import mean_se

SEEDS = range(20)
TRIALS = {"one": (25, 0, 0), "two": (25, 22, 0), "three": (25, 22, 20), "three, second strongest": (22, 25, 20),
          "equal": (25, 25, 25)}
SELECTORS = {  # name: (self-excitation, inhibition onto the outputs)
    "selector": (0.4, 8.0),
    "no competition": (0.4, 0.0),
    "sticky": (0.6, 8.0),
}
REGISTER = dict(w_gate=4.0, w_write=32.0, w_self=0.6, w_ei=4.0, w_ie=8.0)
REGISTERS = {  # name: (changes to REGISTER, lesioned projections)
    "register": ({}, ()),
    "no self-excitation": ({"w_self": 0.0}, ()),
    "no competition": ({"w_ie": 0.0}, ()),
    "no gate": ({}, tuple(f"r_write_{k}_from_g" for k in range(3))),
}
PHASES = (("idle", 0, None, 300), ("write 0", 1, 0, 200), ("hold", 0, None, 500), ("source 1, gate off", 0, 1, 300),
          ("hold", 0, None, 300), ("write 1", 1, 1, 200), ("hold", 0, None, 500))
READS = (("0 held", 2, 0), ("1, gate off", 3, 1), ("0 kept", 4, 0), ("1 written", 6, 1), ("0 erased", 6, 0))


def select(args) -> list[list[float]]:
    w_self, w_ie, seed = args
    c = LIFConfig()
    inputs = ["i0", "i1", "i2"]
    circuit = source(c, "i0") + source(c, "i1") + source(c, "i2")
    circuit = circuit + selector(c, "s", inputs, w_in=6.0, w_self=w_self, w_ei=4.0, w_ie=w_ie)
    bench = Bench(circuit, c, seed=seed)
    out = []
    for drives in TRIALS.values():
        for k, d in enumerate(drives):
            bench.set(inputs[k], d > 0, d)
        start = bench.t
        bench.run(500)
        out.append([bench.rate(f"s_{k}", start + 100, start + 500) for k in range(3)])
        for name in inputs:
            bench.set(name, False)
        bench.run(500)
    return out


def write(args) -> list[list[float]]:
    changes, lesions, seed = args
    c = LIFConfig()
    sources = ["x0", "x1", "x2"]
    circuit = source(c, "x0") + source(c, "x1") + source(c, "x2") + source(c, "g")
    circuit = circuit + register(c, "r", sources, "g", **(REGISTER | changes))
    if lesions:
        circuit = circuit.without(*lesions)
    bench = Bench(circuit, c, seed=seed)
    out = []
    for _, gate, on, duration in PHASES:
        bench.set("g", gate)
        for k, name in enumerate(sources):
            bench.set(name, on == k)
        start = bench.t
        bench.run(duration)
        out.append([bench.rate(f"r_{k}", start + 100, start + duration) for k in range(3)])
    return out


def main() -> None:
    print(f"{len(SEEDS)} seeds.\n\nA. Selector: rate (Hz) of the outputs for each trial; winner and decided")
    for name, (w_self, w_ie) in SELECTORS.items():
        runs = parallel_map(select, [(w_self, w_ie, s) for s in SEEDS])
        print(f"  {name}")
        for t, (trial, drives) in enumerate(TRIALS.items()):
            rates = [[run[t][k] for run in runs] for k in range(3)]
            strongest = int(np.argmax(drives))
            winner = [run[t][strongest] / sum(run[t]) if sum(run[t]) > 0 else np.nan for run in runs]
            line = f"    {trial:<26}" + "".join(f"{mean_se(r, 1):>14}" for r in rates)
            line += f"   winner {mean_se(winner, 2)}"
            if trial == "equal":
                decided = [sorted(run[t])[-1] >= 3 * sorted(run[t])[-2] and sorted(run[t])[-1] > 5 for run in runs]
                line += f"   decided {mean_se(decided, 2)}"
            print(line, flush=True)
    print("\nB. Register: rate (Hz) of items 0 and 1")
    print(f"  {'condition':<22}" + "".join(f"{name:>14}" for name, _, _ in READS))
    for name, (changes, lesions) in REGISTERS.items():
        runs = parallel_map(write, [(changes, lesions, s) for s in SEEDS])
        print(f"  {name:<22}" + "".join(f"{mean_se([run[p][k] for run in runs], 1):>14}" for _, p, k in READS),
              flush=True)


if __name__ == "__main__":
    main()
