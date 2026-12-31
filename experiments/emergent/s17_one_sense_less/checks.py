"""The checks on spikes before any life is run (page of S17): nothing learned, choices by chance, the situations found.

    python checks.py OUT.json [--seed 0] [--ms 600000] [--gpu] [--only shared,recruited]          (THING, TOSS by the environment)
    python checks.py read OUT.json

Each condition is played twice, on one circuit (a copy of the folder with `GIVEN`, the worths given and not learned; only their values differ, so the same units answer the same patterns, which is checked). First with every worth at its start: which unit each pool gives to each pattern of the senses (check iv), and the time from a choice's opening to the want that opens (check i), apart where the full
pattern's own unit is silent (a first visit). Then again, each full pattern worth 1.5 (nowhere, at the store empty-handed), 3 (at the thing),
4.5 (the thing in hand), 6 (at the store with it), the sum of what its units carry: `better` and `worse` over the 500 ms from each change of the senses, up, down and between two patterns of one worth (checks ii and iii),
and the time the pools take to hand over, from the first to the last."""
import json
import os
import re
import shutil
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE, BIN = Path(__file__).parent, 5
STILL = dict(NEEDS_MET="60", ETA_V="1e-9", ETA="1e-9", COST="1e-9", DIP="1e-9", COST_V="0")
WORTH = {0: 1.5, 2: 1.5, 1: 3.0, 3: 4.5, 4: 4.5, 5: 6.0}
PLACES = ("nowhere", "thing", "store", "nowhere+", "thing+", "store+")


def play(folder, condition, seed, end, on_gpu):
    """One life: what is on, bin by bin (`senses`: the full pattern or -1; `unit[pool]`: the pool's unit or -1), the two signals, the choices."""
    from proto.lif.lang.viewer.rates import run_one

    began = time.time()
    bench, *_ = run_one(str(folder), condition, seed, on_gpu, end, [], {})
    edges = np.arange(0, end + 1, BIN)
    smooth = lambda x, n: np.convolve(x, np.ones(n) / n, "same")
    rate = lambda n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / (BIN / 1000)
    on = lambda n: smooth(rate(n), 6) > 40 if n in bench.sizes else np.zeros(len(edges) - 1, bool)
    pools = defaultdict(list)
    for n in bench.sizes:
        if m := re.fullmatch(r"sight_(\d+)", n):
            pools["all"].append((int(m[1]), n))
        elif m := re.fullmatch(r"rough_sight_(\d+)_(\d+)", n):
            pools[m[1]].append((int(m[2]), n))
    unit = {}
    for p, some in pools.items():
        r = np.array([smooth(rate(n), 3) for _, n in sorted(some)])
        best = r.argmax(0)
        unit[p] = np.where(r.max(0) > 40, best, -1)
    body = 1 * on("at_thing") + 2 * on("at_store") + 3 * on("holding")
    thing = sum(i * on(f"seen_thing_{i}") for i in range(3)) if "seen_thing_0" in bench.sizes else 0
    senses = np.where(on("errand"), body + 6 * thing + 18 * on("right"), -1)
    return dict(senses=senses, unit=unit, better=rate("better"), worse=rate("worse"), choosing=on("choosing"), aims=np.array([on(f"aims_{c}") for c in range(4)]), strange=on("strange"),
                worth=smooth(rate("worth"), 6), neurons=sum(bench.sizes.values()), took=time.time() - began)


def stands(run):
    """The stretches of 300 ms or more in one pattern: (pattern, start, end)."""
    s, out, a = run["senses"], [], 0
    for t in range(1, len(s) + 1):
        if t == len(s) or s[t] != s[a]:
            if s[a] >= 0 and (t - a) * BIN >= 300:
                out.append((int(s[a]), a, t))
            a = t
    return out


def fit(A, b):
    """The x of least squares, none below 0 (projected gradient: a few hundred unknowns at most)."""
    x, step = np.maximum(np.linalg.lstsq(A, b, rcond=None)[0], 0), 1 / np.linalg.norm(A, 2) ** 2
    for _ in range(50000):
        x = np.maximum(x - step * A.T @ (A @ x - b), 0)
    return x


def with_worths(condition, seed, given):
    """The bench with these worths, as a folder of its own."""
    folder = HERE.parents[2] / "results" / "scratch" / f"s17_given_{condition}_{seed}"
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(HERE / "1_bench", folder)
    text = (folder / "circuit.consts").read_text(encoding="utf8")
    assert text.count("\nGIVEN = None") == 1
    (folder / "circuit.consts").write_text(re.sub(r"\nGIVEN = None.*", "\nGIVEN = " + repr(given), text), encoding="utf8")
    return folder


def units_of(run):
    """Per pool: the unit on at the end of each stretch in a pattern, counted."""
    spans, found = stands(run), {}
    for p, u in run["unit"].items():
        got = defaultdict(Counter)
        for pat, a, b in spans:
            last = u[max(a, b - 30):b]
            if len(last) and (last >= 0).any():
                got[pat][int(np.bincount(last[last >= 0]).argmax())] += 1
        found[p] = {pat: dict(c) for pat, c in got.items()}
    return found


def check(condition, seed, end, on_gpu):
    os.environ.update(STILL)
    pools = ["all"] + ([str(k) for k in range(5)] if "shared" in condition else [])
    start = {f"{p}/{u}": 0.7 / len(pools) for p in pools for u in range(40)}
    one = play(with_worths(condition, seed, start), condition, seed, end, on_gpu)
    found = units_of(one)
    # the choices: from the opening to the first want, and whether the full pattern's unit was on at the opening
    times, seen = [], set()
    opens = np.flatnonzero(one["choosing"][1:] & ~one["choosing"][:-1]) + 1
    for o in opens:
        a = np.flatnonzero(one["aims"][:, o:o + 1000].any(0))
        w = one["unit"]["all"][o:o + 20]
        if len(a):
            times.append(dict(ms=int(a[0]) * BIN, want=int(one["aims"][:, o + a[0]].argmax()), known=bool((w >= 0).mean() > .5), pattern=int(one["senses"][min(o + 10, len(one["senses"]) - 1)]),
                              pools=int(sum((u[o:o + 20] >= 0).mean() > .5 for u in one["unit"].values()))))
    # the worths given: each unit a share, so that every pattern met sums to its worth
    names = sorted({(p, max(c, key=c.get)) for p, by in found.items() for c in by.values()})
    pats = [pat for pat in found["all"] if all(pat in found[p] for p in found)]
    A = np.zeros((len(pats), len(names)))
    for i, pat in enumerate(pats):
        for p in found:
            A[i, names.index((p, max(found[p][pat], key=found[p][pat].get)))] = 1
    b = np.array([WORTH[pat % 6] for pat in pats])
    mid = b.mean() / len(found)                                        # near an even share, none negative
    x = fit(np.vstack([A, .05 * np.eye(len(names))]), np.r_[b, .05 * np.full(len(names), mid)])
    given = dict.fromkeys(start, 0.0) | {f"{p}/{u}": float(v) for (p, u), v in zip(names, x)}
    two = play(with_worths(condition, seed, {k: max(v, 1e-6) for k, v in given.items()}), condition, seed, end, on_gpu)
    again, top = units_of(two), lambda c: max(c, key=c.get)
    moved = sum(top(found[p][q]) != top(again[p][q]) for p in found for q in found[p] if q in again[p])
    spans, rows = stands(two), []
    for (p, a, b_), (q, c, d) in zip(spans, spans[1:]):
        if c - b_ > 20 or p == q or any(k not in pats for k in (p, q)):
            continue
        w, lag = slice(c, min(d, c + 100)), []
        for u in two["unit"].values():                                 # when each pool's unit gives way to the next
            new = np.flatnonzero(u[max(0, c - 20):c + 100] == np.bincount(u[max(c, d - 30):d][u[max(c, d - 30):d] >= 0]).argmax()) if (u[max(c, d - 30):d] >= 0).any() else []
            if len(new) and new[0] > 0:
                lag.append(int(new[0]) * BIN)
        rows.append(dict(before=p, after=q, better=float(two["better"][w].sum() * BIN / 300), worse=float(two["worse"][w].sum() * BIN / 300), lag=max(lag) - min(lag) if len(lag) > 1 else 0, pools=len(lag), first=not any(s[0] == q for s in spans[:spans.index((q, c, d))])))
    level = {pat: float(np.median([two["worth"][max(a, b - 60):b].mean() for s, a, b in spans if s == pat])) for pat in {s for s, *_ in spans}}
    return dict(condition=condition, seed=seed, ms=end, neurons=one["neurons"], took=[one["took"], two["took"]], found=found, moved=moved, times=times, given=given, miss=float(np.abs(A @ x - b).max()), changes=rows, level=level)


def read(out):
    for r in json.loads(Path(out).read_text(encoding="utf8")):
        print(f"== {r['condition']}, seed {r['seed']}, {r['ms'] / 1000:.0f} s, {r['neurons']} neurons (played in {r['took'][0]:.0f} and {r['took'][1]:.0f} s)")
        print(f"   patterns that another unit answers in the second play: {r.get('moved')}")
        for p, by in r["found"].items():
            most = {pat: max(c, key=c.get) for pat, c in by.items()}
            shared = Counter(most.values())
            print(f"   pool {p}: {len(by)} patterns on {len(shared)} units, up to {max(shared.values())} a unit; patterns with a second unit {sum(len(c) > 1 for c in by.values())}")
        say = lambda v: f"{np.median(v):.0f} ms (middle half {np.percentile(v, 25):.0f} to {np.percentile(v, 75):.0f}, {len(v)})" if v else "-"
        for name, some in (("full pattern's unit on", [t for t in r["times"] if t["known"]]), ("silent at the opening", [t for t in r["times"] if not t["known"]])):
            print(f"   a want opens, {name}: {say([t['ms'] for t in some])}; wants {dict(sorted(Counter(t['want'] for t in some).items()))}; pools on {dict(Counter(t['pools'] for t in some))}")
        for name, some in (("all", lambda t: True), ("full pattern's unit silent", lambda t: not t["known"])):
            same = [b["want"] == a["want"] for a, b in zip(r["times"], r["times"][1:]) if some(b)]
            if same:
                print(f"   a choice repeats the want of the one before ({name}): {np.mean(same):.2f} ± {np.sqrt(np.mean(same) * (1 - np.mean(same)) / len(same)):.2f} ({len(same)}, one life)")
        up = lambda c: WORTH[c["after"] % 6] - WORTH[c["before"] % 6]
        print(f"   worths given within {r['miss']:.2f} mV; `worth` at each place, Hz: " + ", ".join(f"{PLACES[b]} {np.mean([v for k, v in r['level'].items() if int(k) % 6 == b]):.0f}" for b in range(6) if any(int(k) % 6 == b for k in r["level"])))
        rate = {1.5: 69, 3.0: 120, 4.5: 161, 6.0: 194}                 # Hz of `worth` at each worth given; a pattern off it by over 15 was answered by another unit than in the first play, and its changes are left out
        off = {int(k) for k, v in r["level"].items() if abs(v - rate[WORTH[int(k) % 6]]) > 15}
        kept = [c for c in r["changes"] if not {c["before"], c["after"]} & off]
        print(f"   {len(off)} of {len(r['level'])} patterns not at the worth given, their {len(r['changes']) - len(kept)} changes of {len(r['changes'])} left out")
        groups = defaultdict(list)
        for c in kept:
            groups[("up" if up(c) > 0 else "down" if up(c) < 0 else f"a sibling, worth {WORTH[c['before'] % 6]}" if c["before"] % 6 == c["after"] % 6 else "one worth, another place") + (f" {PLACES[c['before'] % 6]} to {PLACES[c['after'] % 6]}" if up(c) else "") + (" (first sight)" if c["first"] else "")].append(c)
        for name, v in sorted(groups.items()):
            e = lambda k: f"{np.mean([c[k] for c in v]):.1f}" + (f" ± {np.std([c[k] for c in v], ddof=1) / len(v) ** .5:.1f}" if len(v) > 1 else "") + f" (most {max(c[k] for c in v):.0f})"
            print(f"   {name:46s} {len(v):3d}: better {e('better')}, worse {e('worse')}, handover from first to last pool {np.mean([c['lag'] for c in v]):.0f} ms (most {max(c['lag'] for c in v)})")


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(sys.argv[2])
    else:
        option = lambda name, other: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else other
        done = []
        for condition in option("--only", "shared,recruited").split(","):
            done.append(check(condition, int(option("--seed", 0)), int(option("--ms", 600000)), "--gpu" in sys.argv))
            Path(sys.argv[1]).write_text(json.dumps(done), encoding="utf8")
        read(sys.argv[1])
