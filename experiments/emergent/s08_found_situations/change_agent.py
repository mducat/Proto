"""The signal at each change of the senses in the agent (`3_agent` with CHANGES=1, the worths at their cap, nothing learned).

    python change_agent.py ROWS.json [...]

Over the acts of each kind of change (the pattern of the senses before and after: 0 nowhere, 1 at the thing, 2 at the store; + 3 with it in hand): `better` over the 300 ms
from leaving, or over the 300 and the 600 ms before the pause that ends the act; how long the old and the new situation both drive `worth` in the same windows (ms of a full
drive: the summed rate of `sight` over what one situation alone gives, the median before the acts)."""
import json
import sys
from collections import defaultdict

import numpy as np

NAMES = ["nowhere", "at the thing", "at the store", "on the way, with it", "at the thing, with it", "at the store, with it"]
CASE = {0: 0, 2: 0, 1: 1, 3: 2, 4: 2, 5: 3}


def main(paths):
    for path in paths:
        for condition, rows in json.load(open(path, encoding="utf8"))["rows"].items():
            kinds, alone, acts = defaultdict(lambda: defaultdict(list)), [], 0
            for row in rows:
                alone += [x[3] for x in row["trace"] if x[0] == "alone sights" and x[3]]
            full = float(np.median(alone))
            for row in rows:
                for kind, label, _, got, *_ in row["trace"]:
                    if kind in ("leave", "leave sights", "end", "end sights", "end wide", "end wide sights"):
                        _, before, after = map(int, label.split())
                        where = "leaving" if kind.startswith("leave") else "ending" if before != after else "nothing changed"
                        what = kind.replace("leave", "end")
                        kinds[where, before if where != "nothing changed" else -1, after if where != "nothing changed" else -1][what].append(got or 0)
            print(f"{condition}: {len(rows)} lives, one situation alone {full:.0f} Hz")
            means = []
            for (where, a, b), got in sorted(kinds.items()):
                v = np.array(got["end"])
                over = (np.array(got["end sights"]) - full) / full * 300
                wide = f", over 600 ms {np.mean(got['end wide']):.0f}" if got["end wide"] else ""
                same = "" if a < 0 else " (one case)" if CASE[a] == CASE[b] else ""
                name = where if a < 0 else f"{where}: {NAMES[a]} -> {NAMES[b]}{same}"
                error = f" ± {v.std(ddof=1) / len(v) ** .5:.1f}" if len(v) > 1 else ""
                print(f"  {name:75s} {len(v):4d}  better {v.mean():5.1f}{error}{wide}, lowest {v.min():.0f}, highest {v.max():.0f}; overlap {over.mean():.0f} ms")
                if a >= 0 and len(v) >= 5 and (CASE[a] != CASE[b] if condition == "named" else a != b):      # a change of situation, met often enough
                    means.append((over.mean(), v.mean()))
            if len(means) > 2:
                x, y = np.array(means).T
                slope, start = np.polyfit(x, y, 1)
                print(f"  between the {len(means)} kinds where the situation changes (5 acts or more): correlation of the overlap and `better` {np.corrcoef(x, y)[0, 1]:.3f}, "
                      f"{slope:.2f} Hz a ms from {start:.0f}")


if __name__ == "__main__":
    main(sys.argv[1:])
