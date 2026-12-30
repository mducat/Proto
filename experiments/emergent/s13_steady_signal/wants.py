"""The right wants along a life (`1_bench` run with `WEIGH`): their slope once the order holds, and what the signal pays after each right step.

    python wants.py ROWS.json [ROWS.json ...]

The order holds from the first of six needs in a row met in 4.5 acts or fewer on average. From there to the end, a straight line through the weight of each right want (the unit the pattern was
lived on, onto the right channel) gives its slope, in mV a need; walks (`go`, `back`) apart from short acts (`take`, `use`). Then `better` over the 300 ms after each right act in those needs, by step, and
after the acts of the whole life that left the body's senses as they were. Means over the lives ± standard error over them."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 2: 0, 1: 1, 4: 2, 5: 3, 3: 2}                     # the channel wanted in each pattern of the senses (0 nowhere, 1 at the thing, 2 at the store; + 3 with it in hand)
STEP = {0: "go", 1: "take", 2: "back", 3: "use"}
fine = lambda v, d=2: f"{np.mean(v):.{d}f} ± {np.std(v, ddof=1) / len(v) ** .5:.{d}f} ({len(v)})" if len(v) > 1 else f"{v[0]:.{d}f} (1)" if v else "-"


def acts_of(trace):
    acts = []
    for kind, label, _, value, *_ in trace:
        if kind == "choice":
            acts.append(dict(need=int(label.split()[0]), aim=value))
        elif acts and kind in ("pattern", "case"):
            acts[-1][kind] = value
        elif acts and kind in ("rise act", "rise reward"):
            acts[-1]["better"] = value
    return acts


def life(row):
    met = [not q["failed"] for q in row["questions"] if q["kind"] == "met"]
    acts = acts_of(row["trace"])
    count = Counter(a["need"] for a in acts)
    held = next((n for n in range(len(met) - 5) if all(met[n:n + 6]) and np.mean([count[m] for m in range(n, n + 6)]) <= 4.5), None)
    good = [m and count[n] <= 4.5 for n, m in enumerate(met)]
    out = dict(seed=row["seed"], first=next((n for n, m in enumerate(met) if m), None), held=held, kept=held is not None and all(met[-6:]) and np.mean([count[n] for n in range(len(met) - 6, len(met))]) <= 4.5,
               slips=None if held is None else sum(not g for g in good[held:]))
    idle = [a["better"] for a, b in zip(acts, acts[1:]) if a["need"] == b["need"] and a.get("pattern") == b.get("pattern") and a.get("better") is not None]
    out["idle"] = float(np.mean(idle)) if idle else None
    if held is None:
        return out
    units = defaultdict(Counter)
    for a in acts:
        if a["need"] >= held and a.get("case") is not None and a.get("pattern") is not None:
            units[(a["pattern"], RIGHT[a["pattern"] % 6])][a["case"]] += 1
    now = {(kind, label): value for kind, label, _, value, *_ in row["trace"] if str(kind).startswith("now ")}
    slopes, ends = defaultdict(list), defaultdict(list)
    for (pattern, right), seen in units.items():
        if sum(seen.values()) < 4:
            continue
        line = sorted((n, v) for (kind, n), v in now.items() if kind == f"now {seen.most_common(1)[0][0]} {right}" and n >= held)
        if len(line) > 2:
            slopes[STEP[right]].append(float(np.polyfit(*zip(*line), 1)[0]))
            ends[STEP[right]].append(line[-1][1])
    out["slope"] = {k: float(np.mean(v)) for k, v in slopes.items()}
    out["end"] = {k: float(np.mean(v)) for k, v in ends.items()}
    paid = defaultdict(list)
    for a in acts:
        if a["need"] >= held and a.get("better") is not None and a.get("pattern") is not None and a["aim"] == RIGHT[a["pattern"] % 6]:
            paid[STEP[a["aim"]]].append(a["better"])
    out["paid"] = {k: float(np.mean(v)) for k, v in paid.items()}
    return out


for name in sys.argv[1:]:
    for condition, rows in json.load(open(name, encoding="utf8"))["rows"].items():
        lives = [life(r) for r in rows]
        print(f"== {condition}, {len(lives)} lives")
        for l in lives:
            print(f"   seed {l['seed']}: first met {l['first']}, holds from {l['held']}, at the end {'yes' if l['kept'] else 'no'}, needs not so after {l['slips']}, idle acts {l['idle'] if l['idle'] is None else round(l['idle'], 2)} Hz, "
                  f"slopes {({k: round(v, 3) for k, v in l.get('slope', {}).items()})}, wants at the end {({k: round(v, 1) for k, v in l.get('end', {}).items()})}")
        have = [l for l in lives if l.get("slope")]
        for group, steps in (("walks", ("go", "back")), ("short acts", ("take", "use")), *((s, (s,)) for s in STEP.values())):
            v = [float(np.mean([l["slope"][s] for s in steps if s in l["slope"]])) for l in have if any(s in l["slope"] for s in steps)]
            p = [float(np.mean([l["paid"][s] for s in steps if s in l["paid"]])) for l in have if any(s in l["paid"] for s in steps)]
            print(f"   {group:10s} slope {fine(v, 3)} mV a need, better after it {fine(p, 1)} Hz")
        print(f"   after an act that leaves the senses as they were: better {fine([l['idle'] for l in lives if l['idle'] is not None])} Hz")
