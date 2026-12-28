"""Choices made while the unit (or the case) of another situation still answers, in the lives of `3_agent`.

    python stale.py ROWS.json [...]

Each unit's own pattern is the one it answers to in the most needs (in needs, not in choices: a unit once held at the store for 69 choices of one need): at the choices, or on the
way back with the thing (3), where no choice is due. A choice is `stale` when the unit
that answers has another own pattern than the senses then. With cases the right case is the one the senses give (`CASE`). For each: the need (from 1), the situation, the want
chosen and the right one, the unit and its own pattern, `better` after the act, the acts of the need. Then the four wants of those units at the end of the life."""
import json
import sys
from collections import Counter, defaultdict

WANT = ("go", "take", "back", "use")
CASE = {0: 0, 2: 0, 1: 1, 3: 2, 4: 2, 5: 3}      # the case S07 gives each pattern of the senses


def lives(path):
    for condition, rows in json.load(open(path, encoding="utf8"))["rows"].items():
        for row in rows:
            yield condition, row["seed"], row["trace"]


def choices(trace):
    made, now = [], None
    for kind, label, _, got, *_ in trace:
        if kind == "choice":
            need, case = map(int, label.split())
            now = dict(need=need + 1, case=case, want=got, unit=None, pattern=None, better=None)
            made.append(now)
        elif now and kind in ("case", "pattern", "rise act"):
            now[{"case": "unit", "pattern": "pattern", "rise act": "better"}[kind]] = got
    return made


def main(paths):
    total = Counter()
    for path in paths:
        for condition, seed, trace in lives(path):
            made = choices(trace)
            acts = Counter(a["need"] for a in made)
            met = {(a["unit"], a["pattern"], a["need"]) for a in made}
            for kind, label, _, got, *_ in trace:
                if kind == "way" and got is not None:
                    met.add((got, int(label.split()[1]), int(label.split()[0]) + 1))
            seen = defaultdict(Counter)
            for unit, pattern, _ in sorted(met, key=str):
                seen[unit][pattern] += 1
            own = {u: c.most_common(1)[0][0] for u, c in seen.items() if u is not None}
            stale = [a for a in made if a["unit"] is not None and (a["unit"] != CASE[a["pattern"]] if condition == "named" else own[a["unit"]] != a["pattern"])]
            none = sum(a["unit"] is None for a in made)
            total[condition, "lives"] += 1
            total[condition, "choices"] += len(made)
            total[condition, "stale"] += len(stale)
            total[condition, "lives with one"] += bool(stale)
            print(f"{condition} seed {seed}: {len(made)} choices, {len(stale)} stale, {none} with no unit; own pattern of each unit {own}")
            for a in stale:
                print(f"    need {a['need']:2d} ({acts[a['need']]} acts) senses {a['pattern']}, unit {a['unit']} of {own.get(a['unit'])}: "
                      f"{WANT[int(a['want'])] if a['want'] is not None else '-'}, right {WANT[a['case']]}, better {'-' if a['better'] is None else round(a['better'])}")
            for u in sorted({a["unit"] for a in stale}):
                wants = {w: [x[3] for x in trace if x[0] == f"w {u} {k}"][-1:] for k, w in enumerate(WANT)}
                print(f"    unit {u} at the end:", ", ".join(f"{w} {v[0]:.2f}" for w, v in wants.items() if v))
    for key, n in total.items():
        print(*key, n)


if __name__ == "__main__":
    main(sys.argv[1:])
