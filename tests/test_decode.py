"""The decoder (`proto.lif.decode`) on small made-up networks, whose answer is known. No simulation, no GPU."""

import numpy as np

from proto.lif.decode.probed import populations
from proto.lif.decode.record import Hidden
from proto.lif.decode.written import read_synapses

AREA, ITEM, INPUT, INPUTS = 400, 25, 20, 8  # inputs 0 to 5 are features, 6 and 7 relations
LOOKS = [(0, 3), (1, 4), (2, 5), (0, 4)]  # the inputs each token is shown by
FACTS = [(0, 6, 2), (1, 7, 3), (2, 6, 1)]  # token, input, token


def stored(seed: int = 0, by_lot: bool = False):
    """Four tokens over two areas and three links in a third, as S03 stores them, cells in a drawn order."""
    rng = np.random.default_rng(seed)
    first = {"seen": 0, "held": AREA, "link": 2 * AREA, "in": 3 * AREA}
    n = 3 * AREA + INPUT * INPUTS
    written = np.zeros((n, n), bool)
    can = np.zeros((n, n), bool)
    where = {k: np.arange(first[k], first[k] + AREA) for k in ("seen", "held", "link")}
    inputs = [np.arange(INPUT) + first["in"] + INPUT * i for i in range(INPUTS)]
    joined = [("seen", "seen"), ("held", "held"), ("seen", "held"), ("held", "seen"), ("held", "link"), ("link", "held"),
              ("link", "link")]
    for a, b in joined:
        can[np.ix_(where[a], where[b])] = True
    can[np.ix_(np.concatenate(inputs[:6]), where["seen"])] = True
    can[np.ix_(np.concatenate(inputs[6:]), where["link"])] = True
    can &= rng.random((n, n)) < 0.5
    np.fill_diagonal(can, False)
    tokens = [(rng.choice(where["seen"], ITEM, False), rng.choice(where["held"], ITEM, False)) for _ in LOOKS]
    for (seen, held), looks in zip(tokens, LOOKS):
        both = np.concatenate([seen, held])
        written[np.ix_(both, both)] = True
        written[np.ix_(np.concatenate([inputs[i] for i in looks]), seen)] = True
    links = [rng.choice(where["link"], ITEM, False) for _ in FACTS]
    for cells, (a, r, b) in zip(links, FACTS):
        written[np.ix_(tokens[a][1], cells)] = written[np.ix_(inputs[r], cells)] = True
        written[np.ix_(cells, tokens[b][1])] = written[np.ix_(cells, cells)] = True
    order = rng.permutation(n)
    channel = np.full(n, -1)
    for i, cells in enumerate(inputs):
        channel[order[cells]] = i
    pre, post = np.nonzero(can)
    on = written[pre, post]
    if by_lot:
        block = np.minimum(pre // AREA, 3) * 4 + np.minimum(post // AREA, 3)
        for b in np.unique(block):
            on[block == b] = rng.permutation(on[block == b])
    none = np.zeros(0, int)
    net = Hidden(n, channel, order[pre], order[post], on.astype(float), none, none, none.astype(float), none)
    return net, [np.sort(order[np.concatenate(t)]) for t in tokens]


def test_tokens_and_links_are_read_from_the_synapses():
    for seed in range(3):
        net, tokens = stored(seed)
        read = read_synapses(net)
        assert len(read.tokens) == len(tokens)
        name = {}
        for i, token in enumerate(read.tokens):
            share = [len(np.intersect1d(token.cells, t)) / len(np.union1d(token.cells, t)) for t in tokens]
            assert max(share) > 0.8
            name[i] = int(np.argmax(share))
            assert tuple(token.inputs) == LOOKS[name[i]]
        assert sorted(name.values()) == [0, 1, 2, 3]
        assert sorted((name[a], r, name[b]) for a, r, b in read.links) == sorted(FACTS)


def test_synapses_written_by_lot_hold_nothing():
    read = read_synapses(stored(0, by_lot=True)[0])
    assert read.tokens == [] and read.links == []


def test_populations_are_found_from_who_they_are_joined_to():
    rng = np.random.default_rng(1)
    size, kinds = 20, 40
    kind = np.repeat(np.arange(kinds), size)
    steps = (kind[None] - kind[:, None]) % kinds  # each excites the first and third after it, inhibits the seventh
    pre, post = np.nonzero(np.isin(steps, (1, 3, 7)) & (rng.random(steps.shape) < 0.6))
    order = rng.permutation(len(kind))
    none = np.zeros(0, int)
    net = Hidden(len(kind), np.full(len(kind), -1), none, none, none.astype(float), order[pre], order[post],
                 np.ones(len(pre)), np.where(steps[pre, post] == 7, 2, 0))
    found = populations(net)[order]
    assert len(np.unique(found)) == kinds
    assert all(len(np.unique(found[kind == k])) == 1 for k in range(kinds))
