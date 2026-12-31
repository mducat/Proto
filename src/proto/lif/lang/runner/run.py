"""Run an experiment written as text: a circuit's folder with its `circuit.net` and `circuit.protocol`.

    .venv\\Scripts\\python -m proto.lif.lang run L62 --gpu 8              # or its folder, experiments/lif/08_tokens/l62_bound_links

`--gpu` runs on the GPU in batches sized by the circuit (about 400,000 neurons a batch, where it is fastest; the same
as `--gpu auto`), `--gpu n` n copies at a time (`--gpu 1`: every job as one network); without it the jobs run on Brian2 in
parallel processes; `--only` picks conditions (comma-separated), `--all` also runs the protocol's `extra` conditions (those a report
leaves out), `--full` runs every seed of a protocol with `contrast` lines (else the run stops once each contrast is
established: `Experiment.main`), `--trace` prints each seed's reads. They set the
experiment's environment (`L62T_GPU`, `L62T_ONLY`, `L62T_ALL`, `L62T_FULL`, `L62T_TRACE`), which can be set instead. Run from PowerShell for
Brian2 (Cython).

The protocol's expectations (`expect found holds over WINDOW`) that failed are listed under each condition's row, by
line, with the seeds and what was seen. The rows of the run (every seed's measures, questions, causes and reads) are
kept as its batches finish (on the GPU, as each life of a batch ends, where the protocol waits on the network) in `results/rows/`, or in the file `--save` names (a report's, beside its table); the last
line says where, and `triage --from` that file lists each failed question without a run (`runner.rows`). `--strict` exits with 1 if one failed (a regression test:
`--only tokens --strict` with `L65_N=2`).
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from ..experiments.ids import label
from .protocol import experiment
from .rows import Rows
from .triage import timeline_of


def asked_for(seeds, report: bool) -> None:
    """Refuses the report seeds unless they are asked for with `--report`: they are the default of `seeds "LNN"`, and a variable
    misnamed (S07A_SEEDS for S07_SEEDS, 2026-12-25) was enough to run on them."""
    from ...config import MORE_REPORT_SEEDS, REPORT_SEEDS

    held = sorted(set(seeds) & {*REPORT_SEEDS, *MORE_REPORT_SEEDS})
    if held and not report:
        raise SystemExit(f"these are report seeds ({held[0]} to {held[-1]}, {len(held)} of them), run once when a setting is final: "
                         "add --report, or name others (the variable of the protocol's `seeds` line: L93_SEEDS=0:4)")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang run")
    parser.add_argument("folder")
    parser.add_argument("--gpu", default=None, nargs="?", const="auto",
                        help="on the GPU: copies at a time (1: all as one network), or sized by the circuit if no number")
    parser.add_argument("--lite", action="store_true",
                        help="as logic, one boolean per population, on the CPU (proto.lif.sim.lite): a check, never a result")
    parser.add_argument("--gates", action="store_true",
                        help="as its gates, one node per operator, event by event (proto.lif.sim.gates): a check, never a result")
    parser.add_argument("--only", default=None, help="conditions, comma-separated")
    parser.add_argument("--report", action="store_true", help="allow the report seeds (100 to 179); refused without it")
    parser.add_argument("--all", action="store_true", help="the protocol's extra conditions too")
    parser.add_argument("--full", action="store_true", help="every seed, even once the protocol's contrasts are established")
    parser.add_argument("--record-all", action="store_true",
                        help="on the GPU, keep every population's spikes, not only those the protocol may read")
    parser.add_argument("--trace", action="store_true", help="print each seed's reads")
    parser.add_argument("--strict", action="store_true", help="exit with 1 if an expectation of the protocol failed")
    parser.add_argument("--save", default=None, help="the file of the rows (by default one of its own in results/rows/)")
    args = parser.parse_args(argv)
    from ..viewer.page import resolve

    again = timeline_of(args.folder)
    args.folder = str(resolve(args.folder))
    e = experiment(args.folder)
    if e.gates_only and (args.gpu or args.lite):
        print(f"{e.name} is a gate experiment (experiments/gate/): run as its gates, --gpu and --lite left aside")
    for key, value in (("LITE", "gates" if args.gates else "1" if args.lite else None), ("GPU", args.gpu), ("ONLY", args.only), ("TRACE", "1" if args.trace else None),
                       ("ALL", "1" if args.all else None), ("FULL", "1" if args.full else None),
                       ("RECORD_ALL", "1" if args.record_all else None)):
        if value is not None:
            os.environ[f"{e.name}_{key}"] = value
    asked_for(e.seeds, args.report)
    seeds = list(e.seeds)
    failed = []

    def after(condition, rows):
        from .triage import histogram

        failed.extend(expectations := failures(rows, seeds))
        lines = expectations + histogram(rows, seeds)  # with `question` or `cause`: `runner.triage`
        if lines:
            print("\n".join(lines))

    upto = "up to " if e.looks(e.env("ONLY", ",".join(e.conditions)).split(","))[0] else ""
    header = f"{label(Path(args.folder))}: {upto}{len(seeds)} seeds ({min(seeds)} to {max(seeds)}), {Path(args.folder).as_posix()}"
    keep = Rows(e.name, header, seeds, e.keys, again, args.save)
    e.main(header, width=12, after=after, keep=keep)
    print(f"  rows kept: {keep.shown()} (each failed question: triage --from it)")
    if args.strict and failed:
        sys.exit(1)


def failures(rows: list[dict], seeds: list[int], shown: int = 3) -> list[str]:
    """The expectations that failed over a condition's rows (one per seed), one line each by statement: how many
    of its checks failed, on which seeds, and what was seen in the first few."""
    by: dict[tuple, list] = {}
    total = 0
    for seed, row in zip(seeds, rows):
        for e in row.get("expects", []):
            total += 1
            by.setdefault((e["line"], e["text"]), []).append((seed, e))
    out = []
    for (line, text), checks in sorted(by.items()):
        bad = [(seed, e) for seed, e in checks if not e["ok"]]
        if not bad:
            continue
        out.append(f"    line {line}: {text}  failed {len(bad)} of {len(checks)}, seeds "
                   + ", ".join(str(s) for s in dict.fromkeys(s for s, _ in bad)))
        for seed, e in bad[:shown]:
            where = f"seed {seed}, {e['window'][0]:.0f} to {e['window'][1]:.0f} ms"
            out.append(f"      {where}" + (f", {e['label']}" if e["label"] is not None else "") + f": {e['detail']}")
    if out:
        out.insert(0, f"    expectations failed ({sum(1 for c in by.values() for _, e in c if not e['ok'])} of {total}):")
    return out


if __name__ == "__main__":
    main()
