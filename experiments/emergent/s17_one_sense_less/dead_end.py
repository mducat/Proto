"""S17: the dead end (at the store empty-handed) along the life, and what each unit wants there.     dead_end.py [--needs 96] ROWS.json ...

First table, any condition with two useless senses: by period of the life, the choices a need, those made at the dead end, what is chosen there (`go` is the way out), the needs lost and where most of their choices were made.
Second table, for lives whose weights were kept along the way (`WEIGH=8`): the wants of the units that stand for the dead end, unit by unit: the full pattern's, then each pool that misses one sense,
averaged over the patterns met there in the period before, each by its number of choices. A pool that says `use` there and five units that have nothing left to say against it: the cost of S17's first lives."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

PLACES = ("nowhere", "at the thing", "the dead end", "nowhere, laden", "at the thing, laden", "at the store, laden")
WANTS = ("go", "take", "back", "use")
PERIODS = ((0, 8), (8, 16), (16, 24), (24, 32), (32, 48), (48, 64), (64, 96), (96, 144), (144, 192))
POOLS = ("all", 0, 1, 2, 3, 4)
MISSED = ("full pattern", "no thing's place", "no store", "no hand", "no which thing", "no side")


def read(row, n):
    """One life, its first n needs: choices [need, want, pattern, {pool: unit}], needs met, weights kept {after need: {(pool, unit, want): mV}} (the step's own synapses as the pool "step")."""
    acts, met, kept = [], {}, defaultdict(dict)
    for kind, label, _, got, *_ in row["trace"]:
        p = kind.split()
        if kind == "choice":
            acts.append([int(str(label).split()[0]), got, None, {}])
        elif kind == "pattern" and acts:
            acts[-1][2] = got
        elif p[0] == "case" and acts:
            acts[-1][3]["all" if len(p) == 1 else int(p[1])] = got
        elif kind == "met":
            met[int(label)] = bool(got)
        elif p[0] == "now" and p[1] != "v" and p[2] != "v" and int(label) <= n:
            pool, unit, want = ("all", *p[1:]) if len(p) == 3 else ("step", *p[2:]) if p[1] == "s" else p[2:]
            kept[int(label)][pool if pool in ("all", "step") else int(pool), int(unit), int(want)] = got
    return [a for a in acts if a[0] < n and a[2] is not None], {k: v for k, v in met.items() if k < n}, kept


def by_period(lives, n):
    for lo, hi in PERIODS:
        if lo >= n:
            break
        many, dead, lost, wants, where = [], [], [], Counter(), Counter()
        for acts, met, _ in lives:
            mine = [a for a in acts if lo <= a[0] < hi]
            there = [a for a in mine if a[2] % 6 == 2]
            many.append(len(mine) / (hi - lo))
            dead.append(len(there) / (hi - lo))
            wants.update(WANTS[a[1]] for a in there)
            gone = [k for k in range(lo, hi) if k in met and not met[k]]
            lost.append(len(gone))
            for k in gone:
                spent = Counter(PLACES[a[2] % 6] for a in mine if a[0] == k)
                where[spent.most_common(1)[0][0] if spent else "?"] += 1
        t = sum(wants.values()) or 1
        print(f"   needs {lo:3d} to {hi - 1:3d}: {np.mean(many):5.1f} choices a need, {np.mean(dead):5.1f} at the dead end ("
              + ", ".join(f"{w} {wants[w] / t:.2f}" for w in WANTS) + f"); {np.mean(lost):4.1f} needs lost a life" + (f", spent at {dict(where)}" if where else ""))


def by_unit(lives, n):
    table = defaultdict(lambda: defaultdict(list))
    for acts, _, kept in lives:
        units = defaultdict(Counter)                     # the unit of each pool that most often stood for a pattern
        for _, _, pattern, held in acts:
            for pool, unit in held.items():
                if unit is not None:
                    units[pattern, pool][unit] += 1
        before = 0
        for t in sorted(kept):
            there = Counter(a[2] for a in acts if before <= a[0] < t and a[2] % 6 == 2)
            before = t
            for pattern, times in there.items():
                for pool in (*POOLS, "step"):
                    known = units[pattern, "all" if pool == "step" else pool]
                    if not known:
                        continue
                    x = [kept[t].get((pool, known.most_common(1)[0][0], w)) for w in range(4)]
                    if None not in x:
                        table[t][pool].append((times, *x))
    if not table:
        return
    print("   what each unit wants there, `use` less `go`, mV (its `use`); then the sums:")
    print("   after | " + " | ".join(f"{m:>16s}" for m in MISSED) + " | go    take  back  use | the step's own")
    for t in sorted(table):
        cells, total, own = [], np.zeros(4), ""
        for pool in (*POOLS, "step"):
            if table[t][pool]:
                x = np.array(table[t][pool], float)
                m = np.average(x[:, 1:], axis=0, weights=x[:, 0])
                total += m
                if pool == "step":
                    own = " ".join(f"{v:.2f}" for v in m)
                else:
                    cells.append(f"{m[3] - m[0]:+.2f} ({m[3]:.2f})".rjust(16))
        print(f"   {t:5d} | " + " | ".join(cells) + " | " + "  ".join(f"{v:.2f}" for v in total) + f" | {own}")


if __name__ == "__main__":
    args = sys.argv[1:]
    N = int(args.pop(args.index("--needs") + 1)) if "--needs" in args else 96
    cells = defaultdict(list)
    for f in (a for a in args if a != "--needs"):
        for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
            cells[condition] += rows
    for condition, rows in cells.items():
        lives = [read(r, N) for r in rows]
        print(f"== {condition}, {len(rows)} lives (seeds {sorted(r['seed'] for r in rows)}), the first {N} needs")
        by_period(lives, N)
        by_unit(lives, N)
