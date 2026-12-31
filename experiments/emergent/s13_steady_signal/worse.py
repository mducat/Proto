"""What `worse` takes from the wants in a learned life, from the rates of one life (marks recomputed as `marks.py` does: every cell the average one).

    python worse.py CONDITION SEED END_MS FROM_MS [--gpu]        (the environment as the run's: NEEDS_MET, WEIGH)

Each time `worse` fires (over 5 Hz for 60 ms) after FROM_MS: when, how much, which situations' units and wants are on round it, what the pay (`better`) did, whether a reward or the end of a need is near, and what it takes from each want whose mark still stands.
Then, want by want, the sum of what `worse` takes and `better` gives, to set beside the weights read in the lives."""
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from marks import BURST, ETA, OVER, STEP, TAU, TRACE, faded
from proto.lif.lang.viewer.rates import run_one

DIP = float(os.environ.get("DIP", 0.00066))

if __name__ == "__main__":
    condition, seed, end, begin = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    began, seen = time.time(), {}
    bench, _, _, _, stop = run_one(os.environ.get("BENCH", str(Path(__file__).parent / "1_bench")), condition, seed, "--gpu" in sys.argv, end, [], seen)
    print(f"{condition}, seed {seed}, to {stop / 1000:.0f} s (simulated in {time.time() - began:.0f} s); eta {ETA}, dip {DIP}, trace {TRACE:.0f} ms", flush=True)
    edges = np.arange(0, end + STEP, STEP)
    count = lambda n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n]           # spikes a cell a step
    names = [sorted((n for n in bench.sizes if n.startswith(p) and n[len(p):].isdigit()), key=lambda n: int(n[len(p):])) for p in ("fact_", "go_")]
    F, G = [np.array([count(n) for n in some]) for some in names]
    other = {n: count(n) for n in ("better", "worse", "reward", "errand_over", "new_question", "choosing", "still_long", "strange", "arrived", "worth", "lately", "now") if n in bench.sizes}
    better, worse = other["better"], other["worse"]
    smooth = lambda x, ms=60: np.convolve(x, np.ones(ms // STEP) / (ms // STEP), "same") * 1000 / STEP
    f_on, g_on = np.array([smooth(f, 30) > 30 for f in F]), np.array([smooth(g, 30) > 60 for g in G])
    pre, burst = [faded(f, TAU) for f in F], [faded(g, BURST) > OVER - .5 for g in G]
    mark = {(s, c): faded(G[c] * burst[c] * pre[s], TRACE) for s in range(len(F)) for c in range(len(G)) if (G[c] * burst[c] * pre[s]).sum() > 1}
    hot = np.flatnonzero((smooth(worse) > 5) & (np.arange(len(worse)) * STEP >= begin))
    events = np.split(hot, np.flatnonzero(np.diff(hot) > 200 // STEP) + 1) if len(hot) else []
    print(f"{len(events)} times `worse` fires after {begin / 1000:.0f} s; {sum(worse[begin // STEP:]):.1f} spikes a cell in all, {sum(worse[e[0] - 20:e[-1] + 20].sum() for e in events):.1f} in them")
    taken, given = defaultdict(float), defaultdict(float)
    for key, m in mark.items():
        taken[key] = DIP * (worse * m)[begin // STEP:].sum()
        given[key] = ETA * (better * m)[begin // STEP:].sum()

    def spans(on, a, b):
        """What was on between two steps: (index, from, to) in ms from the event's start."""
        out = []
        for i in range(len(on)):
            k = np.flatnonzero(on[i, a:b])
            if len(k):
                out += [(i, (a + p[0]) * STEP, (a + p[-1]) * STEP) for p in np.split(k, np.flatnonzero(np.diff(k) > 6) + 1) if len(p) > 3]
        return sorted(out, key=lambda x: x[1])

    rows = []
    for e in events:
        w = slice(max(0, e[0] - 20), e[-1] + 40)
        loss = {k: DIP * (worse[w] * m[w]).sum() for k, m in mark.items()}
        rows.append((sum(loss.values()), e, w, loss))
    for total, e, w, loss in sorted(rows, key=lambda r: -r[0])[:25]:
        at, a, b = e[0] * STEP, max(0, e[0] - 400), min(len(worse), e[-1] + 120)
        rel = lambda spans_, what: ", ".join(f"{what}{i} {p - at:+d}..{q - at:+d}" for i, p, q in spans_)
        near = {n: np.flatnonzero(x[a:b] > .02) for n, x in other.items() if n not in ("worse", "worth", "lately", "now", "choosing")}
        print(f"\n{at / 1000:8.1f} s worse {worse[w].sum():.1f} spikes a cell over {(e[-1] - e[0]) * STEP} ms, takes " + ", ".join(f"fact {k[0]} go {k[1]} -{v:.2f}" for k, v in sorted(loss.items(), key=lambda x: -x[1]) if v > .02))
        print(f"     units {rel(spans(f_on, a, b), 'f')}\n     wants {rel(spans(g_on, a, b), 'g')}")
        print("     " + "; ".join(f"{n} {(a + k[0]) * STEP - at:+d}..{(a + k[-1]) * STEP - at:+d} ({other[n][a:b].sum():.1f})" for n, k in near.items() if len(k)))
        print("     worth, now, lately (Hz, 100 ms from -400 to 600): " + " | ".join(" ".join(f"{other[n][e[0] + j:e[0] + j + 20].sum() * 10:.0f}" for j in range(-80, 120, 20)) for n in ("worth", "now", "lately") if n in other), flush=True)
    print("\nwant by want, mV taken and given after that time: " + "; ".join(f"fact {k[0]} go {k[1]} -{taken[k]:.2f} +{given[k]:.2f}" for k in sorted(taken, key=lambda k: -taken[k]) if taken[k] > .05))
