"""How long the want `use` lasts when the world refuses the key, in kept lives (no run). usage: refusal_ms.py ROWS.json@CONDITION"""
import json, sys, statistics as st
path, cond = sys.argv[1].split("@")
rows = json.load(open(path))["rows"][cond]
def se(xs): return (st.stdev(xs) / len(xs) ** 0.5) if len(xs) > 1 else 0.0
ms = []
for r in rows:
    for t in r["trace"]:
        if t[0] == "act ms":
            need, idx, want, out = str(t[1]).split()
            if want == "3" and out == "came":
                ms.append(t[3])
print("refused `use` acts: n=%d, ms %.0f ± %.0f, min %.0f, max %.0f" % (len(ms), st.mean(ms), se(ms), min(ms), max(ms)))
