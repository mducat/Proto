"""`python redraw.py FILE_gpu.json ... [--parts 6]`: the useless acts of the rewarded lives of 2_distractors, by parts of the life (3 by default).

`again`: a `go` where the body already is, which only draws the side again; of these, those after which the pattern did change, and the rate of
`better` after them when it did and when it did not. `other`: every other act that is not the right one. Then, over all the lives of a file and the
last part of each: `better` after a change of side, by what the new pattern's unit is worth against the old one's (the weights read at the end)."""
import json
import sys

import numpy as np

args = sys.argv[1:]
parts = int(args.pop(args.index("--parts") + 1)) if "--parts" in args else 3
for f in [a for a in args if a != "--parts"]:
    by_worth = {"worth more": [], "worth the same (0.3)": [], "worth less": []}
    for r in json.load(open(f, encoding="utf8"))["rows"]["recruited"]:
        worth = {int(x[0][2:]): x[3] for x in r["trace"] if x[0].startswith("v ")}
        acts, now = [], None                      # need, situation, want, pattern, `better` after
        for kind, label, _, got, *_ in r["trace"]:
            if kind == "choice":
                now = [*map(int, label.split()), got, None, None, None]
                acts.append(now)
            elif kind == "pattern" and now:
                now[3] = got
            elif kind == "rise act" and now:
                now[4] = got
            elif kind == "case" and now:
                now[5] = got
        needs = max(a[0] for a in acts) + 1
        for k in range(parts):
            again, other = [], []
            for a, after in zip(acts, acts[1:] + [None]):
                n, case, want, pattern, better, unit = a
                if not needs * k / parts <= n < needs * (k + 1) / parts or want == case:
                    continue
                changed = after is not None and after[0] == n and after[3] != pattern
                (again if (case, want) in ((1, 0), (3, 2)) else other).append((better or 0, changed))
                if k == parts - 1 and changed and (case, want) in ((1, 0), (3, 2)) and unit is not None and after[5] is not None:
                    more = worth[after[5]] - worth[unit]
                    by_worth["worth more" if more > .3 else "worth less" if more < -.3 else "worth the same (0.3)"].append(better or 0)
            hz = lambda which: "%.0f" % np.mean([b for b, c in again if c == which]) if any(c == which for _, c in again) else "-"
            print(f"{f[-34:-9]} seed {r['seed']} part {k + 1} of {parts}: again {len(again)}, changed {sum(c for _, c in again)}, better {hz(True)} Hz if so, {hz(False)} if not | other {len(other)}, "
                  f"better {np.mean([b for b, _ in other] or [0]):.0f} Hz")
    for name, got in by_worth.items():
        if len(got) > 1:
            print(f"  the new side {name}: {len(got)} acts, better {np.mean(got):.0f} ± {np.std(got, ddof=1) / len(got) ** .5:.0f} Hz")
