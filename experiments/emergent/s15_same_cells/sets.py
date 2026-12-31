"""The cells a fact is written from and those a question lights, read on runs of S15's bench kept cell by cell (kept.py). Per
condition, over the fresh facts asked: the cells recruited with the fact's token where the network stands (R), those firing when
the fact is told (S) and told again (with "twice"), which together are what the fact is written from (W), those lit at an ask (T),
what T shares with W, and when the fact's own cells light in a hop of 250 ms (ms until 12 of them fire at 50 Hz). No run.

    python sets.py PREFIX "CONDITION;CONDITION" SEEDS          (env FACTS=1: a line a fact)

A cell counts in a set when it fires at 50 Hz or more over the window read."""
import json, os, sys
import numpy as np

prefix, conds = sys.argv[1], [c.strip() for c in sys.argv[2].split(";") if c.strip()]
seeds = list(range(*map(int, sys.argv[3].split(":")))) if ":" in sys.argv[3] else [int(x) for x in sys.argv[3].split(",")]
FACTS = os.environ.get("FACTS") == "1"


def ms(x, f="%5.1f ± %4.1f"):
    x = np.asarray([v for v in x if v is not None], float)
    return f % (x.mean(), x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else ("%5.1f       " % x[0] if len(x) else "    -       ")


def rank(x):
    return np.argsort(np.argsort(x)).astype(float)


print("condition: facts | R recruited | S told (in R) | W written from (in R) | T lit at an ask (in R) | T in W, least (T and S by chance) | "
      "T at two asks | fact's cells, lit in the hop | lights after (hops of 250 ms), dark | right at 100, 150, 200, 250 ms | latency against T in W (rank)")
for cond in conds:
    keys = "R S SR W WR T TR TW chance TT F H lat dark shared lats".split()
    v = {k: [] for k in keys}
    right = {}
    lines = []
    for seed in seeds:
        stem = "%s_%s_%d" % (prefix, cond.replace(" ", "_"), seed)
        if not os.path.exists(stem + ".npz"):
            continue
        z, j = np.load(stem + ".npz"), json.load(open(stem + ".json"))
        dt, sp = float(z["dt"]), {}

        def spikes(a, t0, t1):
            if a not in sp:
                t = z["steps_" + a].astype(np.float64) * dt; c = z["cells_" + a]; o = np.argsort(t, kind="stable"); sp[a] = (t[o], c[o], int(z["n_" + a]))
            t, c, n = sp[a]; lo, hi = np.searchsorted(t, t0), np.searchsorted(t, t1); return t[lo:hi], c[lo:hi], n

        def over(a, w, hz=50.0):                     # the cells firing at hz or more over the window
            t, c, n = spikes(a, w[0], w[1]); return np.flatnonzero(np.bincount(c, minlength=n) >= hz * (w[1] - w[0]) / 1000.0)

        def lit(w, own, least=12, win=40.0, step=10.0):   # ms until `least` of the fact's own cells fire twice within 40 ms
            t, c, n = spikes("link_on", w[0], w[1]); mine = np.zeros(n, bool); mine[own] = True; x = w[0]
            while x + win <= w[1] + 1e-6:
                lo, hi = np.searchsorted(t, x), np.searchsorted(t, x + win)
                if int((np.bincount(c[lo:hi], minlength=n)[mine] >= 2).sum()) >= least: return x - w[0]
                x += step
            return None

        window = {(k, label): w for k, label, w, _ in j["reads"]}
        got = {(k, str(label)): (e, g) for k, label, e, g, *_ in j["trace"]}
        R = {int(label): over("current", w) for (k, label), w in window.items() if k == "recruited"}
        S = {int(label): over("current", w) for (k, label), w in window.items() if k == "told" and label != "None"}
        S2 = {int(label): over("current", w) for (k, label), w in window.items() if k == "again"}
        F = {int(label): over("link_on", w) for (k, label), w in window.items() if k == "fact" and label != "None"}
        asks = {}
        for (k, label), w in window.items():
            if k == "lit":
                h, a = (int(x) for x in label.split())
                asks.setdefault(a, {})[h] = (over("current", w), lit(window["hop", label], F[a]), got.get(("fresh", label)), over("link_on", window["hop", label], 20.0))
        for a, hops in asks.items():
            s, r = S[a], R[a]
            w = np.union1d(s, S2[a]) if a in S2 else s
            T = hops[250][0]
            v["R"].append(len(r)); v["S"].append(len(s)); v["SR"].append(len(np.intersect1d(s, r))); v["W"].append(len(w)); v["WR"].append(len(np.intersect1d(w, r)))
            v["T"].append(len(T)); v["TR"].append(len(np.intersect1d(T, r))); v["TW"].append(len(np.intersect1d(T, w))); v["chance"].append(len(T) * len(s) / max(1, len(r)))
            v["TT"].append(len(np.intersect1d(T, hops[150][0]))); v["F"].append(len(F[a])); v["H"].append(len(np.intersect1d(hops[250][3], F[a])))
            lat = hops[250][1]; v["lat"].append(lat); v["dark"].append(lat is None)
            for h in hops: right.setdefault(h, []).append(hops[h][2][0] == hops[h][2][1])
            if lat is not None: v["shared"].append(len(np.intersect1d(T, w))); v["lats"].append(lat)
            lines.append("    seed %2d fact %2d: R %2d, S %2d (%2d in R), W %2d, T %2d, T in W %2d; lights after %s ms; right %s"
                         % (seed, a, len(r), len(s), v["SR"][-1], len(w), len(T), v["TW"][-1], "%3.0f" % lat if lat is not None else "  -",
                            " ".join("%d" % (hops[h][2][0] == hops[h][2][1]) for h in sorted(hops))))
    if not v["R"]:
        print("%-30s nothing kept" % cond); continue
    r = np.corrcoef(rank(np.array(v["shared"])), rank(np.array(v["lats"])))[0, 1] if len(v["lats"]) > 3 else float("nan")
    print("%-28s %3d | %s | %s (%s) | %s (%s) | %s (%s) | %s, %2d (%s) | %s | %s, %s | %s, %d of %d | %s | %+.2f"
          % (cond, len(v["R"]), ms(v["R"]), ms(v["S"]), ms(v["SR"]), ms(v["W"]), ms(v["WR"]), ms(v["T"]), ms(v["TR"]), ms(v["TW"]), min(v["TW"]), ms(v["chance"]), ms(v["TT"]),
             ms(v["F"]), ms(v["H"]), ms(v["lat"]), sum(v["dark"]), len(v["dark"]), " ".join("%.2f" % np.mean(right[h]) for h in sorted(right)), r))
    if FACTS:
        print("\n".join(lines))
