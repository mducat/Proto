"""The agent's lives (`2_agent`) against the bars written before them.

    python agent_read.py ROWS.json ... [--only CONDITION]

For each life: the acts a need by six needs, the need from which the order holds (six in a row met, 4.5 acts or fewer on average), the order at the end, the needs lost, the seconds lived; the wants of each situation's own unit along the life and
the slope of the right one from need 24 on; the choices made on another unit than the situation's own, with `better` after them; the runs of ten choices or more of one act at one place; the wants over 4 mV on a unit hardly chosen on (S08's writer never traced); the strongest want and worth."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT, WANT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}, ("go", "take", "back", "use")
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
files = [a for a in sys.argv[1:] if a.endswith(".json")]
for name in dict.fromkeys(c for f in files for c in json.load(open(f, encoding="utf8"))["rows"]):
    if only and name != only:
        continue
    print(f"== {name}")
    ends, firsts, writes = [], [], 0
    for r in [r for f in files for r in json.load(open(f, encoding="utf8"))["rows"].get(name, [])]:
        acts, W = [], defaultdict(dict)
        for kind, label, _, got, *_ in r["trace"]:
            if kind == "choice":
                acts.append(dict(need=int(label.split()[0]), want=got, p=None, unit=None, better=None))
            elif kind in ("pattern", "case", "rise act") and acts:
                acts[-1][{"pattern": "p", "case": "unit", "rise act": "better"}[kind]] = got
            elif kind.startswith("now "):
                W[tuple(kind.split()[1:])][int(label)] = got
        met = [not q["failed"] for q in r["questions"] if q["kind"] == "met"]
        n, count = len(met), Counter(a["need"] for a in acts)
        holds = lambda i: all(met[i:i + 6]) and np.mean([count[j] for j in range(i, i + 6)]) <= 4.5
        first = next((i for i in range(n - 5) if holds(i)), None)
        ends.append(holds(n - 6))
        firsts.append(np.nan if first is None else first)
        seconds = sum(t[3] for t in r["trace"] if t[0] == "seconds" and t[3] == t[3])
        print(f"seed {r['seed']}: acts by six needs {[round(float(np.mean([count[j] for j in range(i, i + 6)])), 1) for i in range(0, n, 6)]}; holds from need {first}, at the end {holds(n - 6)}; lost {[i for i, m in enumerate(met) if not m]}; {seconds:.0f} s in needs met")
        own = {}
        for p in sorted({a["p"] for a in acts if a["p"] is not None}):
            u = Counter(u for _, u in {(a["need"], a["unit"]) for a in acts if a["p"] == p and a["unit"] is not None}).most_common(1)
            if not u:
                continue
            own[p] = u = u[0][0]
            line = {b: [W[str(u), str(b)][m] for m in sorted(W[str(u), str(b)])] for b in range(4)}
            right, at = line[RIGHT[p % 6]], sorted(W[str(u), "0"])
            late = [(m, w) for m, w in zip(at, right) if m >= 24]
            slope = np.polyfit(*zip(*late), 1)[0] if len(late) > 2 else np.nan
            v = [W["v", str(u)][m] for m in sorted(W["v", str(u)])]
            print(f"   situation {p} unit {u}: {WANT[RIGHT[p % 6]]} {[round(x, 1) for x in right[::2]]} slope {slope:+.3f}; others at the end " + ", ".join(f"{WANT[b]} {line[b][-1]:.1f}" for b in range(4) if b != RIGHT[p % 6] and line[b]) + (f"; worth {v[0]:.1f} to {v[-1]:.1f}" if v else ""))
        odd = [a for a in acts if a["unit"] is not None and a["unit"] != own.get(a["p"]) and a["need"] >= (first if first is not None else 12)]
        for a in odd[:12]:
            w = W[str(a["unit"]), str(a["want"])]
            print(f"   need {a['need']} at situation {a['p']}, on unit {a['unit']}: {WANT[a['want']]}{'' if a['want'] == RIGHT[a['p'] % 6] else ' WRONG'}, better {a['better']}; that want {[round(w[m], 1) for m in sorted(w) if a['need'] - 8 <= m <= a['need'] + 8]}")
        run, start = 0, 0
        for i, a in enumerate(acts + [dict(need=-1, want=None, p=None, unit=None, better=None)]):
            if i and (a["need"], a["want"], a["p"]) == (acts[start]["need"], acts[start]["want"], acts[start]["p"]):
                continue
            if i - start >= 10:
                b, w = acts[start], W[str(acts[start]["unit"]), str(acts[start]["want"])]
                print(f"   RUN of {i - start} {WANT[b['want']]} at situation {b['p']}, need {b['need']}, unit {b['unit']}: better {np.mean([x['better'] or 0 for x in acts[start:i]]):.2f} Hz; that want {[round(w[m], 1) for m in sorted(w) if b['need'] - 5 <= m <= b['need'] + 8]}")
            start = i
        chosen, way = Counter(a["unit"] for a in acts), Counter(t[3] for t in r["trace"] if t[0] == "way")
        idle = [(u, b) for u, b in sorted(k for k in W if k[0] != "v") if chosen[int(u)] <= .02 * len(acts) and max(W[u, b].values()) > 4]
        writes += bool(idle)
        for u, b in idle:                       # S08's writer never traced: a want on a unit hardly ever chosen on
            print(f"   a want over 4 mV on a unit hardly chosen on: unit {u} (chosen on {chosen[int(u)]} times, read on the way {way[int(u)]}), {WANT[int(b)]} {[round(W[u, b][m], 1) for m in sorted(W[u, b])]}")
        print(f"   strongest want {max(x for k, d in W.items() if k[0] != 'v' for x in d.values()):.2f}, worth {max(x for k, d in W.items() if k[0] == 'v' for x in d.values()):.2f}")
    print(f"   the order at the end {sum(ends)} of {len(ends)}; holds from {np.nanmean(firsts):.1f} ± {np.nanstd(firsts, ddof=1) / max(1, np.sum(~np.isnan(firsts))) ** .5:.1f}; lives with a want on a unit hardly chosen on {writes}")
