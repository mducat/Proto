"""The statistical check of the GPU against Brian2 for an experiment of this family (`docs/tools.md`): about 8 report
seeds of two conditions on both simulators, each measure's mean, and the gain of the first condition over the
second paired by seed, with its standard error, on each simulator and their difference.

Run from the project root, in PowerShell (Brian2 compiles with MSVC there):
    .venv\\Scripts\\python experiments/lif/08_tokens/crosscheck.py l53_lif_tokens "tokens" "types" repeat,plain
    .venv\\Scripts\\python experiments/lif/08_tokens/crosscheck.py l64 "selection" "no competition" two,four
(a name that is a folder here: an experiment written as text).
Options by environment: CHECK_N seeds (8), CHECK_GPU copies a batch (8).
"""

import os
import sys
import time

import numpy as np

from proto.experiments import on_path

on_path()


def main() -> None:
    name, first, second, keys = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(",")
    from proto.lif.config import REPORT_SEEDS
    from proto.parallel import parallel_map
    from proto.report import mean_se

    if os.path.isdir(os.path.join(os.path.dirname(__file__), name)):  # an experiment written as text (`l64`)
        from proto.lif.lang.runner.protocol import experiment as from_folder
        experiment = from_folder(os.path.join(os.path.dirname(__file__), name))
    else:
        experiment = __import__(name).EXPERIMENT
    seeds = list(REPORT_SEEDS[:int(os.environ.get("CHECK_N", "8"))])
    jobs = [(c, s) for c in (first, second) for s in seeds]
    os.environ[f"{experiment.name}_GPU"] = os.environ.get("CHECK_GPU", "8")
    t = time.time()
    brian = parallel_map(experiment.run, jobs)  # Brian2 first: the GPU may still be busy with a report
    t_brian = time.time() - t
    t = time.time()
    gpu = experiment.run_gpu(jobs)
    t_gpu = time.time() - t
    n = len(seeds)
    print(f"{experiment.name}: {first} against {second}, report seeds {seeds[0]} to {seeds[-1]}; "
          f"GPU {t_gpu:.0f} s, Brian2 {t_brian / 60:.0f} min ({len(jobs)} runs)\n")
    for key in keys:
        print(f"  {key}")
        gains = {}
        for sim, rows in (("Brian2", brian), ("GPU", gpu)):
            a = np.array([r[key] for r in rows[:n]])
            b = np.array([r[key] for r in rows[n:]])
            gains[sim] = a - b
            print(f"    {sim:<7} {first} {mean_se(a)}   {second} {mean_se(b)}   gain {mean_se(a - b, 3)}")
        print(f"    Brian2 - GPU, the gain: {mean_se(gains['Brian2'] - gains['GPU'], 3)}")


if __name__ == "__main__":
    main()
