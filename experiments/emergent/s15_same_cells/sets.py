"""The cells a token stands on, read on runs of S15's bench kept cell by cell (kept.py). Per condition: the cells recruited with a
token where the network stands (R), those firing when a fact is told from it (S), those lit at an ask (T), what they share, and
when the fact's hop lights (ms until 40 cells of `link_on` fire within 50 ms). No run.

    python sets.py PREFIX "CONDITION;CONDITION" SEEDS          (env FACTS=1: a line a fact)

A cell counts when it fires at 50 Hz or more over the window read."""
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


print("condition: tokens | cells recruited (R) | standing when the fact is told (S; of them in R) | lit at an ask (T; in R) | T and S (by chance) | "
      "the same thing's T at two asks | hops of 250 ms: lights after, dark | of 150 ms: dark | right at 100, 150, 250 ms | latency against T and S (rank correlation)")
for cond in conds:
    R_, S_, T_, TS_, SR_, TR_, chance, TT_, lat250, dark250, dark150, shared, lats, right = [], [], [], [], [], [], [], [], [], [], [], [], [], {100: [], 150: [], 250: []}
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

        def lit(w, least=40, win=50.0, step=10.0):   # ms until 40 cells of link_on fire within 50 ms
            t, c, n = spikes("link_on", w[0], w[1]); x = w[0]
            while x + win <= w[1] + 1e-6:
                lo, hi = np.searchsorted(t, x), np.searchsorted(t, x + win)
                if len(np.unique(c[lo:hi])) >= least: return x - w[0]
                x += step
            return None

        window = {(k, label): w for k, label, w, _ in j["reads"]}
        got = {(k, str(label)): (e, g) for k, label, e, g, *_ in j["trace"]}
        R = {int(label): over("current", w) for (k, label), w in window.items() if k == "recruited"}
        S = {int(label): over("current", w) for (k, label), w in window.items() if k == "told"}
        asks = {}
        for (k, label), w in window.items():
            if k == "lit":
                h, a = (int(x) for x in label.split()); asks.setdefault(a, {})[h] = (over("current", w), lit(window["hop", label]), got.get(("fresh", label)))
        for a, s in S.items():
            R_.append(len(R[a])); S_.append(len(s)); SR_.append(len(np.intersect1d(s, R[a])))
            if a not in asks: continue
            T = asks[a][250][0]
            T_.append(len(T)); TR_.append(len(np.intersect1d(T, R[a]))); TS_.append(len(np.intersect1d(T, s))); chance.append(len(T) * len(s) / max(1, len(R[a])))
            TT_.append(len(np.intersect1d(T, asks[a][150][0])))
            lat = asks[a][250][1]; lat250.append(lat); dark250.append(lat is None); dark150.append(asks[a][150][1] is None)
            for h in right: right[h].append(asks[a][h][2][0] == asks[a][h][2][1])
            if lat is not None: shared.append(len(np.intersect1d(T, s))); lats.append(lat)
            lines.append("    seed %2d fact %2d: R %2d, S %2d (%2d in R), T %2d, T and S %2d; lights after %s ms at 250, %s at 150, %s at 100; right %s"
                         % (seed, a, len(R[a]), len(s), SR_[-1], len(T), TS_[-1], *("%3.0f" % asks[a][h][1] if asks[a][h][1] is not None else "  -" for h in (250, 150, 100)),
                            " ".join("%d" % (asks[a][h][2][0] == asks[a][h][2][1]) for h in (100, 150, 250))))
    if not R_:
        print("%-30s nothing kept" % cond); continue
    r = np.corrcoef(rank(np.array(shared)), rank(np.array(lats)))[0, 1] if len(lats) > 3 else float("nan")
    print("%-30s %3d | %s | %s (%s) | %s (%s) | %s (%s) | %s | %s, %d of %d | %d of %d | %.2f %.2f %.2f | %+.2f"
          % (cond, len(R_), ms(R_), ms(S_), ms(SR_), ms(T_), ms(TR_), ms(TS_), ms(chance), ms(TT_), ms(lat250), sum(dark250), len(dark250), sum(dark150), len(dark150),
             *(np.mean(right[h]) for h in (100, 150, 250)), r))
    if FACTS:
        print("\n".join(lines))
