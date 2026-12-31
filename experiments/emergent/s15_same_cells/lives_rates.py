"""Why does a fact not light in the note between the wipe's last spike and `new` (42 to 127 ms)? The drive it gets there against the drive at a second hop that
holds: the rate of the relation's cells, the cells of `current` firing and their rate, by 50 ms. lives_rates.py PREFIX SEED..."""
import json, sys
import numpy as np
prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
hop, note = [], []
for seed in seeds:
    z = np.load("%s_%d.npz" % (prefix, seed)); j = json.load(open("%s_%d.json" % (prefix, seed))); dt = float(z["dt"]); sp = {}
    def load(a):
        if a not in sp:
            t = z["steps_" + a].astype(np.float64) * dt; c = z["cells_" + a]; o = np.argsort(t, kind="stable"); sp[a] = (t[o], c[o], int(z["n_" + a]))
        return sp[a]
    def spikes(a, t0, t1):
        t, c, n = load(a); lo, hi = np.searchsorted(t, t0), np.searchsorted(t, t1); return t[lo:hi], c[lo:hi], n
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
    def drive(t0, t1):
        """(relation Hz a cell, cells of current firing twice or more, their Hz, cells of shown firing twice or more, spikes of link_on)"""
        w = (t1 - t0) / 1000.0
        tr, cr, nr = spikes("relation_2", t0, t1)
        tc, cc, nc = spikes("current", t0, t1); u, k = np.unique(cc, return_counts=True); on = k >= 2
        ts, cs, ns = spikes("shown", t0, t1); us, ks = np.unique(cs, return_counts=True)
        tl, cl, nl = spikes("link_on", t0, t1)
        return (len(tr) / nr / w, int(on.sum()), float(k[on].mean() / w) if on.any() else 0.0, int((ks >= 2).sum()), len(np.unique(cl)))
    asks = {}
    for k_, label, (t0, t1), stem in j["reads"]:
        if k_ == "lit 900" and label.endswith(" 0"): asks[tuple(int(x) for x in label.split()[:2])] = t1
    for (n, a), t in sorted(asks.items(), key=lambda x: x[1]):
        b0 = first("beat_0", t - 6500, t + 300)
        if b0 is None: continue
        r = first("relation_2", b0 + 3000, b0 + 4000)
        if r is None: continue
        hop.append([drive(r + x, r + x + 50) for x in range(0, 250, 50)])
    for t0, _ in bursts("note_0"):
        beat = {b: first("note_%d" % b, t0 - 20, t0 + 3600) for b in range(22)}
        nl = first("new_link", beat[13], beat[18] + 300); w_end = last("wipe_links", beat[13], nl)
        rows = [drive(w_end + x, w_end + x + 50) for x in range(-100, 250, 50)]
        note.append(rows)
        print("seed %d note at %.0f s (wipe's end to new %.0f ms): by 50 ms from 100 ms before the wipe's end: relation Hz / cells of current (their Hz) / cells of shown / cells of link_on:  %s"
              % (seed, t0 / 1000, nl - w_end, "  ".join("%.0f/%d(%.0f)/%d/%d" % r_ for r_ in rows)))
for name, xs, lab in (("second hops, from the relation's start", hop, range(0, 250, 50)), ("notes, from 100 ms before the wipe's end", note, range(-100, 250, 50))):
    a = np.array(xs, dtype=float)
    print("%s (%d):" % (name, len(a)))
    for i, x in enumerate(lab):
        print("   %4d ms: relation %5.1f Hz a cell | current: %4.1f cells at %5.1f Hz | shown: %4.1f cells | link_on: %5.1f cells" % (x, a[:, i, 0].mean(), a[:, i, 1].mean(), a[:, i, 2].mean(), a[:, i, 3].mean(), a[:, i, 4].mean()))
