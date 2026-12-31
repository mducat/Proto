"""S17: the dead end (at the store empty-handed) along the life, and what each unit wants there.     dead_end.py [--needs 96] ROWS.json ...

First table, any condition with two useless senses: by period of the life, the choices a need, those made at the dead end, what is chosen there (`go` is the way out), the needs lost and where most of their choices were made.
Second table, for lives whose weights were kept along the way (`WEIGH=8`): the wants of the units that stand for the dead end, unit by unit: the full pattern's, then each pool that misses one sense,
averaged over the patterns met there in the period before, each by its number of choices. A pool that says `use` there and five units that have nothing left to say against it: the cost of S17's first lives.
Third table: a visit to the dead end (a run of choices there in one need): how many, how many choices each takes, the share left before the need is lost, and what the signal pays on leaving.
Last table: how pay goes back from the reward. Of the right acts made at each place, the share that is paid, itself (`better` over 5 Hz, or the reward) or through the act after it, whose pay reaches it too (S13)."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

PLACES = ("nowhere", "at the thing", "the dead end", "nowhere, laden", "at the thing, laden", "at the store, laden")
WANTS = ("go", "take", "back", "use")
RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
PERIODS = ((0, 8), (8, 16), (16, 24), (24, 32), (32, 48), (48, 64), (64, 96), (96, 144), (144, 192))
POOLS = ("all", 0, 1, 2, 3, 4)
MISSED = ("full pattern", "no thing's place", "no store", "no hand", "no which thing", "no side")


def read(row, n):
    """One life, its first n needs: choices [need, want, pattern, {pool: unit}, `better` after it in Hz], needs met, weights kept {after need: {(pool, unit, want): mV}} (the step's own synapses as the pool "step")."""
    acts, met, kept = [], {}, defaultdict(dict)
    for kind, label, _, got, *_ in row["trace"]:
        p = kind.split()
        if kind == "choice":
            acts.append([int(str(label).split()[0]), got, None, {}, 0.0])
        elif kind == "pattern" and acts:
            acts[-1][2] = got
        elif p[0] == "case" and acts:
            acts[-1][3]["all" if len(p) == 1 else int(p[1])] = got
        elif kind == "rise act" and acts:
            acts[-1][4] = got or 0.0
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
        for _, _, pattern, held, _ in acts:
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


def by_visit(lives, n):
    for lo in range(0, n, 16):
        sizes, left, paid = [], [], []
        for acts, _, _ in lives:
            runs = []
            for a in acts:
                if runs and (runs[-1][0][0], runs[-1][0][2] % 6) == (a[0], a[2] % 6):
                    runs[-1].append(a)
                else:
                    runs.append([a])
            mine = [(r, i + 1 < len(runs) and runs[i + 1][0][0] == r[0][0]) for i, r in enumerate(runs) if lo <= r[0][0] < lo + 16 and r[0][2] % 6 == 2]
            if mine:
                sizes.append(np.mean([len(r) for r, _ in mine]))
            left += [out for _, out in mine]
            paid += [r[-1][4] for r, out in mine if out]
        if left:
            spread = f" ± {np.std(sizes, ddof=1) / len(sizes) ** .5:.1f}" if len(sizes) > 1 else ""
            print(f"   needs {lo:3d} to {min(lo + 16, n) - 1:3d}: {len(left)} visits in {len(sizes)} lives, {np.mean(sizes):.1f}{spread} choices each; {np.mean(left):.2f} left before the need is lost"
                  + (f", `better` on leaving {np.mean(paid):.1f} Hz" if paid else ""))


def wave(lives, n):
    print("   the right acts that are paid, themselves or through the act after, by 16 needs (over the lives that made some):")
    for place in (5, 4, 1, 0, 2):                        # from the reward backwards
        cells = []
        for lo in range(0, n, 16):
            shares = []
            for acts, met, _ in lives:
                ends = [i + 1 == len(acts) or acts[i + 1][0] != a[0] for i, a in enumerate(acts)]
                paid = [a[4] > 5 or (ends[i] and met.get(a[0], False)) for i, a in enumerate(acts)]
                mine = [paid[i] or (not ends[i] and paid[i + 1]) for i, a in enumerate(acts) if lo <= a[0] < lo + 16 and a[2] % 6 == place and a[1] == RIGHT[place]]
                if mine:
                    shares.append(np.mean(mine))
            cells.append((f"{np.mean(shares):.2f}" + (f" ± {np.std(shares, ddof=1) / len(shares) ** .5:.2f}" if len(shares) > 1 else "")) if shares else "-")
        print(f"      {PLACES[place]:20s} {WANTS[RIGHT[place]]:5s}" + "".join(f"{c:>13s}" for c in cells))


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
        by_visit(lives, N)
        wave(lives, N)
