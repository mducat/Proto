"""For each held situation (one wrong want in 90 % of the choices of the second half, 4 at least): is the held want still paid late in the life,
and how do the worths of the situation and of its sibling by the side stand at the end? late_pay.py ROWS.json [condition]"""
import json, sys
from collections import defaultdict, Counter
import numpy as np
f = sys.argv[1]
d = json.load(open(f, encoding="utf8"))
cond = sys.argv[2] if len(sys.argv) > 2 else list(d["rows"])[0]
RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
NAMES = ["go", "take", "back", "use"]
tot = []
for r in d["rows"][cond]:
    acts, vend, vnow = [], {}, defaultdict(dict)
    for kind, label, _, got, *_ in r["trace"]:
        if kind == "choice": acts.append(dict(need=int(str(label).split()[0]), want=got, pat=None, unit=None, rise=None))
        elif kind in ("pattern", "case", "rise act") and acts: acts[-1][{"pattern": "pat", "case": "unit", "rise act": "rise"}[kind]] = got
        elif str(kind).startswith("v "): vend[int(kind.split()[1])] = got
        elif str(kind).startswith("now v "): vnow[int(label)][int(kind.split()[2])] = got
    needs = max(a["need"] for a in acts) + 1
    unit_of = defaultdict(Counter)
    for a in acts:
        if a["unit"] is not None: unit_of[a["pat"]][int(a["unit"])] += 1
    unit_of = {p: c.most_common(1)[0][0] for p, c in unit_of.items()}
    by = defaultdict(list)
    for a in acts:
        if a["need"] >= needs // 2: by[a["pat"]].append(a["want"])
    for p, v in sorted(by.items()):
        top, n = Counter(v).most_common(1)[0]
        if len(v) >= 4 and n >= 0.9 * len(v) and top != RIGHT[p % 6]:
            sib = p + 18 if p < 18 else p - 18
            # the held want's choices at p: where they lead and what they are paid, by quarter of the life
            rows = []
            for q in range(4):
                lo, hi = q * needs // 4, (q + 1) * needs // 4
                to_sib, to_same, other = [], [], 0
                for a, b in zip(acts, acts[1:]):
                    if a["pat"] == p and a["want"] == top and lo <= a["need"] < hi and b["need"] == a["need"] and a["rise"] is not None:
                        if b["pat"] == sib: to_sib.append(a["rise"])
                        elif b["pat"] == p: to_same.append(a["rise"])
                        else: other += 1
                rows.append(f"q{q + 1}: {len(to_sib)} to the sibling at {np.mean(to_sib) if to_sib else float('nan'):.0f} Hz, {len(to_same)} back to itself at {np.mean(to_same) if to_same else float('nan'):.0f} Hz" + (f", {other} elsewhere" if other else ""))
            vb, va = vend.get(unit_of.get(p)), vend.get(unit_of.get(sib))
            course = lambda u: " ".join(f"{vnow[t].get(u, float('nan')):.1f}" for t in sorted(vnow) if t % 32 == 0)
            print(f"seed {r['seed']} pattern {p} (body {p % 6}), held on `{NAMES[top]}` ({n}/{len(v)}): worth at the end {vb:.2f}, its sibling's {va if va is None else round(va, 2)}"
                  f" (ratio {va / vb if va and vb else float('nan'):.2f})")
            print(f"      worth by 32 needs: itself {course(unit_of.get(p))} | sibling {course(unit_of.get(sib))}")
            for x in rows: print("      " + x)
            tot.append((vb, va))
print(len(tot), "held situations;", "sibling worth over own at the end:", " ".join(f"{a / b:.2f}" for b, a in tot if a and b))
