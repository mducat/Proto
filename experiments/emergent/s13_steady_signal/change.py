"""The signal at the moment the situation changes (`1_bench`, spikes kept; Brian2, or the GPU with `--on gpu --jobs 1`): the worths given, nothing learned, so that choices come by chance and the situation goes forward, back and sideways.

    python change.py run OUT.json [--worths cap|low|stairs] [--seeds 0:12] [--ms 60000] [--jobs 4] [--only "named,named as S08"]     lives already in OUT.json are not run again
    python change.py read OUT.json

`cap`: every worth at 6, no change is a rise; `low`: every worth at 0.7, where a life starts. `stairs`: the four written situations worth 1.5, 3, 4.5, 6 along the errand. A row, for each change of situation (found
ones: to a unit already known): the units, the pattern of the senses before and after (0 nowhere, 1 at the thing, 2 at the store; + 3 with it in hand), `two` and `none` (ms in which both or neither drive the worth, up
to 300 ms after), `better` and `worse` (Hz over the 300 ms from the change), `peak` (`better` in its best 50 ms). Beside them, a life's `rest`: the two signals while a situation stays,
from 600 ms after it came, `most` the most over 300 ms; its `starts`, the situations that come from nothing, at the start of a need; `better` over the 200 ms from each reward."""
import json
import os
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

GIVEN = dict(NEEDS_MET="60", V0="6", ETA_V="1e-9", ETA="1e-9", COST="1e-9", DIP="1e-9", COST_V="0", ETA_OLD="1e-9", COST_OLD="1e-9", ETA_V_OLD="1e-9")
PLACE = {0: 0, 2: 0, 1: 1, 4: 2, 3: 2.5, 5: 3}      # how far along the errand each pattern is
BIN = 5


def life(job):
    condition, seed, end, worths, on_gpu = job
    os.environ.update(GIVEN, STAIRS="1" if worths == "stairs" else "0", **({"V0": "0.7"} if worths == "low" else {}))
    from proto.lif.lang.viewer.rates import run_one

    bench, *_ = run_one(str(Path(__file__).parent / "1_bench"), condition, seed, on_gpu, end, [], {})
    edges = np.arange(0, end + 1, BIN)
    smooth = lambda x, n: np.convolve(x, np.ones(n) / n, "same")
    rate = lambda n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / (BIN / 1000)
    names = sorted((n for n in bench.sizes if re.fullmatch(r"sight_\d+", n)), key=lambda n: int(n.split("_")[1]))
    sight = np.array([smooth(rate(n), 3) for n in names])            # over 15 ms
    better, worse = rate("better"), rate("worse")
    sensed = sum(k * (smooth(rate(n), 10) > 40) for k, n in ((1, "at_thing"), (2, "at_store"), (3, "holding")))
    on = sight > 40
    rate_on = smooth(rate("reward"), 10) > 30          # a pulse, not a stray spike of the input
    rows, seen, last, starts = [], set(), None, []
    ms = lambda n: n // BIN
    for t in range(ms(200), len(edges) - ms(500)):
        for k in np.where(on[:, t] & ~on[:, t - 1])[0]:
            if not on[:, t - ms(300):t].any():                                 # from nothing: the start of a need
                starts.append(dict(ms=t * BIN, better=float(better[t:t + ms(300)].mean()), worse=float(worse[t:t + ms(300)].mean())))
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
    # at rest: a situation on, the same for 600 ms, and no reward in that time
    came = (on[:, 1:] & ~on[:, :-1]).any(0)
    moved = np.convolve(np.r_[False, came] | rate_on, np.ones(ms(600)))[:len(better)] > 0
    rest = on.any(0) & ~moved
    rest[:ms(1000)] = False
    calm = {q: float(x[rest].mean()) for q, x in (("better", better), ("worse", worse))}
    most = max((float(better[t:t + ms(300)].mean()) for t in range(0, len(rest) - ms(300), ms(100)) if rest[t:t + ms(300)].all()), default=0.0)
    paid = [float(better[t:t + ms(200)].mean()) for t in range(1, len(better) - ms(200)) if rate_on[t] and not rate_on[max(0, t - ms(500)):t].any()]
    return dict(condition=condition, seed=seed, ms=end, worths=worths, changes=rows, starts=starts, rest=dict(calm, most=most, seconds=float(rest.sum() * BIN / 1000)), reward=paid)


def run(out, seeds, end, jobs, worths, only, on_gpu):
    done = json.loads(Path(out).read_text(encoding="utf8"))["lives"] if Path(out).exists() else []
    had = {(r["condition"], r["seed"]) for r in done}
    todo = [(c, s, end, worths, on_gpu) for s in seeds for c in only if (c, s) not in had]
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
        rows = [dict(c, seed=r["seed"]) for r in lives if r["condition"] == condition for c in r["changes"]]
        ways = [("all", lambda c: True), ("forward", lambda c: step(c, condition) == 1), ("back", lambda c: step(c, condition) == -1), ("sideways", lambda c: step(c, condition) == 0)]
        if stairs:
            ways += [(f"{a} to {b}", lambda c, a=a, b=b: (c["left"], c["entered"]) == (a, b)) for a in range(4) for b in range(4) if a != b]
        full = [r for r in lives if r["condition"] == condition and "rest" in r]
        if full:
            fine = lambda v: f"{np.mean(v):.2f} ± {np.std(v, ddof=1) / len(v) ** .5:.2f}" if len(v) > 1 else f"{v[0]:.2f}" if v else "-"
            began = [np.mean([c["better"] for c in r["starts"]]) for r in full if r["starts"]]
            print(f"{condition:14s} at rest, {sum(r['rest']['seconds'] for r in full):.0f} s in {len(full)} lives: better {fine([r['rest']['better'] for r in full])} (most over 300 ms {max(r['rest']['most'] for r in full):.1f}), "
                  f"worse {fine([r['rest']['worse'] for r in full])}; start of a need: better {fine(began)}; at a reward: better {fine([float(np.mean(r['reward'])) for r in full if r['reward']])}")
        for name, way in ways:
            some = [c for c in rows if way(c)]
            if some:
                seeds = sorted({c["seed"] for c in some})
                over = lambda what: mean([float(np.mean([c[what] for c in some if c["seed"] == k])) for k in seeds])      # a life's mean first: the error is over the lives
                print(f"{condition:14s} {name:8s} {len(some):3d} changes in {len(seeds):2d} lives, two {over('two')} ms, none {over('none')} ms, better {over('better')} "
                      f"(most {max(c['better'] for c in some):.0f}, over 20 Hz {sum(c['better'] > 20 for c in some)}), worse {over('worse')}")


if __name__ == "__main__":
    what, out, *rest = sys.argv[1:]
    option = dict(zip(rest[::2], rest[1::2]))
    if what == "read":
        read(out)
    else:
        a, b = map(int, option.get("--seeds", "0:12").split(":"))
        run(out, range(a, b), int(option.get("--ms", 60000)), int(option.get("--jobs", 4)), option.get("--worths", "cap"),
            option.get("--only", "named,named as S08" if option.get("--worths") == "stairs" else "named,named as S08,recruited,as S08").split(","), option.get("--on") == "gpu")
