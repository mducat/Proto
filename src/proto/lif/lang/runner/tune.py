"""Tune the values of a circuit written as text: its `?NAME` knobs tried on the search seeds, each setting compared
with the values as written seed by seed, and what is kept confirmed on seeds no search has seen.

    .venv\\Scripts\\python -m proto.lif.lang tune l65 --knob L65_STEP_HOLD=180,260 --knob L65_BIAS=19,23 --gpu 2
    .venv\\Scripts\\python -m proto.lif.lang tune l65 --knob L65_STEP_HOLD=260 --seeds validation --gpu 2

Why (docs/design/tuning.md): a setting picked because it scored best on eight seeds is partly picked for its luck
on them, and the more settings are tried the more so (L65: 0.88 on its eight tuning seeds, 0.69 on the report's).
So here

- every setting runs on the same seeds as the values as written (the base), and is judged on its difference with the
  base seed by seed (paired: a seed's draws are the same whatever the values), with that difference's standard error;
- a setting is a gain only over 2 standard errors (`--z`); the rest is printed as noise and is not to be kept;
- the search runs on `SEARCH_SEEDS` (tuning seeds 0 to 11); what it keeps is run once on `VALIDATION_SEEDS`
  (12 to 19, `--seeds validation`) against the base, and kept only if the gain is still there. The report seeds are
  never used.

Each knob is tried alone around the base (`--grid`: every combination). `--base NAME=value` changes the base itself
(a setting already kept). `--condition` picks the protocol's conditions (the first by default; several,
comma-separated). `--objective` is what a setting is judged on: a measure of the protocol (the first by default),
`condition:measure`, or a sum or difference of them (`tokens:before-types:before`, a gain over a control; quote it).
`--gpu n` runs n copies at a time on the GPU, else Brian2 in parallel processes.

Every job's measures are kept in `results/tuning/<folder>.jsonl`, keyed by the circuit's fingerprint, the protocol's
text, the knobs set, the condition, the seed and the simulator: a setting run before is not run again, and the file
is the record of what was tried (committed). `--dry` prints the settings, their fingerprints and what is left to run.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

STORE = Path("results") / "tuning"
Z = 2.0  # a difference with the base under this many standard errors is noise


# the statistics


def paired(base: list[float], other: list[float]) -> tuple[float, float, int]:
    """The mean of `other - base` over the seeds where both are numbers, its standard error, and how many seeds."""
    d = np.asarray(other, float) - np.asarray(base, float)
    d = d[~np.isnan(d)]
    if d.size == 0:
        return float("nan"), float("nan"), 0
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(d.size)) if d.size > 1 else float("nan"), int(d.size)


def verdict(diff: float, se: float, z: float = Z) -> str:
    """`gain` or `loss` where the paired difference is over `z` standard errors, else `noise` (also with no error:
    one seed, or the same value on every seed but zero)."""
    if np.isnan(diff) or diff == 0:
        return "same" if diff == 0 else "?"
    if np.isnan(se):
        return "noise"
    if se == 0:
        return "gain" if diff > 0 else "loss"
    return "gain" if diff > z * se else "loss" if diff < -z * se else "noise"


def objective_terms(text: str, conditions: list[str], keys: list[str]) -> list[tuple[float, str, str]]:
    """`tokens:before-types:before` as [(+1, "tokens", "before"), (-1, "types", "before")]; a measure alone is the
    first condition's."""
    terms, sign, word = [], 1.0, ""
    for ch in text + "+":
        if ch in "+-" and word.strip():
            condition, _, key = word.strip().rpartition(":")
            condition = condition or conditions[0]
            if condition not in conditions or key not in keys:
                raise SystemExit(f"objective: no {word.strip()!r} (conditions run: {', '.join(conditions)}; "
                                 f"measures: {', '.join(keys)})")
            terms.append((sign, condition, key))
            sign, word = (1.0 if ch == "+" else -1.0), ""
        elif ch in "+-":
            sign = sign if ch == "+" else -sign
        else:
            word += ch
    return terms


def objective(rows: dict, terms, seeds) -> list[float]:
    """The objective per seed: `rows[condition, seed]` are a job's measures."""
    return [sum(sign * float(rows[c, s][k]) for sign, c, k in terms) for s in seeds]


# the settings


def settings_of(knobs: dict[str, list[str]], grid: bool) -> list[dict[str, str]]:
    """The settings to try, beside the base ({}): each value of each knob alone, or every combination."""
    if grid:
        names = list(knobs)
        return [dict(zip(names, values)) for values in itertools.product(*(knobs[n] for n in names))]
    return [{name: value} for name, values in knobs.items() for value in values]


def name_of(setting: dict[str, str]) -> str:
    return ", ".join(f"{k}={v}" for k, v in setting.items()) or "as written"


def seeds_of(text: str) -> list[int]:
    from ...config import SEARCH_SEEDS, VALIDATION_SEEDS

    if text == "search":
        return list(SEARCH_SEEDS)
    if text == "validation":
        return list(VALIDATION_SEEDS)
    if ":" in text:
        a, b = text.split(":")
        seeds = list(range(int(a), int(b)))
    else:
        seeds = [int(s) for s in text.split(",")]
    from ...config import MORE_REPORT_SEEDS, REPORT_SEEDS

    if set(seeds) & {*REPORT_SEEDS, *MORE_REPORT_SEEDS}:
        raise SystemExit("the report seeds are never used for tuning")
    return seeds


# the store


def protocol_print(folder: Path) -> str:
    """A hash of a folder's protocol: of the file as it is, or with what it `use`s where it uses another's."""
    from .protocol import USE, expand

    path = Path(folder) / "circuit.protocol"
    raw = path.read_bytes()
    if any(USE.fullmatch(line) for line in raw.decode("utf-8").splitlines()):
        raw = expand(path).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:12]


def _key(record: dict) -> tuple:
    return (record["circuit"], record["protocol"], json.dumps(record["knobs"], sort_keys=True), record["condition"],
            record["seed"], record["simulator"])


def load(path: Path) -> dict[tuple, dict]:
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8") as f:
        return {_key(r): r for r in map(json.loads, filter(str.strip, f))}


# one setting: run in a process of its own, where the environment gives the knobs their values


def _environment(setting: dict[str, str]) -> dict[str, str]:
    return {**os.environ, **setting}


def _number(measure) -> float:
    return float("nan") if measure is None else float(measure)  # None: nothing to measure in that job


def _worker(folder: str, conditions: list[str], seeds: list[int], gpu: str | None, describe: bool) -> None:
    """In the environment of one setting: the fingerprint of each condition's circuit (`describe`), or the measures
    of each job, as JSON on the last line of the output."""
    import dataclasses

    from ...circuit import fingerprint
    from .protocol import experiment

    if "TUNE_TOGETHER" in os.environ and not describe:
        for rows in run_together(folder, json.loads(os.environ.pop("TUNE_TOGETHER")), conditions, seeds, gpu):
            print("ROWS " + json.dumps(rows), flush=True)
        return

    e = experiment(folder)
    if describe:
        prints = {}
        for condition in conditions:
            c, circuit = e.build(condition)
            prints[condition] = fingerprint(circuit, c)
        print(json.dumps({"conditions": list(e.conditions), "keys": list(e.keys), "prints": prints}))
        return
    if gpu:
        os.environ[f"{e.name}_GPU"] = gpu
    e = dataclasses.replace(e, seeds=tuple(seeds))
    jobs = [(condition, seed) for condition in conditions for seed in seeds]
    results = e.results(jobs)
    rows = [{"condition": c, "seed": s, "measures": {k: _number(r[k]) for k in e.keys}}
            for (c, s), r in zip(jobs, results)]
    print(json.dumps(rows))


def own_protocol(e):
    """The experiment holding its protocol as read under the environment of now: its steps would else read it again when
    they are called, under another one, and a knob that only the protocol reads would be lost."""
    from dataclasses import replace

    from . import protocol

    spec = protocol._loaded_protocol(e.schedule.folder)
    return replace(e, schedule=spec.schedule, measure=spec.measure, live=spec.live if e.live is not None else None)


def run_together(folder: str, settings: list[dict[str, str]], conditions: list[str], seeds: list[int], gpu: str):
    """Several settings' jobs on the GPU, a batch taking those of as many settings as it holds copies (`gpu`: a number,
    or `auto`): on a small circuit a batch of 48 costs about twice one of 12. Yields each batch's rows, as
    (the setting's place, condition, seed, measures). Each setting's experiment is made under its own environment."""
    import gc

    from ...sim.gpu import GpuBatch, listen
    from ...live import play_live
    from . import protocol

    made, jobs = [], [(n, c, s) for n in range(len(settings)) for c in conditions for s in seeds]
    old = dict(os.environ)
    for setting in settings:
        os.environ.update(setting)
        protocol._loaded.clear()
        e = own_protocol(protocol.experiment(folder))
        built: dict = {}
        for condition in conditions:
            e._built(condition, built)
        os.environ[f"{e.name}_GPU"] = gpu
        made.append((e, built, e.batch_size([(c, 0) for c in conditions], built) if gpu != "1" else len(jobs)))
        os.environ.clear()
        os.environ.update(old)
    protocol._loaded.clear()
    per = min(m[2] for m in made)
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        of = [made[n][:2] for n, _, _ in mine]
        batch = GpuBatch([(built[c][1], s) for (_, built), (_, c, s) in zip(of, mine)], of[0][1][mine[0][1]][0])
        for copy, (e, _) in zip(batch.copies, of):
            copy.learning(False)
            e._recorded(copy)
        if of[0][0].live is not None:
            lives = [e.live((c, s)) for (e, _), (_, c, s) in zip(of, mine)]
            advance, times = listen(batch.net, batch.copies)
            play_live(lives, batch.copies, advance, times)
            batch.net._flush(only_if_full=False)
            infos = [live.info for live in lives]
            del advance, times, lives
        else:
            plans = [e.schedule((c, s)) for (e, _), (_, c, s) in zip(of, mine)]
            batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
            infos = [info for _, _, info in plans]
        rows = []
        for copy, (e, _), info, (n, c, s) in zip(batch.copies, of, infos, mine):
            got = e._measure(copy, info, c)
            rows.append((n, c, s, {k: _number(got[k]) for k in e.keys}))
        del batch, copy
        gc.collect()
        yield rows


def _call_together(folder: str, settings: list[dict], conditions: list[str], seeds: list[int], gpu: str):
    """`run_together` in a process of its own (the memory of its batches goes with it); its rows as they come."""
    command = [sys.executable, "-m", "proto.lif.lang", "tune", folder, "--worker", "--seeds", ",".join(map(str, seeds)),
               "--condition", ",".join(conditions), "--gpu", gpu]
    job = subprocess.Popen(command, env={**os.environ, "TUNE_TOGETHER": json.dumps(settings)}, stdout=subprocess.PIPE,
                           text=True, encoding="utf-8")
    for line in job.stdout:
        if line.startswith("ROWS "):
            yield json.loads(line[5:])
    if job.wait():
        raise SystemExit(f"the run of {len(settings)} settings together failed (exit {job.returncode})")


def _call(folder: str, setting: dict[str, str], conditions: list[str], seeds: list[int], gpu: str | None,
          describe: bool):
    command = [sys.executable, "-m", "proto.lif.lang", "tune", folder, "--worker", "--seeds",
               ",".join(map(str, seeds)) or "0"]
    command += ["--condition", ",".join(conditions)] if conditions else []
    command += ["--gpu", gpu] if gpu else []
    command += ["--describe"] if describe else []
    done = subprocess.run(command, env=_environment(setting), stdout=subprocess.PIPE, text=True, encoding="utf-8")
    if done.returncode:
        raise SystemExit(f"the run of {name_of(setting)} failed (exit {done.returncode})")
    return json.loads(done.stdout.strip().splitlines()[-1])


def record_of(setting, d, condition, seed, protocol, simulator) -> dict:
    """A job's key in the store: the circuit's print (`d`, a setting's description), the protocol, the knobs set."""
    return {"circuit": d["prints"][condition], "protocol": protocol, "knobs": setting, "condition": condition,
            "seed": seed, "simulator": simulator}


def gather(folder: Path, settings: list[dict], described: list[dict], conditions: list[str], seeds: list[int],
           gpu: str | None, protocol: str, store: Path, known: dict, dry: bool = False) -> list[dict]:
    """Each setting's measures, `{(condition, seed): measures}`, from the store or run (and kept) for what is
    missing; with `dry`, what is left to run printed instead (and nothing returned)."""
    from ..experiments.ids import gate_only

    simulator = "gates" if gate_only(Path(folder)) else "gpu" if gpu else "brian2"  # a gate experiment: only as its gates
    def keep(setting, d, condition, seed, measures):
        r = {**record_of(setting, d, condition, seed, protocol, simulator), "measures": measures,
             "when": time.strftime("%Y-%m-%d %H:%M")}
        known[_key(r)] = r
        STORE.mkdir(parents=True, exist_ok=True)
        with store.open("a", encoding="utf-8") as f:
            f.write(json.dumps(r) + "\n")

    if simulator == "gpu" and not dry:  # the settings nothing is known of, in the same batches
        new = [(s, d) for s, d in zip(settings, described)
               if all(_key(record_of(s, d, c, seed, protocol, simulator)) not in known for c in conditions for seed in seeds)]
        if len(new) > 1:
            start, done = time.time(), 0
            for rows in _call_together(str(folder), [s for s, _ in new], conditions, seeds, gpu):
                for n, condition, seed, measures in rows:
                    keep(*new[n], condition, seed, measures)
                done += len(rows)
                print(f"  ran {done} jobs of {len(new) * len(conditions) * len(seeds)}, {len(new)} settings together, in "
                      f"{(time.time() - start) / 60:.1f} min", flush=True)
    rows_of = []
    for setting, d in zip(settings, described):
        missing = [s for s in seeds
                   if any(_key(record_of(setting, d, c, s, protocol, simulator)) not in known for c in conditions)]
        if dry:
            print(f"  {name_of(setting):<40} {' '.join(d['prints'].values())}  "
                  f"{len(missing) * len(conditions)} jobs to run")
            continue
        if missing:
            start = time.time()
            got = _call(str(folder), setting, conditions, missing, gpu, False)
            for row in got:
                keep(setting, d, row["condition"], row["seed"], row["measures"])
            print(f"  ran {name_of(setting)}: {len(got)} jobs in {(time.time() - start) / 60:.1f} min", flush=True)
        rows_of.append({(c, s): known[_key(record_of(setting, d, c, s, protocol, simulator))]["measures"]
                        for c in conditions for s in seeds})
    return rows_of


# the table


def table(settings, rows_of, seeds, conditions, keys, terms, z: float) -> tuple[str, list[tuple]]:
    """The base and each setting: each measure's mean and standard error over the seeds, the objective, its paired
    difference with the base and the verdict. Also the settings as (setting, difference, error, verdict)."""
    from ....report import mean_se

    columns = [(c, k) for c in conditions for k in keys]
    heads = [k if len(conditions) == 1 else f"{c}:{k}" for c, k in columns]
    width = max(len(name_of(s)) for s in settings) + 2
    col = max(13, *(len(h) + 2 for h in heads),
              *(len(mean_se([rows[c, s][k] for s in seeds])) + 2 for rows in rows_of for c, k in columns))
    lines = [f"  {'setting':<{width}}" + "".join(f"{h:>{col}}" for h in heads)
             + f"{'objective':>{col}}{'against base':>16}  verdict"]
    base = objective(rows_of[0], terms, seeds)
    judged = []
    for n, setting in enumerate(settings):
        rows = rows_of[n]
        cells = "".join(f"{mean_se([rows[c, s][k] for s in seeds]):>{col}}" for c, k in columns)
        mine = objective(rows, terms, seeds)
        line = f"  {name_of(setting):<{width}}{cells}{mean_se(mine):>{col}}"
        if n:
            diff, se, count = paired(base, mine)
            word = verdict(diff, se, z)
            judged.append((setting, diff, se, word))
            line += f"{f'{diff:+.2f} ± {se:.2f}':>16}  {word}" + (f" ({count} seeds)" if count < len(seeds) else "")
        lines.append(line)
    return "\n".join(lines), judged


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang tune", description=__doc__.split("\n\n")[0])
    parser.add_argument("folder")
    parser.add_argument("--knob", action="append", default=[], metavar="NAME=v1,v2",
                        help="a `?NAME` of the values files and the values to try (a set: NAME=key=1;key=2)")
    parser.add_argument("--base", action="append", default=[], metavar="NAME=value",
                        help="a knob set in the base and in every setting")
    parser.add_argument("--grid", action="store_true", help="every combination of the knobs' values")
    parser.add_argument("--condition", default=None, help="conditions, comma-separated (the protocol's first)")
    parser.add_argument("--objective", default=None, help="measure, condition:measure, or a sum or difference")
    parser.add_argument("--seeds", default="search", help="search (0 to 11), validation (12 to 19), a:b, or a list")
    parser.add_argument("--gpu", default=None, help="copies at a time on the GPU; Brian2 without")
    parser.add_argument("--z", type=float, default=Z, help="standard errors a difference must pass (2)")
    parser.add_argument("--dry", action="store_true", help="print the settings and what is left to run")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--describe", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    from ..viewer.page import resolve

    folder = resolve(args.folder)
    if args.worker:
        _worker(str(folder), [c for c in (args.condition or "").split(",") if c],
                [int(s) for s in args.seeds.split(",")], args.gpu, args.describe)
        return
    seeds = seeds_of(args.seeds)
    base = dict(kv.split("=", 1) for kv in args.base)
    # a set's override is written `key=value,...`; on the command line its values are separated by `;`
    knobs: dict[str, list[str]] = {}
    for kv in args.knob:  # a knob given twice: its values added
        knobs.setdefault(kv.split("=", 1)[0], []).extend(v.replace(";", ",") for v in kv.split("=", 1)[1].split(","))
    settings = [base] + [{**base, **s} for s in settings_of(knobs, args.grid)]
    protocol = protocol_print(folder)
    simulator = "gpu" if args.gpu else "brian2"
    store = STORE / f"{folder.name}.jsonl"
    known = load(store)

    first = _call(str(folder), base, [], [], None, True)  # the protocol's conditions and measures
    conditions = args.condition.split(",") if args.condition else first["conditions"][:1]
    keys = first["keys"]
    terms = objective_terms(args.objective or keys[0], conditions, keys)
    described = [_call(str(folder), s, conditions, [], None, True) for s in settings]
    same = [name_of(s) for s, d in zip(settings[1:], described[1:]) if d["prints"] == described[0]["prints"]]
    if same:  # a knob the circuit does not read, or a value it already has: the same network as the base
        print(f"  the same circuit as the base (a knob not read, or its value as written): {'; '.join(same)}")

    print(f"{folder.name}: {len(settings) - 1} settings and the base, {len(seeds)} seeds ({min(seeds)} to "
          f"{max(seeds)}), {', '.join(conditions)}, on {simulator}; kept in {store.as_posix()}\n")
    rows_of = gather(folder, settings, described, conditions, seeds, args.gpu, protocol, store, known, args.dry)
    if args.dry:
        return
    text, judged = table(settings, rows_of, seeds, conditions, keys, terms, args.z)
    print("\n" + text + "\n")
    gains = sorted((j for j in judged if j[3] == "gain"), key=lambda j: -j[1])
    if args.seeds == "validation":
        print("  On the validation seeds: keep a setting only if it is a gain here too."
              if judged else "  The base on the validation seeds.")
    elif gains:
        best = gains[0][0]
        flags = " ".join(f"--knob {k}={v.replace(',', ';')}" for k, v in best.items() if base.get(k) != v)
        print(f"  Over {args.z:g} standard errors: {'; '.join(name_of(g[0]) for g in gains)}.\n"
              f"  Confirm the best on the validation seeds before keeping it:\n"
              f"    python -m proto.lif.lang tune {args.folder} {flags} --seeds validation"
              + (f" --gpu {args.gpu}" if args.gpu else ""))
    elif judged:
        print(f"  No setting is over {args.z:g} standard errors from the base: keep the values as written.")


if __name__ == "__main__":
    main()
