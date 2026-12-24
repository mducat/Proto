"""Copies of the folders a `use "folder" @ print` pins, so that an experiment still runs once the folder it uses has
changed. Each time a pinned `use` resolves, the folder's `circuit.*` files are copied to `experiments/.pins/` under
the print found (`net_<shape>` for a `.net`, `params_<print>`, `consts_<print>` for the values files), unless a copy
is there already; a `use` whose print no longer matches the folder takes the copy, with a warning, instead of
stopping. The copies are small text files, committed with the experiments, so that a fresh clone runs them too.

A copy keeps the folder it came from (`.origin`, relative to the repository): its own `use`s resolve from there.

Copies no `use` points to any more are removed (`prune`) each time a new copy is kept: the store holds the copies the
circuits under `experiments/` pin, and those their copies pin in turn; older ones stay in git's history.

    .venv\\Scripts\\python -m proto.lif.lang pins      # the copies, each with what pins it; removes the others
"""

from __future__ import annotations

import re
import shutil
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PINS = ROOT / "experiments" / ".pins"
ORIGIN = ".origin"


def origin(folder: Path) -> Path:
    """The folder a copy came from (where it is now, if it was moved since), or `folder` itself."""
    from .ids import renamed

    mark = Path(folder) / ORIGIN
    if not mark.is_file():
        return Path(folder)
    place = mark.read_text(encoding="utf-8").strip()
    if place.startswith("experiments/"):
        place = "experiments/" + renamed(place.removeprefix("experiments/"))
    return ROOT / place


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
        prune()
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


KINDS = {".net": "net", ".consts": "consts", ".params": "params"}
PINNED = re.compile(r'\s*use\s+"[^"]+"\s*@\s*(\w+)')


def _pins(folder: Path) -> list[tuple[str, str]]:
    """The (kind, print) each pinned `use` of a folder's files asks."""
    out = []
    for f in sorted(Path(folder).glob("circuit.*")):
        if f.suffix in KINDS:
            out += [(KINDS[f.suffix], m.group(1)) for line in f.read_text(encoding="utf-8").splitlines()
                    if (m := PINNED.match(line))]
    return out


def pinned() -> dict[Path, list[str]]:
    """Every copy a circuit needs, with what pins it: the circuits under `experiments/` (not the store), then the
    copies they pin, in turn."""
    folders = sorted({f.parent for f in (ROOT / "experiments").rglob("circuit.*")
                      if PINS not in f.parents and "__pycache__" not in f.parts})
    needed: dict[Path, list[str]] = {}
    todo = [(folder, kind, pin) for folder in folders for kind, pin in _pins(folder)]
    while todo:
        folder, kind, pin = todo.pop()
        copy = kept(kind, pin)
        if copy is None:
            continue
        if copy not in needed:
            todo += [(copy, k, p) for k, p in _pins(copy)]
        needed.setdefault(copy, []).append(_shown(folder))
    return needed


def _inside(copy: Path) -> bool:
    """Whether a copy came from a folder of the repository (its `.origin` relative), not from one outside it."""
    mark = copy / ORIGIN
    return mark.is_file() and not Path(mark.read_text(encoding="utf-8").strip()).is_absolute()


def prune() -> list[Path]:
    """The copies of the repository's folders that no circuit needs (`pinned`), removed; copies of folders outside
    it are left, since what pins them is not seen."""
    if not PINS.is_dir():
        return []
    needed = pinned()
    gone = [copy for copy in sorted(PINS.iterdir()) if copy.is_dir() and copy not in needed and _inside(copy)]
    for copy in gone:
        shutil.rmtree(copy)
    return gone


def main() -> None:
    gone = prune()
    for copy, users in sorted(pinned().items()):
        print(f"{copy.name}  pinned by {', '.join(sorted(set(users)))}")
    print(f"removed {len(gone)}: {', '.join(c.name for c in gone)}" if gone else "nothing to remove")


if __name__ == "__main__":
    main()
