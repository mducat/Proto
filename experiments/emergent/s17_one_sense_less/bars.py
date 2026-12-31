"""S17's bars on the rows of a cell: bars.py [--needs 96] ROWS.json ...     (the files of one condition are read together, each life cut at its first `needs`)

Per life: the order (the last six needs all met, 4.5 acts or fewer on average), the last 24 needs met in their four right acts, the situations held (one wrong want in 90 % of the choices of the second half, 4 at the least),
the acts, the needs met, the choices at the dead end (at the store empty-handed), and the first choice of a visit to a pattern where no earlier choice was followed by `better` over 5 Hz or by the reward (its own unit never paid): the share right."""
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
        paid, new = set(), []
        for i, a in enumerate(acts):
            if a["pattern"] not in paid and (i == 0 or (acts[i - 1]["need"], acts[i - 1]["pattern"]) != (a["need"], a["pattern"])):
                new.append((a["pattern"] % 6, a["want"] == RIGHT[a["pattern"] % 6], a["need"]))
            if a["better"] > 5 or (met[a["need"]] and (i + 1 == len(acts) or acts[i + 1]["need"] != a["need"])):
                paid.add(a["pattern"])
        lives.append(dict(seed=r["seed"], n=n, order=good(n - 6), six=next((i + 1 for i in range(n - 5) if good(i)), None), last=sum(bool(met[m]) and count[m] == 4 for m in range(n - 24, n)) if n >= 24 else np.nan,
                          held=held, acts=len(acts), met=sum(map(bool, met.values())), dead=sum(a["pattern"] % 6 == 2 for a in acts), new=new))
    say = lambda k, d=1: err([x[k] for x in lives], d)
    print(f"== {condition}, {len(lives)} lives (seeds {[x['seed'] for x in lives]}), the first {lives[0]['n']} needs")
    print(f"   order at the end {sum(x['order'] for x in lives)} of {len(lives)}; six in a row from need {[x['six'] for x in lives]}")
    print(f"   last 24 in four acts {say('last')}: {[x['last'] for x in lives]};  held {sum(x['held'] for x in lives)}: {[x['held'] for x in lives]}")
    print(f"   acts {say('acts', 0)};  needs met {say('met')}: {[x['met'] for x in lives]};  choices at the dead end {say('dead', 0)}")
    for name, some in (("first half", lambda m, n: m < n // 2), ("second half", lambda m, n: m >= n // 2)):
        share = [np.mean([ok for _, ok, m in x["new"] if some(m, x["n"])] or [np.nan]) for x in lives]
        print(f"   first choice where the pattern was never paid, {name}: right {err(share, 2)} ({sum(some(m, x['n']) for x in lives for *_, m in x['new'])} visits)")
