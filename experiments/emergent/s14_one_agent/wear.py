"""What an act takes from the spare weight of its want (the 2 mV a want has before any pay), by what the act brought and how long it lasted: S11.3's kept report lives, no run.

    python wear.py ROWS@condition"""
import json, sys, statistics as st
import numpy as np
def se(xs): return (st.stdev(xs) / len(xs) ** 0.5) if len(xs) > 1 else 0.0
path, cond = sys.argv[1].split("@")
rows = json.load(open(path))["rows"][cond]
out = {"nothing": [], "fumble": [], "came": []}
for r in rows:
    spare, unit, act = {}, {}, {}
    order = []
    for t in r["trace"]:
        k = t[0]
        if k.startswith("spare "):
            n, a = (int(x) for x in str(t[1]).split()); spare.setdefault((n, a), {})[int(k.split()[1])] = t[3]
        elif k == "unit":
            n, a = (int(x) for x in str(t[1]).split()); unit[(n, a)] = t[3]; order.append((n, a))
        elif k == "act ms":
            n, a, w, o = str(t[1]).split(); act[(int(n), int(a))] = (int(w), o, t[3])
    last = {}                                   # unit -> the last choice made on it
    for key in order:
        u = unit[key]
        if u < 0 or key not in spare:
            continue
        if u in last and last[u] in act and last[u] in spare:
            w, o, ms = act[last[u]]
            if spare[last[u]].get(w, 0) > 0.3:      # a weight that still has something to lose
                out[o].append((ms / 1000.0, spare[key][w] - spare[last[u]][w], spare[last[u]][w]))
        last[u] = key
print(cond)
for o, xs in out.items():
    if len(xs) < 5: continue
    s, d, w0 = (np.array(v) for v in zip(*xs))
    slope, icpt = np.polyfit(s, d, 1)
    rel = d / w0
    slope_r, icpt_r = np.polyfit(s, rel, 1)
    print(f"  {o:8s} n={len(xs):4d}: seconds {s.mean():.2f}, change {d.mean():+.2f} ± {se(list(d)):.2f} mV; fit {icpt:+.2f} mV {slope:+.3f} mV a second; as a share of the weight: {icpt_r:+.2f} {slope_r:+.3f} a second")
    for lo, hi in ((0, 1), (1, 3), (3, 6), (6, 12)):
        m = (s >= lo) & (s < hi)
        if m.sum() >= 5:
            print(f"      acts of {lo} to {hi} s: n={m.sum():4d}, change {d[m].mean():+.2f} ± {se(list(d[m])):.2f} mV, share kept {(1 + rel[m]).mean():.2f}")
