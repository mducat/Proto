"""Circuits written as logic (`proto.lif.logic`): each construct's expansion, and L62 written as logic giving the
circuit of its `net_of`, to the fingerprint."""

import pytest

from proto.experiments import on_path
from proto.lif.circuit import fingerprint
from proto.lif.config import LIFConfig
from proto.lif.logic import Logic, any_of, pair
from proto.lif.net import Net


def logic():
    net = Net(LIFConfig())
    L = Logic(net)
    L.tonic = L.source("tonic")
    return net, L


def test_a_gate_relays_its_left_operand_while_the_right_one_fires_and_takes_its_vetoes():
    net, L = logic()
    a, b, v = L.source("a"), L.source("b"), L.source("v")
    L.let("g", a & b & ~v, veto=30.0, w_relay=8.0, w_hold=30.0)
    links = {(p.source, p.target, p.weight) for p in net.circuit().projections}
    assert ("a", "g", 8.0) in links  # the source
    assert ("b", "g_hold", 8.0) in links  # the opener releases the hold
    assert ("v", "g", 30.0) in links  # the veto
    assert L.view().splitlines()[-1] == "  g = a & b & !v"


def test_or_not_and_their_errors():
    net, L = logic()
    xs = L.sources("x", 3)
    L.let("some", any_of(xs), w=5.0)
    L.let("none", ~any_of(xs))
    links = {(p.source, p.target, p.weight) for p in net.circuit().projections}
    assert {("x_0", "some", 5.0), ("tonic", "none", 12.0), ("x_2", "none", 8.0)} <= links
    with pytest.raises(ValueError, match="veto needs its weight"):
        L.let("g", xs[0] & xs[1] & ~xs[2])
    with pytest.raises(ValueError, match="one gate at a time"):
        L.let("h", xs[0] & xs[1] & xs[2])
    with pytest.raises(ValueError, match="nothing opens it"):
        L.let("i", xs[0], w_relay=3.0)


def test_pair_is_a_permutation_of_the_links_and_the_view_folds_copies_with_indices():
    assert pair(["a", "b", "c"], [2, 0, 1]) == ["c", "a", "b"]
    _, L = logic()
    xs, ys = L.sources("x", 2), L.sources("y", 3)
    for k in range(2):
        for u in range(3):
            L.let(f"w{k}_{u}", xs[k] & ys[u])
    assert "  w{k}_{u} = x_{k} & y_{u}   (x6)" in L.view().splitlines()


def test_l62_written_as_logic_is_its_circuit():
    on_path()
    import l62_lif_bound_links as l62
    import l62_logic

    for condition in l62.CONDITIONS:
        assert fingerprint(*reversed(l62_logic.build(condition))) == fingerprint(*reversed(l62.build(condition)))
