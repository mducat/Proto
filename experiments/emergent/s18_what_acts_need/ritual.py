"""At the store with the thing in hand, where only `use` is right: what is chosen, by the side of the light, along the life. ritual.py ROWS.json [CONDITION]
In a superstition, `use` with the light on one side and `back` on the other, to the end."""
import json, sys
from collections import Counter
d = json.load(open(sys.argv[1])); cond = sys.argv[2] if len(sys.argv) > 2 else "heard"
ACTS = ("go", "take", "back", "use")
for r in sorted(d["rows"][cond], key=lambda r: r["seed"]):
    ch, met = [], {}
    for kind, label, _, got, *_ in r["trace"]:
        if kind == "choice": ch.append([int(label.split()[0]), got, None])
        elif kind == "pattern": ch[-1][2] = got
        elif kind == "met": met[int(label)] = bool(got)
    n_all = max(met) + 1
    print("seed", r["seed"])
    for a, b in ((0, 6), (6, 12), (12, 24), (24, 48), (48, n_all)):
        by = {s: Counter(ACTS[c[1]] for c in ch if a <= c[0] < b and c[2] is not None and c[2] % 6 == 5 and c[2] // 18 % 2 == s) for s in (0, 1)}
        print(f"   needs {a + 1:2d} to {b}: light on side 0: {dict(by[0])}; on side 1: {dict(by[1])}")
