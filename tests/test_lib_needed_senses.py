"""lib/emergent/needed_senses against the experiment it was made from: S18's bench, its own lines of the rule taken out and the library's three
functions called where they stood, is the same circuit. No simulation."""

import re
import shutil
from pathlib import Path

import pytest

from proto.lif.circuit import shape
from proto.lif.lang import compile_net

EXPERIMENTS = Path(__file__).parents[1] / "experiments"
BENCH = EXPERIMENTS / "emergent" / "s18_what_acts_need" / "1_bench"
USE = 'use "lib/emergent/needed_senses"\n'


def cut(text: str, start: str, end: str, put: str) -> str:
    """`text` with what goes from `start` to just before `end` replaced: each has to be there once."""
    assert text.count(start) == 1, start
    i = text.index(start)
    j = text.index(end, i)
    return text[:i] + put + text[j:]


def with_library(folder: Path) -> Path:
    """S18's bench written on the library, in `folder`."""
    shutil.copytree(EXPERIMENTS / "lib" / "emergent" / "needed_senses", folder / "lib" / "emergent" / "needed_senses")
    bench = folder / "bench"
    bench.mkdir()
    net = (BENCH / "circuit.net").read_text(encoding="utf-8")
    net = cut(net, "        for q in range(SENSES):\n            for i in SENSE_LINES[q]:\n                line[i] = told[i] & heard[q]",
              "    bus case : UNITS", "        hear_needed(errand)\n")
    net = cut(net, 'if HEARD:\n    part "what the act was chosen on', "if CURIOUS:",
              "if HEARD:\n    came = any(arrived, gained, met_any)\n    find_needed(came)\n\n")
    net = cut(net, 'if CURIOUS:\n    part "an act tried to find out"', "if FEE_ON:",
              "if CURIOUS:\n    nothing_came = lull & !brought & !renewed & !errand_over\n    try_out(nothing_came)\n\n")
    net = cut(net, "        looked = choosing & chosen_any\n", "        settled_go = tonic & !looked", "")
    title, rest = net.split("\n", 1)
    (bench / "circuit.net").write_text(f"{title}\n{USE}{rest}", encoding="utf-8")
    params = (BENCH / "circuit.params").read_text(encoding="utf-8")
    params = cut(params, "# what an act was chosen on,", "# the fixed step for an act", "came : w=9\nnothing_came : AND\n")
    params = re.sub(r"(?m)^told, line( *):", r"told    \1:", params)
    (bench / "circuit.params").write_text(USE + params, encoding="utf-8")
    (bench / "circuit.consts").write_text(USE + (BENCH / "circuit.consts").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.copy(BENCH / "circuit.protocol", bench / "circuit.protocol")
    return bench


@pytest.mark.parametrize("condition", ["heard curious patient fee", "heard patient coincidence"])
def test_the_library_gives_the_circuit_of_s18(tmp_path, condition, monkeypatch):
    for name, value in (("THING", "1"), ("TOSS", "1")):
        monkeypatch.setenv(name, value)
    assert shape(compile_net(with_library(tmp_path), condition)[1].circuit()) == shape(compile_net(BENCH, condition)[1].circuit())
