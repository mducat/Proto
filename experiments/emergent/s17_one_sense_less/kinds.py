"""S17: what a life's choices were, by what the body feels of them.     kinds.py [--needs 96] ROWS.json ...

The right act; an act with nothing felt (`take` or `use` where there is nothing to take or open); an act that is felt and useless (going elsewhere, or where the body already stands: it arrives, and the side is drawn again).
Per life of each condition: the choices of each kind; by place, the wrong choices, and how many of them are the act that is right next door, one sense apart and nearer to the reward (learned first there, it is what the pool that misses that sense teaches); the situations held over the second half (`bars.py`: one wrong want in 90 % of the choices, 4 at the least) by the act they are held on; how often a useless act is tried at one pattern over the life;
and, with the fixed step ("fee"), what one try with nothing felt took from the step's synapses (those not yet emptied), against an act that was felt."""
import json
import sys
from collections import Counter, defaultdict

import numpy as np

RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}
PLACES = ("nowhere", "at the thing", "the dead end", "nowhere, laden", "at the thing, laden", "at the store, laden")
WANTS = ("go", "take", "back", "use")
KINDS = ("right", "nothing felt", "felt, useless")
NEXT_DOOR = {0: 1, 1: 2, 2: 3, 3: 3}       # nowhere, less the thing's place: `take`; at the thing, less the hand: `back`; the dead end, less the hand: `use`; nowhere laden, less the store: `use`
err = lambda v, d=0: f"{np.mean(v):.{d}f}" + (f" ± {np.std(v, ddof=1) / len(v) ** .5:.{d}f}" if len(v) > 1 else "")


def kind(place, want):
    if want == RIGHT[place]:
        return "right"
    return "felt, useless" if want in (0, 2) else "nothing felt"


def read(row, n):
    """Its choices [need, want, pattern, the full pattern's unit] and what is left of the step's synapses {(unit, want): mV}."""
    acts, left = [], {}
    for name, label, _, got, *_ in row["trace"]:
        p = name.split()
        if name == "choice":
            acts.append([int(label.split()[0]), got, None, None])
        elif name == "pattern" and acts:
            acts[-1][2] = got
        elif name == "case" and acts:
            acts[-1][3] = got
        elif p[0] == "s" and len(p) == 3:
            left[int(p[1]), int(p[2])] = got
    return [a for a in acts if a[2] is not None], left


if __name__ == "__main__":
    args = sys.argv[1:]
    N = int(args.pop(args.index("--needs") + 1)) if "--needs" in args else 96
    cells = defaultdict(list)
    for f in (a for a in args if a != "--needs"):
        for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
            cells[condition] += rows
    for condition, rows in cells.items():
        many, held, tries, small, none = defaultdict(list), Counter(), defaultdict(list), [], []
        wrong = [[Counter() for _ in rows] for _ in PLACES]
        for life, r in enumerate(rows):
            acts, left = read(r, N)
            mine = [a for a in acts if a[0] < N]
            last = max(a[0] for a in mine) + 1
            count = Counter(kind(a[2] % 6, a[1]) for a in mine)
            for _, want, pattern, _ in mine:
                if want != RIGHT[pattern % 6]:
                    wrong[pattern % 6][life][want] += 1
            for k in KINDS:
                many[k].append(count[k])
            late, by = defaultdict(list), Counter((a[2], a[1]) for a in mine)
            for need, want, pattern, _ in mine:
                if need >= last // 2:
                    late[pattern].append(want)
            for pattern, wants in late.items():
                for w in set(wants):
                    if len(wants) >= 4 and wants.count(w) >= .9 * len(wants) and w != RIGHT[pattern % 6]:
                        held[f"{PLACES[pattern % 6]}: {WANTS[w]} ({kind(pattern % 6, w)})"] += 1
            for pattern in {p for p, _ in by}:
                for w in range(4):
                    if w != RIGHT[pattern % 6]:
                        tries[pattern % 6, w].append(by[pattern, w])
            if left:
                room = max(left.values())
                nothing = Counter((a[3], a[1]) for a in acts if a[3] is not None and kind(a[2] % 6, a[1]) == "nothing felt")
                other = Counter((a[3], a[1]) for a in acts if a[3] is not None and kind(a[2] % 6, a[1]) != "nothing felt")
                small += [(room - left[q]) / m for q, m in nothing.items() if room - left[q] < .8 * room]
                none += [(room - left[q]) / m for q, m in other.items() if q not in nothing]
        print(f"== {condition}, {len(rows)} lives (seeds {sorted(r['seed'] for r in rows)}), the first {N} needs")
        print("   choices a life: " + "; ".join(f"{k} {err(many[k])}" for k in KINDS))
        print("   wrong choices a life, by place:")
        for p, lives in enumerate(wrong):
            total = [sum(c.values()) for c in lives]
            print(f"      {PLACES[p]:20s} {err(total):>12s}" + (f"; of them `{WANTS[NEXT_DOOR[p]]}`, right next door, {err([c[NEXT_DOOR[p]] / n for c, n in zip(lives, total) if n] or [0], 2)}" if p in NEXT_DOOR else ""))
        print(f"   held over the second half, in all {sum(held.values())}: " + "; ".join(f"{k} {m}" for k, m in held.most_common()))
        print("   tries of a useless act at one pattern, mean (most): " + "; ".join(f"{PLACES[p]} {WANTS[w]} {np.mean(v):.0f} ({max(v)})" for (p, w), v in sorted(tries.items()) if max(v) > 9))
        if small:
            print(f"   the step: a try with nothing felt takes {err(small, 3)} mV ({len(small)} synapse sets not yet emptied); an act that was felt {np.mean(none):.4f} (the most {max(none):.3f}, {len(none)} sets)")
