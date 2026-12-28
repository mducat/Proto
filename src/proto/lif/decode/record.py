"""A run kept without its names, for the readers: what an experimenter with every synapse and every spike would
have, and, apart, the answer.

`record(folder, condition, seeds)` runs the experiment and gives, per seed, a `Hidden` network (cells in a drawn order,
the synapses with their weights at the end, the inputs as numbered channels) and its `Key` (what each cell belonged
to, when each thing and fact was written), which the decoder never receives."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Hidden:
    """A network with no names. Cells are numbered in an order drawn at random. A synapse of `bound_*` is one a rule can
    write: its weight now, 0 if it is not written. `channel[c]` is the input channel a cell belongs to, or -1: the
    experimenter knows which cells it drives together, not what they stand for (their numbers are drawn too)."""

    n: int
    channel: np.ndarray
    bound_pre: np.ndarray
    bound_post: np.ndarray
    bound_w: np.ndarray
    fixed_pre: np.ndarray
    fixed_post: np.ndarray
    fixed_w: np.ndarray
    fixed_onto: np.ndarray  # 0 fast excitation, 1 slow, 2 inhibition
    rate: np.ndarray | None = None  # each cell's rate (Hz) when the network is read, if its state was recorded
    drive: np.ndarray | None = None  # and the steady drive it is under (mV)


@dataclass
class Key:
    """The answer: `cell[i]` the decoder's number of the circuit's cell i; `slices` where each named population lies in
    the circuit; `channels` the decoder's number of each input; `fired[name]` the cells of an area that fired in each
    write window; `reads` the network's own answers."""

    cell: np.ndarray
    slices: dict
    channels: dict
    events: list
    fired: dict = field(default_factory=dict)
    trace: list = field(default_factory=list)


def windows(events, name: str) -> list[tuple[float, float]]:
    """When an input was on."""
    out, since = [], None
    for t, n, on in sorted((e for e in events if e[1] == name), key=lambda e: e[0]):
        if on and since is None:
            since = t
        elif not on and since is not None:
            out.append((since, t))
            since = None
    return out


def hide(copy, circuit, seed: int, without: str = "") -> tuple[Hidden, Key]:
    """A copy as it stands, its names taken off. `without`: populations left out (a probe the network does not hear), which
    keep a number and have no synapse."""
    rng = np.random.default_rng((seed, 77))
    net = copy.net
    n = net.copies[copy.k]["n"]
    order = rng.permutation(n).astype(np.int32)
    out = np.zeros(n, bool)
    for name, where in copy.slices.items():
        out[where] = bool(without and re.match(without, name))
    targets = {p.target for p in circuit.projections}
    inputs = [name for name, where in copy.slices.items() if name not in targets and not out[where.start]]
    number = dict(zip(inputs, rng.permutation(len(inputs)).tolist()))
    channel = np.full(n, -1)
    for name in inputs:
        channel[order[copy.slices[name]]] = number[name]

    def synapses(group, w):
        a, b = copy._range(group)
        pre, post = net.host[group][0][a:b] - copy.offset, net.host[group][1][a:b] - copy.offset
        shuffled = rng.permutation(np.flatnonzero(~out[pre] & ~out[post]))
        return order[pre][shuffled], order[post][shuffled], w(a, b)[shuffled], shuffled

    bp, bq, bw, _ = synapses("bind", lambda a, b: net.bound_weights(a, b).get())
    f = net.f
    fp, fq, fw, shuffled = synapses("fixed", lambda a, b: f["w"][a:b].get())
    a, b = copy._range("fixed")
    onto = f["target"][a:b].get()[shuffled] if "target" in f else np.zeros(len(fp), np.int8)
    return (Hidden(n, channel, bp, bq, bw, fp, fq, fw, onto),
            Key(order, dict(copy.slices), number, []))


def record(folder: str, condition: str, seeds, writes=None, per: int = 6, without: str = ""):
    """Each seed's (Hidden, Key). `writes`: {area: the input whose windows write it}."""
    from ..lang.runner.protocol import experiment
    from ..sim.gpu import GpuBatch

    e = experiment(folder)
    config, circuit = e.build(condition)
    out = []
    for i in range(0, len(seeds), per):
        mine = list(seeds)[i:i + per]
        plans = [e.schedule((condition, s)) for s in mine]
        batch = GpuBatch([(circuit, s) for s in mine], config)
        for copy in batch.copies:
            copy.learning(False)
            copy.watch([*(writes or {}), *(x for x in e.reads if x in copy.sizes)])
        full = []
        for events, _, _ in plans:
            keep = [w for name in set((writes or {}).values()) for w in windows(events, name)]
            full.append(sorted(events + [x for a, b in keep for x in ((a, "recording", True), (b, "recording", False))],
                               key=lambda x: x[0]))
        batch.play(full, max(end for _, end, _ in plans))
        for copy, s, (events, end, info) in zip(batch.copies, mine, plans):
            hidden, key = hide(copy, circuit, s, without)
            key.events = events
            key.trace = e.measure(copy, info)["trace"]
            for area, signal in (writes or {}).items():
                for other in set(writes.values()):  # what was on in each area at each write, its own or another's
                    key.fired[area, other] = [_fired(copy, area, a, b) for a, b in windows(events, other)]
                key.fired[area] = key.fired[area, signal]
            out.append((hidden, key))
        del batch
    return out


def _fired(copy, area: str, a: float, b: float, least: int = 4) -> np.ndarray:
    """The cells of an area (numbered in the area) with `least` spikes or more in a window."""
    steps, bounds = copy.net.stretches()
    where = copy._global(area)
    dt = copy.config.dt
    count = np.zeros(where.stop - where.start, int)
    for s, bound in zip(steps, bounds):
        lo, hi = bound[where.start], bound[where.stop]
        mine = s[lo:hi] * dt
        cell = np.repeat(np.arange(where.stop - where.start), np.diff(bound[where.start:where.stop + 1]))
        inside = (mine >= a) & (mine < b)
        count += np.bincount(cell[inside], minlength=len(count))
    return np.flatnonzero(count >= least)


def record_state(folder: str, condition: str, seeds, before: str, over: float = 200.0, per: int = 4):
    """As `record`, each run stopped the first time the input `before` comes on, with the rate of every cell over the
    last `over` ms and its drive: a network whose memory is the cells it keeps on."""
    from ..lang.runner.protocol import experiment
    from ..sim.gpu import GpuBatch

    e = experiment(folder)
    config, circuit = e.build(condition)
    out = []
    for i in range(0, len(seeds), per):
        mine = list(seeds)[i:i + per]
        plans = [e.schedule((condition, s))[0] for s in mine]
        ends = [windows(events, before)[0][0] for events in plans]
        if len(set(ends)) > 1:
            raise ValueError(f"{folder}: the seeds of a batch must stop together, not at {ends}")
        end = ends[0]
        batch = GpuBatch([(circuit, s) for s in mine], config)
        for copy in batch.copies:
            copy.learning(False)
        batch.play([[(0.0, "recording", False), *(x for x in events if x[0] < end and x[1] != "recording"),
                     (end - over, "recording", True)] for events in plans], end)
        for copy, s, events in zip(batch.copies, mine, plans):
            hidden, key = hide(copy, circuit, s)
            key.events = [x for x in events if x[0] < end]
            n, net = hidden.n, copy.net
            count = sum(np.diff(b[copy.offset:copy.offset + n + 1]) for b in net.stretches()[1])
            where = net.pop[copy.offset:copy.offset + n].get().astype(int)
            hidden.rate, hidden.drive = np.zeros(n), np.zeros(n)
            hidden.rate[key.cell] = count / (over / 1000)
            hidden.drive[key.cell] = net.drive.get()[where]
            out.append((hidden, key))
        del batch
    return out
