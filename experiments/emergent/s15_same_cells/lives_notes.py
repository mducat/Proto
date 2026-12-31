"""The network's own writings of a key's fact, cell by cell, in lives kept by cells.py: what fires in the area of facts (link_on) while the
relation is named with the store standing and nothing new yet (after the links are wiped at beat 13, before the pool opens at beat 16), what is
recruited under `new`, and whose cells those are: the fact's own earlier writing, or a fact of the showing. No run.

    python lives_notes.py PREFIX SEED...     (env DETAIL=1: the timing of each note's signals)"""
import json, os, sys
import numpy as np

prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
DETAIL = os.environ.get("DETAIL") == "1"
allrows = []
for seed in seeds:
    z = np.load("%s_%d.npz" % (prefix, seed)); j = json.load(open("%s_%d.json" % (prefix, seed))); dt = float(z["dt"]); sp = {}
    def load(a):
        if a not in sp:
            t = z["steps_" + a].astype(np.float64) * dt; c = z["cells_" + a]; o = np.argsort(t, kind="stable"); sp[a] = (t[o], c[o], int(z["n_" + a]))
        return sp[a]
    def spikes(a, t0, t1):
        t, c, n = load(a); lo, hi = np.searchsorted(t, t0), np.searchsorted(t, t1); return t[lo:hi], c[lo:hi], n
    def cells(a, t0, t1, least=1):
        t, c, n = spikes(a, t0, t1); return np.flatnonzero(np.bincount(c, minlength=n) >= least)
    def rate(a, t0, t1):
        t, c, n = spikes(a, t0, t1); return 1000.0 * len(t) / n / max(t1 - t0, 1e-9)
    def bursts(a, gap=60.0, least=5):
        t, c, n = load(a)
        if not len(t): return []
        cuts = np.flatnonzero(np.diff(t) > gap); lo = np.r_[0, cuts + 1]; hi = np.r_[cuts, len(t) - 1]
        return [(float(t[a_]), float(t[b_])) for a_, b_ in zip(lo, hi) if b_ - a_ + 1 >= least]
    def first(a, t0, t1, least=3, within=20.0):
        t, c, n = spikes(a, t0, t1)
        for i in range(len(t) - least + 1):
            if t[i + least - 1] - t[i] <= within: return float(t[i])
        return None
    def last(a, t0, t1):
        t, c, n = spikes(a, t0, t1); return float(t[-1]) if len(t) else None

    # the first hops of the asks: the assemblies of the showing's facts (a thing kept in its store), by kind of need
    asks = {}
    for k_, label, (t0, t1), stem in j["reads"]:
        if k_ == "lit 900" and label.endswith(" 0"): asks[tuple(int(x) for x in label.split()[:2])] = t1
    hop1 = {0: [], 1: [], 2: []}
    for (n, a), t in sorted(asks.items(), key=lambda x: x[1]):
        b0 = first("beat_0", t - 6500, t + 300)
        if b0 is None: continue
        r0 = first("relation_0", b0 + 1300, b0 + 2300)
        w1 = first("wipe_current", (r0 or b0 + 1500) + 100, b0 + 2600)
        if w1 is None: continue
        s = cells("link_on", w1 + 100, w1 + 400, 3)
        if len(s) >= 15: hop1[n % 3].append(s)
    olds = {k: (np.flatnonzero(np.bincount(np.concatenate(v), minlength=800) >= max(1, len(v) // 2)) if v else np.array([], int)) for k, v in hop1.items()}

    # the notes: each start of note_0, and which need it belongs to (the reads "note lit 600" end with the note)
    need_of = sorted((w[1], int(label.split()[0])) for k_, label, w, stem in j["reads"] if k_ == "note lit 600" and label.endswith(" 0"))
    starts = [b[0] for b in bursts("note_0")]
    own = {}                                           # kind -> list of the cells each earlier writing recruited
    print("seed %d: %d notes; cells of the showing's facts by kind: %s" % (seed, len(starts), {k: len(v) for k, v in olds.items()}))
    for t0 in starts:
        beat = {b: first("note_%d" % b, t0 - 20, t0 + 3600) for b in range(22)}
        if beat[13] is None or beat[16] is None or beat[18] is None: print("   note at %.0f: beats missing" % t0); continue
        ends = [n for t, n in need_of if t >= t0 - 200]
        need = ends[0] if ends else -1
        kind = need % 3
        wl = first("wipe_links", beat[13] - 30, beat[13] + 200); wl_end = last("wipe_links", beat[13] - 30, beat[13] + 250)
        nl = first("new_link", beat[13], beat[18] + 300); nl_end = last("new_link", beat[13], beat[18] + 400)
        wr = first("write_link", beat[13], beat[18] + 300); wr_end = last("write_link", beat[13], beat[18] + 400)
        rel = first("relation_2", beat[10], beat[18]); rel_end = last("relation_2", beat[10], beat[18] + 400)
        a0, a1 = (wl_end or beat[13] + 130) + 10, (nl or beat[16])           # the relation named, the store standing, nothing new: A
        before = cells("link_on", a0, a1, 2)
        under = cells("link_on", nl or beat[16], (wr_end or beat[18]) + 20, 5)  # recruited: 5 spikes or more from `new` to the end of the write
        after = cells("link_on", (wr_end or beat[18]) + 150, (wr_end or beat[18]) + 450, 3)
        prev = np.unique(np.concatenate(own[kind])) if own.get(kind) else np.array([], int)
        share = lambda s, ref: len(np.intersect1d(s, ref))
        allolds = {k: share(under, olds[k]) for k in range(3)}
        row = {"seed": seed, "need": need, "kind": kind, "nth": len(own.get(kind, [])) + 1, "A ms": a1 - a0, "A cells": len(before), "A own": share(before, prev),
               "A old": {k: share(before, olds[k]) for k in range(3)}, "A rate": rate("link_on", a0, a1), "B": len(under), "B own": share(under, prev), "B old": allolds,
               "after": len(after), "after own": share(after, prev), "after B": share(after, under), "prev": len(prev),
               "cur": rate("current", a0, a1), "shown": rate("shown", a0, a1), "used": len(spikes("on_used", nl or beat[16], (wr_end or beat[18]) + 20)[0])}
        allrows.append(row)
        print("   need %2d kind %d writing %d | before new (%3.0f ms): %3d cells fire twice (%4.1f Hz a cell), %2d of its earlier writing's %2d, old %s | under new: %3d recruited, %2d of its earlier, old %s | stand after: %2d (%2d earlier, %2d of the recruited) | current %4.1f Hz shown %4.1f Hz"
              % (need, kind, row["nth"], row["A ms"], row["A cells"], row["A rate"], row["A own"], row["prev"], list(row["A old"].values()), row["B"], row["B own"], list(allolds.values()), row["after"], row["after own"], row["after B"], row["cur"], row["shown"]))
        if DETAIL:
            print("        from the note's start: beats 12 13 16 17 18 at %s | links wiped %s to %s | opened-by %s to %s | new %s to %s | write %s to %s"
                  % (" ".join("%.0f" % (beat[b] - t0) for b in (12, 13, 16, 17, 18)), *("%.0f" % (x - t0) if x is not None else "none" for x in (wl, wl_end, rel, rel_end, nl, nl_end, wr, wr_end))))
            # link_on by 50 ms from the wipe's end to the write's end: cells firing, of which its earlier writing's
            x = a0; bins = []
            while x < (wr_end or beat[18]) + 20:
                s = cells("link_on", x, x + 50, 1); bins.append("%d/%d" % (len(s), share(s, prev))); x += 50
            print("        link_on by 50 ms from the wipe's end (cells firing / of its earlier writing): " + " ".join(bins))
        own.setdefault(kind, []).append(under)
json.dump(allrows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes_cells.json"), "w"), default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
