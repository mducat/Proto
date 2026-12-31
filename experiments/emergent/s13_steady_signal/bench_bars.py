"""The bench's report against its bars (page of S13, "The bench's report"): bench_bars.py ROWS.json ...   (`recruited` and `as S08` of 96 needs, `unpaid` of 24; the lives of two files paired by seed)"""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
err = lambda v, d=2: f"{np.nanmean(v):.{d}f} ± {np.nanstd(v, ddof=1) / np.sum(~np.isnan(v)) ** .5:.{d}f}"
kept = {}
for f in sys.argv[1:]:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        out = kept[condition] = {}
        for r in rows:
            acts, W, met = [], defaultdict(dict), {}
            for kind, label, _, got, *_ in r["trace"]:
                if kind == "choice":
                    acts.append([int(label.split()[0]), got, None, None, None])
                elif kind in ("pattern", "case", "rise act") and acts:
                    acts[-1][{"pattern": 2, "case": 3, "rise act": 4}[kind]] = got
                elif kind == "met":
                    met[int(label)] = got
                elif kind.startswith("now "):
                    W[tuple(kind.split()[1:])][int(label)] = got
            n, count = len(met), Counter(a[0] for a in acts)
            own = {p: str(Counter(a[3] for a in acts if a[2] == p and a[3] is not None).most_common(1)[0][0]) for p in (0, 1, 4, 5) if any(a[2] == p and a[3] is not None for a in acts)}
            good = lambda i: all(met[j] for j in range(i, i + 6)) and np.mean([count[j] for j in range(i, i + 6)]) <= 4.5
            slope = [np.polyfit(*zip(*[(m, v) for m, v in sorted(W[u, str(RIGHT[p])].items()) if m >= 48]), 1)[0] for p, u in own.items()] if n >= 96 else [np.nan]
            better = [a[4] for a in acts if a[4] is not None]
            out[r["seed"]] = dict(end=good(n - 6), holds=next((i for i in range(n - 5) if good(i)), np.nan), slope=min(slope), slips=sum(count[j] != 4 or not met[j] for j in range(48, n)) if n >= 96 else np.nan,
                                  worth=[W["v", own[p]][max(W["v", own[p]])] for p in (0, 1, 4, 5) if p in own], acts=len(acts), lost=sum(not x for x in met.values()), better=np.mean(better),
                                  want=max(max(d.values()) for k, d in W.items() if k[0] != "v"), top=max(max(d.values()) for k, d in W.items() if k[0] == "v"),
                                  after={p: np.mean([a[4] for a in acts if a[2] == p and a[1] == RIGHT[p] and a[4] is not None and a[0] >= 48] or [np.nan]) for p in (0, 1, 4)})
        L = list(out.values())
        print(f"== {condition}, {len(L)} lives, seeds {min(out)} to {max(out)}: {sum(x['acts'] for x in L)} acts")
        print(f"   the order at the end {sum(x['end'] for x in L)}; holds from {err([x['holds'] for x in L], 1)}; acts in the life {err([x['acts'] for x in L], 0)}; needs lost {err([x['lost'] for x in L], 1)}")
        if len(L[0]["worth"]) == 4 and not np.isnan(L[0]["slope"]):
            print(f"   needs 48 to 96: no slope under -0.01 in {sum(x['slope'] >= -.01 for x in L)} (least {min(x['slope'] for x in L):.3f}); no slip in {sum(x['slips'] == 0 for x in L)}, slips {sum(x['slips'] for x in L)} of {48 * len(L)}")
            print("   `better` after go, take, back, needs 48 to 96: " + ", ".join(err([x["after"][p] for x in L], 1) for p in (0, 1, 4)) + " Hz")
        print(f"   worths rise along the errand in {sum(len(x['worth']) == 4 and all(np.diff(x['worth']) > 0) for x in L)}: " + (", ".join(err([x["worth"][k] for x in L]) for k in range(4)) if all(len(x["worth"]) == 4 for x in L) else ""))
        print(f"   strongest want {max(x['want'] for x in L):.2f}, worth {max(x['top'] for x in L):.2f}, `better` after an act {err([x['better'] for x in L])} Hz")
if {"recruited", "as S08"} <= set(kept):
    a, b = kept["recruited"], kept["as S08"]
    for what in ("holds", "acts", "lost"):
        d = [a[s][what] - b[s][what] for s in a]
        print(f"recruited less as S08, {what}: {err(d, 1)} seed by seed {[(s, a[s][what], b[s][what]) for s in a]}")
