"""Where the spiking core's experiments live: `experiments/lif/<family>/lNN_*.py`, a folder per family of
experiments (`FAMILIES`; their docs in `docs/experiments/lif/<family>/`, each with a README).

An experiment builds on earlier ones by importing them by name (`import l45_lif_amplified_steps as l45`), from
whichever family: `on_path()` puts every family's folder on `sys.path` first. `lif_path(name)` finds an experiment's
file (the viewers load circuits from them)."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # src/proto/experiments.py -> the project's root
LIF = ROOT / "experiments" / "lif"

# family: (first, last) experiment, what it asks; the last family is open (999), a new one closes it
FAMILIES = {
    "01_core": (1, 18, "the spiking workspace, chains, a world with needs: the rate model's results again in spikes"),
    "02_motifs": (19, 26, "small circuits tested alone and composed, a planner on a grid, its transitions learned"),
    "03_facts": (27, 31, "facts held as roles, stored in one presentation, recalled in chains across relations"),
    "04_programs": (32, 37, "programs of chains run by the network on its own clock, on units recruited by use"),
    "05_search": (38, 47, "a path between two objects found by trying, guided by a wave; its generalization, margins"),
    "06_memory": (48, 49, "working memory held in the synapses, read by pulses"),
    "07_walk": (50, 52, "a path walked one step at a time, the step repeated in place of the programs listed"),
    "08_tokens": (53, 65, "replicated modules: objects held as tokens in identical modules linked in a direction"),
    "09_map": (66, 68, "acting in a world, a map explored and stored, knowledge of other kinds placed on it"),
    "10_questions": (69, 75, "questions of several relations held by the network, conclusions stored, definitions applied"),
    "11_puzzles": (76, 80, "a goal barred by doors: what is left to do, taken up again; facts found by trying"),
    "12_rules": (81, 97, "kinds deduced from traits, rules on kinds learnt, revised, chained, used while exploring"),
    "13_time": (98, 100, "cycles foreseen, a clock of the network's own, when to leave"),
    "14_communication": (101, 109, "two agents: rules told and said, knowledge split, signs agreed, heard, taught, ordered"),
    "15_essay": (110, 121, "back to the essay: the workspace in the network that reasons, writing by what was not predicted"),
    "16_relations": (122, 122, "relations not named: the kinds of relation found by the network, and what each lets it infer"),
    "17_agent": (123, 999, "one agent: what L110 to L122 built, in one network that asks, supposes, tries and learns with nobody asking"),
}


def family_of(number: int) -> str:
    """The family of experiment L`number`."""
    return next(name for name, (first, last, _) in FAMILIES.items() if first <= number <= last)


def on_path() -> None:
    """Every family's folder on `sys.path`, so the experiments import each other by name."""
    for name in reversed(list(FAMILIES)):
        folder = str(LIF / name)
        if folder not in sys.path:
            sys.path.insert(0, folder)


def lif_path(name: str) -> Path:
    """The file of experiment `name` (e.g. "l45_lif_amplified_steps")."""
    path = LIF / family_of(int(re.match(r"l(\d+)", name)[1])) / f"{name}.py"
    if not path.exists():
        raise FileNotFoundError(f"{path} not found")
    return path
