"""How far a worth moves in one need, by its difference to the next situation's (`1_bench` with `WEIGH=1`): the size of a step of learning.

    python gain.py ROWS.json

Over the needs met in the four right acts: the change of a situation's worth (mV) on what the next one was worth more, both read at the need before. A slope of 1 closes the whole difference in one need; over 1 it overshoots."""
import json
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, __file__.rsplit("gain.py", 1)[0] or ".")
import worths

NEXT = {"start": "thing", "thing": "held", "held": "store"}
if __name__ == "__main__":
    for condition, rows in json.load(open(sys.argv[1], encoding="utf8"))["rows"].items():
        by, slopes, all_ = {a: [] for a in NEXT}, [], []
        for r in rows:
            needs, worth, _, _ = worths.life(r)
            acts = Counter(int(label.split()[0]) for kind, label, *_ in r["trace"] if kind == "choice")
            mine = []
            for a, b in NEXT.items():
                if a in worth and b in worth:
                    for i in range(1, len(needs)):
                        if needs[i] - needs[i - 1] == 1 and acts[needs[i] - 1] == 4:
                            pair = (worth[b][i - 1] - worth[a][i - 1], worth[a][i] - worth[a][i - 1])
                            mine.append(pair)
                            by[a].append(pair)
            all_ += mine
            if len(mine) > 5:
                slopes.append(np.polyfit(*zip(*mine), 1)[0])
        print(f"== {condition}: slope by life {np.mean(slopes):.2f} ± {np.std(slopes, ddof=1) / len(slopes) ** .5:.2f} ({len(slopes)} lives): " + " ".join(f"{s:.2f}" for s in slopes))
        for a, v in by.items():
            if len(v) > 5:
                fit = np.polyfit(*zip(*v), 1)
                print(f"   {a:5s} slope {fit[0]:.2f}, at no difference {fit[1]:+.2f} ({len(v)} needs)")
        d, u = map(np.array, zip(*all_))
        for lo, hi in ((-9, -1.5), (-1.5, -.7), (-.7, -.2), (-.2, .2), (.2, .7), (.7, 1.5), (1.5, 9)):
            m = (d > lo) & (d <= hi)
            if m.sum() > 1:
                print(f"   difference {d[m].mean():+.2f}: change {u[m].mean():+.2f}, spread {u[m].std(ddof=1):.2f} ({m.sum()})")
