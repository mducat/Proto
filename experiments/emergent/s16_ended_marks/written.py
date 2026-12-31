"""What the pay of the next act writes on the act before it, read on the weights themselves (the rows' reads along the life), not recomputed from rates.

    python written.py ROWS.json ...        (the bench with two useless senses)

An event: a useless want at a situation, followed at once, in the same need, by a paid act (rewarded, or `better` over 20 Hz) at a sibling, a situation with the same body senses. Between two reads of the weights, a want that had events there and no pay
of its own over 5 Hz: its rise, by the number of events. The wants already over 6 mV at the first read are left out (the ceiling is 8)."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}

for f in sys.argv[1:]:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        rises, lives = [], []
        for r in rows:
            acts, weight, met = [], defaultdict(dict), {}
            for kind, label, _, got, *_ in r["trace"]:
                if kind == "choice":
                    acts.append(dict(n=int(label.split()[0]), w=got, p=None, u=None, b=0.0))
                elif kind in ("pattern", "case", "rise act") and acts:
                    acts[-1][{"pattern": "p", "case": "u", "rise act": "b"}[kind]] = got if got is not None else 0.0 if kind == "rise act" else None
                elif kind == "met":
                    met[int(label)] = got
                elif kind.startswith("now ") and not kind.startswith("now v"):
                    weight[tuple(int(x) for x in kind.split()[1:])][int(label)] = got
            if not weight:
                continue
            events, own = defaultdict(Counter), defaultdict(Counter)
            reads = sorted(next(iter(weight.values())))
            span = lambda n: next((m for m in reads if m > n), None)                  # a read labelled m is made once m needs are over
            for i, a in enumerate(acts):
                b = acts[i + 1] if i + 1 < len(acts) and acts[i + 1]["n"] == a["n"] else None
                if a["w"] == RIGHT[a["p"] % 6]:
                    continue
                if a["b"] > 5:
                    own[a["u"], a["w"]][span(a["n"])] += 1
                last = b is not None and (i + 2 == len(acts) or acts[i + 2]["n"] != b["n"])
                if b and b["p"] != a["p"] and b["p"] % 6 == a["p"] % 6 and (b["b"] > 20 or last and met.get(b["n"])):
                    events[a["u"], a["w"]][span(a["n"])] += 1
            mine = []
            for key, by in events.items():
                for m, k in by.items():
                    before = [x for x in reads if m is not None and x < m]
                    start = weight[key][before[-1]] if before and key in weight else 2.0
                    if m is not None and key in weight and start < 6 and not own[key][m]:
                        mine.append(((weight[key][m] - start) / k, k, key[1]))
            rises += mine
            lives.append(np.average([x[0] for x in mine], weights=[x[1] for x in mine]) if mine else np.nan)
        v = [x for x in lives if x == x]
        if len(v) < 2:
            print(f"{condition}, {f}: too few reads or events ({len(rises)})")
            continue
        print(f"{condition}, {f}: {len(rises)} wants between two reads, {sum(x[1] for x in rises)} events; a rise of {np.mean(v):.2f} ± {np.std(v, ddof=1) / len(v) ** .5:.2f} mV an event (over {len(v)} lives; the most {max(x[0] for x in rises):.2f})")
