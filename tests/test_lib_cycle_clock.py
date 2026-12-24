"""lib/cycle_clock against the experiment it was made from: it gives L99's circuit. No simulation."""

from pathlib import Path

import pytest

from proto.lif.circuit import shape
from proto.lif.lang import compile_net

EXPERIMENTS = Path(__file__).parents[1] / "experiments"
L99, LIBRARY = EXPERIMENTS / "lif" / "13_time" / "l99_own_pace", EXPERIMENTS / "lib" / "kinds" / "cycle_clock"


def test_the_library_gives_the_circuit_of_l99():
    if not (L99 / "circuit.net").is_file():
        pytest.skip("l99_own_pace is not in this checkout")
    assert shape(compile_net(LIBRARY)[1].circuit()) == shape(compile_net(L99, "tracked")[1].circuit())
