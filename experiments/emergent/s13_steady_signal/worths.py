"""Each right want and each situation's worth along a life (`1_bench` with `WEIGH`), want by want.

    python worths.py ROWS.json [--from 24]

A situation is the unit its pattern of senses was most often lived on over the whole life (start: nowhere; thing: at the thing; held: thing in hand; store: at the store with it; empty: at the store without). The slope
of each right want (mV a need) from need `--from` to the last; the worths (mV) at the last read, and by need; `take`'s change between two reads by the ratio of the next situation's worth to its own."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, __file__.rsplit("worths.py", 1)[0] or ".")
WHERE = {"start": (0,), "thing": (1,), "held": (4, 3), "store": (5,), "empty": (2,)}
WANT = {"go": ("start", 0), "take": ("thing", 1), "back": ("held", 2), "use": ("store", 3)}
fine = lambda v, d=3: f"{np.mean(v):+.{d}f} ± {np.std(v, ddof=1) / len(v) ** .5:.{d}f} ({len(v)})" if len(v) > 1 else f"{v[0]:+.{d}f} (1)" if v else "-"


def life(row):
    seen, pattern = defaultdict(Counter), None
    for kind, _, _, value, *_ in row["trace"]:
        if kind == "pattern":
            pattern = value
        elif kind == "case" and value is not None and pattern is not None:
            seen[pattern % 6][value] += 1
    unit = {w: sum((seen[p] for p in ps), Counter()).most_common(1) for w, ps in WHERE.items()}
    now = {(kind, label): value for kind, label, _, value, *_ in row["trace"] if str(kind).startswith("now ")}
    needs = sorted({n for _, n in now})
    line = lambda name: [now.get((name, n), np.nan) for n in needs]
    worth = {w: line(f"now v {u[0][0]}") for w, u in unit.items() if u}
    want = {k: line(f"now {unit[w][0][0]} {c}") for k, (w, c) in WANT.items() if unit[w]}
    leave = line(f"now {unit['empty'][0][0]} 0") if unit["empty"] else None
    return needs, worth, want, leave


if __name__ == "__main__":
    since = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 24
    for condition, rows in json.load(open(sys.argv[1], encoding="utf8"))["rows"].items():
        lives = [(r["seed"], *life(r)) for r in rows]
        print(f"== {condition}")
        for want in WANT:
            slope = [np.polyfit([n for n in needs if n >= since], [v for n, v in zip(needs, wants[want]) if n >= since], 1)[0] for _, needs, _, wants, _ in lives if want in wants and sum(n >= since for n in needs) > 2]
            print(f"   {want:5s} {fine(slope)} mV a need from need {since}: " + " ".join(f"{s:+.3f}" for s in slope))
        # a want wears or is paid only where it is used: the longest run of needs met in the four right acts, in each life
        runs = {}
        for r in rows:
            met = [not q["failed"] for q in r["questions"] if q["kind"] == "met"]
            acts = Counter(int(label.split()[0]) for kind, label, *_ in r["trace"] if kind == "choice")
            best = here = (0, 0)
            for n in range(len(met)):
                here = (here[0], n + 1) if met[n] and acts[n] == 4 else (n + 1, n + 1)
                best = max(best, here, key=lambda x: x[1] - x[0])
            runs[r["seed"]] = best
        print("   the longest run of needs met in the four right acts: " + ", ".join(f"seed {k} {a} to {b - 1}" if b > a else f"seed {k} none" for k, (a, b) in runs.items()))
        for want in WANT:
            slope = []
            for seed, needs, _, wants, _ in lives:
                a, b = runs[seed]
                kept = [(n, v) for n, v in zip(needs, wants.get(want, [])) if a < n <= b]
                if len(kept) > 3:
                    slope.append(np.polyfit(*zip(*kept), 1)[0])
            print(f"   {want:5s} {fine(slope)} mV a need over that run: " + " ".join(f"{x:+.3f}" for x in slope))
        for w in WHERE:
            print(f"   worth of {w:5s} at the last read {fine([worth[w][-1] for _, _, worth, _, _ in lives if w in worth], 2)}: " + " ".join(f"{worth[w][-1]:.1f}" for _, _, worth, _, _ in lives if w in worth))
        for need in (4, 8, 12, 16, 20, 24, 36, 48, 72, 96):
            if need in lives[0][1]:
                i = lives[0][1].index(need)
                print(f"   need {need:2d}: " + ", ".join(f"{w} {np.nanmean([worth[w][i] for _, _, worth, _, _ in lives if w in worth]):.2f}" for w in WHERE))
        bins = defaultdict(list)
        for _, needs, worth, wants, _ in lives:
            if "take" in wants and "held" in worth and "thing" in worth:
                for i in range(1, len(needs)):
                    ratio = (worth["held"][i] + worth["held"][i - 1]) / (worth["thing"][i] + worth["thing"][i - 1])
                    if needs[i - 1] >= 12:
                        bins["a rise of 5 % or more" if ratio > 1.05 else "level" if ratio > .95 else "a fall of 5 % or more"].append((wants["take"][i] - wants["take"][i - 1]) / (needs[i] - needs[i - 1]))
        for k, v in bins.items():
            print(f"   take, where its step is {k}: {fine(v)} mV a need (intervals)")
