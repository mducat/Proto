"""The second reader: a wired network, whose memory is not in synapses a rule wrote but in the cells it keeps on.

Nothing is known of a population's name or kind. `populations` finds which cells go together, from who they are joined
to. `Reduced` stands for the network with one rate a population, from its synapses and the neuron's own rate curve, so
that it can be probed: put it in the state found, switch a population and an input on, see what lights. `read_state`
then asks, for populations that have the same place in the wiring (the copies of a module), what one and an input light
together that neither lights alone, once with the state found and once with it wiped: what is lost with the state was
**stored**, what stays is wiring. A token is a copy; a link, from a copy and by an input, the copy lit."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ..config import LIFConfig
from ..sim import INPUT_RATES

PAIR = 0.15  # two cells may be of one population when they have this share of their partners in common, on every side
TOGETHER = 0.3  # a cell is of a population when it has this share in common with its cells on average


def _lists(key: np.ndarray, value: np.ndarray, n: int):
    order = np.argsort(key, kind="stable")
    return value[order], np.concatenate([[0], np.cumsum(np.bincount(key, minlength=n))])


def populations(net) -> np.ndarray:
    """Each cell's population: cells that have their sources and their targets in common. Populations are joined at
    random, each pair of cells with some probability: two cells of one share a good part of what each excites, inhibits,
    is excited and is inhibited by; two of others share little of one of the four at least."""
    n = net.n
    label = np.where(net.channel >= 0, net.channel, -1)
    pre, post = net.fixed_pre.astype(np.int64), net.fixed_post.astype(np.int64)
    inhibits = (net.fixed_onto == 2).astype(np.int64)
    mine = np.concatenate([post, pre])
    side = np.concatenate([inhibits, 2 + inhibits])  # which of the four a partner is
    other = np.concatenate([pre, post]) + n * side
    partners, p_at = _lists(mine, other, n)
    owners, o_at = _lists(other, mine, 4 * n)
    number = np.array([np.bincount(mine[side == s], minlength=n) for s in range(4)], np.float64)

    def like(cells) -> np.ndarray:  # each cell's least share of partners in common with those given, on the four sides
        least = np.full(n, np.inf)
        ps = np.concatenate([partners[p_at[i]:p_at[i + 1]] for i in cells])
        for s in range(4):
            here = ps[ps // n == s]
            usual = number[s][cells].mean()
            if not len(here):
                least[number[s] > 0] = 0
                continue
            p, times = np.unique(here, return_counts=True)
            reach = np.concatenate([owners[o_at[x]:o_at[x + 1]] for x in p])
            shared = np.bincount(reach, np.repeat(times, np.diff(o_at)[p]), n) / len(cells)
            least = np.minimum(least, shared / np.sqrt(np.maximum(number[s], 1) * usual))
        return least

    new = net.channel.max() + 1
    for i in np.argsort(-number.sum(0), kind="stable"):
        if label[i] >= 0:
            continue
        near = np.flatnonzero((like([i]) >= PAIR) & (label < 0))
        for _ in range(2):
            if len(near) > 1:
                near = np.flatnonzero((like(near[:40]) >= TOGETHER) & (label < 0))
        label[near] = new
        label[i] = new
        new += 1
    size = np.bincount(label)
    for i in np.flatnonzero(size[label] < 5):  # a cell left alone goes to the population it is most like
        likeness = np.where(size[label] >= 5, like([i]), 0)
        mean = np.bincount(label, likeness, len(size)) / np.maximum(size, 1)
        if mean.max() >= PAIR:
            label[i] = mean.argmax()
    return np.unique(label, return_inverse=True)[1]


class Reduced:
    """The network with one rate a population: the mean input its synapses bring, and the rate a neuron of this kind fires
    at for that input (`INPUT_RATES`, measured with the noise). Many probes run side by side: a state is (populations,
    probes), in Hz."""

    def __init__(self, net, label, drive, config: LIFConfig | None = None):
        c = self.config = config or LIFConfig()
        self.n = int(label.max()) + 1
        self.size = np.bincount(label, minlength=self.n)
        self.drive = np.bincount(label, drive, self.n) / self.size
        key = (net.fixed_onto.astype(np.int64) * self.n + label[net.fixed_post]) * self.n + label[net.fixed_pre]
        edge, where = np.unique(key, return_inverse=True)
        weight = np.bincount(where, net.fixed_w)
        self.edges = []
        for onto in range(3):
            mine = edge // self.n // self.n == onto
            post, pre = edge[mine] // self.n % self.n, edge[mine] % self.n
            w = (weight[mine] / self.size[post]).astype(np.float32)
            keep = w > 0.05 * w.max(initial=0) * 0.2
            self.edges.append((pre[keep], post[keep], w[keep]))
        self.slow = np.unique(self.edges[1][1])
        self.tau = (c.tau_ampa, c.tau_nmda, c.tau_inh)
        mv, hz = np.array(INPUT_RATES, float).T
        top = np.arange(mv[-1] + 5, 400, 5.0)
        lif = 1000 / (c.refractory + c.tau_m * np.log((top + c.rest - c.reset) / (top + c.rest - c.threshold)))
        self.table = np.interp(np.arange(0, 400, 0.25), np.concatenate([[mv[0] - 4], mv, top]),
                               np.concatenate([[0], hz, np.maximum(lif, hz[-1])])).astype(np.float32)  # every 0.25 mV

    def _onto(self, k, r):
        pre, post, w = self.edges[k]
        out = np.zeros_like(r)
        if len(post):
            first = np.flatnonzero(np.diff(post, prepend=-1))
            out[post[first]] = np.add.reduceat(r[pre] * w[:, None], first, axis=0)
        return out

    def run(self, rates, ms: float, drive=None, clamp=None, last: float = 100.0, dt: float = 2.0):
        """From `rates`, the mean rates over the `last` ms of `ms`. `drive`: (populations, probes) mV added; `clamp`:
        (populations, probes) Hz held at least."""
        c = self.config
        r = rates.astype(np.float32).copy()
        g = [(self._onto(k, r) * (self.tau[k] / 1000)).astype(np.float32) for k in range(3)]
        base = self.drive[:, None].astype(np.float32) + (0 if drive is None else drive)
        mean, steps = np.zeros_like(r), int(ms / dt)
        block0 = float(1 + c.mg / 3.57 * np.exp(-0.062 * c.threshold))
        mu = (base + g[0] - g[2] + g[1] * 0.5).astype(np.float32)
        for step in range(steps):
            there = self.slow  # the few populations with slow synapses: their magnesium block
            v = np.minimum(c.rest + np.maximum(mu[there], 0), 0.5 * (c.threshold + c.reset))
            to = base + g[0] - g[2]
            to[there] += g[1][there] * (block0 / (1 + c.mg / 3.57 * np.exp(-0.062 * v))).astype(np.float32)
            mu += (to - mu) * min(dt / 5.0, 1)
            r = self.table[np.clip(mu * 4, 0, len(self.table) - 1).astype(np.int32)]
            if clamp is not None:
                r = np.maximum(r, clamp)
            for k in range(3):
                g[k] += (self._onto(k, r) - g[k] * 1000 / self.tau[k]) * dt / 1000
            if step >= steps - last / dt:
                mean += r
        return mean / min(steps, last / dt)


def alike(net, label, rounds: int = 2) -> np.ndarray:
    """Populations that have the same place in the wiring, as the copies of a module have: the same kinds of synapses with
    the same kinds of populations. How many of a kind is not counted: copies differ in that."""
    n = int(label.max()) + 1
    weight = np.unique(np.round(net.fixed_w, 4), return_inverse=True)[1].astype(np.int64)
    key = np.unique(np.stack([label[net.fixed_pre], label[net.fixed_post], weight * 3 + net.fixed_onto]), axis=1)
    colour = np.zeros(n, np.int64)
    colour[np.unique(label[net.channel >= 0])] = 1
    size = np.bincount(label, minlength=n)
    colour = np.unique(np.stack([colour, np.round(size / 10).astype(np.int64)]), axis=1, return_inverse=True)[1].ravel()
    for _ in range(rounds):
        around = [set() for _ in range(n)]
        for pre, post, kind in key.T.tolist():
            around[post].add((0, kind, int(colour[pre])))
            around[pre].add((1, kind, int(colour[post])))
        names: dict = {}
        colour = np.array([names.setdefault((int(colour[i]), frozenset(around[i])), len(names)) for i in range(n)])
    return colour


ON, QUIET = 40.0, 15.0  # Hz: a population is lit by a probe above the one, was silent without it under the other
CLAMP = 100.0  # Hz: a population held on by a probe
FEW, MANY = 3, 64  # copies of a module, at least and at most


def _probed(reduced, base, probes, drive_on: float, ms: float) -> np.ndarray:
    clamp, drive = np.zeros((2, reduced.n, len(probes)), np.float32)
    for q, (x, r) in enumerate(probes):
        if x >= 0:
            clamp[x, q] = CLAMP
        if r >= 0:
            drive[r, q] = drive_on
    return (reduced.run(np.repeat(base[:, None], len(probes), 1), ms, drive, clamp) >= ON).T


def together(pool, reduced, base, xs, channels, drive_on: float = 25.0, ms: float = 400.0, batch: int = 64) -> np.ndarray:
    """What each population of `xs`, held on, lights with each input of `channels` that neither lights alone: (xs,
    channels, populations), booleans."""
    probes = [(int(x), int(r)) for x in (-1, *xs) for r in (-1, *channels)]
    parts = [probes[a:a + batch] for a in range(0, len(probes), batch)]
    lit = np.concatenate(list(pool.map(_probed, *zip(*((reduced, base, p, drive_on, ms) for p in parts)))))
    lit = lit.reshape(len(xs) + 1, len(channels) + 1, reduced.n) & (base < QUIET)
    return lit[1:, 1:] & ~lit[1:, :1] & ~lit[:1, 1:]


def _one(lit: np.ndarray, members: np.ndarray) -> np.ndarray:
    """For each probe, which of `members` is lit when one alone is, else -1."""
    got = lit[..., members]
    return np.where(got.sum(-1) == 1, got.argmax(-1), -1)


def read_state(net, seed: int = 0, screened: int = 5, workers: int = 6) -> dict:
    """The tokens and links of a network whose memory is its state. The network's `rate` (Hz) and
    `drive` (mV) are each cell's when it is read. Among the populations with the same place in the wiring:

    - a **step** is a lawful one: member i and input r light one member of a second set, which depends on the state;
    - a **return** is wiring: with some input, each member of the second set lights its own member of the first, whatever
      the state.

    Sets with both are a token's: a link leads from one to another from which a link can be followed again. Gives
    `tokens` (the populations of each, by the sets it is seen in), `links` (from, input channel, to) and `label`."""
    with ProcessPoolExecutor(workers) as pool:
        return _read_state(pool, net, np.random.default_rng(seed), screened)


def _read_state(pool, net, rng, screened: int) -> dict:
    label = populations(net)
    colour, reduced = alike(net, label), Reduced(net, label, net.drive)
    inputs = np.unique(label[net.channel >= 0])
    channel_of = {int(label[i]): int(net.channel[i]) for i in np.flatnonzero(net.channel >= 0)}
    channels = [int(x) for x in inputs if reduced.drive[x] < 1]  # those off now
    held = np.bincount(label, net.rate, reduced.n) / reduced.size
    now = reduced.run(held[:, None], 500)[:, 0]
    wiped = reduced.run(np.zeros((reduced.n, 1)), 500)[:, 0]
    sets = [np.flatnonzero(colour == c) for c in np.unique(colour)]
    sets = [s for s in sets if FEW <= len(s) <= MANY and not np.isin(s, inputs).any()]
    some = [int(x) for s in sets for x in rng.permutation(s)[:screened]]
    lit = together(pool, reduced, now, some, channels)
    active = set()
    for x, mine in zip(some, lit):  # those that light, with an input, one member alone of a set as large as their own
        size = len(next(s for s in sets if x in s))
        if any((mine[:, s].sum(1) == 1).any() for s in sets if len(s) == size and x not in s):
            active.add(int(colour[x]))
    found = []
    for first in (s for s in sets if colour[s[0]] in active):
        step = together(pool, reduced, now, first, channels) & ~together(pool, reduced, wiped, first, channels)
        for second in sets:
            if len(second) != len(first) or not step[..., second].any() or second[0] == first[0]:
                continue
            to = _one(step, second)
            if (to >= 0).sum() < 2:
                continue
            back = _one(together(pool, reduced, wiped, second, channels), first)
            whole = [r for r in range(len(channels)) if sorted(back[:, r]) == list(range(len(first)))]
            if not whole:
                continue
            back = back[:, whole[0]]
            links = [(int(i), channel_of[channels[r]], int(back[to[i, r]])) for i, r in zip(*np.nonzero(to >= 0))]
            found.append((first, second[np.argsort(back)], links))
    if not found:
        return {"label": label, "tokens": [], "links": [], "found": []}
    first, second, links = max(found, key=lambda f: len(f[2]))
    used = sorted({i for i, _, j in links} | {j for _, _, j in links})
    return {"label": label, "links": [(used.index(i), r, used.index(j)) for i, r, j in links],
            "tokens": [np.flatnonzero(np.isin(label, [first[i], second[i]])) for i in used], "found": found}
