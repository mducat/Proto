"""S19's bars, read from the rows of its lives, and what goes with no bar (docs/experiments/emergent/s19_listening_again.md).

    python bars.py ROWS.json [...]          every condition found in the files; a life is read from its trace, not from the run's own measures"""
import json
import sys

import numpy as np

KEEN = 3.0                                           # mV: a demand under a third of what it starts at drives nothing
USEFUL, LIGHT = (0, 1, 2, 4), 4                      # at the thing, at the store, in hand, the light; the other one is which thing is wanted
GO, TAKE, BACK, USE = range(4)


def life(row, turn):
    """One life, need by need: met, acts, acts too many, the senses asked for, the first act, `use` with the light on the wrong side; and the demands written before the change."""
    of = lambda kind: [x for x in row["trace"] if x[0] == kind]
    met, acts = [bool(x[3]) for x in of("met")], [int(x[3]) for x in of("acts")]
    needs = len(met)
    extra, vain, first = [0] * needs, [0] * needs, [None] * needs
    for c, p in zip(of("choice"), of("pattern")):
        n, case = (int(v) for v in c[1].split())
        if n >= needs:
            continue
        right = BACK if case == 3 and n >= turn and int(p[3]) // 18 == 1 else case
        extra[n] += c[3] != right
        vain[n] += c[3] == USE and case == 3 and right == BACK
        first[n] = c[3] if first[n] is None else first[n]
    hears, early = [set() for _ in range(needs + 1)], 0
    for x in row["trace"]:
        word, *rest = x[0].split()
        if word in ("hears", "again") and len(rest) == 2 and x[3] > KEEN:
            hears[int(x[1])].add(int(rest[1]))
            early += word == "again" and int(x[1]) <= turn
    units = len({x[3] for x in of("case") if x[3] is not None})
    return dict(seed=row["seed"], met=met, acts=acts, extra=extra, vain=vain, first=first, hears=hears[1:], early=early, units=units, finds=any(hears))


def six(lf, start, stop):
    return next((i - start + 1 for i in range(start, stop - 5) if all(lf["met"][i:i + 6]) and sum(lf["extra"][i:i + 6]) <= 3), None)


def heard_from(lf, turn):
    """The need after the change from which the light is heard for good."""
    last = lf["hears"][turn:]
    return next((i + 1 for i in range(len(last)) if all(LIGHT in h for h in last[i:])), None)


def e(values, digits=1):
    v = np.array([x for x in values if x is not None], float)
    return "none" if not len(v) else f"{v.mean():.{digits}f}" + (f" ± {v.std(ddof=1) / len(v) ** .5:.{digits}f}" if len(v) > 1 else "")


def show(name, lives, turn):
    needs = len(lives[0]["met"])
    print(f"\n{name}: seeds {', '.join(str(lf['seed']) for lf in lives)}; {needs} needs, the change after {turn}")
    firsts, lates = [six(lf, 0, turn) for lf in lives], [six(lf, turn, needs) for lf in lives]
    print(f"  before the change: six in a row from need {firsts}, {e(firsts)}; needs met {[sum(lf['met'][:turn]) for lf in lives]}; acts {e([sum(lf['acts'][:turn]) for lf in lives], 0)}")
    if lives[0]["finds"]:
        print(f"  1. demands written again before the change: {[lf['early'] for lf in lives]}")
        back = [heard_from(lf, turn) for lf in lives]
        print(f"  2. the light heard for good, from the need after it: {back}, {e(back)}")
        print(f"  3. heard at the end, the four that matter and not the thing wanted: {[lf['hears'][-1] == set(USEFUL) for lf in lives]} {[sorted(lf['hears'][-1]) for lf in lives]}")
    late, soon = [np.mean(lf["extra"][-24:]) for lf in lives], [np.mean(lf["extra"][turn:turn + 24]) for lf in lives]
    print(f"  4. acts too many a need: 24 needs after it {e(soon)}; the last 24 {[round(float(x), 1) for x in late]}, {e(late)}")
    after = [sum(lf["met"][turn:]) for lf in lives]
    print(f"  5. needs met since: {after}, {e(after)} of {needs - turn}")
    print(f"  six in a row again, from the need after it: {lates}, {e(lates)}; `use` with the light on the wrong side {e([sum(lf['vain']) for lf in lives], 0)}, the most in one need {[max(lf['vain']) for lf in lives]}")
    share = lambda a, b: e([np.mean([f == GO for f in lf["first"][a:b]]) for lf in lives], 2)
    print(f"  the first act of a need is `go`: the 12 needs before {share(turn - 12, turn)}; the 4th to 9th after {share(turn + 3, turn + 9)}; the last 12 {share(needs - 12, needs)}")
    print(f"  units {[lf['units'] for lf in lives]}; acts {[sum(lf['acts']) for lf in lives]}, {e([sum(lf['acts']) for lf in lives], 0)}")
    return dict(met=after, late=late, acts=[sum(lf["acts"]) for lf in lives])


if __name__ == "__main__":
    turn, files = 48, []
    for a in sys.argv[1:]:
        if a.startswith("turn="):
            turn = int(a[5:])
        else:
            files.append(a)
    cells = {}
    for path in files:
        for name, rows in json.load(open(path))["rows"].items():
            cells.setdefault(name, {}).update({r["seed"]: life(r, turn) for r in rows})
    for name, by_seed in cells.items():
        show(name, [by_seed[s] for s in sorted(by_seed)], turn)
    for one, other in (("again", "deaf"), ("again", "every sense"), ("again sure", "deaf sure")):
        both = sorted(set(cells.get(one, {})) & set(cells.get(other, {})))
        if len(both) > 1:
            of = lambda f: [f(cells[one][s]) - f(cells[other][s]) for s in both]
            after = of(lambda lf: sum(lf["met"][turn:]))
            print(f"\n{one} less {other}, seed by seed ({len(both)}): needs met since the change {e(after)} {after}; acts too many a need, the last 24 {e(of(lambda lf: np.mean(lf['extra'][-24:])))}; "
                  f"acts {e(of(lambda lf: sum(lf['acts'])))}")
