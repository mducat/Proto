"""Experiment L43: the guided step held to its own agent (§3, §9.7, step 3).

L42's guided try, on recruited units, wrote a wrong program 19 times in 292, each time one relation twice. When B
was copied into the agent's role, the first step's relation was still held: B's unit for that relation had its whole
pair and fired, though not pointed at, drowned the unit pointed at, and kept its relation's latch `go` on. The same
leak found the programs that repeat their relation: L42 took nothing while T_copy was on (the first step's unit,
still lit, set its relation again), and without the relation held B's unit faded before its latch was set.

Here each step of the guided try is held to its own agent, by two changes to L42's circuit (`l42.net_of(held=...)`):
  the relation   in the guided try, T_clear_agent and T_copy inhibit the relation register (80 mV): the first step's
  emptied        relation is gone when B is put in the role, and B's unit for it has half its pair only
  the latches    `lead` is taken while T_copy is on too, as while T_restore is; T_clear_agent inhibits `go` (60 mV),
                 `clear_prog` empties it, `bind` holds its input off
The storage, the wave, the programs and the questions are L42's.

  held step      as above
  relation held  the lesion of the relation emptied: the first step's relation is held when B is copied
  no teacher     L42's lesion: the wave learns nothing, and L40's search follows

Measures: L42's. Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l43_lif_held_step.py
L43_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L43_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l42_lif_recruited_wave as l42  # noqa: E402  (its circuit, trials and measures)
from l42_lif_recruited_wave import l41  # noqa: E402  (its search, for the viewer)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L43_SEEDS", 20)))
CONDITIONS = ("held step", "relation held", "no teacher")
KEYS = l42.KEYS
UNITS, STORED, OBJECTS, TRIES = l42.UNITS, l42.STORED, l42.OBJECTS, l42.TRIES
TICKS, ROLES, PROGRAMS = l42.TICKS, l42.ROLES, l42.PROGRAMS
HELD = {"cut_go": 60.0, "cut_rel": 80.0} | l28.settings("L43_HELD")
VIEW = ("a path of two steps, the guided try's steps each held to their own agent", "L43 held step")


def net_of(condition: str, registers: dict | None = None):
    """L42's circuit, each guided step held to its own agent; `registers`, L44's changes to the origin and goal
    registers (`l44_lif_held_registers`)."""
    c, net = l42.net_of(condition, held=HELD, registers=registers)
    net.lesion("relation held", *[f"cut_rel_{t}_{r}" for t in ("t_clear_agent", "t_copy") for r in range(STORED)])
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


phases_of, schedule, measure = l42.phases_of, l42.schedule, l42.measure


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

    per = int(os.environ.get("L43_GPU")) if os.environ.get("L43_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("held step")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, L42's facts and questions, each step of the guided try held to its own agent"
          + (", on the GPU" if os.environ.get("L43_GPU") else "") + ".\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L43_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L43_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L43_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
