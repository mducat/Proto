"""Experiment L44: the patient and the registers held through the search (§3, §9.7, step 3).

L43's search on recruited units found 0.85 of the paths, against L41's 0.99 on the conjunctions, and ended 32 linked
questions of 292 on nothing, every program failing. A probe of every phase of every try traced two causes:
  the patient   the patient's role was emptied at each question only. At each step's take, the gate that copies the
                result into it let a little of B through; when tries took the same B in turn, it added up and held
                itself (30 Hz), and B, held as patient while it was the agent, turned the second step's answer to
                another fact: 45 of 51 such second steps failed, against 16 of 142 with the patient empty
  the goal      the goal register held C by itself at 25 to 35 Hz, near its floor, and on some questions went out
                in the guided try; no program could then reach C. The origin register, which holds A for each try's
                restore, is built the same way

Here, on L43's circuit (`l43.net_of(registers=...)`):
  the patient emptied   T_clear_agent drives `clear_patient` too, before each step
  the registers held    the goal and origin registers' self-excitation 0.7, not L38's 0.65
The storage, the wave, the guided try, the programs and the questions are L43's.

  held registers       as above
  patient held         the lesion of the patient emptied
  registers as before  the goal and origin registers as in L43
  no teacher           L42's lesion: the wave learns nothing, the guided try writes no relation, and L40's search
                       follows

Measures: L42's. Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l44_lif_held_registers.py
L44_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L44_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l43_lif_held_step as l43  # noqa: E402  (its circuit, trials and measures)
from l43_lif_held_step import l41, l42  # noqa: E402  (their search and wiring, for the viewer)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L44_SEEDS", 20)))
CONDITIONS = ("held registers", "patient held", "registers as before", "no teacher")
KEYS = l43.KEYS
UNITS, STORED, OBJECTS, TRIES = l43.UNITS, l43.STORED, l43.OBJECTS, l43.TRIES
TICKS, ROLES, PROGRAMS = l43.TICKS, l43.ROLES, l43.PROGRAMS
REGISTERS = {"w_self": 0.7} | l28.settings("L44_REGISTERS")  # the origin and goal registers' changes to L38's
VIEW = ("a path of two steps, the patient emptied at each step and the origin and goal held", "L44 held registers")


def net_of(condition: str):
    """L43's circuit, the patient's role emptied before each step and the origin and goal held more strongly."""
    c, net = l43.net_of(condition, registers=None if condition == "registers as before" else REGISTERS)
    with net.part("L44: the patient's role emptied before each step"):
        net.lesion("patient held", net["T_clear_agent"].excites("clear_patient", l42.WIRE["tick"]))
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


phases_of, schedule, measure = l43.phases_of, l43.schedule, l43.measure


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

    per = int(os.environ.get("L44_GPU")) if os.environ.get("L44_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("held registers")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, L42's facts and questions, the patient emptied at each step and the registers held"
          + (", on the GPU" if os.environ.get("L44_GPU") else "") + ".\n")
    print(f"  {'condition':<20}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L44_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L44_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<20}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L44_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
