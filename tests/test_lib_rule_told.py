"""lib/rule_told against the experiment it was made from: it gives L101's circuit. No simulation."""

from pathlib import Path

import pytest

from proto.lif.circuit import shape
from proto.lif.lang import compile_net

EXPERIMENTS = Path(__file__).parents[1] / "experiments"
L101, LIBRARY = EXPERIMENTS / "lif" / "14_communication" / "l101_rule_told", EXPERIMENTS / "lib" / "kinds" / "rule_told"


def test_the_library_gives_the_circuit_of_l101():
    if not (L101 / "circuit.net").is_file():
        pytest.skip("l101_rule_told is not in this checkout")
    assert shape(compile_net(LIBRARY)[1].circuit()) == shape(compile_net(L101, "told")[1].circuit())
