"""What was read in the bench's report after the fact (page of S13): afterwards.py RECRUITED.json AS_S08.json UNPAID.json

Where the acts are (by the body's sense at the choice), visits to the store empty-handed, what a choice wears, falls inside the lives, sudden falls of a right want. Means over lives ± standard error."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
WHERE = {0: "nowhere", 1: "at the thing", 2: "store empty-handed", 3: "nowhere with it", 4: "at the thing with it", 5: "store with it"}
WANT = ["go", "take", "back", "use"]
err = lambda v, d=2: f"{np.nanmean(v):.{d}f} ± {np.nanstd(v, ddof=1) / np.sum(~np.isnan(v)) ** .5:.{d}f}"


def life(r):
    acts, W = [], defaultdict(dict)
    for kind, label, _, got, *_ in r["trace"]:
        if kind == "choice":
            acts.append(dict(n=int(label.split()[0]), w=got, p=None, u=None, b=None))
        elif kind in ("pattern", "case", "rise act") and acts:
            acts[-1][{"pattern": "p", "case": "u", "rise act": "b"}[kind]] = got
        elif kind.startswith("now ") and not kind.startswith("now v"):
            W[tuple(int(x) for x in kind.split()[1:])][int(label)] = got
    for a, b in zip(acts, acts[1:]):
        a["next"] = b["p"] if b["n"] == a["n"] else None
        a["then"] = b["w"] if b["n"] == a["n"] else None
    return acts, W


lives, seconds = {}, {}
for f in sys.argv[1:]:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        lives[condition] = {r["seed"]: life(r) for r in rows}
        seconds[condition] = {r["seed"]: {int(t[1]): t[3] for t in r["trace"] if t[0] == "seconds"} for r in rows}

a, b = lives["recruited"], lives["as S08"]
print("a. acts by the body's sense, recruited less as S08")
for p in WHERE:
    d = [sum(x["p"] == p for x in a[s][0]) - sum(x["p"] == p for x in b[s][0]) for s in a]
    print(f"   {WHERE[p]:22s} {err(d, 1)}, more in {sum(x > 0 for x in d)} of {len(d)}")
for c in ("recruited", "as S08"):
    visits = []
    for s, (acts, _) in lives[c].items():
        run = None
        for x in acts:
            if x["p"] == 2 and run and run[1] == x["n"]:
                run[2] += 1
            elif x["p"] == 2:
                run = [s, x["n"], 1]
                visits.append(run)
            else:
                run = None
    part = lambda lo, hi: [v[2] for v in visits if lo <= v[1] < hi]
    print(f"   {c}: {len(visits)} visits to the store empty-handed ({err([sum(v[0] == s for v in visits) for s in lives[c]], 1)} a life, the last at need {max(v[1] for v in visits)}), {np.mean([v[2] for v in visits]):.1f} acts each; "
          + "; ".join(f"needs {lo} to {hi - 1}: {len(part(lo, hi))} of {np.mean(part(lo, hi)):.1f}" for lo, hi in ((0, 6), (6, 24))))

print("b. mV lost a choice before the first read, from 2 (unit by unit, a unit's four wants, at least 3 choices, no pay over 1 Hz after them)")
for c, L in lives.items():
    lost = defaultdict(list)
    for acts, W in L.values():
        first = min(m for d in W.values() for m in d)
        count, paid, sense = Counter(), Counter(), {}
        for x in acts:
            if x["n"] < first and x["u"] is not None:
                count[x["u"], x["w"]] += 1
                paid[x["u"], x["w"]] += (x["b"] or 0) > 1
                sense[x["u"]] = x["p"]
        for (u, w), n in count.items():
            if n >= 3 and not paid[u, w] and (u, w) in W:
                lost[sense[u], w].append((2 - W[u, w][first]) / n)
    for p in (0, 2, 3, 4):
        print(f"   {c:10s} {WHERE[p]:22s} " + ", ".join(f"{WANT[w]} {np.mean(lost[p, w]):.3f} ({len(lost[p, w])})" for w in range(4) if lost[p, w]))
L = lives["unpaid"]
early = {s: [x for x in acts if x["n"] < 12] for s, (acts, _) in L.items()}
for p, w in ((2, 0), (0, 0), (0, 2), (4, 2)):
    print(f"   unpaid, needs 0 to 11, {WHERE[p]}: share of {WANT[w]} {err([np.mean([x['w'] == w for x in v if x['p'] == p] or [np.nan]) for v in early.values()])}")

print("c. falls inside the lives")
for c in ("recruited", "as S08"):
    falls = [(s, x["n"], x["b"]) for s, (acts, _) in lives[c].items() for x in acts if x["p"] == 5 and x.get("next") == 4]
    print(f"   {c}: from the store to the thing, with it: {len(falls)}: (seed, need, better) {falls}")

print("e. falls of a right want over 0.5 mV between two reads, from need 24 on")
for c in ("recruited", "as S08"):
    n = 0
    for s, (acts, W) in lives[c].items():
        late = [x for x in acts if x["n"] >= 24 and x["u"] is not None]
        for (u, w), d in sorted(W.items()):
            p = Counter(x["p"] for x in late if x["u"] == u).most_common(1)
            if not p or RIGHT[p[0][0]] != w:
                continue
            m = sorted(x for x in d if x >= 24)
            for i, j in zip(m, m[1:]):
                if d[i] - d[j] > .5:
                    n += 1
                    print(f"   {c} seed {s}, unit {u} ({p[0][1]} choices, {WHERE[p[0][0]]}), {WANT[w]}: {d[i]:.2f} to {d[j]:.2f}, needs {i} to {j}")
    print(f"   {c}: {n}")

print("f. seconds")
whole = lambda c, s, lo=0, hi=999: sum(v for m, v in seconds[c][s].items() if lo <= m < hi)
print(f"   a life {err([whole('recruited', s) for s in a], 1)} against {err([whole('as S08', s) for s in a], 1)}; " + "; ".join(
    f"needs {lo} to {hi}: {err([whole('recruited', s, lo, hi) - whole('as S08', s, lo, hi) for s in a], 1)}, more in {sum(whole('recruited', s, lo, hi) > whole('as S08', s, lo, hi) for s in a)}" for lo, hi in ((0, 96), (0, 24), (24, 96))))
for c, L in lives.items():
    X, y, moves = [], [], []
    for s, (acts, _) in L.items():
        for m in range(12):
            of = [x for x in acts if x["n"] == m]
            walk = sum(x.get("next") not in (None, x["p"]) and (x["p"] % 3 != x["next"] % 3) for x in of)
            X.append([len(of) - walk, walk, 1])
            y.append(seconds[c][s][m])
        moves.append([np.mean([sum(x["n"] == m for x in acts) for m in range(12)]), np.mean([sum(x["n"] == m and x.get("next") is not None and x["p"] % 3 != x["next"] % 3 for x in acts) for m in range(12)])])
    fit = np.linalg.lstsq(np.array(X, float), np.array(y, float), rcond=None)[0]
    print(f"   {c}: an act that stays {fit[0]:.2f} s, a walk {fit[1]:.2f} s, a need {fit[2]:.2f} s more; {err([x[0] for x in moves], 1)} acts a need, {err([x[1] for x in moves], 1)} of them walks (needs 0 to 11)")

print("d. acts that left the senses as they were, and are paid over 5 Hz; the slips from need 48 on")
for c in ("recruited", "as S08"):
    same = [(s, x["n"], x["u"], WANT[x["w"]], round(x["b"], 1)) for s, (acts, _) in lives[c].items() for x in acts if x.get("next") == x["p"] and x["b"] is not None]
    print(f"   {c}: {sum(x[4] > 5 for x in same)} of {len(same)}: {[x for x in same if x[4] > 5][:6]}")
    for s, (acts, _) in lives[c].items():
        for m in range(48, 96):
            of = [x for x in acts if x["n"] == m]
            if len(of) != 4:
                print(f"   seed {s} need {m}: " + ", ".join(f"{WHERE[x['p']]} (unit {x['u']}) {WANT[x['w']]} {x['b']}" for x in of))
    aside = [x["b"] for acts, _ in lives[c].values() for x in acts if x["p"] == 1 and x.get("next") == 2 and x["b"] is not None]
    print(f"   {c}: from the thing to the store, empty-handed: {len(aside)}, better {np.mean(aside):.1f} Hz; exits from the store empty-handed: {np.mean([x['b'] for acts, _ in lives[c].values() for x in acts if x['p'] == 2 and x['w'] == 0 and x['b'] is not None]):.1f} Hz")
