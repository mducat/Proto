"""The errand by length (`3_longer`): the life read stage by stage, from the end of the errand.

    python longer.py ROWS.json ...

A stage is a situation of the errand run right; k steps from the end (0: at the store with everything, whose act is paid by the reward). For each: the lives where its right want came first at every visit of the last six needs,
the need from which it came first at every visit of six needs in a row, its worth at the end and the first read where that worth is over 1 mV, the right want, and `better` after the right act over the last quarter of the needs."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np


def err(v, d=1):
    v = [x for x in v if x is not None and x == x]
    return f"{np.mean(v):.{d}f} ± {np.std(v, ddof=1) / len(v) ** .5:.{d}f}" if len(v) > 1 else f"{v[0]:.{d}f}" if v else "-"


def life(r, fetch):
    acts, weight, met = [], defaultdict(dict), {}
    for kind, label, _, got, *_ in r["trace"]:
        if kind == "choice":
            acts.append(dict(n=int(label.split()[0]), right=int(label.split()[1]), w=got, p=None, u=None, b=None))
        elif kind in ("pattern", "case", "rise act") and acts:
            acts[-1][{"pattern": "p", "case": "u", "rise act": "b"}[kind]] = got
        elif kind == "met":
            met[int(label)] = got
        elif kind.startswith("now "):
            weight[tuple(kind.split()[1:])][int(label)] = got
    n, most, count = len(met), 2 * fetch + 2.5, Counter(a["n"] for a in acts)
    holds = next((i for i in range(n - 5) if all(met[j] for j in range(i, i + 6)) and np.mean([count[j] for j in range(i, i + 6)]) <= most), np.nan)
    end = all(met[j] for j in range(n - 6, n)) and np.mean([count[j] for j in range(n - 6, n)]) <= most
    path = [q for k in range(fetch) for q in (3 * k, 3 * k + 1)] + [3 * fetch, 3 * fetch + 2]
    first, seen = defaultdict(dict), set()                   # by situation: the need, whether every visit of it began with the right want
    for a, b in zip(acts, [None] + acts):
        if b is None or (b["n"], b["p"]) != (a["n"], a["p"]):
            first[a["p"]][a["n"]] = first[a["p"]].get(a["n"], True) and a["w"] == a["right"]
    stages = []
    for back, p in enumerate(reversed(path)):
        by = first[p]
        needs = sorted(by)
        good = [all(by[m] for m in needs[i:i + 6]) for i in range(len(needs) - 5)]
        late = [by[m] for m in needs if m >= n - 6]
        here = [a for a in acts if a["p"] == p]
        unit = Counter(a["u"] for a in here if a["u"] is not None).most_common(1)
        u = str(unit[0][0]) if unit else None
        v, want = weight["v", u], weight[u, str(here[0]["right"])] if here else {}
        over = [m for m in sorted(v) if v[m] > 1]
        stages.append(dict(k=back, p=p, learned=len(late) >= 3 and all(late), since=needs[good.index(True)] if True in good else np.nan, worth=v[max(v)] if v else np.nan, over=over[0] if over else np.nan,
                           want=want[max(want)] if want else np.nan, better=np.mean([a["b"] for a in here if a["w"] == a["right"] and a["b"] is not None and a["n"] >= 3 * n // 4] or [np.nan])))
    lost = sum(not x for x in met.values())
    return dict(seed=r["seed"], holds=holds, end=end, lost=lost, n=n, acts=len(acts), late=np.mean([count[j] for j in range(n - 6, n)]), stages=stages)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
            fetch = (max(p for r in rows for c, p in zip([t for t in r["trace"] if t[0] == "choice"], [t[3] for t in r["trace"] if t[0] == "pattern"]) if c[1].split()[1] == "3") - 2) // 3    # at the store with everything
            lives = [life(r, fetch) for r in rows]
            print(f"== {condition}, {2 * fetch + 2} acts, {len(lives)} lives of {lives[0]['n']} needs")
            print(f"   the order at the end {sum(x['end'] for x in lives)} of {len(lives)}; holds from {err([x['holds'] for x in lives])} ({[x['holds'] for x in lives]}); needs lost {err([x['lost'] for x in lives])}; acts in the life {err([x['acts'] for x in lives], 0)}, a need over the last six {err([x['late'] for x in lives])}")
            for k in range(2 * fetch + 2):
                s = [x["stages"][k] for x in lives]
                print(f"   {k} from the end: right want first {sum(x['learned'] for x in s)} of {len(s)}, since need {err([x['since'] for x in s])}; worth {err([x['worth'] for x in s], 2)}, over 1 mV from need {err([x['over'] for x in s])}; right want {err([x['want'] for x in s])}; better {err([x['better'] for x in s])} Hz")
