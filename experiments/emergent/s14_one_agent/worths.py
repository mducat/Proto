"""The worth of each situation of the errand at the end of S13.2's kept lives (S08's world, wired store), in the order a learned need passes
them: whether they rise along the errand. No run. usage: worths.py  (reads results/s13_2*_gpu.json)"""
import json, collections, re, statistics as st, sys, glob
def se(xs): return st.stdev(xs) / len(xs) ** 0.5 if len(xs) > 1 else 0.0
by_cond = collections.defaultdict(list)
for p in glob.glob(r"results\s13_2*_gpu.json"):
    try:
        d = json.load(open(p))
    except Exception as e:
        print(p, "unreadable", e); continue
    for c, rs in d["rows"].items():
        by_cond[c] += [(p, r) for r in rs]
for c, lives in by_cond.items():
    out, n_ok, n = [], 0, 0
    for p, r in lives:
        pat = [t for t in r["trace"] if t[0] == "pattern"]; cas = [t for t in r["trace"] if t[0] == "case"]
        needs = len([t for t in r["trace"] if t[0] == "met"])
        by = collections.defaultdict(collections.Counter)
        for a, b in zip(pat, cas):
            if int(str(a[1]).split()[0]) >= needs - 12 and b[3] is not None:
                by[a[3]][b[3]] += 1
        v = {int(t[0].split()[1]): t[3] for t in r["trace"] if re.fullmatch(r"v \d+", t[0])}
        if not v or not all(k in by for k in (0, 1, 4, 5)):
            continue
        w = [v[by[k].most_common(1)[0][0]] for k in (0, 1, 4, 5)]
        n += 1; n_ok += all(x < y for x, y in zip(w, w[1:])); out.append(w)
    if out:
        print("%-22s %d lives (%d needs), in order %d of %d; worths %s" % (c, len(lives), needs, n_ok, n, ", ".join("%.2f ± %.2f" % (st.mean(x), se(x)) for x in zip(*out))))
    else:
        print("%-22s %d lives: no worth read" % (c, len(lives)))
