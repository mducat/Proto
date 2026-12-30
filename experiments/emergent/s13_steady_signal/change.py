"""The signal at the moment the situation changes (`1_bench`, Brian2, spikes kept): the worths given, nothing learned, so that choices come by chance and the situation goes forward, back and sideways.

    python change.py run OUT.json [--worths cap|stairs] [--seeds 0:12] [--ms 60000] [--jobs 4] [--only "named,named as S08"]     lives already in OUT.json are not run again
    python change.py read OUT.json

`cap`: every worth at 6, no change is a rise. `stairs`: the four written situations worth 1.5, 3, 4.5, 6 along the errand. A row, for each change of situation (found
ones: to a unit already known): the units, the pattern of the senses before and after (0 nowhere, 1 at the thing, 2 at the store; + 3 with it in hand), `two` and `none` (ms in which both or neither drive the worth, up
to 300 ms after), `better` and `worse` (Hz over the 300 ms from the change), `peak` (`better` in its best 50 ms)."""
import json
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

GIVEN = dict(NEEDS_MET="60", V0="6", ETA_V="1e-9", ETA="1e-9", COST="1e-9", DIP="1e-9", COST_V="0")
PLACE = {0: 0, 2: 0, 1: 1, 4: 2, 3: 2.5, 5: 3}      # how far along the errand each pattern is
BIN = 5


def life(job):
    condition, seed, end, worths = job
    os.environ.update(GIVEN, STAIRS="1" if worths == "stairs" else "0")
    from proto.lif.lang.viewer.rates import run_one

    bench, *_ = run_one(str(Path(__file__).parent / "1_bench"), condition, seed, False, end, [], {})
    edges = np.arange(0, end + 1, BIN)
    smooth = lambda x, n: np.convolve(x, np.ones(n) / n, "same")
    rate = lambda n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / (BIN / 1000)
    names = sorted((n for n in bench.sizes if re.fullmatch(r"sight_\d+", n)), key=lambda n: int(n.split("_")[1]))
    sight = np.array([smooth(rate(n), 3) for n in names])            # over 15 ms
    better, worse = rate("better"), rate("worse")
    sensed = sum(k * (smooth(rate(n), 10) > 40) for k, n in ((1, "at_thing"), (2, "at_store"), (3, "holding")))
    on = sight > 40
    rows, seen, last = [], set(), None
    ms = lambda n: n // BIN
    for t in range(ms(200), len(edges) - ms(500)):
        for k in np.where(on[:, t] & ~on[:, t - 1])[0]:
            if k == last or on[k, t - ms(100):t].any():
                continue
            known = condition.startswith("named") or k in seen             # a unit recruited just now is not a situation come back
            if known and last is not None and on[last, t - ms(300):t].any():
                span = slice(t, t + ms(300))
                rows.append(dict(ms=t * BIN, left=int(last), entered=int(k), before=int(sensed[t - ms(100)]), after=int(sensed[t + ms(150)]), two=int((on[:, span].sum(0) > 1).sum() * BIN),
                                 none=int((on[:, t - ms(100):t + ms(300)].sum(0) == 0).sum() * BIN), better=float(better[span].mean()), worse=float(worse[span].mean()),
                                 peak=float(smooth(better[span], ms(50)).max())))
            seen.add(int(k))
            last = k
    return dict(condition=condition, seed=seed, ms=end, worths=worths, changes=rows)


def run(out, seeds, end, jobs, worths, only):
    done = json.loads(Path(out).read_text(encoding="utf8"))["lives"] if Path(out).exists() else []
    had = {(r["condition"], r["seed"]) for r in done}
    todo = [(c, s, end, worths) for s in seeds for c in only if (c, s) not in had]
    with Pool(jobs, maxtasksperchild=1) as pool:
        for got in pool.imap_unordered(life, todo):
            done.append(got)
            Path(out).write_text(json.dumps(dict(command=" ".join(sys.argv), given=GIVEN, lives=done)), encoding="utf8")
            print(got["condition"], got["seed"], len(got["changes"]), "changes", flush=True)


def read(out):
    mean = lambda v: f"{np.mean(v):5.1f} ± {np.std(v, ddof=1) / len(v) ** .5:4.1f}" if len(v) > 1 else f"{v[0]:5.1f}" if v else "-"
    lives = json.loads(Path(out).read_text(encoding="utf8"))["lives"]
    stairs = lives[0]["worths"] == "stairs"
    sign = lambda x: (x > 0) - (x < 0)
    step = lambda c, condition: sign(c["entered"] - c["left"]) if condition.startswith("named") else sign(PLACE[c["after"]] - PLACE[c["before"]])   # written, a situation's number is its place along the errand
    for condition in dict.fromkeys(r["condition"] for r in lives):
        rows = [c for r in lives if r["condition"] == condition for c in r["changes"]]
        way_of = lambda c, condition=condition: step(c, condition)
        ways = [("all", lambda c: True), ("forward", lambda c: way_of(c) == 1), ("back", lambda c: way_of(c) == -1), ("sideways", lambda c: way_of(c) == 0)]
        if stairs:
            ways += [(f"{a} to {b}", lambda c, a=a, b=b: (c["left"], c["entered"]) == (a, b)) for a in range(4) for b in range(4) if a != b]
        for name, way in ways:
            some = [c for c in rows if way(c)]
            if some:
                print(f"{condition:14s} {name:8s} {len(some):4d} changes, two {mean([c['two'] for c in some])} ms, none {mean([c['none'] for c in some])} ms, better {mean([c['better'] for c in some])} "
                      f"(most {max(c['better'] for c in some):.0f}, over 20 Hz {sum(c['better'] > 20 for c in some)}), worse {mean([c['worse'] for c in some])}")


if __name__ == "__main__":
    what, out, *rest = sys.argv[1:]
    option = dict(zip(rest[::2], rest[1::2]))
    if what == "read":
        read(out)
    else:
        a, b = map(int, option.get("--seeds", "0:12").split(":"))
        run(out, range(a, b), int(option.get("--ms", 60000)), int(option.get("--jobs", 4)), option.get("--worths", "cap"),
            option.get("--only", "named,named as S08" if option.get("--worths") == "stairs" else "named,named as S08,recruited,as S08").split(","))
