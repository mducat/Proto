"""Build the page of an experiment written as text, asking which one: its id (`L62`, `l66.2`, any case), a folder's
name from before the ids (`l66_world`) or another folder's name (`playground`), looked up among the folders under
`experiments/` that hold a `circuit.net`, run on the GPU and shown as the viewer's page (`proto.lif.lang.viewer.view`),
opened in the browser.

    .venv\\Scripts\\python -m proto.lif.lang page                    # asks which experiment, listing them
    .venv\\Scripts\\python -m proto.lif.lang page L64 --until 12000  # the rest goes to proto.lif.lang.viewer.view
    view.pyw (double-click)                                          # the same in a small window

`--cpu` runs on Brian2 instead of the GPU, `--lite` as logic (`proto.lif.sim.lite`: a boolean per population, the
same page; never a result), `--gates` as its gates (`proto.lif.sim.gates`, the same page); `--no-open` writes the page without opening it. A run asked again is
drawn from the cache (`proto.lif.lang.viewer.view`); `--fresh` runs it again.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
EXPERIMENTS = ROOT / "experiments"


def folders() -> dict[str, Path]:
    """Every experiment written as text, by its id in lower case (`l66.2`, `proto.lif.lang.experiments.ids`), else by the name
    of its folder (`playground`)."""
    from ..experiments.ids import id_of

    found = [p.parent for p in sorted(EXPERIMENTS.rglob("circuit.net")) if "__pycache__" not in p.parts
             and ".pins" not in p.parts]
    named = {f.name.lower(): f for f in found if id_of(f) is None}
    return named | {id_of(f).lower(): f for f in found if id_of(f) is not None}  # an id is never shadowed by a name


def resolve(name: str) -> Path:
    """The folder of an experiment: a path to it, from here or from `experiments/` (`lif/08_tokens/l64_bound_walk`),
    its id (`L66.2`, any case), a folder's name from before the ids (`l66_world`, `ids.ALIASES`), a prefix only one id
    has, or a word only one folder's path or title has (`world`). Every tool of the package takes its folder so."""
    from ..experiments.ids import ALIASES, FOLDER_ALIASES, id_of, title_of

    path = Path(name)
    if (path / "circuit.net").is_file():
        return path.resolve()
    if (EXPERIMENTS / path / "circuit.net").is_file():
        return (EXPERIMENTS / path).resolve()
    if (moved := FOLDER_ALIASES.get(path.as_posix().removeprefix("experiments/"))) is not None:
        return (EXPERIMENTS / moved).resolve()
    known, key = folders(), name.strip().lower()
    key = ALIASES.get(key, key).lower()
    if key in known:
        return known[key]
    matches = [k for k in known if k.startswith(key)]
    if not matches:  # a word of the folder's path or of its title
        matches = [k for k, f in known.items()
                   if key in f"{f.relative_to(EXPERIMENTS).as_posix()} {title_of(f) or ''}".lower()]
    if len(matches) > 1:  # a folder with an id before a stray one (a copy made to try something)
        matches = [k for k in matches if id_of(known[k]) is not None] or matches
    if len(matches) == 1:
        return known[matches[0]]
    raise SystemExit(f"no experiment {name!r}" + (f" (several match: {', '.join(matches)})" if matches else "")
                     + f"; known: {', '.join(known)}")


def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    gpu = "--cpu" not in argv
    lite = "--lite" in argv
    gates = "--gates" in argv
    open_page = "--no-open" not in argv
    argv = [a for a in argv if a not in ("--cpu", "--no-open", "--lite", "--gates")]
    if argv and not argv[0].startswith("-"):
        name, rest = argv[0], argv[1:]
    else:
        known = folders()
        print("Experiments: " + ", ".join(known))
        name, rest = input("Which experiment? ").strip().lstrip("﻿"), argv
        if not name:
            raise SystemExit("no experiment given")
    folder = resolve(name)
    from ..experiments.ids import gate_only

    if gate_only(folder):  # a gate experiment runs only as its gates
        gates, lite = True, False
    try:
        shown = folder.relative_to(ROOT).as_posix()
    except ValueError:
        shown = folder.as_posix()
    print(f"{shown}, " + ("as its gates (--gates)" if gates else "as logic (--lite)" if lite else f"on the {'GPU' if gpu else 'CPU (Brian2)'}"))
    from .view import main as view

    view([shown, *(["--gates"] if gates else ["--lite"] if lite else ["--gpu"] if gpu else []),
          *(["--open"] if open_page else []), *rest])


if __name__ == "__main__":
    main()
