"""What a life with no reward writes (`1_bench`, `flat unpaid`, with `WEIGH`): its wants, its worths, what `better` fires after an act.

    python unpaid.py ROWS.json"""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

fine = lambda v: f"{np.nanmean(v):.2f} ± {np.nanstd(v, ddof=1) / len(v) ** .5:.2f}"

if __name__ == "__main__":
    for condition, rows in json.load(open(sys.argv[1], encoding="utf8"))["rows"].items():
        ends, highest, changing, idle, over, wants = [], [], [], [], 0, []
        print(f"== {condition}")
        for r in rows:
            best, now, top, acts = defaultdict(float), {}, 0, []
            for kind, label, _, value, *_ in r["trace"]:
                kind = str(kind)
                if kind.startswith("now v "):
                    now[kind], top = value, max(top, value)
                elif kind.startswith("now "):
                    best[kind[4:]] = max(best[kind[4:]], value)
                elif kind == "choice":
                    acts.append([int(label.split()[0]), None, None])
                elif kind == "pattern" and acts:
                    acts[-1][1] = value
                elif kind == "rise act" and acts:
                    acts[-1][2] = value
            pairs = [(a, b) for a, b in zip(acts, acts[1:]) if a[0] == b[0] and a[2] is not None]
            changing.append(np.mean([a[2] for a, b in pairs if a[1] != b[1]] or [np.nan]))
            idle.append(np.mean([a[2] for a, b in pairs if a[1] == b[1]] or [np.nan]))
            ends.append(max(now.values()))
            highest.append(top)
            wants.append(max(best.values()))
            over += wants[-1] > 4
            count = Counter(a[0] for a in acts)
            met = [not q["failed"] for q in r["questions"] if q["kind"] == "met"]
            print(f"   seed {r['seed']}: wants over 4 mV " + (", ".join(f"{k}: {v:.1f}" for k, v in best.items() if v > 4) or "none") + f" (highest {wants[-1]:.1f}); highest worth {top:.2f}, at the end {ends[-1]:.2f}; acts of the needs met " + " ".join(str(count[i]) if m else "x" for i, m in enumerate(met)))
        print(f"   lives with a want over 4 mV: {over} of {len(rows)}; highest want {fine(wants)}; lives with a worth under 1.4 throughout: {sum(h < 1.4 for h in highest)}; highest worth at the end {fine(ends)}; better after an act that changes the senses {fine(changing)} Hz, after another {fine(idle)}")
