"""Each way of telling a fact against `straight` at the same load, seed by seed, on the rows a run of S15's bench saved. No run.

    python pairs.py ROWS.json [ROWS.json ...]

Per load and way: each measure's mean with its standard error over the seeds, then its difference from `straight` on the same
seeds with the standard error of the differences, marked `*` when over 2 standard errors. Then the same over the loads together
(a seed's mean over the loads it has for both)."""
import json, sys
import numpy as np

MEASURES = ["fresh_100", "fresh_150", "fresh_200", "fresh_250", "back", "later", "two", "none", "wrong", "recall", "every", "lights"]
rows = {}
for path in sys.argv[1:]:
    for cond, runs in json.load(open(path, encoding="utf-8"))["rows"].items():
        for run in runs:
            rows.setdefault(cond, {})[run["seed"]] = run["measures"]


def load_of(cond):
    words = cond.split()
    return int(words[words.index("load") + 1])


def way_of(cond):
    words = cond.split()
    i = words.index("load")
    return " ".join(words[:i] + words[i + 2:])


def se(x):
    x = np.asarray(x, float)
    return x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else float("nan")


for load in sorted({load_of(c) for c in rows}):
    base = rows.get(f"straight load {load}", {})
    print(f"\n{load} things" + (f" ({len(base)} seeds: {min(base)} to {max(base)})" if base else ""))
    print("  %-18s" % "" + "".join("%-22s" % m for m in MEASURES))
    for cond in [c for c in rows if load_of(c) == load]:
        mine = rows[cond]
        line = "  %-18s" % way_of(cond)
        for m in MEASURES:
            x = [mine[s][m] for s in sorted(mine) if mine[s].get(m) is not None and not np.isnan(mine[s][m])]
            line += ("%.2f ± %.2f" % (np.mean(x), se(x)) if m != "lights" else "%.0f ± %.0f" % (np.mean(x), se(x))).ljust(22) if x else "-".ljust(22)
        print(line)
        if cond.startswith("straight load") and way_of(cond) == "straight":
            continue
        line = "  %-18s" % "  against straight"
        for m in MEASURES:
            both = [s for s in sorted(mine) if s in base and not np.isnan(mine[s][m]) and not np.isnan(base[s][m])]
            d = [mine[s][m] - base[s][m] for s in both]
            if len(d) < 2:
                line += "-".ljust(22); continue
            mean, err = float(np.mean(d)), se(d)
            mark = "*" if err > 0 and abs(mean) > 2 * err else ("*" if err == 0 and mean != 0 else "")
            line += (("%+.2f ± %.2f%s" if m != "lights" else "%+.0f ± %.0f%s") % (mean, err, mark)).ljust(22)
        print(line)


loads = sorted({load_of(c) for c in rows})
ways = []
for c in rows:
    if way_of(c) not in ways:
        ways.append(way_of(c))
print(f"\nall loads together ({', '.join(str(n) for n in loads)} things; a seed's mean over the loads)")
print("  %-18s" % "" + "".join("%-22s" % m for m in MEASURES))
for way in ways:
    if way == "straight":
        continue
    words = way.split()
    name = lambda n, w=words: " ".join(w[:1 + (w[1:2] == ["twice"])] + ["load", str(n)] + w[1 + (w[1:2] == ["twice"]):])
    mine = {n: rows.get(name(n), {}) for n in loads}
    base = {n: rows.get(f"straight load {n}", {}) for n in loads}
    line = "  %-18s" % way
    for m in MEASURES:
        d = []
        for seed in sorted(set().union(*[set(x) for x in mine.values()])):
            per = [mine[n][seed][m] - base[n][seed][m] for n in loads
                   if seed in mine[n] and seed in base[n] and not np.isnan(mine[n][seed][m]) and not np.isnan(base[n][seed][m])]
            if len(per) == len(loads):
                d.append(np.mean(per))
        if len(d) < 2:
            line += "-".ljust(22); continue
        mean, err = float(np.mean(d)), se(d)
        mark = "*" if err > 0 and abs(mean) > 2 * err else ""
        line += (("%+.3f ± %.3f%s" if m != "lights" else "%+.0f ± %.0f%s") % (mean, err, mark)).ljust(22)
    print(line)
