"""Experiment L19: the first two motifs of a library, AND and a latch, each tested alone (proto.lif.motifs).

The rate model's failures in experiments 19 to 23 each lacked one operation. Two are tested here, built
from neurons of the motifs' kind (fast AMPA-like and slow NMDA-like excitation, the slow one blocked by
magnesium at rest) and two inputs of 20 neurons, each on at about 47 Hz or off.

A. AND: an output of 20 neurons that both inputs excite (each pair joined with probability 0.5).
   fast              fast synapses: the AND is a threshold on the sum
   slow              slow synapses, with the magnesium block
   slow, no block    the same with `mg` 0: the lesion of the block
   Rates of the output for each pair of inputs (00, 10, 01, 11), in a window of 400 ms after 100 ms, and
   selectivity: the rate with both over the larger rate with one.
   A last row lesions one input's projection.

B. Latch: 40 neurons with recurrent excitation and a small inhibitory population of their own; a set
   input excites them, a reset input inhibits them. Phases: before (300 ms), set (200 ms), held (1 s
   after the set ends), reset (200 ms), after (1 s). Rates in each phase after its first 100 ms.
   slow                         slow recurrence (0.6 mV), feedback inhibition (4 and 8 mV)
   fast                         fast recurrence (6 mV), feedback inhibition (3 and 4 mV)
   slow, no recurrence          the lesion of the recurrence
   slow, no feedback inhibition the lesion of the latch's inhibitory population
   slow, no reset               the lesion of the reset's projection

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/02_motifs/l19_lif_motifs.py
"""

from dataclasses import replace

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig
from proto.lif.motifs import Bench, and_gate, latch, source
from proto.report import mean_se

SEEDS = range(20)
PAIRS = ((0, 0), (1, 0), (0, 1), (1, 1))
AND_FORMS = {  # name: (slow, magnesium, weights in mV)
    "fast": (False, 1.0, (3.0, 4.0, 5.0, 6.0)),
    "slow": (True, 1.0, (0.2, 0.3, 0.4, 0.5)),
    "slow, no block": (True, 0.0, (0.15, 0.2, 0.3, 0.4)),
}
LATCHES = {  # name: (slow, recurrent weight, w_ei, w_ie, lesioned projection)
    "slow": (True, 0.6, 4.0, 8.0, None),
    "fast": (False, 6.0, 3.0, 4.0, None),
    "slow, no recurrence": (True, 0.6, 4.0, 8.0, "m_recurrent"),
    "slow, no feedback inhibition": (True, 0.6, 0.0, 0.0, None),
    "slow, no reset": (True, 0.6, 4.0, 8.0, "m_reset"),
}
PHASES = (("before", 0, 0, 300), ("set", 1, 0, 200), ("held", 0, 0, 1000), ("reset", 0, 1, 200), ("after", 0, 0, 1000))


def truth_table(args) -> list[float]:
    slow, mg, w, lesion, seed = args
    c = replace(LIFConfig(), mg=mg)
    circuit = source(c, "a") + source(c, "b") + and_gate(c, "y", "a", "b", w, slow)
    if lesion:
        circuit = circuit.without(lesion)
    bench = Bench(circuit, c, seed=seed)
    rates = []
    for a, b in PAIRS:
        bench.set("a", a)
        bench.set("b", b)
        start = bench.t
        bench.run(500)
        rates.append(bench.rate("y", start + 100, start + 500))
    return rates


def phases(args) -> list[float]:
    slow, w, w_ei, w_ie, lesion, seed = args
    c = LIFConfig()
    circuit = source(c, "s") + source(c, "r") + latch(c, "m", "s", "r", w, slow, w_ei=w_ei, w_ie=w_ie)
    if lesion:
        circuit = circuit.without(lesion)
    bench = Bench(circuit, c, seed=seed)
    rates = []
    for _, s, r, duration in PHASES:
        bench.set("s", s)
        bench.set("r", r)
        start = bench.t
        bench.run(duration)
        rates.append(bench.rate("m", start + 100, start + duration))
    return rates


def selectivity(rates: list[float]) -> float:
    one = max(rates[1], rates[2])
    return rates[3] / one if one > 0 else np.nan


def main() -> None:
    print(f"{len(SEEDS)} seeds.\n\nA. AND: output rate (Hz) for inputs 00, 10, 01, 11, and selectivity")
    print(f"  {'form':<16}{'w (mV)':>8}" + "".join(f"{f'{a}{b}':>14}" for a, b in PAIRS) + f"{'selectivity':>16}")
    rows = [(name, slow, mg, w, None) for name, (slow, mg, weights) in AND_FORMS.items() for w in weights]
    rows.append(("slow, one input", True, 1.0, 0.3, "y_from_b"))
    for name, slow, mg, w, lesion in rows:
        tables = parallel_map(truth_table, [(slow, mg, w, lesion, s) for s in SEEDS])
        cells = [mean_se([t[k] for t in tables], 1) for k in range(4)]
        sel = mean_se([selectivity(t) for t in tables], 1)
        print(f"  {name:<16}{w:>8}" + "".join(f"{x:>14}" for x in cells) + f"{sel:>16}", flush=True)
    print("\nB. Latch: rate (Hz) in each phase")
    print(f"  {'condition':<30}" + "".join(f"{p[0]:>14}" for p in PHASES))
    for name, (slow, w, w_ei, w_ie, lesion) in LATCHES.items():
        runs = parallel_map(phases, [(slow, w, w_ei, w_ie, lesion, s) for s in SEEDS])
        print(f"  {name:<30}" + "".join(f"{mean_se([r[k] for r in runs], 1):>14}" for k in range(len(PHASES))),
              flush=True)


if __name__ == "__main__":
    main()
