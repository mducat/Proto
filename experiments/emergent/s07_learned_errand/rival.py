"""How the wants' weights move along a life, from a run with WEIGH: `python rival.py FILE.json`. A life: acts a need (x: not met); then, for each situation, the right
want's weight and the strongest other's (which) at each reading; the need from which six in a row are met in 4.5 acts or fewer on average, and the needs after it with a useless act."""
import json
import sys

import numpy as np

NAMES = ["go", "take", "back", "use"]
rows = json.load(open(sys.argv[1], encoding="utf8"))["rows"]
for condition, lives in rows.items():
    drift = []
    for r in lives:
        got = lambda kind: [x[3] for x in r["trace"] if x[0] == kind]
        acts, met = got("acts"), got("met")
        good = [i for i in range(len(acts) - 5) if all(met[i:i + 6]) and np.mean(acts[i:i + 6]) <= 4.5]
        since = good[0] if good else None
        slips = [i + 1 for i in range(since, len(acts)) if acts[i] > 4 or not met[i]] if good else []
        print(condition, r["seed"], "acts", " ".join(f"{int(a)}{'' if m else 'x'}" for a, m in zip(acts, met)), "| holds from", since and since + 1, "| useless act or lost at", slips)
        w = {}
        for x in r["trace"]:
            if x[0].startswith("now "):
                _, a, b = x[0].split()
                w.setdefault(int(x[1]), np.zeros((4, 4)))[int(a), int(b)] = x[3]
        at = sorted(w)
        for a in range(4):
            rival = [max((w[n][a, b], b) for b in range(4) if b != a) for n in at]
            if max(v for v, _ in rival) > 3:
                print(f"     {NAMES[a]:5s}", " ".join(f"{w[n][a, a]:.1f}/{v:.1f}{NAMES[b][0]}" for n, (v, b) in zip(at, rival)))
        if good:
            first = min((n for n in at if n >= since + 1), default=None)
            if first is not None:
                last = at[-1]
                drift.append([max(w[last][a, b] for b in range(4) if b != a) - max(w[first][a, b] for b in range(4) if b != a) for a in range(4)])
    if len(drift) > 1:
        d = np.array(drift)
        print(condition, "the rival from the reading after the order holds to the last (mV), by situation:", "; ".join(f"{m:+.2f} ± {s:.2f}" for m, s in zip(d.mean(0), d.std(0, ddof=1) / len(d) ** .5)), f"n {len(d)}\n")
