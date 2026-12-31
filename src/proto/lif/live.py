"""Runs whose schedule depends on what the network does: a protocol that waits until a population holds (`wait
until found, dead within WINDOW`) is run as the simulation goes, a tick of `every` ms at a time, rather than written
out beforehand.

Each job's schedule runs in a thread of its own (`proto.lif.lang.runner.protocol.Live`). It writes events as a fixed
schedule does, and stops at each wait. The runner applies each copy's events at the start of the tick they fall
in, as `Bench.play` and `GpuBatch.play` do, runs a tick, and lets a copy waiting go on once one of its populations
starts to hold (`hold`: the reading of `read ... at onset of`; in a loop of waits on the same populations, counted
from the onset that ended the wait before, and the population that ended it must let go first) or its time is up. The copy's clock then moves to the tick
where it went on: a question answered early ends early, and the next starts then. On the GPU the copies of a batch
share the clock, so a batch takes as long as its slowest copy; a copy that has ended is frozen (`_Copy.freeze`), so
that it no longer costs the others.
"""

from __future__ import annotations

import heapq

import numpy as np

FREEZE = True  # stop a copy of a GPU batch once its schedule has ended (False: as before, to check it changes nothing)
HELD, BIN = 50.0, 10.0  # Hz and ms: a population held above HELD over 10 bins of BIN ms has its onset (L56's reading)


def hold(times: np.ndarray, size: int, t0: float, t1: float, rise: str = "") -> float | None:
    """The time a population first holds above HELD Hz over 100 ms, in [t0, t1]: the first bin above it in that
    run of 100 ms (L56's reading of `found`), or None. `times` are its spikes (ms), `size` its neurons. With
    `rise`, only once it is under HELD in that span (a population held from its start does not count until it has
    let go and holds again), and with `rise="let go"` only once it is under HELD / 2 over 50 ms (a register that
    fades slowly crosses HELD back and forth)."""
    edges = np.arange(t0, t1 + BIN, BIN)
    if len(edges) < 11:
        return None
    times = times[(times >= edges[0]) & (times <= edges[-1])]  # the span alone: sorting a whole life at each tick took more time than the network
    rate = np.histogram(times, edges)[0] / size / (BIN / 1000)
    held = np.flatnonzero(np.convolve(rate, np.ones(10) / 10, "valid") > HELD)
    if rise == "let go":
        under = np.flatnonzero(np.convolve(rate, np.ones(5) / 5, "valid") <= HELD / 2)
        held = held[held >= under[0] + 5] if len(under) else held[:0]
    elif rise:
        under = np.flatnonzero(rate <= HELD)
        held = held[held >= under[0]] if len(under) else held[:0]
    if not len(held):
        return None
    first = held[0] + int(np.argmax(rate[held[0]:held[0] + 10] > HELD))
    return t0 + BIN * first


class AllRecorded:
    """A bench whose recording the protocol does not turn off, for a viewer that shows the whole run, and which notes
    when the protocol had it on: `heard` gives a population's spikes as the experiment's own run hears them, those
    of the stretches the protocol records (its waits). A wait then ends here when it ends there (a population that
    fired just before a wait, unrecorded there, would end it early here), and the run shown is the experiment's."""

    def __init__(self, bench):
        self._bench, self._spans, self._since = bench, [], 0.0  # a bench starts recording

    def recording(self, on: bool) -> None:
        if on and self._since is None:
            self._since = self._bench.t
        elif not on and self._since is not None:
            self._spans.append((self._since, self._bench.t))
            self._since = None

    def heard(self, times: np.ndarray) -> np.ndarray:
        keep = np.zeros(len(times), bool)
        for a, b in self._spans + ([(self._since, np.inf)] if self._since is not None else []):
            keep |= (times >= a - 1e-9) & (times < b - 1e-9)
        return times[keep]

    def __getattr__(self, name):
        return getattr(self._bench, name)


def _apply(copy, name: str, on) -> None:
    if name == "learning":
        copy.learning(on)
    elif name == "recording":
        copy.recording(on)
    elif name == "weigh":  # `read weight now`: `on` is the read
        source, target = on["weight"]
        on["got"] = float(copy.weights([source], [target])[0, 0])
    else:
        copy.set(name, on)


def play_live(lives: list, copies: list, advance, times, every: float = 50.0, stop: float | None = None, ended=None) -> float:
    """Run `lives` (each a job's schedule as it goes, `Live`) on `copies` (their benches), `advance(ms)` moving
    them all on, `times(k, name, since)` giving copy k's spikes of a population (ms) so far (those before `since` may be
    left out: a wait doesn't read them). Returns the end (ms): that
    of the schedules, or `stop` if they go on past it (they are left where they are). `ended(k)` is called when the schedule of
    copy k has ended, the others still running: it may read the copy, not change it."""
    pending: list[list] = [[] for _ in lives]  # each copy's events not yet applied: (t, order, name, on)
    seen = [0] * len(lives)
    order = 0
    over: set[int] = set()
    for live in lives:
        live.go_on(0.0)
    now = 0.0
    while True:
        changed = True
        while changed:
            changed = False
            for k, live in enumerate(lives):
                for t, name, on in live.run.events[seen[k]:]:
                    heapq.heappush(pending[k], (t, order, name, on))
                    order += 1
                seen[k] = len(live.run.events)
                while pending[k] and pending[k][0][0] <= now + 1e-6:
                    _, _, name, on = heapq.heappop(pending[k])
                    _apply(copies[k], name, on)
                if live.waiting is not None:
                    names, t0, until = live.waiting
                    # A wait on the populations the wait before was on (a loop: the moves of a walk) looks back to
                    # the onset that ended that one, so that what rose in between counts. A wait on others starts
                    # where it starts: looking back, a latch of the question before that flickered after that
                    # onset (`dead`, at 86 Hz) ended the next question's wait before it began, and the schedule's
                    # clock went back by 900 ms (L83, seed 12: the events written after it fell in the past).
                    back = live.since is not None and tuple(names) == live.names and not getattr(live, "fresh", False)
                    start = min(t0, live.since) if back else t0
                    def rise(n):  # since the last wait ended: a population starting to hold; the one that ended it
                        # must let go first
                        return "" if not back else "let go" if n == live.last else "rise"

                    onsets = [(at, n) for n in names
                              if (at := hold(times(k, n, start), copies[k].sizes[n], start, now, rise(n))) is not None]
                    if onsets or now >= until - 1e-6:
                        at, which = min(onsets) if onsets else (None, None)
                        live.go_on(now, which)
                        live.since, live.last = (None, None) if at is None else (at + BIN, which)
                        live.names = tuple(names)
                        changed = True
                if live.done and not pending[k] and now >= live.run.t - 1e-6 and k not in over:
                    over.add(k)  # on the GPU, a copy that has ended costs nothing more while the others go on
                    if FREEZE and hasattr(copies[k], "freeze"):
                        copies[k].freeze()
                    if ended is not None:
                        ended(k)
        if all(live.done for live in lives) and not any(pending) and now >= max(l.run.t for l in lives) - 1e-6:
            return now
        if stop is not None and now >= stop - 1e-6:
            return now
        advance(every)
        now += every
