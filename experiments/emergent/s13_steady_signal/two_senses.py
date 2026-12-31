"""The world with two senses that do not matter (`1_bench`, THING=1 TOSS=1), by quarters of the life.

    python two_senses.py ROWS.json ...

`better` after a `go` where the body already is, when the side alone changed; the needs met in the four right acts; the acts that are not the right one, by whether they are such a `go`
(`useless`: from the thing to it before taking it, from the store to it with the thing in hand; `any act aimed` counts the two others too, the thing already in hand or the hand still empty);
then, for the last quarter, how often the pattern a wrong act was made on had been met before, and how many visits a pattern takes before its right want comes first for good."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

err = lambda v: f"{np.nanmean(v):.1f} ± {np.nanstd(v, ddof=1) / np.sum(~np.isnan(v)) ** .5:.1f}"
RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}

for f in sys.argv[1:]:
    rows = json.load(open(f, encoding="utf8"))["rows"]
    rows = [r for some in rows.values() for r in some]
    out, few, after = defaultdict(list), [], [[], []]
    for r in rows:
        acts, now = [], None
        for kind, label, _, got, *_ in r["trace"]:
            if kind == "choice":
                now = dict(need=int(label.split()[0]), case=int(label.split()[1]), want=got, pattern=None, better=None)
                acts.append(now)
            elif now and kind in ("pattern", "rise act"):
                now["pattern" if kind == "pattern" else "better"] = got
        met = [not q["failed"] for q in r["questions"] if q["kind"] == "met"]
        count, n = Counter(a["need"] for a in acts), len(met)
        seen = Counter()
        for a, b in zip(acts, acts[1:] + [None]):
            a["quarter"], a["visit"] = 4 * a["need"] // n, seen[a["pattern"]]
            seen[a["pattern"]] += 1
            a["again"] = (a["case"], a["want"]) in ((1, 0), (3, 2))
            a["side"] = a["again"] and b is not None and b["need"] == a["need"] and b["pattern"] != a["pattern"]
        for q in range(4):
            mine = [a for a in acts if a["quarter"] == q]
            needs = range(n * q // 4, n * (q + 1) // 4)
            out["right", q].append(sum(met[i] and count[i] == 4 for i in needs) / len(needs) * 24)
            out["again", q].append(sum(a["again"] for a in mine) / len(needs))
            out["still", q].append(sum((a["want"], (a["pattern"] or 0) % 6) in ((0, 1), (0, 4), (2, 2), (2, 5)) for a in mine) / len(needs))
            out["other", q].append(sum(a["want"] != a["case"] and not a["again"] for a in mine) / len(needs))
            v = [a["better"] for a in mine if a["side"] and a["better"] is not None]
            out["side", q].append(np.mean(v) if v else np.nan)
        for a in acts:
            if a["side"] and a["better"] is not None:
                after[a["want"] == 2].append(a["better"])
        tries = defaultdict(list)
        for a in acts:
            tries[a["pattern"]].append(a["want"] == a["case"])
        few.append((len(tries), np.median([len(t) for t in tries.values()]), sum(t[-1] and all(t[-3:]) and len(t) >= 3 for t in tries.values()),
                    np.mean([a["visit"] for a in acts if a["quarter"] == 3 and a["want"] != a["case"] and not a["again"]] or [np.nan])))
    print(f"== {f} ({len(rows)} lives)")
    for name, what in (("right", "needs of 24 met in the four right acts"), ("side", "`better` after a change of side alone, Hz"), ("again", "useless `go` a need"), ("still", "any act aimed where the body already is"), ("other", "other wrong acts a need")):
        print(f"   {what:45s} " + " | ".join(err(np.array(out[name, q], float)) for q in range(4)))
    print(f"   patterns met {err([x[0] for x in few])}, visits to each (median) {err([x[1] for x in few])}, patterns whose last three wants were right {err([x[2] for x in few])}; at a wrong act of the last quarter the pattern had been visited {err(np.array([x[3] for x in few], float))} times")
    print("   `better` after a change of side: at the thing " + (err(np.array(after[0])) if len(after[0]) > 1 else "-") + f" ({len(after[0])}), at the store " + (err(np.array(after[1])) if len(after[1]) > 1 else "-") + f" ({len(after[1])}); over 20 Hz {sum(x > 20 for v in after for x in v)}")
