"""What wrote each lock: the read of the weights where the useless want of a held situation first rises by over 1 mV, and every choice of it between that read and the one before.     what_wrote.py ROWS.json ...

For each: its own pay (`better` over the 300 ms after the act), the worth of the situation left and of the one it led to at the read before, the pay of the act that followed. The held situations are `locked.py`'s (90 % of the visits of the second half)."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
WANT = ("go", "take", "back", "use")
for f in sys.argv[1:]:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        kind, ratio, needs = Counter(), [], []
        print(f"== {condition}, {f}")
        for r in rows:
            acts, W, met = [], defaultdict(dict), {}
            for k, label, _, got, *_ in r["trace"]:
                if k == "choice":
                    acts.append(dict(n=int(label.split()[0]), w=got, p=None, u=None, b=0.0))
                elif k in ("pattern", "case", "rise act"):
                    acts[-1][{"pattern": "p", "case": "u", "rise act": "b"}[k]] = got if got is not None else 0.0 if k == "rise act" else None
                elif k == "met":
                    met[int(label)] = got
                elif k.startswith("now "):
                    W[tuple(k.split()[1:])][int(label)] = got
            n = len(met)
            for p in sorted({a["p"] for a in acts}):
                late = [a["w"] for a in acts if a["p"] == p and a["n"] >= n // 2]
                if len(late) < 4:
                    continue
                w, k = Counter(late).most_common(1)[0]
                if w == RIGHT[p % 6] or k < .9 * len(late):
                    continue
                for u in {a["u"] for a in acts if a["p"] == p and a["u"] is not None}:
                    d = W[str(u), str(w)]
                    m = sorted(d)
                    up = next((j for j in range(len(m)) if d[m[j]] - (d[m[j - 1]] if j else 2.0) > 1), None)
                    if up is None or max(d.values()) < 5:
                        continue
                    lo, hi = m[up - 1] if up else 0, m[up]
                    worth = lambda x: W["v", str(x)].get(lo, .7)
                    here = []
                    for i, a in enumerate(acts):
                        if a["p"] == p and a["u"] == u and a["w"] == w and lo <= a["n"] < hi:
                            b = acts[i + 1] if i + 1 < len(acts) and acts[i + 1]["n"] == a["n"] else None
                            here.append((a["n"], a["b"], worth(u), worth(b["u"]) if b and b["u"] is not None else None, b["p"] if b else None, b["b"] if b else 0.0, b and i + 2 < len(acts) and acts[i + 2]["n"] != b["n"] and met[b["n"]]))
                    own = [h for h in here if h[1] > 5]
                    what = "its own pay" if own else "the next act's" if any(h[5] > 20 or h[6] for h in here) else "neither"
                    kind[what, WANT[w]] += 1
                    needs.append(lo)
                    if own and own[0][3]:
                        ratio.append(own[0][3] / max(own[0][2], .01))
                    print(f"   seed {r['seed']} pattern {p} ({p % 6}) `{WANT[w]}` {d[m[up - 1]] if up else 2.0:.1f} to {d[hi]:.1f} mV, needs {lo} to {hi}, {len(here)} choices: {what}; "
                          + "; ".join(f"need {h[0]}: own pay {h[1]:.0f} Hz, worth {h[2]:.1f} to {h[3] if h[3] is None else round(h[3], 1)} (pattern {h[4]}), then {h[5]:.0f} Hz{' REWARD' if h[6] else ''}" for h in (own or here)[:3]))
        print(f"   written by: {dict(kind)}; read before the rise at need {np.mean(needs):.0f}; the situation it led to was worth {np.median(ratio) if ratio else float('nan'):.1f} times the one left (median of {len(ratio)})")
