"""The signal at the moment the situation changes, on the bench (`1_bench`), on Brian2: every worth at its cap and nothing learned, so that no change is a rise.

    python change.py run OUT.json [--seeds 0:12] [--ms 60000] [--jobs 4]      `recruited` and `named`; lives already in OUT.json are not run again
    python change.py read OUT.json                                            `better` over the 300 ms from a change between two situations already known, by direction

Choices are not learned either, so they come by chance and the situation goes forward, back and sideways. A row: the time, the pattern of the senses before and after
(0 nowhere, 1 at the thing, 2 at the store; + 3 with it in hand), how long both situations drive `worth` (ms of a full drive), `better` (Hz)."""
import json
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

SETTING = dict(VETO="1", ONCE="1", ONE="1", NEEDS_MET="60", V0="6", ETA_V="1e-9", ETA="1e-9", COST="1e-9", DIP="1e-9")
PLACE = {0: 0, 2: 0, 1: 1, 4: 2, 3: 2.5, 5: 3}      # how far along the errand each pattern is
BIN = 50


def life(job):
    condition, seed, end = job
    os.environ.update(SETTING)
    from proto.lif.lang.viewer.rates import run_one

    bench, *_ = run_one(str(Path(__file__).parent / "1_bench"), condition, seed, False, end, [], {})
    edges = np.arange(0, end + 1, BIN)
    rate = lambda n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / (BIN / 1000)
    sight = np.array([rate(n) for n in bench.sizes if re.fullmatch(r"sight_\d+", n)])
    better = rate("better")
    sensed = (rate("at_thing") > 40) + 2 * (rate("at_store") > 40) + 3 * (rate("holding") > 40)
    full = float(np.median(sight.max(0)[sight.max(0) > 40]))
    rows, seen, last = [], set(), None
    for t in range(8, len(edges) - 12):
        for k in np.where((sight[:, t] > 40) & (sight[:, t - 1] <= 40))[0]:
            if sight[k, t - 8:t - 2].max() < 20 and k != last:
                if k in seen and last is not None and sight[last, t - 6:t].max() > 40:
                    rows.append(dict(ms=t * BIN, before=int(sensed[t - 5]), after=int(sensed[t + 3]), both=float((sight[:, t - 1:t + 5].sum(0) - full).clip(0).sum() * BIN / full),
                                     better=float(better[t - 1:t + 5].mean())))
                seen.add(int(k))
                last = k
    return dict(condition=condition, seed=seed, ms=end, changes=rows)


def run(out, seeds, end, jobs):
    done = json.loads(Path(out).read_text(encoding="utf8"))["lives"] if Path(out).exists() else []
    had = {(r["condition"], r["seed"]) for r in done}
    todo = [(c, s, end) for s in seeds for c in ("recruited", "named") if (c, s) not in had]
    with Pool(jobs, maxtasksperchild=1) as pool:
        for got in pool.imap_unordered(life, todo):
            done.append(got)
            Path(out).write_text(json.dumps(dict(command=" ".join(sys.argv), setting=SETTING, lives=done)), encoding="utf8")
            print(got["condition"], got["seed"], len(got["changes"]), "changes", flush=True)


def read(out):
    mean = lambda v: f"{np.mean(v):.0f} ± {np.std(v, ddof=1) / len(v) ** .5:.0f}" if len(v) > 1 else f"{v[0]:.0f}" if v else "-"
    lives = json.loads(Path(out).read_text(encoding="utf8"))["lives"]
    for condition in ("named", "recruited"):
        rows = [c for r in lives if r["condition"] == condition for c in r["changes"]]
        way = lambda c: "forward" if PLACE[c["after"]] > PLACE[c["before"]] else "back" if PLACE[c["after"]] < PLACE[c["before"]] else "sideways"
        for name in ("all", "forward", "back", "sideways"):
            some = [c for c in rows if name in ("all", way(c))]
            print(f"{condition:9s} {name:8s} {len(some):3d} changes, both drive {mean([c['both'] for c in some])} ms, better {mean([c['better'] for c in some])} Hz, under 20 Hz {sum(c['better'] < 20 for c in some)}")


if __name__ == "__main__":
    what, out, *rest = sys.argv[1:]
    option = dict(zip(rest[::2], rest[1::2]))
    if what == "read":
        read(out)
    else:
        a, b = map(int, option.get("--seeds", "0:12").split(":"))
        run(out, range(a, b), int(option.get("--ms", 60000)), int(option.get("--jobs", 4)))
