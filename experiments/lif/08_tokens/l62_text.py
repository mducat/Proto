"""L62 with its circuit read from `l62/circuit.net` (the text form written for reading), on L62's protocol and
measures: the check that the readable circuit is the same network as `l62_lif_bound_links.net_of`.

The two have one shape (`circuit.shape`: the same graph with other names) but not one fingerprint: the names set
the synapses drawn and the order of populations Brian2's layout of the noise, so the two give other numbers seed by
seed and should give the same means within their standard errors. The text form names its inputs and its answer
in words; the protocol's names are mapped onto them here.

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l62_text.py
L62T_GPU=n (8 is best), L62T_ONLY, L62T_TRACE; L62_SEEDS, L62_N as L62's.
"""

import re
from pathlib import Path

from proto.experiments import on_path

on_path()
import l62_lif_bound_links as l62  # noqa: E402

from proto.lif.experiment import Experiment  # noqa: E402
from proto.lif.netlang import build as build_text  # noqa: E402

FOLDER = Path(__file__).parent / "l62"
NAMES = [(r"obj_(\d+)", r"object_\1"), (r"rel_(\d+)", r"relation_\1"), (r"orig_(\d+)", r"origin_\1"),
         (r"clear_ans", "clear_answer"), (r"ans_(\d+)", r"answer_\1")]


def renamed(name: str) -> str:
    """A population of the protocol, by the name the text form gives it."""
    for pattern, repl in NAMES:
        if re.fullmatch(pattern, name):
            return re.sub(pattern, repl, name)
    return name


class Renamed:
    """A bench read by the protocol's names."""

    def __init__(self, bench):
        self.bench = bench

    def rate(self, name: str, start: float, end: float) -> float:
        return self.bench.rate(renamed(name), start, end)


def schedule(job):
    events, end, info = l62.schedule(job)
    return [(t, renamed(name), on) for t, name, on in events], end, info


def measure(bench, info) -> dict:
    return l62.measure(Renamed(bench), info)


EXPERIMENT = Experiment("L62T", build_text(FOLDER), schedule, measure, l62.CONDITIONS, l62.KEYS, l62.SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(l62.SEEDS)} seeds ({l62.SEEDS.start} to {l62.SEEDS.stop - 1}), L62's circuit read from "
                    f"l62/circuit.net", width=12)


if __name__ == "__main__":
    main()
