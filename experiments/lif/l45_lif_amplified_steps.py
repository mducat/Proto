"""Experiment L45: each step's unit amplified while its question is on (§3, §9.7, step 3).

L44's search on recruited units found 0.94 of the paths, against L41's 0.99 on the conjunctions. A probe of every
phase of every try, on the 9 seeds where it missed, traced most of what is left to the programs after the guided try:
  the guided try   the unit pointed at is relayed back onto itself (L42's guide): it fires at 100 to 200 Hz, and the
                   patient it recalls at 250 to 370 Hz
  the programs     no pointer, no loop: the unit fires from its pair alone, at about 30 Hz, and the answer at 9 to
                   32 Hz, near what the hit and the result need. Of the 11 programs that failed where every program
                   failed, 5 had the second step's answer too weak for the hit, 3 the first step's too weak for B to
                   be copied as agent
Two changes of settings were tried first and set aside (the relation register held at 0.7, the read onto the answer
at 8 mV); they are in the notes.

Here, on L44's circuit, each recruited unit of the patients' pool is relayed back onto itself while the question is
on (`ask_pa`), through L41's guide gate and L42's guide weight: the loop of the guided try, opened by the question
rather than by the pointer. The guided try's pointer (`pp_0`) shuts it there: the guided try has its own loop, and
with both, the first step's unit stayed on through the copy and the guided try wrote one relation twice.
The storage, the wave, the guided try, the programs and the questions are L44's.

  amplified        as above
  not amplified    the lesion of the loop: L44's circuit, with its gates idle (the same draws)
  no teacher       L42's lesion: the wave learns nothing, the guided try writes no relation, and L40's search follows,
                   each step's unit amplified
  neither          both lesions: L40's search, not amplified

Measures: L42's. Means over 40 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l45_lif_amplified_steps.py
L45_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L45_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l44_lif_held_registers as l44  # noqa: E402  (its circuit, trials and measures)
from l44_lif_held_registers import l41, l42, l43  # noqa: E402  (their search and wiring, for the viewer)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L45_SEEDS", 40)))
CONDITIONS = ("amplified", "not amplified", "no teacher", "neither")
KEYS = l44.KEYS
UNITS, STORED, OBJECTS, TRIES = l44.UNITS, l44.STORED, l44.OBJECTS, l44.TRIES
TICKS, ROLES, PROGRAMS = l44.TICKS, l44.ROLES, l44.PROGRAMS
AMP = l41.GUIDE | l28.settings("L45_AMP")  # the loop's gate: L41's guide
W_AMP = float(os.environ.get("L45_W_AMP", l42.WIRE["guide"]))  # the loop back onto the unit: L42's guide weight
VIEW = ("a path of two steps, each step's unit amplified while its question is on", "L45 amplified steps")


def net_of(condition: str):
    """L44's circuit, each unit of the patients' pool relayed back onto itself while the question is on."""
    c, net = l44.net_of(condition)
    net.lesion("neither", *net.lesions("no teacher"))
    with net.part("L45: each step's unit amplified while its question is on"):
        for j in range(UNITS):
            unit = f"{l42.POOLS[0]}_{j}"
            loop = net.gate(f"amp_{j}", unit, by="ask_pa", **AMP).excites(unit, W_AMP)
            net.lesion("not amplified", loop)
            net.lesion("neither", loop)
            # shut in the guided try, which has its own loop through the pointer: open there too, it held the first
            # step's unit through the copy, and the guided try wrote one relation twice
            net["pp_0"].inhibits(f"amp_{j}", l42.WIRE["unguide"])
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


phases_of, schedule, measure = l44.phases_of, l44.schedule, l44.measure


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

    per = int(os.environ.get("L45_GPU")) if os.environ.get("L45_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("amplified")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, L42's facts and questions, each step's unit amplified while its question is on"
          + (", on the GPU" if os.environ.get("L45_GPU") else "") + ".\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L45_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L45_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L45_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
