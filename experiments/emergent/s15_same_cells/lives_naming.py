"""Does a relation named longer light a fact where none answers? Lives kept at the agent's hop (the relation named two beats): over the hops, the pool's
highest rate in a 50 ms bin and the most cells of link_on firing in one, for the hops that hold and those that do not; and how long the relation is
named. lives_naming.py PREFIX SEED..."""
import json, sys
import numpy as np
prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
rows = []
for seed in seeds:
    z = np.load("%s_%d.npz" % (prefix, seed)); j = json.load(open("%s_%d.json" % (prefix, seed))); dt = float(z["dt"]); sp = {}
    def load(a):
        if a not in sp:
            t = z["steps_" + a].astype(np.float64) * dt; c = z["cells_" + a]; o = np.argsort(t, kind="stable"); sp[a] = (t[o], c[o], int(z["n_" + a]))
        return sp[a]
    def spikes(a, t0, t1):
        t, c, n = load(a); lo, hi = np.searchsorted(t, t0), np.searchsorted(t, t1); return t[lo:hi], c[lo:hi], n
    def bursts(a, gap=60.0, least=20):
        t, c, n = load(a)
        if not len(t): return []
        cuts = np.flatnonzero(np.diff(t) > gap); lo = np.r_[0, cuts + 1]; hi = np.r_[cuts, len(t) - 1]
        return [(float(t[a_]), float(t[b_])) for a_, b_ in zip(lo, hi) if b_ - a_ + 1 >= least]
    names = [k[6:] for k in z.files if k.startswith("steps_relation_")]
    news = bursts("new_link") if "steps_new_link" in z.files else []
    for rel in names:
        for t0, t1 in bursts(rel):
            if any(a - 400 <= t0 <= b for a, b in news) or any(t0 <= a <= t1 for a, b in news): continue      # a telling or a note, not a question
            cells, pool = [], []
            x = t0
            while x < t1 + 100:
                t, c, n = spikes("link_on", x, x + 50); cells.append(len(np.unique(c)))
                tp, cp, npool = spikes("on_pool", x, x + 50); pool.append(1000.0 * len(tp) / npool / 50.0)
                x += 50
            rows.append((seed, rel, t1 - t0, max(cells), max(pool), next((50 * i for i, k in enumerate(cells) if k >= 40), None)))
a = np.array([(r[2], r[3], r[4]) for r in rows])
held = a[:, 1] >= 40
print("%d namings of a relation with nothing new (questions): named for %.0f ms on average (%.0f to %.0f)" % (len(a), a[:, 0].mean(), a[:, 0].min(), a[:, 0].max()))
print("   a fact lights (40 cells in 50 ms) in %d: the pool's highest rate in 50 ms: min %.0f, median %.0f Hz" % (held.sum(), a[held, 2].min(), np.median(a[held, 2])))
print("   none lights in %d: most cells of link_on in 50 ms: median %.0f, max %.0f; the pool's highest rate: median %.0f, max %.0f Hz; the pool fires at all in %d"
      % ((~held).sum(), np.median(a[~held, 1]), a[~held, 1].max(), np.median(a[~held, 2]), a[~held, 2].max(), (a[~held, 2] > 0).sum()))
late = [r[5] for r in rows if r[5] is not None]
print("   when a fact lights, the 50 ms bin from the relation's start in which it does: %s" % ", ".join("%d ms: %d" % (b, late.count(b)) for b in sorted(set(late))))
for lo, hi in ((0, 200), (200, 300), (300, 400), (400, 2000)):
    m = (a[:, 0] >= lo) & (a[:, 0] < hi)
    if m.any(): print("   named %d to %d ms: %d namings, a fact lights in %d, the pool fires with no fact lit in %d" % (lo, hi, m.sum(), (m & held).sum(), (m & ~held & (a[:, 2] > 0)).sum()))
