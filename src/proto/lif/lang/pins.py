"""Copies of the folders a `use "folder" @ print` pins, so that an experiment still runs once the folder it uses has
changed. Each time a pinned `use` resolves, the folder's `circuit.*` files are copied to `experiments/.pins/` under
the print found (`net_<shape>` for a `.net`, `params_<print>`, `consts_<print>` for the values files), unless a copy
is there already; a `use` whose print no longer matches the folder takes the copy, with a warning, instead of
stopping. The copies are small text files, committed with the experiments, so that a fresh clone runs them too.

A copy keeps the folder it came from (`.origin`, relative to the repository): its own `use`s resolve from there.
"""

from __future__ import annotations

import shutil
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PINS = ROOT / "experiments" / ".pins"
ORIGIN = ".origin"


def origin(folder: Path) -> Path:
    """The folder a copy came from, or `folder` itself."""
    mark = Path(folder) / ORIGIN
    return ROOT / mark.read_text(encoding="utf-8").strip() if mark.is_file() else Path(folder)


def keep(folder: Path, kind: str, found: str) -> Path:
    """`folder`'s `circuit.*` files copied under `kind_found` in the store, unless there already."""
    dest = PINS / f"{kind}_{found[:12]}"
    if not dest.is_dir():
        dest.mkdir(parents=True)
        for f in sorted(Path(folder).glob("circuit.*")):
            shutil.copyfile(f, dest / f.name)
        source = origin(folder).resolve()
        try:
            source = source.relative_to(ROOT)
        except ValueError:  # a folder outside the repository: its absolute path
            pass
        (dest / ORIGIN).write_text(source.as_posix() + "\n", encoding="utf-8")
    return dest


def kept(kind: str, pin: str) -> Path | None:
    found = sorted(PINS.glob(f"{kind}_{pin}*")) if PINS.is_dir() else []
    return found[0] if found else None


def resolve_pin(folder: Path, pin: str, kind: str, print_of, label: str, where: str = "") -> Path:
    """The folder a `use "label" @ pin` reads: `folder` if `print_of(folder)` starts with `pin` (and then a copy is
    kept), else the copy kept at that print, with a warning; with neither, the compiler stops."""
    found = print_of(folder)
    if found.startswith(pin):
        keep(folder, kind, found)
        return folder
    copy = kept(kind, pin)
    if copy is not None:
        warnings.warn(f'{where}use "{label}" @ {pin}: that folder now gives {found}; the copy kept at {pin} '
                      f"({_shown(copy)}) is used", stacklevel=2)
        return copy
    raise ValueError(f'{where}use "{label}" @ {pin}: that folder now gives {found}: it changed since it was pinned, '
                     f"and no copy is kept at {pin} (experiments/.pins). Check what changed, then pin it at {found}")


def _shown(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()
