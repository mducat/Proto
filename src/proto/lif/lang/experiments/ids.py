"""Ids and titles of the experiments written as text (`docs/design/experiment_naming.md`).

One experiment is one id, one folder, one doc, one line of the status table
(`docs/experiments/README.md`). The id comes from the path, never
written in a file, so the two cannot drift:

    experiments/lif/08_tokens/l64_bound_walk/                 L64
    experiments/lif/08_tokens/l65a_four_relations/            L65a     (a letter: an experiment inserted)
    experiments/lif/09_map/l66_closed_loop/2_world/        L66.2    (a number: a step, ordered in time)
    experiments/lif/08_tokens/l62_bound_links/faithful/       L62.faithful  (a word: a variant)
    experiments/gate/g01_push_one_box/                        G01      (a gate experiment: run only as its gates)
    experiments/emergent/s01_one_column/                      S01      (a circuit whose operators are not wired)

Gate experiments (`experiments/gate/gNN_<slug>/`, no families) are developed and run only as their gates
(`proto.lif.sim.gates`, `gate_only`): every tool runs them so, whatever simulator it is asked for.
Emergent experiments (`experiments/emergent/sNN_<slug>/`, no families; docs/design/emergent_circuits.md) run as those of
`experiments/lif/` do, on the GPU or Brian2.

A circuit's title is the `title "..."` directive of its `circuit.net` (it makes nothing: fingerprints and shapes do
not see it). `use "L65" @ print` finds a folder by its id, so that moving a folder breaks no `use`; the folders'
names before this scheme are kept as aliases (`ALIASES`), for commands and notes written with them.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
LIF = ROOT / "experiments" / "lif"
GATE = ROOT / "experiments" / "gate"  # experiments run only as their gates (`gate_only`)
EMERGENT = ROOT / "experiments" / "emergent"  # self-organised circuits (docs/design/emergent_circuits.md)

EXPERIMENT = re.compile(r"l(\d+)([a-z]?)(?:_([a-z]\w*))?")  # l64_bound_walk, l65a_four_relations
STEP = re.compile(r"(\d+)_([a-z]\w*)")  # 2_world
GATE_EXPERIMENT = re.compile(r"g(\d+)([a-z]?)(?:_([a-z]\w*))?")  # g01_push_one_box
EMERGENT_EXPERIMENT = re.compile(r"s(\d+)([a-z]?)(?:_([a-z]\w*))?")  # s01_one_column
VARIANT = re.compile(r"[a-z]\w*")  # faithful
ID = re.compile(r"([LGS])(\d+)([a-z]?)((?:\.\w+)*)", re.IGNORECASE)
TITLE = re.compile(r'title\s+"([^"]*)"\s*(#.*)?')

# the folders' names before this scheme (under experiments/lif/08_tokens/), by the id they now have
ALIASES = {
    "l62": "L62", "l62_faithful": "L62.faithful", "l63": "L63", "l64": "L64", "l65": "L65", "l65a": "L65a",
    "l66": "L66.1", "l66_world": "L66.2", "l66_explore": "L66.3",
}
# other folders renamed, by their path in `use` (`{"lib/old": "lib/new"}`): the circuits and the pinned copies written
# before keep the old path
FOLDER_ALIASES: dict[str, str] = {
    f"lib/{name}": f"lib/{group}/{name}"  # the libraries, grouped on 2026-12-24
    for group, names in {
        "map": ("bound_links", "tour_walk", "map", "map_plan", "map_plan_shared"),
        "questions": ("held_question", "held_question_synaptic"),
        "puzzles": ("puzzle", "puzzle_synaptic"),
        "kinds": ("kinds", "kind_rules", "rule_told", "cycle_clock", "surprise_write", "spoken_names"),
        "agent": ("needs_suppose", "agent_looks", "agent_sees", "agent_revises"),
        "emergent": ("learned_order", "recruited_tokens", "lottery_tokens"),
    }.items() for name in names
}


def renamed(path: str) -> str:
    """A path from `experiments/`, of a folder or of a file in it, where it is now (`lib/map/circuit.net` was in the
    folder that is now `lib/map/map`)."""
    here = ROOT / "experiments" / path
    if here.is_file() or is_circuit(here):
        return path
    for old, new in FOLDER_ALIASES.items():
        if path == old or path.startswith(old + "/"):
            return new + path[len(old):]
    return path


def is_circuit(folder: Path) -> bool:
    """Whether a folder holds a circuit's files: `lib/map`, a group of libraries, holds none."""
    return next(Path(folder).glob("circuit.*"), None) is not None


def id_of(folder: Path) -> str | None:
    """The id of an experiment's folder (or of one of its steps or variants), from its path; None outside
    `experiments/lif/<family>/`, `experiments/gate/` and `experiments/emergent/`, or for a name that does not follow the scheme."""
    folder = Path(folder).resolve()
    for root, prefix, pattern, depth in ((LIF, "L", EXPERIMENT, 1), (GATE, "G", GATE_EXPERIMENT, 0),
                                         (EMERGENT, "S", EMERGENT_EXPERIMENT, 0)):
        try:
            parts = folder.relative_to(root.resolve()).parts
        except ValueError:
            continue
        if len(parts) <= depth or not (m := pattern.fullmatch(parts[depth])):
            return None
        ident = f"{prefix}{int(m.group(1)):02d}{m.group(2)}"
        for sub in parts[depth + 1:]:
            if s := STEP.fullmatch(sub):
                ident += f".{int(s.group(1))}"
            elif VARIANT.fullmatch(sub):
                ident += f".{sub}"
            else:
                return None
        return ident
    return None


def gate_only(folder: Path) -> bool:
    """Whether a folder is a gate experiment's (under `experiments/gate/`): run only as its gates
    (`proto.lif.sim.gates`), never on Brian2, the GPU or `--lite`."""
    try:
        Path(folder).resolve().relative_to(GATE.resolve())
    except ValueError:
        return False
    return True


def is_id(text: str) -> bool:
    return ID.fullmatch(text.strip()) is not None


def normal(ident: str) -> str:
    """`l66.2`, `L66.2`, `L066.2` as `L66.2`; `g1` as `G01`."""
    m = ID.fullmatch(ident.strip())
    if not m:
        raise ValueError(f"not an id: {ident!r}")
    return f"{m.group(1).upper()}{int(m.group(2)):02d}{m.group(3).lower()}{m.group(4).lower()}"


def index() -> dict[str, Path]:
    """Every circuit under `experiments/lif/`, `experiments/gate/` and `experiments/emergent/` by its id."""
    out: dict[str, Path] = {}
    for net in [*sorted(LIF.rglob("circuit.net")), *sorted(GATE.rglob("circuit.net")),
                *sorted(EMERGENT.rglob("circuit.net"))]:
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
    outside `experiments/lif/<family>/` (the playground); `results/traces/gate/` for a gate experiment,
    `results/traces/emergent/` for an emergent one."""
    if gate_only(folder):
        return TRACES / "gate"
    if EMERGENT.resolve() in Path(folder).resolve().parents:
        return TRACES / "emergent"
    try:
        parts = Path(folder).resolve().relative_to(LIF.resolve()).parts
    except ValueError:
        return TRACES
    return TRACES / "lif" / parts[0] if len(parts) >= 2 else TRACES


def short_marker(page: Path) -> Path:
    """The file beside a short page that says what it leaves out (none beside a whole page)."""
    return page.with_name(page.stem + ".short.txt")
