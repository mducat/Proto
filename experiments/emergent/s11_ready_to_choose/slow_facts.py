"""What makes a fact slow to light. Reads lives kept cell by cell (cells.py), fact by fact of the showing (a thing "kept in" its
store): when its first hop lights after the relation is named, against what drives it: the cells of the thing's token that stand in
`current` at the asks, how many of them still fired when the fact was written, and the synapses written onto the fact's cells from
the token, from the relation and among themselves. No run.

    python slow_facts.py PREFIX SEED...

env ROWS=path:cond   rows of the same lives, for the role of each need when the kept life holds no trace (the first kept lives)
env ASKS=path@cond   report rows of the same seeds (any length of life): per fact, the share of its store's asks that name nothing or
                     another token, set beside what is read here
env LEAST=2          first hops a fact needs to be read (4; a showing alone asks each fact three times)"""
import json, os, sys
import numpy as np

prefix, seeds = sys.argv[1], [int(x) for x in sys.argv[2:]]
LEAST = int(os.environ.get("LEAST", "4"))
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
        for w0, w1 in writes:                         # its writing: the write signal while "kept in" is named and the token's cells fire
            if not any(r0 - 50 <= w0 <= r1 + 50 for r0, r1 in rel): continue
            cT = counts("current", w0, w1 + 20); Tw = np.flatnonzero(cT >= 2)
            if len(np.intersect1d(Tw, T)) < 0.5 * len(Tw): continue
            before = counts("current", w0 - 200.0, w0)
            course = []                               # the token in the 2 s before: its cells over 50 Hz / every cell of `current` over 50 Hz, by 200 ms
            for x in np.arange(w0 - 2000.0, w0 + 400.0, 200.0):
                c_ = counts("current", x, x + 200.0); course.append("%d/%d" % ((c_[T] >= 10).sum(), (c_ >= 10).sum()))
            stood = np.flatnonzero(counts("link_on", w1 + 30, w1 + 230) >= 3)
            f["writings"].append({"ms": w1 - w0, "core": int((before[T] >= 10).sum()), "others": int((before >= 10).sum() - (before[T] >= 10).sum()),
                                  "rate": float(before[T].mean() / 0.2), "stood": stood, "course": " ".join(course)})
        if ok:                                        # the fact's cells: those standing after its hop in half or more of the asks that light
            A = np.flatnonzero(np.bincount(np.concatenate([h["after"] for h in ok]), minlength=N) >= max(1, (len(ok) + 1) // 2))
        elif f["writings"]: A = f["writings"][0]["stood"]   # a fact that never lights: the cells left standing by its writing
        else: continue
        f.update(nA=len(A), A=A, tok=onto("current>link_on", T)[A], rel=onto("relation_0>link_on")[A], hold=onto("link_on>link_on", A)[A])
        facts.append(f); here.append(f)
        for h in hs: h["f"] = f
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
print("the token in the 2 s before its fact's writing and 400 ms into it, by 200 ms: its cells over 50 Hz / every cell of `current` over 50 Hz")
for f in sorted(facts, key=lambda f: -late(f)):
    if f["writings"]: print("  %d.%d (%2d cells): %s" % (f["seed"], f["role"], f["nT"], f["writings"][0]["course"]))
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
dark = [h for h in hops if h["lat"] is None]; ok = [h for h in hops if h["lat"] is not None]
if dark and ok:
    print("dark hops %d: the token's cells %s at %s Hz, the relation named %s ms; lit hops %d: %s at %s Hz, %s ms"
          % (len(dark), ms([len(h["T"]) for h in dark]), ms([h["rate"] for h in dark]), ms([h["named"] for h in dark]), len(ok), ms([len(h["T"]) for h in ok]), ms([h["rate"] for h in ok]), ms([h["named"] for h in ok])))
