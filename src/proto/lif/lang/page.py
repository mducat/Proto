"""Build the page of an experiment written as text, asking which one: its name (`l62`, `L64`, `playground`, any case)
is looked up among the folders under `experiments/` that hold a `circuit.net`, run on the GPU and shown as the
viewer's page (`proto.lif.lang.view`), opened in the browser.

    .\\view.ps1                      # asks which experiment, listing them
    .\\view.ps1 l64 --until 12000    # the rest goes to proto.lif.lang.view (--seed, --until, --only, --all, --out)
    .venv\\Scripts\\python -m proto.lif.lang.page L62

`--cpu` runs on Brian2 instead of the GPU; `--no-open` writes the page without opening it.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
EXPERIMENTS = ROOT / "experiments"


def folders() -> dict[str, Path]:
    """Every experiment written as text, by the name of its folder (lower case)."""
    return {p.parent.name.lower(): p.parent for p in sorted(EXPERIMENTS.rglob("circuit.net"))
            if "__pycache__" not in p.parts}


def resolve(name: str) -> Path:
    """The folder of an experiment: a path to it, from here or from `experiments/` (`lif/08_tokens/l64`), its
    folder's name (`l64`), or a prefix only one folder has. Every tool of the package takes its folder so."""
    path = Path(name)
    if (path / "circuit.net").is_file():
        return path.resolve()
    if (EXPERIMENTS / path / "circuit.net").is_file():
        return (EXPERIMENTS / path).resolve()
    known, key = folders(), name.strip().lower()
    if key in known:
        return known[key]
    matches = [k for k in known if k.startswith(key)]
    if len(matches) == 1:
        return known[matches[0]]
    raise SystemExit(f"no experiment {name!r}" + (f" (several match: {', '.join(matches)})" if matches else "")
                     + f"; known: {', '.join(known)}")


def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    gpu = "--cpu" not in argv
    open_page = "--no-open" not in argv
    argv = [a for a in argv if a not in ("--cpu", "--no-open")]
    if argv and not argv[0].startswith("-"):
        name, rest = argv[0], argv[1:]
    else:
        known = folders()
        print("Experiments: " + ", ".join(known))
        name, rest = input("Which experiment? ").strip().lstrip("﻿"), argv
        if not name:
            raise SystemExit("no experiment given")
    folder = resolve(name)
    try:
        shown = folder.relative_to(ROOT).as_posix()
    except ValueError:
        shown = folder.as_posix()
    print(f"{shown}, on the {'GPU' if gpu else 'CPU (Brian2)'}")
    from .view import main as view

    view([shown, *(["--gpu"] if gpu else []),
          *(["--open"] if open_page else []), *rest])


if __name__ == "__main__":
    main()
