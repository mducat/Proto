"""How a need goes unmet (`1_bench`): the shuttle between the thing and the empty store, or a want tried on and on that brings nothing.

    python circles.py ROWS.json"""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

if __name__ == "__main__":
    for condition, rows in json.load(open(sys.argv[1], encoding="utf8"))["rows"].items():
        print(f"== {condition}")
        shares = []
        for r in rows:
            acts = defaultdict(list)
            for kind, label, _, value, *_ in r["trace"]:
                if kind == "choice":
                    acts[int(label.split()[0])].append([value, None])
                elif kind == "pattern":
                    acts[int(label.split()[0])][-1][1] = value % 6
            met = [not q["failed"] for q in r["questions"] if q["kind"] == "met"]
            unmet = [n for n in range(len(met)) if not met[n]]
            ways = Counter()
            for n in unmet:
                did = Counter((at, want) for want, at in acts[n])
                trips = min(did[1, 2], did[2, 0])   # from the thing to the store with empty hands, and from there to the thing
                stuck = sum(a[1] == b[1] for a, b in zip(acts[n], acts[n][1:]))
                ways["circles" if trips >= 5 else "stuck" if stuck > len(acts[n]) / 2 else "other"] += 1
            print(f"   seed {r['seed']}: {len(unmet)} needs not met" + (": " + ", ".join(f"{k} {v}" for k, v in ways.items()) if unmet else ""))
            shares.append(ways)
        total = sum(shares, Counter())
        print(f"   in all {sum(total.values())}: " + ", ".join(f"{k} {v}" for k, v in total.most_common()) + f"; lives with 5 needs or more lost in circles: {sum(s['circles'] >= 5 for s in shares)} of {len(rows)}")
