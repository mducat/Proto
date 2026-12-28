"""The first reader: what a network holds, read from the synapses a rule wrote, with no name given.

It is given a `Hidden` network (`record`): cells in no order, their synapses, which of them a rule can write
and which of those are written, and which cells are inputs driven together. It gives back **tokens** (groups of cells)
and **links** (from a token, by an input, to a token). It uses no spike. Three steps:

1. `areas`: cells that a rule can bind to the same classes of cells are one area.
2. `assemblies`: in an area whose cells can bind to each other, sets of cells all bound to each other. A write joins
   every cell on at that moment with every other, so a stored item is a clique, whose synapses are the half that exist;
   a cell may be in several.
3. `read_synapses`: which assemblies and inputs were written onto which. What a group is follows from its place in that graph
   alone: assemblies written onto each other both ways are one token; cells written on by a token and by an input, and
   onto another token, are a link.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

FULL = 0.7  # a cell is in an assembly when this share of the synapses it could have with it is written
JOINED = 0.3  # two assemblies are tied when this share of the synapses between them is written, both ways
SEEN = 0.7  # an input is part of what a token looks like when this share of its synapses onto it is written
CLEAN = 0.9  # an assembly with this share of its synapses written is one clique
NEW = 0.5  # an assembly is kept when this share of its synapses is explained by no assembly kept before it
ALIKE = 0.8  # two cells whose kinds of synapses overlap this much are of one area
HALF = 0.5  # a cell is written by a group when it has this share of what cells written by such a group have
LEAST = 12  # cells in an assembly, at least


@dataclass
class Token:
    groups: list  # its assemblies: (area, cells) each
    inputs: list  # the channels written onto it: what it looks like

    @property
    def cells(self) -> np.ndarray:
        return np.concatenate([c for _, c in self.groups])


@dataclass
class Decoded:
    area: np.ndarray  # each cell's area
    tokens: list
    links: list  # (token from, channel, token to)
    link_cells: list  # each link's cells


def areas(net, rounds: int = 3) -> np.ndarray:
    """Each cell's area: cells are told apart by the classes of cells they have a synapse with that a rule can write, on
    either side, written or not; the classes are those of the round before (the inputs' channels at first). Cells with no
    such synapse are left together. The other synapses are not used: they may differ from cell to cell within an area."""
    inner = net.channel < 0
    label = np.where(inner, net.channel.max() + 1, net.channel)
    pre, post = net.bound_pre, net.bound_post
    for _ in range(rounds):
        used, column = np.unique(np.concatenate([label[pre] * 2, label[post] * 2 + 1]), return_inverse=True)
        x = np.zeros((net.n, len(used)), bool)
        x[np.concatenate([post, pre]), column] = True
        new = _same(x)
        label = np.where(inner, new + net.channel.max() + 1, net.channel)
    return np.unique(label, return_inverse=True)[1]


def _same(x: np.ndarray) -> np.ndarray:
    """Rows of a boolean matrix grouped by likeness: the groups are the common rows, each other row goes to the nearest."""
    rows, first, count = np.unique(x, axis=0, return_inverse=True, return_counts=True)
    first, rows = first.ravel(), rows.astype(np.float32)
    both, size = rows @ rows.T, rows.sum(1)
    like = both / np.maximum(size[:, None] + size[None] - both, 1)
    kept: list[int] = []
    for r in np.argsort(-count, kind="stable"):  # a common row is a group's, unless it is nearly one kept already
        if count[r] >= 2 and (not kept or like[r, kept].max() <= ALIKE):
            kept.append(int(r))
    return like[:, kept or [0]].argmax(1)[first]


def assemblies(can: np.ndarray, written: np.ndarray, rng, tries: int = 8) -> list[np.ndarray]:
    """The sets of cells all bound to each other. From two cells bound to each other, those bound to both; then, until it
    stays the same, every cell bound to enough of the set. The sets found are taken by the synapses they explain."""
    can, written = (can + can.T).astype(np.float32), (written + written.T).astype(np.float32)
    starts = []
    for i in np.flatnonzero(written.sum(1) > 0):
        near = np.flatnonzero(written[i])
        for j in rng.choice(near, min(tries, len(near)), replace=False):
            both = (written[i] > 0) & (written[j] > 0)
            both[[i, j]] = True
            starts.append(both)
    if not starts:
        return []
    sets = np.unique(np.array(starts), axis=0)
    for _ in range(12):
        x = sets.astype(np.float32)
        share = (x @ written) / np.maximum(x @ can, 1)
        new = share >= FULL
        new = np.unique(new[new.sum(1) >= LEAST], axis=0)
        if new.shape == sets.shape and (new == sets).all():
            break
        sets = new
        if not len(sets):
            return []
    left, kept = written.copy(), []
    x = sets.astype(np.float32)
    while len(x):
        whole = np.einsum("ij,ij->i", x @ written, x)
        fresh = np.einsum("ij,ij->i", x @ left, x)
        fit = whole / np.maximum(np.einsum("ij,ij->i", x @ can, x), 1)
        good = np.where((fresh / np.maximum(whole, 1) >= NEW) & (fit >= FULL), fresh, -1)
        good[(good > 0) & (fit >= CLEAN)] += written.size  # first those that are whole cliques: two that overlap much make a loose one
        best = int(good.argmax())
        if good[best] <= 0:
            break
        cells = np.flatnonzero(x[best])
        kept.append(cells)
        left[np.ix_(cells, cells)] = 0
        x = x[good > 0]
    return kept


def read_synapses(net, seed: int = 0) -> Decoded:
    rng = np.random.default_rng(seed)
    area = areas(net)
    on = net.bound_w > 0
    a_pre, a_post = area[net.bound_pre], area[net.bound_post]
    # the groups: the inputs that can be written onto something, and the assemblies
    groups = []  # (area, cells), or (-1 - channel, cells)
    for c in np.unique(net.channel[net.bound_pre][net.channel[net.bound_pre] >= 0]):
        groups.append((-1 - int(c), np.flatnonzero(net.channel == c)))
    for a in np.unique(a_pre[a_pre == a_post]):
        here = (a_pre == a) & (a_post == a)
        cells = np.flatnonzero(area == a)
        at = np.full(net.n, -1)
        at[cells] = np.arange(len(cells))
        can, written = np.zeros((2, len(cells), len(cells)), bool)
        can[at[net.bound_pre[here]], at[net.bound_post[here]]] = True
        there = here & on
        written[at[net.bound_pre[there]], at[net.bound_post[there]]] = True
        groups += [(int(a), cells[s]) for s in assemblies(can, written, rng)]
    can, written = _between(net, on)
    share = _share(groups, groups, can, written)
    kind = np.array([a for a, _ in groups])
    ties, groups = _ties(area, groups, kind, share, can, written)
    kind = np.array([a for a, _ in groups])
    share = _share(groups, groups, can, written)
    tokens, of = _tokens(groups, kind, share, ties)
    links, link_cells = [], []
    held = {a for g, a in enumerate(kind) if g in of}
    for a in sorted({int(a) for a in kind[kind >= 0]} - held):
        found = _links(np.flatnonzero(area == a), groups, kind, of, can, written)
        links += [link for link, _ in found]
        link_cells += [cells for _, cells in found]
    return Decoded(area, tokens, links, link_cells)


def _between(net, on):
    """The synapses a rule can write, and those written, as matrices over the cells that have any."""
    some = np.unique(np.concatenate([net.bound_pre, net.bound_post]))
    at = np.full(net.n, -1)
    at[some] = np.arange(len(some))
    can, written = np.zeros((2, len(some), len(some)), np.float32)
    can[at[net.bound_pre], at[net.bound_post]] = 1
    written[at[net.bound_pre[on]], at[net.bound_post[on]]] = 1
    return (at, can), (at, written)


def _members(groups, at, n: int) -> np.ndarray:
    member = np.zeros((len(groups), n), np.float32)
    for g, (_, cells) in enumerate(groups):
        member[g, at[cells][at[cells] >= 0]] = 1
    return member


def _share(sources, targets, can, written) -> np.ndarray:
    """Of the synapses from each group to each other that a rule can write, the share that is written."""
    at, c = can
    s, t = _members(sources, at, len(c)), _members(targets, at, len(c))
    return (s @ written[1] @ t.T) / np.maximum(s @ c @ t.T, 1)


def _matched(value: np.ndarray) -> dict[int, int]:
    """Rows and columns paired one to one for the largest sum: the best pairs first, then swaps while one gains."""
    pairs, left = {}, value.copy()
    while left.size and left.max() >= JOINED:
        i, j = np.unravel_index(left.argmax(), left.shape)
        pairs[int(i)] = int(j)
        left[i], left[:, j] = -1, -1
    gained = True
    while gained:
        gained = False
        free = set(range(value.shape[0])) - set(pairs)
        spare = set(range(value.shape[1])) - set(pairs.values())
        for i, j in list(pairs.items()):  # a pair undone for two others, or for one row and one column left alone
            x = max(free, key=lambda r: value[r, j], default=None)
            y = max(spare, key=lambda q: value[i, q], default=None)
            if x is not None and y is not None and min(value[x, j], value[i, y]) >= JOINED \
                    and value[x, j] + value[i, y] > value[i, j]:
                pairs[i], pairs[x], gained = y, j, True
                break
            for k, m in pairs.items():
                if k != i and min(value[i, m], value[k, j]) >= JOINED and value[i, m] + value[k, j] > value[i, j] + value[k, m] + 1e-6:
                    pairs[i], pairs[k], gained = m, j, True
                    break
            if gained:
                break
    return pairs


def _ties(area, groups, kind, share, can, written):
    """Assemblies of different areas written onto each other both ways, paired one to one: a token. Where two tokens share
    many cells in one area they are taken there for one, and an assembly of the other area is left alone: its partner is
    then the cells written with it, both ways."""
    (at, c), (_, w) = can, written
    groups, ties = list(groups), []
    inner = [int(a) for a in np.unique(kind[kind >= 0])]
    for n, a in enumerate(inner):
        for b in inner[n + 1:]:
            i, j = np.flatnonzero(kind == a), np.flatnonzero(kind == b)
            both = np.minimum(share[np.ix_(i, j)], share[np.ix_(j, i)].T)
            pairs = _matched(both)
            if not pairs:
                continue
            ties += [(int(i[x]), int(j[y])) for x, y in pairs.items()]
            usual = np.median([both[x, y] for x, y in pairs.items()])
            for mine, other, taken in ((i, b, set(pairs)), (j, a, set(pairs.values()))):
                cells = np.flatnonzero((area == other) & (at >= 0))
                for x in set(range(len(mine))) - taken:
                    g = at[groups[mine[x]][1]]
                    q = at[cells]
                    bound = [m[np.ix_(g, q)].sum(0) + m[np.ix_(q, g)].sum(1) for m in (w, c)]
                    partner = cells[bound[0] / np.maximum(bound[1], 1) >= HALF * min(1.0, usual / FULL)]
                    if len(partner) >= LEAST:
                        ties.append((int(mine[x]), len(groups)))
                        groups.append((other, partner))
    tie = np.zeros((len(groups), len(groups)), bool)
    for x, y in ties:
        tie[x, y] = tie[y, x] = True
    return tie, groups


def _tokens(groups, kind, share, tie):
    """Assemblies tied to each other are one token."""
    inner = np.flatnonzero(kind >= 0)
    tokens, of = [], {}
    for i in inner:
        if i in of or not tie[i].any():
            continue
        mine, todo = [], [i]
        while todo:
            g = todo.pop()
            if g not in of:
                of[g] = len(tokens)
                mine.append(g)
                todo += list(np.flatnonzero(tie[g]))
        looks = [int(-1 - kind[c]) for c in np.flatnonzero(kind < 0) if share[c, mine].max() >= SEEN]
        tokens.append(Token([groups[g] for g in mine], looks))
    return tokens, of


def _links(cells, groups, kind, of, can, written) -> list:
    """The links whose cells are in one area. A cell of a link was written on by the token it starts from and by an
    input, and onto the token it leads to: for each such triple, the cells that have all three. The triple with the most
    cells is taken, the synapses it explains are set aside, and so on: cells shared by two links also make up false
    triples (the start of one, the end of the other), whose synapses are then all explained."""
    (at, c), (_, w) = can, written
    mine = at[cells]
    tokens = [g for g in range(len(groups)) if g in of]
    sides = []
    for which, forward in ((tokens, True), (list(np.flatnonzero(kind < 0)), True), (tokens, False)):
        m = _members([groups[g] for g in which], at, len(c))
        got = m @ (w[:, mine] if forward else w[mine].T)
        full = m @ (c[:, mine] if forward else c[mine].T)
        share = got / np.maximum(full, 1)
        ks = kind[which]
        for a in np.unique(ks if which is tokens else [0]):  # each area by its own scale: what a written cell has there
            rows = ks == a if which is tokens else slice(None)
            top = share[rows].max(0)
            if top.max(initial=0) == 0:
                continue
            share[rows] /= np.quantile(top[top > 0], 0.75)
        sides.append((which, share >= HALF))
    (starts, come), (inputs, by), (ends, go) = sides
    new = [x.copy() for x in (come, by, go)]  # what no link taken explains yet
    count = np.einsum("ac,rc,bc->arb", *(x.astype(np.float32) for x in (come, by, go)), optimize=True)
    found, barred = [], np.zeros_like(count, bool)
    while True:
        best = np.unravel_index(np.where(barred, 0, count).argmax(), count.shape)
        if barred[best] or count[best] < LEAST:
            return found
        barred[best] = True
        a, r, b = best
        on = come[a] & by[r] & go[b]
        fresh = np.mean([new[0][a][on], new[1][r][on], new[2][b][on]])
        if fresh < NEW:
            continue
        for x, i in zip(new, best):
            x[i] &= ~on
        found.append(((of[starts[a]], int(-1 - kind[inputs[r]]), of[ends[b]]), cells[on]))
