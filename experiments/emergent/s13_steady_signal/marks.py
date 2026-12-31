"""How much of a pay each act gets: the marks of the wants, from the rates of one life.

    python marks.py CONDITION SEED END_MS [--gpu]        (the learning steps, THING, TOSS and another folder than 1_bench, BENCH, by the environment)

A want `fact_s` onto `go_c` is marked by each spike of `go_c` whose cell is in a burst (over `burst` spikes of late, 50 ms) with its fact cell's spikes of the last 20 ms; the mark fades over `trace` ms and each spike of `better` pays it
`eta` times. The marks are recomputed here from the populations' rates (every cell taken as the average one: the GPU's bench does not keep which cell fired). For every pay (`better` over 20 Hz): what the act paid and the one before gain by it,
before the ceiling of 8 mV, and how long before the pay each want stopped firing. Then where the pay falls: the share of its spikes while the want is on, in the pause, and after the next choice has opened (`choosing` comes back on);
and, round each opening of a choice, when the stages that could end a mark fire and how much (spikes a cell), against the first spike of the next want."""
import os
import sys
import time
from pathlib import Path

import numpy as np

from proto.lif.lang.viewer.rates import run_one

TRACE, TAU, BURST, OVER, ETA = float(os.environ.get("TRACE", 500)), 20.0, 50.0, float(os.environ.get("GO_BURST", 5)), float(os.environ.get("ETA", 0.001))
STEP = 5


def faded(x, tau):
    """Counts `x` a step, summed and fading over `tau` ms."""
    out, keep, now = np.zeros(len(x)), np.exp(-STEP / tau), 0.0
    for k, v in enumerate(x):
        now = now * keep + v
        out[k] = now
    return out


if __name__ == "__main__":
    condition, seed, end = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    began = time.time()
    bench, *_ = run_one(os.environ.get("BENCH", str(Path(__file__).parent / "1_bench")), condition, seed, "--gpu" in sys.argv, end, [], {})
    facts, gos = [sorted((n for n in bench.sizes if n.startswith(p) and n[len(p):].isdigit()), key=lambda n: int(n[len(p):])) for p in ("fact_", "go_")]
    print(f"{condition}, seed {seed}, {end / 1000:.0f} s (simulated in {time.time() - began:.0f} s); trace {TRACE:.0f} ms, eta {ETA}", flush=True)
    count = lambda n: np.histogram(bench.spike_times(n), np.arange(0, end + STEP, STEP))[0] / bench.sizes[n]   # spikes a cell a step
    hz = 1000 / STEP
    F, G, better, reward = [count(n) for n in facts], [count(n) for n in gos], count("better"), count("reward")
    pre, burst = [faded(f, TAU) for f in F], [faded(g, BURST) > OVER - .5 for g in G]
    smooth = lambda x: np.convolve(x, np.ones(6) / 6, "same") * hz
    f_on, g_on = np.array([smooth(f) > 30 for f in F]), np.array([smooth(g) > 60 for g in G])
    traces = {}

    # what each act would gain with its mark ended by a stage of the network (each synapse listens to one neuron: the share of it left is that of the cells which have not fired), or fading faster
    def left(s, c, trace, ender):
        out, keep, now = np.zeros(len(better)), np.exp(-STEP / trace), 0.0
        laid, stop = G[c] * burst[c] * pre[s], count(ender) if ender else np.zeros(len(better))
        for k in range(len(better)):
            now = now * keep * max(0.0, 1 - stop[k]) + laid[k]
            out[k] = now
        return out

    def mark(s, c):
        if (s, c) not in traces:
            traces[s, c] = left(s, c, TRACE, "still_long") if "marks ended" in condition else faded(G[c] * burst[c] * pre[s], TRACE)
        return traces[s, c]

    acts, now = [], None                       # one stretch of a want on a unit: (unit, want, start, stop)
    for k in range(len(better)):
        c = np.flatnonzero(g_on[:, k])
        s = np.flatnonzero(f_on[:, k])
        pair = (int(s[0]), int(c[0])) if len(c) == 1 and len(s) == 1 else None
        if pair and now and now[:2] == list(pair) and k - now[3] < 40:
            now[3] = k
        elif pair:
            now = [*pair, k, k]
            acts.append(now)
    acts = [a for a in acts if (a[3] - a[2]) * STEP >= 40]
    on = smooth(better) > 20
    starts = [k for k in range(200, len(on) - 80) if on[k] and not on[k - 60:k].any()]
    rows = []
    for k in starts:
        window, past = slice(k, k + 80), [a for a in acts if a[2] < k + 10][-2:]
        gain = [ETA * (better[window] * mark(a[0], a[1])[window]).sum() for a in past]
        paid = reward[max(0, k - 10):k + 50].sum() * hz / 60 > 10
        print(f"  {k * STEP / 1000:6.1f} s {'REWARD' if paid else 'pay   '} better {better[window].sum():5.1f} spikes a cell: "
              + "; ".join(f"unit {a[0]} want {a[1]} (on {(a[3] - a[2]) * STEP} ms, off {max(0, k - a[3]) * STEP} ms before) +{g:.2f} mV" for a, g in list(zip(past, gain))[::-1]), flush=True)
        if len(past) == 2:
            rows.append((paid, gain[1], gain[0], max(0, k - past[0][3]) * STEP))
    choosing = smooth(count("choosing")) > 30
    opens = np.flatnonzero(choosing[1:] & ~choosing[:-1]) + 1
    for what, some in (("rewards", [k for k in starts if reward[max(0, k - 10):k + 50].sum() * hz / 60 > 10]), ("other pays", [k for k in starts if reward[max(0, k - 10):k + 50].sum() * hz / 60 <= 10])):
        split = []
        for k in some:
            a = [a for a in acts if a[2] < k + 10][-1:]
            if not a:
                continue
            off = a[0][3] + 1
            after = next((o for o in opens if o > off), len(better))
            stop = min(k + 200, len(better))                                  # one second
            whole = better[k - 4:stop].sum()
            lone = better[k - 4:min(stop, off)].sum() if off > k - 4 else 0
            late = better[max(k - 4, after):stop].sum() if after < stop else 0
            last = max((j for j in range(k - 4, stop) if better[k - 4:j].sum() < .95 * whole), default=k)
            split.append((lone / whole, (whole - lone - late) / whole, late / whole, (after - last) * STEP))
        if split:
            print(f"{len(split)} {what}: share of the spikes with the want on {np.mean([x[0] for x in split]):.2f}, in the pause {np.mean([x[1] for x in split]):.2f}, after the next choice opened {np.mean([x[2] for x in split]):.3f} (most {max(x[2] for x in split):.2f}); "
                  f"95 % of them in {np.median([x[3] for x in split]):.0f} ms before that opening (least {min(x[3] for x in split)})")
    any_go, renewed = sum(G), count("renewed")
    inner = [o for o in opens if 100 < o < len(better) - 200 and renewed[o - 60:o].sum() > .5]    # the openings after an act, not at a need's start
    print(f"{len(inner)} openings after an act; ms from the opening:")
    for name in ("lull", "renewed", "still_long", "rehanded", "opened_0", "opened_1", "opened_2", "opened_3"):
        if name not in bench.sizes:
            continue
        x = count(name)
        near = [x[o - 100:o + 100] for o in inner]
        cells = [n.sum() for n in near if n.sum() > .2]
        if cells:
            first, last = [np.percentile([f(np.flatnonzero(n > .02)) for n in near if n.sum() > .2], 50) * STEP - 500 for f in (np.min, np.max)]
            print(f"  {name:11s} in {len(cells):4d}, {np.mean(cells):5.1f} spikes a cell (least {min(cells):.1f}), from {first:.0f} to {last:.0f} ms (medians)")
    lag = [np.flatnonzero(any_go[o:o + 200] > .02) for o in inner]
    print(f"  the next want's first spikes {np.median([x[0] for x in lag if len(x)]) * STEP:.0f} ms after it, 5 % of them within {np.percentile([x[0] for x in lag if len(x)], 5) * STEP:.0f} ms", flush=True)
    if "still_long" in bench.sizes:                                          # does what ends the marks still fire once the next want marks?
        end_, over_, lost_, gaps = count("still_long"), 0, [], []
        for o in inner:
            g, e = any_go[o:o + 200], np.flatnonzero(end_[o:o + 200] > 0)
            begun = np.flatnonzero(g > 0)
            if len(begun) == 0:
                continue
            last = e[-1] if len(e) else -1
            gaps.append((begun[0] - last) * STEP)
            lost_.append(g[:last + 1].sum() / g.sum())
        print(f"  from the last spike of still_long to the next want's first: {np.median(gaps):.0f} ms (median), 5 % under {np.percentile(gaps, 5):.0f}, least {min(gaps):.0f}; it overlaps in {sum(x <= 0 for x in gaps)} of {len(gaps)}; "
              f"the share of the next want's first second fired by then: {np.mean(lost_):.4f} (most {max(lost_):.3f})", flush=True)
        much, late = [o for o, x in zip([o for o in inner if (any_go[o:o + 200] > 0).any()], lost_) if x > .2], []
        for o in much:
            k = np.flatnonzero(end_[o:o + 200] > 0)
            begun = np.flatnonzero(any_go[o:o + 200] > 0)[0]
            late.append((o * STEP / 1000, round(float(end_[o + begun:o + 200].sum()), 3), int(k[-1]) * STEP))
        print(f"  over a fifth of that second in {len(much)}: (s of the life, spikes a cell of still_long after the want's first, ms of the last after the opening) {late}", flush=True)
    print("what a pay gives with other marks (the act paid; the act before), mV before the ceiling, rewards then other pays:")
    for name, trace, ender in (("as written", TRACE, None), ("ended by still_long", TRACE, "still_long"), ("ended by rehanded", TRACE, "rehanded"), ("ended by renewed", TRACE, "renewed"), ("ended by lull", TRACE, "lull"),
                               ("150 ms", 150.0, None), ("100 ms", 100.0, None)):
        if ender and ender not in bench.sizes:
            continue
        kept, got = {}, {True: [], False: []}
        for k in starts:
            past = [a for a in acts if a[2] < k + 10][-2:]
            if len(past) < 2:
                continue
            for a in past:
                if (a[0], a[1]) not in kept:
                    kept[a[0], a[1]] = left(a[0], a[1], trace, ender)
            paid = reward[max(0, k - 10):k + 50].sum() * hz / 60 > 10
            got[bool(paid)].append([ETA * (better[k - 4:k + 80] * kept[a[0], a[1]][k - 4:k + 80]).sum() for a in past[::-1]])
        print(f"  {name:20s} " + " | ".join(f"{np.mean([x[0] for x in v]):.2f}; {np.mean([x[1] for x in v]):.2f} ({len(v)})" for v in (got[True], got[False]) if v), flush=True)
    idle = {}                                  # the marks an act lays when nothing pays it: what its cost is taken from
    for a in acts:
        if better[a[2]:a[3] + 300].sum() < .5:
            idle.setdefault(a[1], []).append(((a[3] - a[2]) * STEP, (G[a[1]] * burst[a[1]] * pre[a[0]])[a[2] - 10:a[3] + 10].sum()))
    print("acts nothing pays: want, ms on, marks laid, marks a second on: " + "; ".join(f"{c}: {np.mean([x[0] for x in v]):.0f} ms, {np.mean([x[1] for x in v]):.0f}, {sum(x[1] for x in v) / sum(x[0] for x in v) * 1000:.0f} ({len(v)})" for c, v in sorted(idle.items())))
    for what, some in (("rewards", [r for r in rows if r[0]]), ("other pays", [r for r in rows if not r[0]])):
        if len(some) > 1:
            e = lambda j: f"{np.mean([r[j] for r in some]):.2f} ± {np.std([r[j] for r in some], ddof=1) / len(some) ** .5:.2f}"
            print(f"at {len(some)} {what}: the act paid +{e(1)} mV, the act before +{e(2)} mV, whose want had stopped {e(3)} ms before")
