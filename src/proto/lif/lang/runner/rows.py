"""The rows of a run kept in a file: for every condition and seed the measures, each question with how it ended and
its causes, the reads and the expectations that failed. `run` and `triage` write them as the batches finish, so that a
failure in a report is looked at without running it again, and a run that is stopped keeps what it had done:

    .venv\\Scripts\\python -m proto.lif.lang run L92 --gpu          # ... rows kept in results/rows/L92_2026-12-13_0215.json
    .venv\\Scripts\\python -m proto.lif.lang triage --from results/rows/L92_2026-12-13_0215.json

`results/rows/` is ignored by git; a report's rows are kept beside its table with `--save results/lNN_<slug>_gpu.json`.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[5]
ROWS = ROOT / "results" / "rows"
OWN = ("questions", "trace", "expects")  # what a row holds beside its measures


def plain(x):
    """A value as JSON holds it: numpy's numbers as numbers (nan as null), what JSON has no form for as text."""
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set, np.ndarray)):
        return [plain(v) for v in x]
    if isinstance(x, np.generic):
        x = x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x if x is None or isinstance(x, (bool, int, float, str)) else str(x)


def code() -> dict:
    """The commit the run was made from, and the files of the code and the experiments that differ from it. On a rented machine,
    which has no repository, what `proto.remote` wrote beside the code."""
    if (ROOT / "COMMIT.json").is_file():
        return json.loads((ROOT / "COMMIT.json").read_text(encoding="utf-8"))

    def git(*args):
        done = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8")
        return done.stdout if done.returncode == 0 else ""

    try:
        changed = git("status", "--porcelain", "--", "src", "experiments").splitlines()
        return {"commit": git("rev-parse", "--short", "HEAD").strip() or None, "changed": [c[3:] for c in changed]}
    except OSError:  # no git at hand
        return {"commit": None, "changed": []}


class Rows:
    """The file of a run's rows. `start(circuits)` once the circuits are made, `add(jobs, rows)` after each batch
    (`Experiment.main`'s `keep`), `early(job, row)` as a life ends in a batch on the GPU that goes on: the file is written again whole, in place of the one before."""

    def __init__(self, name: str, header: str, seeds: list[int], keys, again: str | None = None, path=None):
        now = datetime.now()
        self.path = Path(path) if path else ROWS / f"{name}_{now:%Y-%m-%d_%H%M%S}.json"
        self.data = {"experiment": name, "header": header, "date": f"{now:%Y-%m-%d %H:%M}", "command": sys.argv[1:],
                     **code(), "circuits": None, "seeds": list(seeds), "measures": list(keys), "again": again,
                     "rows": {}}

    def start(self, circuits: str) -> None:
        self.data["circuits"] = circuits.strip()

    def add(self, jobs: list[tuple], rows: list[dict]) -> None:
        for condition, seed in jobs:  # those given early, in the order the lives ended
            if condition in self.data["rows"]:
                self.data["rows"][condition] = [r for r in self.data["rows"][condition] if r["seed"] != seed]
        for (condition, seed), row in zip(jobs, rows):
            kept = {"seed": seed, "measures": {k: row[k] for k in self.data["measures"] if k in row}}
            kept |= {k: row[k] for k in OWN if k in row and k != "expects"}
            kept["expects"] = [e for e in row.get("expects", []) if not e["ok"]]
            self.data["rows"].setdefault(condition, []).append(plain(kept))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        part = self.path.with_name(self.path.name + ".part")  # a run stopped while it writes leaves the last whole file
        part.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")
        part.replace(self.path)

    def early(self, job: tuple, row: dict) -> None:
        """The row of a life that has ended in a batch still running; its batch's `add` puts its own in its place."""
        self.add([job], [row])

    def shown(self) -> str:
        """The file as a command names it, from the repository if it is there."""
        path = self.path.resolve()
        return (path.relative_to(ROOT) if path.is_relative_to(ROOT) else path).as_posix()


def load(path) -> dict:
    """A file of rows. Those `triage --save` wrote before 2026-12-13 hold no seed in a row: given by their order."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for rows in data["rows"].values():
        for seed, row in zip(data["seeds"], rows):
            row.setdefault("seed", seed)
    return data
