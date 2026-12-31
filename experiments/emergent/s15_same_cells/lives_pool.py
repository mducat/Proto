"""What a detector of a lit fact would hear: over the second hops of the kept lives, by 50 ms from the relation, the cells of link_on that fire and the
rate of its pool (on_pool, Hz a cell), for the hops that hold and for those that fail; and the same in the 250 ms before `new` at each note. No run.

    python lives_pool.py PREFIX SEED...     (env ROWS=path:cond)"""
import json, os, sys
import numpy as np

prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
path, cond = os.environ["ROWS"].rsplit(":", 1)
rows = {r["seed"]: r for r in json.load(open(path))["rows"][cond]}
held, lost, pairs = [], [], []
for seed in seeds:
    row = rows[seed]
    z = np.load("%s_%d.npz" % (prefix, seed)); j = json.load(open("%s_%d.json" % (prefix, seed))); dt = float(z["dt"]); sp = {}
    def load(a):
        if a not in sp:
            t = z["steps_" + a].astype(np.float64) * dt; c = z["cells_" + a]; o = np.argsort(t, kind="stable"); sp[a] = (t[o], c[o], int(z["n_" + a]))
        return sp[a]
    def spikes(a, t0, t1):
        t, c, n = load(a); lo, hi = np.searchsorted(t, t0), np.searchsorted(t, t1); return t[lo:hi], c[lo:hi], n
    def ncells(a, t0, t1):
        t, c, n = spikes(a, t0, t1); return len(np.unique(c))
    def rate(a, t0, t1):
        t, c, n = spikes(a, t0, t1); return 1000.0 * len(t) / n / max(t1 - t0, 1e-9)
    def first(a, t0, t1, least=3, within=20.0):
        t, c, n = spikes(a, t0, t1)
        for i in range(len(t) - least + 1):
            if t[i + least - 1] - t[i] <= within: return float(t[i])
        return None
    def last(a, t0, t1):
        t, c, n = spikes(a, t0, t1); return float(t[-1]) if len(t) else None
    def bursts(a, gap=60.0, least=5):
        t, c, n = load(a)
        if not len(t): return []
        cuts = np.flatnonzero(np.diff(t) > gap); lo = np.r_[0, cuts + 1]; hi = np.r_[cuts, len(t) - 1]
        return [(float(t[a_]), float(t[b_])) for a_, b_ in zip(lo, hi) if b_ - a_ + 1 >= least]
    asks = {}
    for k_, label, (t0, t1), stem in j["reads"]:
        if k_ == "lit 900" and label.endswith(" 0"): asks[tuple(int(x) for x in label.split()[:2])] = t1
    sent = {}
    for e in row["trace"]:
        if e[0] == "sent" and str(e[1]).endswith("key"):
            n = int(str(e[1]).split()[0]); mine = [k for k in sorted(asks, key=lambda k: asks[k]) if k[0] == n and k not in sent]
            if mine: sent[mine[0]] = (e[2], e[3])
    for (n, a), t in sorted(asks.items(), key=lambda x: x[1]):
        b0 = first("beat_0", t - 6500, t + 300)
        if b0 is None: continue
        for rel, lo, hi in (("relation_0", 1300, 2300), ("relation_2", 3000, 4000)):
            r = first(rel, b0 + lo, b0 + hi)
            if r is None: continue
            bins = [(ncells("link_on", r + x, r + x + 50), rate("on_pool", r + x, r + x + 50)) for x in range(0, 300, 50)]
            ok = max(b[0] for b in bins) >= 40
            (held if ok else lost).append(bins)
            for b in bins: pairs.append(b)
    for t0, _ in bursts("note_0"):
        beat = {b: first("note_%d" % b, t0 - 20, t0 + 3600) for b in range(22)}
        nl = first("new_link", beat[13], beat[18] + 300)
        bins = [(ncells("link_on", nl - x - 50, nl - x), rate("on_pool", nl - x - 50, nl - x)) for x in (200, 150, 100, 50, 0)]
        print("seed %d note at %.0f s: the 250 ms before new, by 50 ms: cells of link_on / pool Hz: %s | the first 100 ms of new: %d cells, pool %.0f Hz"
              % (seed, t0 / 1000, " ".join("%d/%.0f" % b for b in bins), ncells("link_on", nl, nl + 100), rate("on_pool", nl, nl + 100)))
        for b in bins: pairs.append(b)
print("%d hops that hold, %d that do not (first and second together)" % (len(held), len(lost)))
for name, hs in (("hold", held), ("fail", lost)):
    if hs:
        a = np.array(hs)
        print("  %s: cells of link_on by 50 ms from the relation: %s | pool Hz: %s | pool Hz, highest in a hop: min %.0f median %.0f max %.0f"
              % (name, " ".join("%.0f" % x for x in a[:, :, 0].mean(0)), " ".join("%.0f" % x for x in a[:, :, 1].mean(0)), a[:, :, 1].max(1).min(), np.median(a[:, :, 1].max(1)), a[:, :, 1].max(1).max()))
p = np.array(pairs)
print("the pool's rate against the cells of link_on firing in the same 50 ms:")
for lo, hi in ((0, 1), (1, 5), (5, 10), (10, 20), (20, 30), (30, 40), (40, 60), (60, 100), (100, 900)):
    m = (p[:, 0] >= lo) & (p[:, 0] < hi)
    if m.any(): print("   %3d to %3d cells: %4d bins, pool %5.1f Hz on average (%.0f to %.0f)" % (lo, hi - 1, m.sum(), p[m, 1].mean(), p[m, 1].min(), p[m, 1].max()))
