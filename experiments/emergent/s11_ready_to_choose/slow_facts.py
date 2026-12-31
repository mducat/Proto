"""What makes a fact slow to light. Reads lives kept cell by cell (cells.py), fact by fact of the showing (a thing "kept in" its
store): when its first hop lights after the relation is named, against what drives it: the cells of the thing's token that stand in
`current` at the asks, how many of them still fired when the fact was written, and the synapses written onto the fact's cells from
the token, from the relation and among themselves. No run.

    python slow_facts.py PREFIX SEED...

env ROWS=path:cond   rows of the same lives, for the role of each need when the kept life holds no trace (the first kept lives)
env ASKS=path@cond   report rows of the same seeds (any length of life): per fact, the share of its store's asks that name nothing or
                     another token, set beside what is read here
env LEAST=2          first hops a fact needs to be read (4; a showing alone asks each fact three times)
env TOKENS=1         also token by token: the cells its twin lights against those that stand alone, and what was written onto each
env HOPS=1           also hop by hop: what stands in the areas when the relation is named
env BY_WRITING=1     a fact's cells are those its writing recruited, for every fact (else those standing after its hops, and the
                     recruited ones only for a fact that never lights)"""
import json, os, sys
import numpy as np

prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
LEAST = int(os.environ.get("LEAST", "4"))
BY_WRITING = os.environ.get("BY_WRITING") == "1"     # a fact's cells taken as those its writing recruited (10 spikes or more through the write)
rows = {}
if os.environ.get("ROWS"):
    path, cond = os.environ["ROWS"].rsplit(":", 1)
    rows = {r["seed"]: r for r in json.load(open(path))["rows"][cond]}
failed = {}                                           # (seed, fact) -> [asks for its store that did not name it, asks]
if os.environ.get("ASKS"):
    path, cond = os.environ["ASKS"].split("@")
    for r in json.load(open(path))["rows"][cond]:
        role = {int(e[1]): int(e[3]) for e in r["trace"] if e[0] == "role"}
        for e in r["trace"]:
            if e[0] == "sent" and str(e[1]).endswith("store"):
                k = (r["seed"], role[int(str(e[1]).split()[0])]); failed.setdefault(k, [0, 0])
                failed[k][0] += e[2] != e[3]; failed[k][1] += 1

facts, hops = [], []
for seed in seeds:
    z = np.load("%s_%d.npz" % (prefix, seed)); j = json.load(open("%s_%d.json" % (prefix, seed))); y = np.load("%s_%d_syn.npz" % (prefix, seed))
    dt = float(z["dt"]); sp = {}
    trace = j.get("trace") or (rows[seed]["trace"] if seed in rows else [])
    role = {int(e[1]): int(e[3]) for e in trace if e[0] == "role"}
    asked = sorted((w[1], k, str(label)) for k, label, w, stem in j["reads"] if k in ("taught", "asked", "kept", "sent"))
    def load(a):
        if a not in sp:
            t = z["steps_" + a].astype(np.float64) * dt; c = z["cells_" + a]; o = np.argsort(t, kind="stable"); sp[a] = (t[o], c[o], int(z["n_" + a]))
        return sp[a]
    def spikes(a, t0, t1):
        t, c, n = load(a); lo, hi = np.searchsorted(t, t0), np.searchsorted(t, t1); return t[lo:hi], c[lo:hi], n
    def counts(a, t0, t1):
        t, c, n = spikes(a, t0, t1); return np.bincount(c, minlength=n)
    def bursts(a, gap=60.0, least=5):                # the stretches where a small population fires: (first, last) spike
        t, c, n = load(a)
        if not len(t): return []
        cuts = np.flatnonzero(np.diff(t) > gap); lo = np.r_[0, cuts + 1]; hi = np.r_[cuts, len(t) - 1]
        return [(float(t[a_]), float(t[b_])) for a_, b_ in zip(lo, hi) if b_ - a_ + 1 >= least]
    def lit(t0, t1, least=40, win=50.0, step=10.0):  # ms until 40 cells of link_on fire within 50 ms
        t, c, n = spikes("link_on", t0, t1); x = t0
        while x + win <= t1:
            lo, hi = np.searchsorted(t, x), np.searchsorted(t, x + win)
            if len(np.unique(c[lo:hi])) >= least: return x - t0
            x += step
        return None
    N, NC = int(z["n_link_on"]), int(z["n_current"])
    def onto(pair, pre=None, least=0.05):            # per cell of link_on, its written synapses from `pre` (all the source's cells if None)
        w, v = y["w " + pair], y["v " + pair]; keep = v > least
        if pre is not None: keep &= np.isin(w[0], pre)
        return np.bincount(w[1][keep], minlength=N)
    wipes = [b[0] for b in bursts("wipe_current")]
    writes = [b for b in bursts("write_link") if b[1] - b[0] >= 100]
    rel = bursts("relation_0")                        # every naming of "kept in": a first hop, or a fact's writing at the showing
    mine = []
    for r0, r1 in rel:
        if any(w0 - 400 <= r0 <= w1 + 50 or r0 <= w0 <= r1 + 50 for w0, w1 in writes): continue       # a writing, not a question
        w = next((x for x in wipes if x > r0 + 100), None)
        if w is None or w - r0 > 900: continue
        end = min(r1, r0 + 400); tok = counts("current", r0, end); T = np.flatnonzero(tok >= 2)
        after = np.flatnonzero(counts("link_on", w + 100, w + 400) >= 3)
        lat = lit(r0, r0 + 600)
        if len(after) < 15: lat = None                # lit, but it did not hold
        ask = next(((k, label) for t1, k, label in asked if r0 < t1 < r0 + 7000), None)
        n = int(ask[1].split()[0]) if ask else None
        mine.append({"t": r0, "named": r1 - r0, "T": T, "rate": tok[T].sum() / max(1, len(T)) / (end - r0) * 1000.0, "after": after, "lat": lat,
                     "kind": ask[0] if ask else "?", "before": np.flatnonzero(counts("link_on", r0 - 100.0, r0) >= 3), "seed": seed,
                     "shown": int((counts("shown", r0 - 100.0, r0) >= 3).sum()), "first": counts("link_on", r0, r0 + 50.0),
                     "role": None if n is None else role.get(n, n % 3) if ask[0] == "sent" else n})
    groups = []                                       # the hops are grouped by the cells standing in `current`: three things a life
    for h in mine:
        h["g"] = None
        if len(h["T"]) < 10: continue
        for g in groups:
            if len(np.intersect1d(g["T"], h["T"])) >= 0.5 * min(len(g["T"]), len(h["T"])): h["g"] = g["i"]; break
        else:
            groups.append({"i": len(groups), "T": h["T"]}); h["g"] = groups[-1]["i"]
    here = []
    for g in groups:
        hs = [h for h in mine if h["g"] == g["i"]]; ok = [h for h in hs if h["lat"] is not None]
        if len(hs) < LEAST: continue
        T = np.flatnonzero(np.bincount(np.concatenate([h["T"] for h in hs]), minlength=NC) >= max(1, (len(hs) + 1) // 2))
        roles = [h["role"] for h in hs if h["role"] is not None]
        f = {"seed": seed, "role": max(set(roles), key=roles.count) if roles else g["i"], "asks": len(hs), "dark": len(hs) - len(ok), "lat": [h["lat"] for h in ok],
             "nT": len(T), "rate": float(np.mean([h["rate"] for h in hs])), "T": T, "writings": []}
        told = [w for w in writes if any(r0 - 50 <= w[0] <= r1 + 50 for r0, r1 in rel)]   # the writings of "kept in": the showing's three, thing by thing
        for w0, w1 in told[f["role"]:f["role"] + 1] if len(told) >= 3 and isinstance(f["role"], int) and f["role"] < 3 else []:
            cT = counts("current", w0, w1 + 20); Tw = np.flatnonzero(cT >= 2)
            before = counts("current", w0 - 200.0, w0)
            course = []                               # the token in the 2 s before: its cells over 50 Hz / every cell of `current` over 50 Hz, by 200 ms
            for x in np.arange(w0 - 2000.0, w0 + 400.0, 200.0):
                c_ = counts("current", x, x + 200.0); course.append("%d/%d" % ((c_[T] >= 10).sum(), (c_ >= 10).sum()))
            stood = np.flatnonzero(counts("link_on", w0, w1 + 20) >= 10)      # the cells recruited: those firing all through the write
            f["writings"].append({"ms": w1 - w0, "core": int((before[T] >= 10).sum()), "others": int((before >= 10).sum() - (before[T] >= 10).sum()),
                                  "rate": float(before[T].mean() / 0.2), "stood": stood, "course": " ".join(course)})
            # the token's two sets among the cells recruited with it (R, over 50 Hz while the pool was open): those its twin lights at
            # an ask (T) and those that stand once the twin is gone (S); and what was written onto each cell then, from the twin and from R
            R = np.flatnonzero(counts("current", w0 - 1400.0, w0 - 1200.0) >= 10); S = np.flatnonzero(before >= 10)
            twin = np.flatnonzero(counts("shown", w0 - 1400.0, w0 - 1200.0) >= 10)
            def written(pair, pre):
                w, v = y["w " + pair], y["v " + pair]; keep = (v > 0.05) & np.isin(w[0], pre); return np.bincount(w[1][keep], minlength=NC)
            across, hold = written("shown>current", twin), written("current>current", R)
            fired = counts("current", w0 - 1400.0, w0 - 1200.0).astype(float)   # how hard the recruitment drove each cell
            top = lambda score, k: R[np.argsort(-score[R], kind="stable")[:k]]
            f["sets"] = {"R": len(R), "twin": len(twin), "S": len(S), "TS": len(np.intersect1d(T, S)), "TinR": len(np.intersect1d(T, R)), "SinR": len(np.intersect1d(S, R)),
                         "T by across": len(np.intersect1d(T, top(across, len(T)))), "S by hold": len(np.intersect1d(S, top(hold, len(S)))),
                         "T by hold": len(np.intersect1d(T, top(hold, len(T)))), "S by across": len(np.intersect1d(S, top(across, len(S)))),
                         "T by fired": len(np.intersect1d(T, top(fired, len(T)))), "S by fired": len(np.intersect1d(S, top(fired, len(S)))),
                         "chance": len(T) * len(S) / max(1, len(R)),
                         "across": [float(across[x].mean()) if len(x) else float("nan") for x in (np.intersect1d(T, S), np.setdiff1d(T, S), np.setdiff1d(S, T), np.setdiff1d(R, np.union1d(T, S)))],
                         "hold": [float(hold[x].mean()) if len(x) else float("nan") for x in (np.intersect1d(T, S), np.setdiff1d(T, S), np.setdiff1d(S, T), np.setdiff1d(R, np.union1d(T, S)))],
                         "r": float(np.corrcoef(across[R], hold[R])[0, 1]) if len(R) > 3 else float("nan")}
        if ok and not BY_WRITING:                     # the fact's cells: those standing after its hop in half or more of the asks that light
            A = np.flatnonzero(np.bincount(np.concatenate([h["after"] for h in ok]), minlength=N) >= max(1, (len(ok) + 1) // 2))
        elif f["writings"]: A = f["writings"][0]["stood"]   # ... or, for a fact that never lights (and for all with BY_WRITING=1), those its writing recruited
        else: continue
        if ok and f["writings"]:
            hop = np.flatnonzero(np.bincount(np.concatenate([h["after"] for h in ok]), minlength=N) >= max(1, (len(ok) + 1) // 2))
            f["same"] = "%d recruited, %d standing after its hops, %d both" % (len(f["writings"][0]["stood"]), len(hop), len(np.intersect1d(hop, f["writings"][0]["stood"])))
        f.update(nA=len(A), A=A, tok=onto("current>link_on", T)[A], rel=onto("relation_0>link_on")[A], hold=onto("link_on>link_on", A)[A])
        facts.append(f); here.append(f)
        for h in hs:                                  # what reaches the fact's cells through written synapses in the hop's first 100 ms, mV a cell
            h["f"] = f; h["in"] = []
            for src in ("current", "relation_0"):
                w, v = y["w %s>link_on" % src], y["v %s>link_on" % src]; keep = (v > 0.05) & np.isin(w[1], A)
                h["in"].append(float((v[keep] * counts(src, h["t"], h["t"] + 100.0)[w[0][keep]]).sum() / max(1, len(A))))
        hops += hs
    for i, a in enumerate(here):
        a["shared"] = [len(np.intersect1d(a["A"], b["A"])) for k, b in enumerate(here) if k != i]

def ms(x, f="%5.1f ± %4.1f"):
    x = np.asarray(x, float); return f % (x.mean(), x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else ("%5.1f       " % x[0] if len(x) else "    -       ")
def rank(x): return np.argsort(np.argsort(x)).astype(float)
def late(f): return np.mean(f["lat"]) if f["lat"] else 999.0
print("fact (seed.thing): first hops, dark | lights after, ms | its token at the asks: cells, Hz | at its writing: the token's cells over 50 Hz, other cells, the token's rate | the fact's cells | synapses"
      " written a cell: from the token, from the relation, from its own cells | cells shared with the life's other facts | its store's asks failed in the report rows")
for f in sorted(facts, key=lambda f: -late(f)):
    w = f["writings"][0] if f["writings"] else {"core": -1, "others": -1, "rate": float("nan")}
    k = failed.get((f["seed"], f["role"]))
    print("  %d.%d: %2d hops, %2d dark | %s | %2d cells at %3.0f Hz | %2d of %2d, %2d others, %3.0f Hz | %2d cells | %s  %s  %s | %s | %s"
          % (f["seed"], f["role"], f["asks"], f["dark"], ms(f["lat"]), f["nT"], f["rate"], w["core"], f["nT"], w["others"], w["rate"], f["nA"], ms(f["tok"]), ms(f["rel"]),
             ms(f["hold"]), f.get("shared"), "" if k is None else "%d of %d" % tuple(k)))
print("the fact's cells, two ways: " + "; ".join("%d.%d %s" % (f["seed"], f["role"], f["same"]) for f in facts if f.get("same")))
print("the token in the 2 s before its fact's writing and 400 ms into it, by 200 ms: its cells over 50 Hz / every cell of `current` over 50 Hz")
for f in sorted(facts, key=lambda f: -late(f)):
    if f["writings"]: print("  %d.%d (%2d cells): %s" % (f["seed"], f["role"], f["nT"], f["writings"][0]["course"]))
if os.environ.get("TOKENS") == "1":                   # why a token left alone keeps part of its cells: two sets drawn among the cells recruited
    print("a thing's token, two sets among the cells recruited with it (R): T, those its twin lights at an ask; S, those standing 200 ms before its fact is written")
    print("fact: R, the twin's cells | T, of them in R | S, of them in R | in both | T among the |T| cells of R with most synapses from the twin, with most from R | S the same |"
          " synapses a cell from the twin, from R: in both; T only; S only; neither | r of the two counts over R")
    for f in sorted(facts, key=lambda f: -late(f)):
        k = f.get("sets")
        if k: print("  %d.%d: %2d, %2d | %2d, %2d | %2d, %2d | %2d | %2d, %2d | %2d, %2d | %s | %+.2f" % (f["seed"], f["role"], k["R"], k["twin"], f["nT"], k["TinR"], k["S"], k["SinR"], k["TS"],
              k["T by across"], k["T by hold"], k["S by across"], k["S by hold"], "; ".join("%4.1f, %4.1f" % (a, h) for a, h in zip(k["across"], k["hold"])), k["r"]))
    ks = [f["sets"] for f in facts if f.get("sets")]
    if len(ks) > 1:
        print("  over the %d tokens: in both %s cells; T among the cells with most synapses from the twin %s of %s, S among those with most from R %s of %s; crossed: T by R's %s, S by the twin's %s"
              % (len(ks), ms([k["TS"] for k in ks], "%.1f ± %.1f"), ms([k["T by across"] for k in ks], "%.1f ± %.1f"), ms([f["nT"] for f in facts if f.get("sets")], "%.1f ± %.1f"),
                 ms([k["S by hold"] for k in ks], "%.1f ± %.1f"), ms([k["S"] for k in ks], "%.1f ± %.1f"), ms([k["T by hold"] for k in ks], "%.1f ± %.1f"), ms([k["S by across"] for k in ks], "%.1f ± %.1f")))
        print("  among the cells of R that fired most while recruited: T %s, S %s; two sets of those sizes drawn blind in R share %s cells; R %s cells"
              % (ms([k["T by fired"] for k in ks], "%.1f ± %.1f"), ms([k["S by fired"] for k in ks], "%.1f ± %.1f"), ms([k["chance"] for k in ks], "%.1f ± %.1f"), ms([k["R"] for k in ks], "%.1f ± %.1f")))
core = lambda f: f["writings"][0]["core"] if f["writings"] else np.nan
what = (("the token's cells at the asks", [f["nT"] for f in facts]), ("their rate at the asks", [f["rate"] for f in facts]),
        ("the token's cells over 50 Hz at the fact's writing", [core(f) for f in facts]),
        ("that share of the token", [core(f) / f["nT"] for f in facts]),
        ("the fact's own cells", [f["nA"] for f in facts]),
        ("synapses a cell from the token", [f["tok"].mean() for f in facts]),
        ("synapses a cell from the relation", [f["rel"].mean() for f in facts]),
        ("synapses a cell from its own cells", [f["hold"].mean() for f in facts]),
        ("cells shared with another fact", [max(f.get("shared") or [0]) for f in facts]))
lit_facts = [f for f in facts if f["lat"]]
if len(lit_facts) >= 4:
    lat = np.array([late(f) for f in facts])
    print("over the %d facts, rank correlation of the time to light (a fact that never lights is last) with:" % len(facts))
    for name, v in what: print("   %-52s %+.2f" % (name, np.corrcoef(rank(lat), rank(np.array(v, float)))[0, 1]))
    x = np.array([f["tok"].mean() for f in lit_facts]); t = np.array([late(f) for f in lit_facts])
    b, a = np.polyfit(x, t, 1); res = t - (a + b * x); sb = np.sqrt(res.var(ddof=2) / ((x - x.mean()) ** 2).sum()) if len(x) > 2 else float("nan")
    print("   the time to light against the synapses a cell from the token, over the %d facts that light: %.0f ± %.0f ms a synapse (r = %+.2f), %.0f ms at 10 synapses"
          % (len(x), b, sb, np.corrcoef(x, t)[0, 1], a + 10 * b))
    low = np.array([f["tok"].mean() < 9 for f in facts])
    print("   facts under 9 synapses a cell from the token: %d, dark hops %d of %d;  the others: %d, dark %d of %d"
          % (low.sum(), sum(f["dark"] for f, l in zip(facts, low) if l), sum(f["asks"] for f, l in zip(facts, low) if l), (~low).sum(), sum(f["dark"] for f, l in zip(facts, low) if not l), sum(f["asks"] for f, l in zip(facts, low) if not l)))
if failed and len(facts) >= 4:
    share = np.array([failed[(f["seed"], f["role"])][0] / max(1, failed[(f["seed"], f["role"])][1]) if (f["seed"], f["role"]) in failed else np.nan for f in facts])
    keep = ~np.isnan(share)
    print("over the %d facts, rank correlation of the share of the store's asks failed in the report rows with:" % keep.sum())
    for name, v in what: print("   %-52s %+.2f" % (name, np.corrcoef(rank(share[keep]), rank(np.array(v, float)[keep]))[0, 1]))
    slow = share >= 0.15
    if slow.any() and (~slow & keep).any():
        for name, v in what[2:4] + what[5:6]:
            v = np.array(v, float); print("   %-52s facts failing 15 %% or more of their asks: %s (%d);  the others: %s (%d)" % (name, ms(v[slow & keep], "%.1f ± %.1f"), (slow & keep).sum(), ms(v[~slow & keep], "%.1f ± %.1f"), (~slow & keep).sum()))
xs, ys = [], []                                       # within a fact, ask by ask
for f in facts:
    hs = [h for h in hops if h.get("f") is f and h["lat"] is not None]
    if len(hs) >= 4:
        l = np.array([h["lat"] for h in hs], float); r = np.array([h["rate"] for h in hs]); xs += list(r - r.mean()); ys += list(l - l.mean())
if len(xs) > 10: print("within a fact, ask by ask (%d hops): the time to light against the token's rate at that ask, r = %+.2f; its spread within a fact: sd %.0f ms" % (len(xs), np.corrcoef(xs, ys)[0, 1], np.std(ys, ddof=len(facts))))
if os.environ.get("HOPS") == "1":                     # hop by hop: what stands when the relation is named
    print("hop by hop (fact, s, the read it serves): lights after | cells of link_on standing in the 100 ms before, of them the fact's | cells of `shown` standing before |"
          " cells of `current` with the token, not of it | the fact's cells firing in the hop's first 50 ms, other cells firing then | what reaches a cell of the fact in the first 100 ms: from the token + from the relation")
    for f in sorted(facts, key=lambda f: -late(f)):
        for h in [h for h in hops if h.get("f") is f]:
            fi = np.flatnonzero(h["first"] >= 2)
            print("  %d.%d %7.1f s %-6s: %s | %2d, %2d | %2d | %2d | %2d, %2d | %5.1f + %5.1f mV" % (f["seed"], f["role"], h["t"] / 1000.0, h["kind"], "%3.0f ms" % h["lat"] if h["lat"] is not None else "  dark",
                  len(h["before"]), len(np.intersect1d(h["before"], f["A"])), h["shown"], len(np.setdiff1d(h["T"], f["T"])), len(np.intersect1d(fi, f["A"])), len(np.setdiff1d(fi, f["A"])), h["in"][0], h["in"][1]))
dark = [h for h in hops if h["lat"] is None]; ok = [h for h in hops if h["lat"] is not None]
if len(ok) > 10:                                      # hop by hop: the time to light against what reaches the fact's cells
    both = np.array([sum(h["in"]) for h in ok]); l = np.array([h["lat"] for h in ok], float)
    print("hop by hop (%d lit hops): rank correlation of the time to light with what reaches a cell of the fact in the hop's first 100 ms: from the token %+.2f, from the relation %+.2f, both %+.2f"
          % (len(ok), np.corrcoef(rank(l), rank(np.array([h["in"][0] for h in ok])))[0, 1], np.corrcoef(rank(l), rank(np.array([h["in"][1] for h in ok])))[0, 1], np.corrcoef(rank(l), rank(both))[0, 1]))
    edges = np.quantile(both, [0, 0.25, 0.5, 0.75, 1.0]); alls = np.array([sum(h["in"]) for h in hops]); isdark = np.array([h["lat"] is None for h in hops])
    for a, b in zip(edges[:-1], edges[1:]):
        m = (both >= a) & (both <= b); n = (alls >= a) & (alls <= b)
        print("   %5.1f to %5.1f mV: lights after %s ms (%d hops), dark %d of %d" % (a, b, ms(l[m]), m.sum(), (isdark & n).sum(), n.sum()))
    if (alls < edges[0]).any(): print("   under %5.1f mV: dark %d of %d" % (edges[0], (isdark & (alls < edges[0])).sum(), (alls < edges[0]).sum()))
    print("   by fact, slowest first, mV in 100 ms (mean ± standard error over its hops): from the token + from the relation = both")
    for f in sorted(facts, key=lambda f: -late(f)):
        hs = [h for h in hops if h.get("f") is f]
        print("      %d.%d: %s + %s = %s, dark %d of %d" % (f["seed"], f["role"], ms([h["in"][0] for h in hs], "%.0f ± %.0f"), ms([h["in"][1] for h in hs], "%.0f ± %.0f"), ms([sum(h["in"]) for h in hs], "%.0f ± %.0f"), f["dark"], f["asks"]))
    dd, ll, n = [], [], 0                             # within a fact: its dark hops against its lit ones
    for f in facts:
        d_ = [h["in"] for h in hops if h.get("f") is f and h["lat"] is None]; l_ = [h["in"] for h in hops if h.get("f") is f and h["lat"] is not None]
        if len(d_) >= 3 and len(l_) >= 3: dd.append(np.mean(d_, axis=0)); ll.append(np.mean(l_, axis=0)); n += 1
    if n >= 2:
        dd, ll = np.array(dd), np.array(ll)
        print("   within a fact (%d facts with 3 or more dark hops and 3 or more lit): from the token %s mV in its dark hops against %s in its lit ones (the difference %s); from the relation %s against %s (%s)"
              % (n, ms(dd[:, 0], "%.0f ± %.0f"), ms(ll[:, 0], "%.0f ± %.0f"), ms(dd[:, 0] - ll[:, 0], "%.0f ± %.0f"), ms(dd[:, 1], "%.0f ± %.0f"), ms(ll[:, 1], "%.0f ± %.0f"), ms(dd[:, 1] - ll[:, 1], "%.0f ± %.0f")))
    fm = np.array([np.mean([sum(h["in"]) for h in hops if h.get("f") is f]) for f in facts])
    print("   over the %d facts, rank correlation of the time to light with both: %+.2f" % (len(facts), np.corrcoef(rank(np.array([late(f) for f in facts])), rank(fm))[0, 1]))
    if failed and len(facts) >= 4 and keep.sum() >= 4: print("   and of the share of the store's asks failed in the report rows with both: %+.2f" % np.corrcoef(rank(share[keep]), rank(fm[keep]))[0, 1])
if dark and ok:
    print("dark hops %d: the token's cells %s at %s Hz, the relation named %s ms; lit hops %d: %s at %s Hz, %s ms"
          % (len(dark), ms([len(h["T"]) for h in dark]), ms([h["rate"] for h in dark]), ms([h["named"] for h in dark]), len(ok), ms([len(h["T"]) for h in ok]), ms([h["rate"] for h in ok]), ms([h["named"] for h in ok])))
