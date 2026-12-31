"""A cell of S16 (192 needs, two useless senses) by stretches of 24 needs: cells.py [--first] ROWS.json ...     (the files of one condition are read together)

Per life, mean ± standard error over lives: needs met in the four right acts, all of them and those that touch no held situation (a want that is not the right one, chosen in 90 % of the visits of the second half, 4 visits or more: `locked.py`'s count; with --first, of the first choices of the visits, a visit being a run of acts at one pattern within a need);
the narrow useless act (`go` at the thing, `back` at the store with it) a need; and the need from which each situation's right want comes first at every later visit (medians over the patterns that are not held)."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
err = lambda v, d=2: f"{np.nanmean(v):.{d}f} ± {np.nanstd(v, ddof=1) / np.sum(~np.isnan(v)) ** .5:.{d}f}"
FIRST = "--first" in sys.argv
cells = defaultdict(list)
for f in [a for a in sys.argv[1:] if a != "--first"]:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        cells[condition] += rows
for condition, rows in cells.items():
    lives, known = [], defaultdict(list)
    for r in rows:
        acts, met = [], {}
        for kind, label, _, got, *_ in r["trace"]:
            if kind == "choice":
                acts.append([int(label.split()[0]), got, None])
            elif kind == "pattern":
                acts[-1][2] = got
            elif kind == "met":
                met[int(label)] = got
        n = len(met)
        held, opening = set(), [i == 0 or acts[i - 1][0] != a[0] or acts[i - 1][2] != a[2] for i, a in enumerate(acts)]
        for p in {a[2] for a in acts}:
            late = [a[1] for a, new in zip(acts, opening) if a[2] == p and a[0] >= n // 2 and (new or not FIRST)]
            if len(late) >= 4 and any(late.count(w) >= .9 * len(late) and w != RIGHT[p % 6] for w in set(late)):
                held.add(p)
        by = defaultdict(list)
        for a in acts:
            by[a[0]].append(a)
        four = lambda m: met[m] and len(by[m]) == 4
        free = [m for m in met if not any(a[2] in held for a in by[m])]
        stretch = [range(i, min(i + 24, n)) for i in range(0, n, 24)]
        narrow = [sum(a[2] % 6 == 1 and a[1] == 0 or a[2] % 6 == 5 and a[1] == 2 for m in s for a in by[m]) / len(s) for s in stretch]
        lives.append(dict(seed=r["seed"], held=len(held), all=[np.mean([four(m) for m in s]) for s in stretch], free=[np.mean([four(m) for m in s if m in free] or [np.nan]) for s in stretch],
                          kept=[sum(m in free for m in s) for s in stretch], narrow=narrow, end=all(met[m] for m in range(n - 6, n)) and np.mean([len(by[m]) for m in range(n - 6, n)]) <= 4.5))
        for p in {a[2] for a in acts} - held:
            wrong = [a[0] for a in acts if a[2] == p and a[1] != RIGHT[p % 6]]
            if sum(a[2] == p for a in acts) >= 4:
                known[p % 6].append(max(wrong, default=-1) + 1)
    print(f"== {condition}, {len(lives)} lives ({min(x['seed'] for x in lives)} to {max(x['seed'] for x in lives)}), {n} needs: the order at the end {sum(x['end'] for x in lives)}; situations held{' (first choices)' if FIRST else ''} {[x['held'] for x in lives]}, in all {sum(x['held'] for x in lives)}")
    print(f"   needs of the last 24 in four acts {err([24 * x['all'][-1] for x in lives], 1)}: {[round(24 * x['all'][-1]) for x in lives]}")
    for name, key, d in (("in four acts, all needs", "all", 2), ("in four acts, no held situation", "free", 2), ("such needs, of 24", "kept", 1), ("narrow useless act a need", "narrow", 2)):
        print(f"   {name:32s} " + " | ".join(err([x[key][k] for x in lives], d) for k in range(len(lives[0][key]))))
    quarter = [err([np.mean(x["narrow"][k * len(x["narrow"]) // 4:(k + 1) * len(x["narrow"]) // 4]) for x in lives]) for k in range(4)] if n >= 96 else []
    print(f"   the narrow useless act by quarter: {quarter}")
    print("   the right want for good from need (median, patterns): " + ", ".join(f"{s} {np.median(known[p]):.0f} ({len(known[p])})" for p, s in ((5, "store"), (4, "in hand"), (1, "thing"), (0, "nowhere")) if known[p]))
