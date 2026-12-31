"""The world with two senses that do not matter: the situations whose useless act is chosen at every visit (`locked`), and what keeps it so.

    python locked.py ROWS.json ...

A pattern is locked over the second half of a life if one wrong want is chosen in 90 % of its visits or more (`SHARE`; 4 visits at the least). For each: its unit's four wants and its worth at the reads, `better` after the act,
the worth of the units the act led to, and when the right want was last tried on it. Last, the choices made on another unit than the pattern's own (the handover's slips, S08)."""
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

SHARE = float(os.environ.get("SHARE", .9))
RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
WANT = ("go", "take", "back", "use")
mean = lambda v: f"{np.mean(v):.2f} ± {np.std(v, ddof=1) / len(v) ** .5:.2f}" if len(v) > 1 else "-"

rows = [r for f in sys.argv[1:] for some in json.load(open(f, encoding="utf8"))["rows"].values() for r in some]
first, all_, lives, wrong_all, wrong_locked, other = [], [], [], 0, 0, defaultdict(list)
for r in rows:
    acts, weight = [], defaultdict(dict)
    for kind, label, _, got, *_ in r["trace"]:
        if kind == "choice":
            acts.append(dict(visit=0, need=int(label.split()[0]), want=got, p=None, unit=None, better=None))
        elif kind in ("pattern", "case", "rise act") and acts:
            acts[-1][{"pattern": "p", "case": "unit", "rise act": "better"}[kind]] = got
        elif kind.startswith("now "):
            weight[tuple(kind.split()[1:])][int(label)] = got
    seen = Counter()
    for a in acts:
        a["visit"] = seen[a["p"]]
        seen[a["p"]] += 1
    own = {p: Counter(u for _, u in {(a["need"], a["unit"]) for a in acts if a["p"] == p}).most_common(1)[0][0] for p in {a["p"] for a in acts}}
    for a, b in zip(acts, acts[1:] + [None]):
        if a["unit"] is not None and a["unit"] != own[a["p"]] and a["visit"] > 5:
            other[a["p"] % 6, a["want"], a["want"] == RIGHT[a["p"] % 6]].append((r["seed"], a["better"] or 0))
    n, found = sum(q["kind"] == "met" for q in r["questions"]), 0
    late = [a for a in acts if a["need"] >= n // 2]
    wrong_all += sum(a["want"] != RIGHT[a["p"] % 6] for a in late)
    for p in sorted({a["p"] for a in late}):
        here = [a for a in late if a["p"] == p]
        want, k = Counter(a["want"] for a in here).most_common(1)[0]
        if want == RIGHT[p % 6] or len(here) < 4 or k < SHARE * len(here):
            continue
        found, wrong_locked = found + 1, wrong_locked + k
        unit = Counter(a["unit"] for a in here).most_common(1)[0][0]
        whole = [i for i, a in enumerate(acts) if a["p"] == p]
        right = [j for j, i in enumerate(whole) if acts[i]["want"] == RIGHT[p % 6]]
        at = lambda b: [weight[str(unit), str(b)][m] for m in sorted(weight[str(unit), str(b)])]
        v = [weight["v", str(unit)][m] for m in sorted(weight["v", str(unit)])]
        led = Counter((acts[i + 1]["p"], acts[i + 1]["unit"]) for i in whole if acts[i]["need"] >= n // 2 and i + 1 < len(acts) and acts[i + 1]["need"] == acts[i]["need"] and acts[i + 1]["p"] != p)
        worth_there = sum(k_ * weight["v", str(u)][max(weight["v", str(u)])] for (_, u), k_ in led.items() if weight["v", str(u)]) / max(1, sum(led.values()))
        pay = [acts[i]["better"] for i in whole if acts[i]["need"] >= n // 2 and acts[i]["better"] is not None]
        big = next((i for i in whole if acts[i]["want"] == want and (acts[i]["better"] or 0) > 20), None)   # the first time the useless want was well paid
        if big is not None and big + 1 < len(acts):
            to = acts[big + 1]
            known = to["need"] == acts[big]["need"] and to["p"] != p and any(a["p"] == to["p"] and a["want"] == RIGHT[to["p"] % 6] for a in acts[:big])
            first.append((acts[big]["need"], whole.index(big), acts[big]["better"], known, to["p"] % 6 == p % 6))
        all_.append(dict(kind=(p % 6, want), tried=len(right), last=right[-1] if right else -1, visits=len(whole), wrong=at(want), right=at(RIGHT[p % 6]), v=v, there=worth_there, pay=np.mean(pay) if pay else np.nan, led=led))
        print(f"seed {r['seed']} pattern {p} ({p % 6}) unit {unit}: `{WANT[want]}` {k} of {len(here)}; right want tried {len(right)} times in {len(whole)} visits, last at visit {right[-1] if right else '-'}; "
              f"it {[round(x, 1) for x in at(want)[::3]]} right one {[round(x, 1) for x in at(RIGHT[p % 6])[::3]]}; worth {[round(x, 1) for x in v[::3]]}, led to {worth_there:.1f}; better {all_[-1]['pay']:.1f} Hz")
    lives.append(found)
print(f"\nlocked situations a life {mean(lives)}, {lives}; they make {wrong_locked} of the {wrong_all} wrong acts of the second half")
print("by (situation, want):", Counter(a["kind"] for a in all_).most_common())
print("right want tried before the lock:", mean([a["tried"] for a in all_]), "times; never:", sum(a["tried"] == 0 for a in all_), "of", len(all_))
print(f"the useless want first paid over 20 Hz in {len(first)} of {len(all_)}: at need", mean([x[0] for x in first]), ", visit", mean([x[1] for x in first]), ", at", mean([x[2] for x in first]), "Hz; it led to the same place with another side in",
      sum(x[4] for x in first), "and to a pattern whose right want had already been made in", sum(x[3] for x in first))
all_ = [a for a in all_ if a["wrong"] and a["right"] and a["v"]]
if all_:
    print("at the end: the useless want", mean([a["wrong"][-1] for a in all_]), "the right one", mean([a["right"][-1] for a in all_]), "; at the middle", mean([a["wrong"][len(a["wrong"]) // 2 - 1] for a in all_]), mean([a["right"][len(a["right"]) // 2 - 1] for a in all_]))
    print("worth of the locked situation", mean([a["v"][-1] for a in all_]), ", of those the act leads to", mean([a["there"] for a in all_]), "; `better` after it", mean([a["pay"] for a in all_ if a["pay"] == a["pay"]]))
print("choices on another unit than the pattern's usual one, from its sixth visit on: " + ("; ".join(f"situation {k[0]} `{WANT[k[1]]}` {'right' if k[2] else 'WRONG'} {len(v)} (seeds {sorted({x[0] for x in v})}, better {np.mean([x[1] for x in v]):.0f} Hz)" for k, v in sorted(other.items(), key=lambda x: -len(x[1]))) or "none"))
