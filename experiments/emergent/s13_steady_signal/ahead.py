"""The bar on the law of the staircase (`3_longer`): does a stage's right want come first for good only once the situation it leads to is worth over 1 mV?     ahead.py ROWS.json ...

By stage (steps from the end): the need from which its right want comes first at six needs in a row, less the first read (every 4 needs) where the next situation is worth over 1 mV; the stages where that is -6 or less;
the worth the next situation had at the last read before the want came; the steps between two worths in a row at the end."""
import json
import sys

import numpy as np

from longer import err, life

for f in sys.argv[1:]:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        fetch = (max(p for r in rows for c, p in zip([t for t in r["trace"] if t[0] == "choice"], [t[3] for t in r["trace"] if t[0] == "pattern"]) if c[1].split()[1] == "3") - 2) // 3
        lives = [life(r, fetch) for r in rows]
        print(f"== {condition}, {2 * fetch + 2} acts")
        early = total = 0
        for k in range(1, 2 * fetch + 2):
            gap = [x["stages"][k]["since"] - x["stages"][k - 1]["over"] for x in lives]
            ratio = [x["stages"][k - 1]["worth"] / x["stages"][k]["worth"] for x in lives]
            early, total = early + sum(g <= -6 for g in gap), total + sum(g == g for g in gap)
            print(f"   {k} from the end: {err(gap)} needs after ({[int(g) if g == g else None for g in gap]}); its step at the end, a ratio of {err(ratio, 2)}")
        print(f"   6 needs or more before: {early} stages of {total}")
