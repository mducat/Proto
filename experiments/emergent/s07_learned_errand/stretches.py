"""The signal read by stretches of six needs, counted from the need where the order comes to hold (`after`: six needs in a row met in 4.5 acts or fewer on average).

    python stretches.py FILE_gpu.json ...     per condition: `better` (Hz, 300 ms) after `go`, `take` and `back` when they are the step forward, mean over the lives ± standard error;
                                              then, from six needs after the order holds, every wrong act: life, need, situation, want, `better`

A mean over the life mixes when the order comes with how high the signal then goes (margin.py). The situation is the world's, from the choice's label."""
import json
import sys

import numpy as np

STEP = 6


def life(trace):
    """(need, situation, want, `better`) of each act that did not meet the need, and the need from which the order holds."""
    acts = [x[3] for x in trace if x[0] == "acts"]
    met = [x[3] for x in trace if x[0] == "met"]
    after = next((i for i in range(len(acts) - STEP + 1) if all(met[i:i + STEP]) and np.mean(acts[i:i + STEP]) <= 4.5), None)
    out, now = [], None
    for kind, label, _, got, *_ in trace:
        if kind == "choice":
            now = (*map(int, label.split()), int(got))
        elif kind == "rise act" and now:
            out.append((*now, got or 0))
            now = None
    return out, after, len(acts)


def mean(per):
    return "%3.0f ± %-2.0f" % (np.mean(per), np.std(per, ddof=1) / len(per) ** .5) if len(per) > 1 else "%3.0f     " % per[0] if per else "   -    "


for f in sys.argv[1:]:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        lives = [(r["seed"], *life(r["trace"])) for r in rows]
        held = [v for v in lives if v[2] is not None]
        print(f"{f.split('/')[-1]} {condition}: the order comes to hold in {len(held)} lives of {len(lives)}" + (f", from need {', '.join(str(v[2] + 1) for v in held)}" if held else ""))
        for a in range(-STEP, max((v[3] - v[2] for v in held), default=0), STEP):
            cells = []
            for s in range(3):
                per = [[b for n, case, want, b in acts if case == want == s and a <= n - after < a + STEP] for _, acts, after, _ in held]
                cells.append(mean([np.mean(p) for p in per if p]))
            print(f"    needs {a:+3d} to {a + STEP - 1:+3d}   go {cells[0]}  take {cells[1]}  back {cells[2]}")
        late = [(seed, n + 1, case, want, round(b)) for seed, acts, after, _ in held for n, case, want, b in acts if case != want and n - after >= STEP]
        print(f"    wrong acts from +{STEP}: {len(late)}" + (f", `better` at most {max(x[4] for x in late)} Hz, over 50 Hz after {sum(x[4] > 50 for x in late)}; (life, need, situation, want, Hz) {late[:8]}" if late else ""))
