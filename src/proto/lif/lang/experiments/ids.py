"""Ids and titles of the experiments written as text (`docs/design/experiment_naming.md`).

One experiment is one id, one folder, one doc, one line of the status table
(`docs/experiments/README.md`). The id comes from the path, never
written in a file, so the two cannot drift:

    experiments/lif/08_tokens/l64_bound_walk/                 L64
    experiments/lif/08_tokens/l65a_four_relations/            L65a     (a letter: an experiment inserted)
    experiments/lif/09_map/l66_closed_loop/2_world/        L66.2    (a number: a step, ordered in time)
    experiments/lif/08_tokens/l62_bound_links/faithful/       L62.faithful  (a word: a variant)

A circuit's title is the `title "..."` directive of its `circuit.net` (it makes nothing: fingerprints and shapes do
not see it). `use "L65" @ print` finds a folder by its id, so that moving a folder breaks no `use`; the folders'
names before this scheme are kept as aliases (`ALIASES`), for commands and notes written with them.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
LIF = ROOT / "experiments" / "lif"

EXPERIMENT = re.compile(r"l(\d+)([a-z]?)(?:_([a-z]\w*))?")  # l64_bound_walk, l65a_four_relations
STEP = re.compile(r"(\d+)_([a-z]\w*)")  # 2_world
VARIANT = re.compile(r"[a-z]\w*")  # faithful
ID = re.compile(r"L(\d+)([a-z]?)((?:\.\w+)*)", re.IGNORECASE)
TITLE = re.compile(r'title\s+"([^"]*)"\s*(#.*)?')

# the folders' names before this scheme (under experiments/lif/08_tokens/), by the id they now have
ALIASES = {
    "l62": "L62", "l62_faithful": "L62.faithful", "l63": "L63", "l64": "L64", "l65": "L65", "l65a": "L65a",
    "l66": "L66.1", "l66_world": "L66.2", "l66_explore": "L66.3",
}
# other folders renamed, by their path in `use` (`{"lib/old": "lib/new"}`)
FOLDER_ALIASES: dict[str, str] = {}


def id_of(folder: Path) -> str | None:
    """The id of an experiment's folder (or of one of its steps or variants), from its path; None outside
    `experiments/lif/<family>/` or for a name that does not follow the scheme."""
    try:
        parts = Path(folder).resolve().relative_to(LIF.resolve()).parts
    except ValueError:
        return None
    if len(parts) < 2 or not (m := EXPERIMENT.fullmatch(parts[1])):
        return None
    ident = f"L{int(m.group(1)):02d}{m.group(2)}"
    for sub in parts[2:]:
        if s := STEP.fullmatch(sub):
            ident += f".{int(s.group(1))}"
        elif VARIANT.fullmatch(sub):
            ident += f".{sub}"
        else:
            return None
    return ident


def is_id(text: str) -> bool:
    return ID.fullmatch(text.strip()) is not None


def normal(ident: str) -> str:
    """`l66.2`, `L66.2`, `L066.2` as `L66.2`."""
    m = ID.fullmatch(ident.strip())
    if not m:
        raise ValueError(f"not an id: {ident!r}")
    return f"L{int(m.group(1)):02d}{m.group(2).lower()}{m.group(3).lower()}"


def index() -> dict[str, Path]:
    """Every circuit under `experiments/lif/` by its id."""
    out: dict[str, Path] = {}
    for net in sorted(LIF.rglob("circuit.net")):
        if "__pycache__" in net.parts:
            continue
        ident = id_of(net.parent)
        if ident is None:
            continue
        if ident in out:
            raise ValueError(f"two folders have the id {ident}: {out[ident]} and {net.parent}")
        out[ident] = net.parent
    return out


def find(ident: str) -> Path:
    """The folder of an id (`L66.2`, any case), or of an old folder name (`l66_world`)."""
    key = ident.strip()
    if key.lower() in ALIASES:
        key = ALIASES[key.lower()]
    known = index()
    found = known.get(normal(key))
    if found is None:
        near = [i for i in known if i.startswith(normal(key) + ".")]
        raise FileNotFoundError(f"no experiment {ident}" + (f" (its steps: {', '.join(near)})" if near else ""))
    return found


def title_of(folder: Path) -> str | None:
    """The `title "..."` of a folder's own `circuit.net` (not of the circuits it uses), or None."""
    net = Path(folder) / "circuit.net"
    if not net.is_file():
        return None
    for line in net.read_text(encoding="utf-8").splitlines():
        if m := TITLE.fullmatch(line.strip()):
            return m.group(1)
    return None


def label(folder: Path) -> str:
    """`L66.2 The moves carried out in the world`: the id and title, as far as the folder has them."""
    words = [w for w in (id_of(folder), title_of(folder)) if w]
    return " ".join(words) if words else Path(folder).name


def stem(folder: Path) -> str:
    """A file name for what a tool writes about a folder: its id (`l66.2`), else the folder's name."""
    ident = id_of(folder)
    return ident.lower() if ident else Path(folder).name


def description_of(folder: Path) -> str:
    """The circuit's description: the comment lines that open its `circuit.net` (after its `title`, before its first
    statement), joined as one text, as a docstring is."""
    net = Path(folder) / "circuit.net"
    if not net.is_file():
        return ""
    lines = []
    for line in net.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if TITLE.fullmatch(text) or (not text and not lines):
            continue
        if not text.startswith("#"):
            break
        lines.append(text[1:].strip())
    return " ".join(w for w in lines if w)


TRACES = ROOT / "results" / "traces"


def pages_folder(folder: Path) -> Path:
    """Where the pages of a folder go: `results/traces/` laid out as `experiments/` down to the family
    (`results/traces/lif/08_tokens/` for L62, `results/traces/lif/09_map/` for L66.2); `results/traces/` for a folder
    outside `experiments/lif/<family>/` (the playground)."""
    try:
        parts = Path(folder).resolve().relative_to(LIF.resolve()).parts
    except ValueError:
        return TRACES
    return TRACES / "lif" / parts[0] if len(parts) >= 2 else TRACES


def short_marker(page: Path) -> Path:
    """The file beside a short page that says what it leaves out (none beside a whole page)."""
    return page.with_name(page.stem + ".short.txt")
