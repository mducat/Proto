"""Would a fact found again light while the note listens? What a key's fact is written from (the cells of the store's token standing in `current`
at its first writing), against the cells of that token standing when the note of its second writing names the relation, and against those standing
at the asks between the two (where the fact was or was not found). No run.

    python lives_token.py PREFIX SEED...     (env ROWS=path:cond)"""
import json, os, sys
import numpy as np

prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
path, cond = os.environ["ROWS"].rsplit(":", 1)
rows = {r["seed"]: r for r in json.load(open(path))["rows"][cond]}
tot = []
for seed in seeds:
    row = rows[seed]
    z = np.load("%s_%d.npz" % (prefix, seed)); j = json.load(open("%s_%d.json" % (prefix, seed))); dt = float(z["dt"]); sp = {}
    def load(a):
        if a not in sp:
            t = z["steps_" + a].astype(np.float64) * dt; c = z["cells_" + a]; o = np.argsort(t, kind="stable"); sp[a] = (t[o], c[o], int(z["n_" + a]))
        return sp[a]
    def spikes(a, t0, t1):
        t, c, n = load(a); lo, hi = np.searchsorted(t, t0), np.searchsorted(t, t1); return t[lo:hi], c[lo:hi], n
    def cells(a, t0, t1, least=1):
        t, c, n = spikes(a, t0, t1); return np.flatnonzero(np.bincount(c, minlength=n) >= least)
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
    def lit(t0, t1, least=40, win=50.0, step=10.0):  # ms until 40 cells of link_on fire within 50 ms
        t, c, n = spikes("link_on", t0, t1); x = t0
        while x + win <= t1:
            lo, hi = np.searchsorted(t, x), np.searchsorted(t, x + win)
            if len(np.unique(c[lo:hi])) >= least: return x - t0
            x += step
        return None
    share = lambda a, b: len(np.intersect1d(a, b))

    asks = {}
    for k_, label, (t0, t1), stem in j["reads"]:
        if k_ == "lit 900" and label.endswith(" 0"): asks[tuple(int(x) for x in label.split()[:2])] = t1
    sent = {}
    for e in row["trace"]:
        if e[0] == "sent" and str(e[1]).endswith("key"):
            n = int(str(e[1]).split()[0]); mine = [k for k in sorted(asks, key=lambda k: asks[k]) if k[0] == n and k not in sent]
            if mine: sent[mine[0]] = (e[2], e[3])
    hops = []                                         # second hops: (time of the relation, need, what was sent, cells of current, ms to light)
    for (n, a), t in sorted(asks.items(), key=lambda x: x[1]):
        b0 = first("beat_0", t - 6500, t + 300)
        if b0 is None: continue
        r2 = first("relation_2", b0 + 3000, b0 + 4000)
        if r2 is None: continue
        r2_end = last("relation_2", r2, r2 + 500)
        hops.append({"t": r2, "n": n, "sent": sent.get((n, a)), "cur": cells("current", r2, r2 + 250, 3), "lit": lit(r2, r2_end + 60), "named": r2_end - r2})
    need_of = sorted((w[1], int(label.split()[0])) for k_, label, w, stem in j["reads"] if k_ == "note lit 600" and label.endswith(" 0"))
    notes = {}
    for t0, _ in bursts("note_0"):
        beat = {b: first("note_%d" % b, t0 - 20, t0 + 3600) for b in range(22)}
        ends = [n for t, n in need_of if t >= t0 - 200]
        need = ends[0] if ends else -1
        wl_end = last("wipe_links", beat[13] - 30, beat[13] + 250)
        nl = first("new_link", beat[13], beat[18] + 300)
        wr = first("write_link", beat[13], beat[18] + 300); wr_end = last("write_link", beat[13], beat[18] + 400)
        notes.setdefault(need % 3, []).append({"t": t0, "need": need, "listen": cells("current", nl - 200, nl, 3), "write": cells("current", wr, wr_end, 3),
                                              "shown_listen": cells("shown", nl - 200, nl, 3), "shown_write": cells("shown", wr, wr_end, 3)})
    for k, ns in sorted(notes.items()):
        if len(ns) < 2: continue
        for i in range(1, len(ns)):
            a, b = ns[i - 1], ns[i]
            between = [h for h in hops if h["n"] % 3 == k and a["t"] < h["t"] < b["t"]]
            print("seed %d key of kind %d, writings at needs %d and %d: written from %d cells of the store's token (and onto %d of the key's); at the second note %d stand, %d of them the same (the key: %d stand, %d the same)"
                  % (seed, k, a["need"], b["need"], len(a["write"]), len(a["shown_write"]), len(b["listen"]), share(a["write"], b["listen"]), len(b["shown_listen"]), share(a["shown_write"], b["shown_listen"])))
            for h in between:
                what = "no trace" if h["sent"] is None else ("the key" if h["sent"][0] == h["sent"][1] else ("nothing" if h["sent"][1] is None else "another"))
                print("      ask in need %2d (relation named %3.0f ms): %2d cells of the token stand, %2d of those written from; the fact lights after %s ms; named: %s"
                      % (h["n"], h["named"], len(h["cur"]), share(a["write"], h["cur"]), "%.0f" % h["lit"] if h["lit"] is not None else "never", what))
            tot.append({"seed": seed, "kind": k, "note": share(a["write"], b["listen"]), "asks": [share(a["write"], h["cur"]) for h in between], "lost": [share(a["write"], h["cur"]) for h in between if h["lit"] is None]})
if tot:
    m = lambda xs: (float(np.mean(xs)), float(np.std(xs, ddof=1) / np.sqrt(len(xs))) if len(xs) > 1 else float("nan")) if len(xs) else (float("nan"), float("nan"))
    print("over %d second writings: cells shared with those written from: at the note %.1f +- %.1f; at the asks between %.1f +- %.1f (%d asks); at the asks where the fact did not light %.1f +- %.1f (%d)"
          % (len(tot), *m([t["note"] for t in tot]), *m([x for t in tot for x in t["asks"]]), sum(len(t["asks"]) for t in tot), *m([x for t in tot for x in t["lost"]]), sum(len(t["lost"]) for t in tot)))
