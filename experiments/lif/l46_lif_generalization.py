"""Experiment L46: L45's circuit, as it stands, on tasks it was not tuned on (§3, §9.7, step 3).

From L40 on, each experiment traced a failure with a probe and added a wire, a register or a loop, set by hand on
the GPU, on L42's facts (12 facts of two relations over six objects) and on the seeds it reported. Here nothing is
set: L45's circuit runs on facts it never saw, on seeds never used for tuning (`REPORT_SEEDS`, 100 to 139).

The circuit's wiring is drawn from the number of objects and relations (`l30.IN_FACTS`, `l30.STORED`): an object's
places, registers and items, a relation's leads, one recruited unit per fact in each pool, one program per pair of
relations. The number of steps is not: the clock has two steps, and a path of three steps would need new wiring.
That task is therefore left out here, and its absence is a result of its own (`docs/experiments/lif/`).

  as tuned          L42's facts: 6 objects in facts, 2 relations, 12 facts, 4 programs; L45 on new seeds
  more objects      9 objects in facts, 2 relations: 18 facts, 18 units per pool, 4 programs
  more relations    6 objects in facts, 3 relations: 18 facts, 18 units per pool, 9 programs (11 tries)

Each task with two conditions of L45's: "amplified" (L45's circuit) and "no teacher" (the wave learns nothing, the
guided try writes no relation, and the programs follow in their fixed order, each step's unit amplified).

Measures: L42's, and the linked questions that end on nothing. Means over the seeds with standard errors.
Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l46_lif_generalization.py
L46_GPU=1 runs each task's conditions and seeds on the GPU (proto.lif.gpu); L46_GPU=n, n copies at a time.
L46_TASKS picks tasks (comma-separated), L46_SEEDS the number of report seeds, L46_TRACE prints each seed's trace.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

TASKS = {"as tuned": (6, 2), "more objects": (9, 2), "more relations": (6, 3)}
CONDITIONS = ("amplified", "no teacher")
VIEW = ("L45's circuit on facts it was not tuned on", "L46 generalization")

_task = os.environ.get("L46_TASK")
if _task:  # a task's sizes, set before L30's module reads them
    os.environ["L30_IN_FACTS"], os.environ["L30_STORED"] = (str(x) for x in TASKS[_task])

sys.path.insert(0, str(Path(__file__).parent))
import l45_lif_amplified_steps as l45  # noqa: E402  (its circuit, trials and measures)

from proto import parallel_map  # noqa: E402
from proto.lif.config import REPORT_SEEDS  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = REPORT_SEEDS[:int(os.environ.get("L46_SEEDS", len(REPORT_SEEDS)))]
KEYS = (*l45.KEYS, "none")


def net_of(condition: str):
    return l45.net_of(condition)


build, phases_of, schedule = l45.build, l45.phases_of, l45.schedule


def measure(bench, info) -> dict:
    out = l45.measure(bench, info)
    _, trace = out["trace"]
    linked = [t for t in trace if t[2]]
    return out | {"none": sum(t[3] is None for t in linked)}


def run(args) -> dict:
    from proto.lif.motifs import Bench

    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return measure(bench, info)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    import gc

    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L46_GPU")) if os.environ.get("L46_GPU", "1") != "1" else len(jobs)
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


def summary(values) -> str:
    kept = [v for v in values if v == v]  # without the NaNs of a measure a seed has no question for
    return mean_se(kept, 2) if kept else "-"


def task() -> None:
    """One task, in a process of its own: its rows, then its results as JSON for the parent."""
    jobs = [(name, s) for name in CONDITIONS for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L46_GPU") else parallel_map(run, jobs)
    rows = {name: results[k * len(SEEDS):(k + 1) * len(SEEDS)] for k, name in enumerate(CONDITIONS)}
    print("JSON " + json.dumps({name: [{k: r[k] for k in KEYS} | {"trace": r["trace"]} for r in rs]
                                for name, rs in rows.items()}), flush=True)


def main() -> None:
    names = os.environ.get("L46_TASKS", ",".join(TASKS)).split(",")
    print(f"{len(SEEDS)} report seeds ({SEEDS.start} to {SEEDS.stop - 1}), L45's circuit unchanged"
          + (", on the GPU" if os.environ.get("L46_GPU") else "") + ".\n")
    print(f"  {'task':<16}{'condition':<12}" + "".join(f"{k:>14}" for k in KEYS))
    for name in names:
        objects, relations = TASKS[name]
        done = subprocess.run([sys.executable, __file__], env=os.environ | {"L46_TASK": name}, capture_output=True,
                              text=True, encoding="utf-8")
        line = next((x for x in done.stdout.splitlines() if x.startswith("JSON ")), None)
        if line is None:
            print(f"  {name}: failed\n{done.stderr[-3000:]}", flush=True)
            continue
        rows = json.loads(line[5:])
        for condition, rs in rows.items():
            print(f"  {name:<16}{condition:<12}" + "".join(f"{summary([r[k] for r in rs]):>14}" for k in KEYS),
                  flush=True)
            if os.environ.get("L46_TRACE"):
                for r in rs:
                    print("    ", tuple(r["trace"]))
        print(f"    ({objects} objects in facts, {relations} relations, {objects * relations} facts)", flush=True)


if __name__ == "__main__":
    task() if _task else main()
