"""The signal at the moment the situation changes, on the bench (`1_bench`), on Brian2: every worth at its cap and nothing learned, so that no change is a rise.

    python change.py recruited|named SEED MS       environment: VETO=1 ONCE=1 ONE=1 NEEDS_MET=4 V0=6 ETA_V=1e-9 ETA=1e-9 COST=1e-9 DIP=1e-9 (choices then stay by chance)

Prints, over the changes between two situations already known: `better` over the 300 ms from the change, how long the synapses of both drive `worth` (as ms of a
full drive), and the mean course in bins of 50 ms, from 200 ms before."""
import re
import sys
from pathlib import Path

import numpy as np

from proto.lif.lang.viewer.rates import run_one

BIN = 50


def main(condition, seed, end):
    bench, *_ = run_one(str(Path(__file__).parent / "1_bench"), condition, seed, False, end, [], {})
    edges = np.arange(0, end + 1, BIN)
    rate = lambda n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / (BIN / 1000)
    sight = np.array([rate(n) for n in bench.sizes if re.fullmatch(r"sight_\d+", n)])
    courses = {"sights, sum": sight.sum(0), **{n: rate(n) for n in ("worth", "before", "better", "just_changed")}}
    changes, seen, last = [], set(), None
    for t in range(8, len(edges) - 20):
        for k in np.where((sight[:, t] > 40) & (sight[:, t - 1] <= 40))[0]:
            if sight[k, t - 8:t - 2].max() < 20 and k != last:
                if k in seen and last is not None and sight[last, t - 6:t].max() > 40:
                    changes.append(t)
                seen.add(k)
                last = k
    if not changes:
        return print("no change between known situations")
    full = np.median(sight.max(0)[sight.max(0) > 40])
    paid = [courses["better"][t - 1:t + 5].mean() for t in changes]
    both = [(sight[:, t - 1:t + 5].sum(0) - full).clip(0).sum() * BIN / full for t in changes]
    print(f"{condition} seed {seed}: {len(changes)} changes; `better` {[round(x) for x in paid]} Hz, both driving {[round(x) for x in both]} ms")
    for name, v in courses.items():
        print(f"  {name:13s}", " ".join(f"{x:4.0f}" for x in np.mean([v[t - 4:t + 14] for t in changes], axis=0)))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
