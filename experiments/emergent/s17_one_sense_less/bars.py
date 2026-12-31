"""S17's bars on the rows of a cell: bars.py [--needs 96] ROWS.json ...     (the files of one condition are read together, each life cut at its first `needs`)

Per life: the order (the last six needs all met, 4.5 acts or fewer on average), the last 24 needs met in their four right acts, the situations held (one wrong want in 90 % of the choices of the second half, 4 at the least),
the acts, the needs met, the choices at the dead end (at the store empty-handed), and the first choice of a visit to a pattern where no earlier choice was followed by `better` over 5 Hz or by the reward (its own unit never paid): the share right, the dead end apart.
Then what siblings teach each other: the first choice of a visit (a run of choices in one need and one pattern), right or not, by the number of the visit in the life of that pattern, and how often it repeats the want of the choice before."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
args = sys.argv[1:]
N = int(args.pop(args.index("--needs") + 1)) if "--needs" in args else 96
files = [a for a in args if a != "--needs"]
err = lambda v, d=1: f"{np.nanmean(v):.{d}f}" + (f" ± {np.nanstd(v, ddof=1) / np.sum(~np.isnan(v)) ** .5:.{d}f}" if len(v) > 1 else "")
cells = defaultdict(list)
for f in files:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        cells[condition] += rows
for condition, rows in cells.items():
    lives = []
    for r in sorted(rows, key=lambda r: r["seed"]):
        acts, met = [], {}
        for kind, label, _, got, *_ in r["trace"]:
            if kind == "choice" and int(label.split()[0]) < N:
                acts.append(dict(need=int(label.split()[0]), want=got, pattern=None, better=0))
            elif kind == "pattern" and int(label.split()[0]) < N:
                acts[-1]["pattern"] = got
            elif kind == "rise act" and acts and int(label) < N:
                acts[-1]["better"] = got or 0
            elif kind == "met" and int(label) < N:
                met[int(label)] = got
        n, count = len(met), Counter(a["need"] for a in acts)
        good = lambda i: all(met[m] for m in range(i, i + 6)) and np.mean([count[m] for m in range(i, i + 6)]) <= 4.5
        held = 0
        for p in {a["pattern"] for a in acts}:
            late = [a["want"] for a in acts if a["pattern"] == p and a["need"] >= n // 2]
            held += len(late) >= 4 and any(late.count(w) >= .9 * len(late) and w != RIGHT[p % 6] for w in set(late))
        paid, new, visits, ranks = set(), [], Counter(), []
        for i, a in enumerate(acts):
            if a["pattern"] not in paid and (i == 0 or (acts[i - 1]["need"], acts[i - 1]["pattern"]) != (a["need"], a["pattern"])):
                new.append((a["pattern"] % 6, a["want"] == RIGHT[a["pattern"] % 6], a["need"]))
            if i == 0 or (acts[i - 1]["need"], acts[i - 1]["pattern"]) != (a["need"], a["pattern"]):
                visits[a["pattern"]] += 1
                ranks.append((visits[a["pattern"]], a["pattern"] % 6 == 2, a["want"] == RIGHT[a["pattern"] % 6], i > 0 and a["want"] == acts[i - 1]["want"]))
            if a["better"] > 5 or (met[a["need"]] and (i + 1 == len(acts) or acts[i + 1]["need"] != a["need"])):
                paid.add(a["pattern"])
        lives.append(dict(seed=r["seed"], n=n, order=good(n - 6), six=next((i + 1 for i in range(n - 5) if good(i)), None), last=sum(bool(met[m]) and count[m] == 4 for m in range(n - 24, n)) if n >= 24 else np.nan,
                          held=held, acts=len(acts), met=sum(map(bool, met.values())), dead=sum(a["pattern"] % 6 == 2 for a in acts), new=new, ranks=ranks))
    say = lambda k, d=1: err([x[k] for x in lives], d)
    print(f"== {condition}, {len(lives)} lives (seeds {[x['seed'] for x in lives]}), the first {lives[0]['n']} needs")
    print(f"   order at the end {sum(x['order'] for x in lives)} of {len(lives)}; six in a row from need {[x['six'] for x in lives]}")
    print(f"   last 24 in four acts {say('last')}: {[x['last'] for x in lives]};  held {sum(x['held'] for x in lives)}: {[x['held'] for x in lives]}")
    print(f"   acts {say('acts', 0)};  needs met {say('met')}: {[x['met'] for x in lives]};  choices at the dead end {say('dead', 0)}")
    for name, some in (("first half", lambda m, n: m < n // 2), ("second half", lambda m, n: m >= n // 2)):
        for where, dead in (("off the dead end", False), ("at the dead end", True)):
            share = [np.mean([ok for b, ok, m in x["new"] if some(m, x["n"]) and (b == 2) == dead] or [np.nan]) for x in lives]
            print(f"   first choice where the pattern was never paid, {name}, {where}: right {err(share, 2)} ({sum(some(m, x['n']) and (b == 2) == dead for x in lives for b, _, m in x['new'])} visits)")
    for where, dead in (("off the dead end", False), ("at the dead end", True)):
        print(f"   first choice of a visit, {where}, by the pattern's own visits:")
        for a, b in ((1, 1), (2, 5), (6, 10), (11, 20), (21, 10**9)):
            mine = [[q for q in x["ranks"] if a <= q[0] <= b and q[1] == dead] for x in lives]
            if any(mine):
                right, same = ([np.mean([q[j] for q in m] or [np.nan]) for m in mine] for j in (2, 3))
                print(f"      visits {a} {'on' if b > 999 else f'to {b}'}: right {err(right, 2)}, the want before again {err(same, 2)} ({sum(map(len, mine))} visits)")
