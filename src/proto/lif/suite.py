"""The suite: a small fixed set of tasks run on every circuit of the search (L39 on), with its lesions, so that a
fix that breaks another is seen at once (`docs/tools.md`, the suite).

    .venv\\Scripts\\python -m proto.lif.suite l45_lif_amplified_steps
    .venv\\Scripts\\python -m proto.lif.suite l49_lif_pulsed_registers --against l45_lif_amplified_steps:amplified

The circuit is the experiment's `EXPERIMENT` (its build, trials and measures), run on its conditions (its
`SUITE_CONDITIONS` if it has them, else all, or `--only`) on the report seeds, with no setting changed. Each task
runs in a process of its own, since the facts' sizes are read when L30's module is imported (as L46):

  as tuned         L42's facts: 6 objects in facts, 2 relations, 12 facts, the paths of two steps between them
  mirror           the same draws, every fact stored with its roles swapped ("B r A" for "A r B"): the question
                   A to C of "as tuned", linked by the program (r1, r2), is here C to A, linked by (r2, r1)
  more objects     9 objects in facts, 2 relations (L46)
  more relations   6 objects in facts, 3 relations, nine programs (L46)
  three steps      paths of three steps (`SUITE_STEPS=3`, read by the circuit's questions): run only on a circuit
                   whose `PATH_STEPS` is 3 or more (L50 on); the programs of L39 to L49 are wired for two, and the
                   suite says so

"as tuned" and "mirror" run by default (`--tasks` for others). Measures: the experiment's own, and `none` (the
linked questions per seed that end on nothing); the unlinked questions are among them (`unlinked`). Systematicity,
from the two tasks paired question by question: `mirror − as tuned` (paths found, paired by seed), `agree` (share
of the linked questions found in both or missed in both) against `chance` (what agreement independent outcomes
with the same shares would give). Every mean with its standard error over seeds.

Each run is saved in `results/suite/<experiment>.json`; `--against <experiment>[:<condition>]` reads a saved run
and prints, for each task, each condition's paths found against it, paired by seed (the draws are the seed's,
whatever the circuit), and the linked questions found there and missed here. Functional markers only (§9.3, §9.4).
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import subprocess
import sys
from dataclasses import replace

import numpy as np

from ..awake import awake
from ..experiments import ROOT, on_path
from ..report import mean_se

on_path()  # the experiments import each other by name, here and in the workers

# task: (objects in facts, relations stored, facts reversed, steps of a path)
TASKS = {
    "as tuned": (6, 2, False, 2),
    "mirror": (6, 2, True, 2),
    "more objects": (9, 2, False, 2),
    "more relations": (6, 3, False, 2),
    "three steps": (6, 2, False, 3),
}
DEFAULT_TASKS = ("as tuned", "mirror")
OUT = ROOT / "results" / "suite"


def seeds_of(spec: str | None) -> range:
    """The report seeds (all by default, the first n with "n"), or the tuning seeds with "tuning"."""
    from .config import REPORT_SEEDS, TUNING_SEEDS

    if spec == "tuning":
        return TUNING_SEEDS
    return REPORT_SEEDS[:int(spec)] if spec else REPORT_SEEDS


def linked_found(trace) -> dict[tuple[int, int], bool]:
    """{(A, C): found} over the linked questions of a seed's trace: (A, C, programs, ..., program got) each."""
    return {(t[0], t[1]): t[-1] is not None and t[-1] in t[2] for t in trace if t[2]}


def none_of(trace) -> int:
    """The linked questions that end on nothing."""
    return sum(t[-1] is None for t in trace if t[2])


def mirrored(forward: dict, backward: dict) -> dict:
    """One seed's systematicity: the linked questions A to C of "as tuned" paired with C to A of "mirror"."""
    pairs = [(found, backward[(c, a)]) for (a, c), found in forward.items() if (c, a) in backward]
    if not pairs:
        return {"agree": np.nan, "chance": np.nan, "paired": 0}
    x = np.array(pairs, dtype=float)
    p, q = x.mean(axis=0)
    return {"agree": float(np.mean(x[:, 0] == x[:, 1])), "chance": float(p * q + (1 - p) * (1 - q)),
            "paired": len(pairs)}


def paired(here: list[float], there: list[float], digits: int = 3) -> str:
    """Mean and standard error of the differences, seed by seed."""
    return mean_se(np.asarray(here, float) - np.asarray(there, float), digits)


def task_env(task: str) -> dict[str, str]:
    objects, relations, reverse, steps = TASKS[task]
    return {"L30_IN_FACTS": str(objects), "L30_STORED": str(relations), "L30_REVERSED": "1" if reverse else "0",
            "SUITE_STEPS": str(steps)}


def run_task(name: str, conditions: list[str], seeds: range, per: str | None) -> dict:
    """One task, in this process (its sizes already in the environment): rows by condition."""
    module = importlib.import_module(name)
    experiment = replace(module.EXPERIMENT, seeds=seeds)
    if per:
        os.environ[f"{experiment.name}_GPU"] = per
    jobs = [(c, s) for c in conditions for s in seeds]
    results = experiment.results(jobs)
    keys = list(experiment.keys)
    out = {}
    for k, condition in enumerate(conditions):
        rows = results[k * len(seeds):(k + 1) * len(seeds)]
        out[condition] = [{key: r[key] for key in keys if key != "none"}
                          | {"none": none_of(r["trace"][1]), "trace": r["trace"]} for r in rows]
    return out


def conditions_of(module, only: str | None) -> list[str]:
    if only:
        return only.split(",")
    return list(getattr(module, "SUITE_CONDITIONS", module.EXPERIMENT.conditions))


def keys_of(rows: list[dict]) -> list[str]:
    return [k for k in rows[0] if k != "trace"]


def table(task: str, by_condition: dict, width: int = 16, column: int = 14) -> None:
    keys = keys_of(next(iter(by_condition.values())))
    print(f"\n  {task}\n  {'condition':<{width}}" + "".join(f"{k:>{column}}" for k in keys))
    for condition, rows in by_condition.items():
        print(f"  {condition:<{width}}" + "".join(f"{mean_se([r[k] for r in rows], 2):>{column}}" for k in keys),
              flush=True)


def systematicity(forward: dict, backward: dict, width: int = 16, column: int = 14) -> None:
    print(f"\n  systematicity (mirror against as tuned, question by question)\n  {'condition':<{width}}"
          + "".join(f"{k:>{column}}" for k in ("mirror − tuned", "agree", "chance", "pairs")))
    for condition in forward:
        if condition not in backward:
            continue
        f, b = forward[condition], backward[condition]
        per_seed = [mirrored(linked_found(x["trace"][1]), linked_found(y["trace"][1])) for x, y in zip(f, b)]
        print(f"  {condition:<{width}}"
              + f"{paired([y['linked'] for y in b], [x['linked'] for x in f]):>{column}}"
              + f"{mean_se([s['agree'] for s in per_seed], 2):>{column}}"
              + f"{mean_se([s['chance'] for s in per_seed], 2):>{column}}"
              + f"{sum(s['paired'] for s in per_seed):>{column}}", flush=True)


def against(run: dict, spec: str, width: int = 16, column: int = 14) -> None:
    """Each condition's paths found against a saved run's condition, paired by seed, and the questions lost."""
    other, _, condition = spec.partition(":")
    path = OUT / f"{other}.json"
    if not path.exists():
        print(f"\n  against {spec}: no saved run ({path})")
        return
    base = json.loads(path.read_text(encoding="utf-8"))
    print(f"\n  against {spec}: paths found, paired by seed; linked questions found there and missed here")
    for task, by_condition in run["tasks"].items():
        theirs = base["tasks"].get(task, {})
        there = theirs.get(condition or next(iter(theirs), ""))
        if there is None:
            print(f"  {task}: not in the saved run")
            continue
        seeds = [s for s in run["seeds"] if s in base["seeds"]]
        at = {s: k for k, s in enumerate(base["seeds"])}
        for name, rows in by_condition.items():
            mine = [rows[k] for k, s in enumerate(run["seeds"]) if s in at]
            theirs_rows = [there[at[s]] for s in seeds]
            lost = sum(found and not linked_found(m["trace"][1]).get(q, False)
                       for m, t in zip(mine, theirs_rows) for q, found in linked_found(t["trace"][1]).items())
            gained = sum(found and not linked_found(t["trace"][1]).get(q, False)
                         for m, t in zip(mine, theirs_rows) for q, found in linked_found(m["trace"][1]).items())
            print(f"  {task:<16}{name:<{width}}"
                  + f"{paired([m['linked'] for m in mine], [t['linked'] for t in theirs_rows]):>{column}}"
                  + f"{'lost ' + str(lost):>{column}}{'gained ' + str(gained):>{column}}  ({len(seeds)} seeds)",
                  flush=True)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("experiment", help="the experiment's module, e.g. l45_lif_amplified_steps")
    parser.add_argument("--tasks", default=",".join(DEFAULT_TASKS), help=f"comma-separated, of {', '.join(TASKS)}")
    parser.add_argument("--only", help="conditions, comma-separated (default: SUITE_CONDITIONS, else all)")
    parser.add_argument("--seeds", help="n: the first n report seeds; tuning: the tuning seeds (default: all 40)")
    parser.add_argument("--gpu", help="n: on the GPU, n copies at a time (else Brian2)")
    parser.add_argument("--against", help="a saved run to compare with: <experiment>[:<condition>]")
    parser.add_argument("--task", help=argparse.SUPPRESS)  # a child: one task, its rows as JSON
    args = parser.parse_args(argv)
    seeds = seeds_of(args.seeds)
    if args.task:
        module = importlib.import_module(args.experiment)
        rows = run_task(args.experiment, conditions_of(module, args.only), seeds, args.gpu)
        print("JSON " + json.dumps(rows, default=lambda x: x.item()), flush=True)
        return
    module = importlib.import_module(args.experiment)
    tasks = args.tasks.split(",")
    print(f"The suite on {args.experiment}, {len(seeds)} seeds ({seeds.start} to {seeds.stop - 1}), conditions "
          + ", ".join(conditions_of(module, args.only)) + (f", on the GPU ({args.gpu} a batch)" if args.gpu else "")
          + ".", flush=True)
    run = {"experiment": args.experiment, "seeds": list(seeds), "tasks": {}}
    for task in tasks:
        if TASKS[task][3] > getattr(module, "PATH_STEPS", 2):
            print(f"\n  {task}: not run, the programs are wired for paths of {getattr(module, 'PATH_STEPS', 2)} steps")
            continue
        command = [sys.executable, "-m", "proto.lif.suite", args.experiment, "--task", task]
        command += [f"--{k}={v}" for k, v in (("only", args.only), ("seeds", args.seeds), ("gpu", args.gpu)) if v]
        with awake():  # the computer kept from sleeping while a task runs
            done = subprocess.run(command, env=os.environ | task_env(task), capture_output=True, text=True,
                                  encoding="utf-8")
        line = next((x for x in done.stdout.splitlines() if x.startswith("JSON ")), None)
        if line is None:
            print(f"\n  {task}: failed\n{done.stderr[-3000:]}", flush=True)
            continue
        run["tasks"][task] = json.loads(line[5:])
        table(task, run["tasks"][task])
    if "as tuned" in run["tasks"] and "mirror" in run["tasks"]:
        systematicity(run["tasks"]["as tuned"], run["tasks"]["mirror"])
    OUT.mkdir(parents=True, exist_ok=True)
    saved = OUT / f"{args.experiment}.json"
    if saved.exists():  # keep what an earlier run on the same seeds saved of other tasks and conditions
        earlier = json.loads(saved.read_text(encoding="utf-8"))
        if earlier.get("seeds") == run["seeds"]:
            run["tasks"] = {task: earlier["tasks"].get(task, {}) | run["tasks"].get(task, {})
                            for task in {**earlier["tasks"], **run["tasks"]}}
    saved.write_text(json.dumps(run, default=lambda x: x.item()), encoding="utf-8")
    print(f"\n  saved in {saved}")
    if args.against:
        against(run, args.against)


if __name__ == "__main__":
    main()
