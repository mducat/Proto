"""Run an experiment written as text: a circuit's folder with its `circuit.net` and `circuit.protocol`.

    .venv\\Scripts\\python -m proto.lif.lang.run L62 --gpu 8              # or its folder, experiments/lif/08_tokens/l62_bound_links

`--gpu n` runs n copies at a time on the GPU (`--gpu 1`: every job as one network), else the jobs run on Brian2 in
parallel processes; `--only` picks conditions (comma-separated), `--trace` prints each seed's reads. They set the
experiment's environment (`L62T_GPU`, `L62T_ONLY`, `L62T_TRACE`), which can be set instead. Run from PowerShell for
Brian2 (Cython).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from .ids import label
from .protocol import experiment


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang.run")
    parser.add_argument("folder")
    parser.add_argument("--gpu", default=None, help="copies at a time on the GPU (1: all as one network)")
    parser.add_argument("--only", default=None, help="conditions, comma-separated")
    parser.add_argument("--trace", action="store_true", help="print each seed's reads")
    args = parser.parse_args(argv)
    from .page import resolve

    args.folder = str(resolve(args.folder))
    e = experiment(args.folder)
    for key, value in (("GPU", args.gpu), ("ONLY", args.only), ("TRACE", "1" if args.trace else None)):
        if value is not None:
            os.environ[f"{e.name}_{key}"] = value
    seeds = list(e.seeds)
    e.main(f"{label(Path(args.folder))}: {len(seeds)} seeds ({min(seeds)} to {max(seeds)}), "
           f"{Path(args.folder).as_posix()}", width=12)


if __name__ == "__main__":
    main()
