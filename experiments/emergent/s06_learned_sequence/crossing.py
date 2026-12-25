"""The controls of S06 with the reward withheld, per condition and setting: `python crossing.py FILE.json ...` (a list of lives, as the runs of
several settings in one batch keep them). Lives that settle (ten episodes in a row under half an act too many), when; whether the choices settle
from the last to the first (correlation of a choice's place with the episode from which it is right five times running); the rise at the
first situation and at the reward, first and last episodes."""
import json
import sys

import numpy as np


def got(life, kind):
    return [r["got"] for r in life["reads"] if r["kind"] == kind]


def se(x):
    x = [v for v in x if v is not None and np.isfinite(v)]
    return "-" if not x else f"{np.mean(x):.2f}" + (f" ± {np.std(x, ddof=1) / len(x) ** .5:.2f}" if len(x) > 1 else "") + f" (n {len(x)})"


def order(life, n):
    first = {}
    for r in life["reads"]:
        if r["kind"] == "choice":
            episode, s = map(int, r["label"].split())
            first.setdefault((s, episode), r["got"])
    last = max(e for _, e in first)
    at = [next((e for e in range(last - 3) if all(first.get((s, f)) == s % 4 for f in range(e, e + 5))), np.nan) for s in range(n)]
    ok = ~np.isnan(at)
    return np.corrcoef(np.arange(n)[ok], np.array(at)[ok])[0, 1] if ok.sum() > 3 and np.nanstd(at) > 0 else None


for file in sys.argv[1:]:
    print(file)
    cells = {}
    for life in json.load(open(file, encoding="utf8")):
        cells.setdefault((life["condition"], json.dumps(life["setting"])), []).append(life)
    for (condition, setting), lives in cells.items():
        n = int(got(lives[0], "length")[0])
        acts = [got(life, "acts") for life in lives]
        when = [next((i + 1 for i in range(len(a) - 9) if np.mean(a[i:i + 10]) < n + .5), None) for a in acts]
        print(f"{condition:14s} {setting}\n    settle {sum(w is not None for w in when)} of {len(lives)}, after {se(when)}; acts, last ten {se([np.mean(a[-10:]) for a in acts])}; "
              f"stuck (40 acts and over, last ten all) {sum(min(a[-10:]) >= 10 * n for a in acts)}"
              + ("" if condition.endswith("door") else f"; order {se([order(life, n) for life in lives])}"))
        rise = [(got(life, "rise start"), got(life, "rise reward")) for life in lives]
        print("    rise (Hz), first three and last ten: at the start " + ", ".join(se([np.mean(r[0][s]) for r in rise]) for s in (slice(0, 3), slice(-10, None)))
              + "; at the reward " + ", ".join(se([np.mean(r[1][s]) for r in rise]) for s in (slice(0, 3), slice(-10, None))))
