"""The innate share: what is counted, by which rule, and that the count is the number of synapses drawn."""

from dataclasses import replace

import pytest

from proto.lif.lang.experiments.innate import circuit_of, count, synapses
from proto.lif.synapses import draw


@pytest.fixture(scope="module")
def bench():
    return circuit_of("S04.1:learned")


def test_the_decision_alone(bench):
    c = count(bench)
    assert c.synapses["reward"] == 2400  # the figure of docs/experiments/emergent/s04_learned_order.md
    assert c.total == 23400
    assert c.innate() == pytest.approx(21000 / 23400)


def test_the_count_is_what_is_drawn(bench):
    size = {p.name: p.size for p in bench.populations}
    for p in bench.projections[:12]:
        for connect in ("even", "all", "random"):
            q = replace(p, connect=connect)
            a, b = size[p.source], size[p.target]
            drawn = sum(len(draw(q, seed, a, b)[0]) for seed in range(20)) / 20
            assert drawn == pytest.approx(synapses(q, a, b), rel=0.1 if connect == "random" else 0)


def test_what_is_left_out(bench):
    whole, less = count(bench), count(bench, without="go_")
    assert less.total < whole.total and "reward" not in less.synapses
    assert count(bench, but=frozenset(p.name for p in bench.projections)).total == 0


def test_a_rule_it_does_not_know(bench):
    p = bench.projections[0]
    other = replace(bench, projections=(replace(p, synapse=replace(p.synapse, rule="new")),))
    with pytest.raises(ValueError, match="innate or plastic"):
        count(other)
