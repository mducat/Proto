"""How long after the links are wiped can a fact light? Over the hops of the kept lives: from the end of the wipe to the relation, and to the first 50 ms
in which 40 cells of link_on fire. lives_wipe.py PREFIX SEED..."""
import json, sys
import numpy as np
prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
gaps, lits, rels = [], [], []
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
    def lit(t0, t1, least=40, win=50.0, step=5.0):
        t, c, n = spikes("link_on", t0, t1); x = t0
        while x + win <= t1:
            lo, hi = np.searchsorted(t, x), np.searchsorted(t, x + win)
            if len(np.unique(c[lo:hi])) >= least: return x
            x += step
        return None
    def firstcell(t0, t1):
        t, c, n = spikes("link_on", t0, t1); return float(t[0]) if len(t) else None
    asks = {}
    for k_, label, (t0, t1), stem in j["reads"]:
        if k_ == "lit 900" and label.endswith(" 0"): asks[tuple(int(x) for x in label.split()[:2])] = t1
    for (n, a), t in sorted(asks.items(), key=lambda x: x[1]):
        b0 = first("beat_0", t - 6500, t + 300)
        if b0 is None: continue
        for rel, lo, hi in (("relation_0", 1300, 2300), ("relation_2", 3000, 4000)):
            r = first(rel, b0 + lo, b0 + hi)
            if r is None: continue
            w_end = last("wipe_links", r - 700, r + 50)
            if w_end is None: continue
            x = lit(r, r + 320); f = firstcell(w_end + 5, r + 320)
            rels.append(r - w_end)
            if x is not None: lits.append(x - w_end)
            if f is not None: gaps.append(f - w_end)
q = lambda xs: "min %.0f, 5%% %.0f, median %.0f, 95%% %.0f, max %.0f (n %d)" % (np.min(xs), np.percentile(xs, 5), np.median(xs), np.percentile(xs, 95), np.max(xs), len(xs))
print("from the end of the wipe of the links, in ms:")
print("   to the relation's first spikes:        ", q(rels))
print("   to the first spike of a cell of link_on:", q(gaps))
print("   to 40 cells firing within 50 ms:        ", q(lits))
