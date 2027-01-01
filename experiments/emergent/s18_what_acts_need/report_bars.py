"""The report's bars (written before its lives): report_bars.py A=ROWS.json[,ROWS.json]:CONDITION B=... C=... D=... E=... F=... G=...   (the cells of the page's table; those left out are skipped)

Six needs in a row, all met in 4.5 acts or fewer on average; a sense is asked for while one act's demand on it is over 3 mV; a unit is in use if it answers at a choice of the last 24 needs. Needs count from 1. Means over the lives with their standard errors."""
import json
import sys
from collections import defaultdict

import numpy as np

ACTS = ("go", "take", "back", "use")
err = lambda v, d=1: "-" if not len(v) else f"{np.mean(v):.{d}f}" + (f" ± {np.std(v, ddof=1) / len(v) ** .5:.{d}f}" if len(v) > 1 else "")


def life(row) -> dict:
    """What one life gives: its first six in a row and whether its last six are, its acts and needs met, the senses asked for along it, its highest want, the `back` made at the store laden."""
    acts, met, asks, wants, seen, laden = {}, {}, defaultdict(dict), [], {}, 0
    for kind, label, _, got, *_ in row["trace"]:
        word = kind.split()
        if kind == "acts":
            acts[int(label)] = got
        elif kind == "met":
            met[int(label)] = bool(got)
        elif kind == "choice":
            act = got
        elif kind == "pattern" and got is not None:
            laden += act == 2 and got % 6 == 5
        elif kind == "case" and got is not None:
            seen[got] = int(str(label).split()[0])
        elif word[0] == "hears":
            asks[int(label)][int(word[1]), int(word[2])] = got
        elif word[0] == "w" and len(word) == 3:
            wants.append(got)
    n = len(acts)
    good = [i + 1 for i in range(n - 5) if all(met[j] for j in range(i, i + 6)) and np.mean([acts[j] for j in range(i, i + 6)]) <= 4.5]
    asked = {m: {q for (_, q), w in a.items() if w > 3} for m, a in asks.items()}          # after m needs
    out = dict(seed=row["seed"], needs=n, six=good[0] if good else None, order=bool(good) and good[-1] == n - 5, acts=sum(acts.values()), met=sum(met.values()), want=max(wants, default=None), ritual=laden / n,
               units=len(seen), use=sum(k >= n - 24 for k in seen.values()))
    if asked:
        last = asked[max(asked)]
        out |= dict(useless={q for q in last if q > 2}, needed=len([q for q in last if q < 3]),
                    gone=None if any(q > 2 for q in last) else max([m for m in asked if any(q > 2 for q in asked[m])], default=-1) + 1)
    return out


def main(args):
    cells = {}
    for arg in args:
        name, rest = arg.split("=", 1)
        files, condition = rest.rsplit(":", 1)
        cells[name] = sorted((life(r) for f in files.split(",") for r in json.load(open(f, encoding="utf8"))["rows"][condition]), key=lambda x: x["seed"])
        c = cells[name]
        of = lambda k: [x[k] for x in c]
        print(f"{name}  {condition}: {len(c)} lives (seeds {of('seed')}), {c[0]['needs']} needs")
        print(f"   six in a row from need {of('six')}: {err([s for s in of('six') if s])};  the order at the end {sum(of('order'))};  acts {err(of('acts'), 0)};  needs met {err(of('met'))};  highest want {max(w for w in of('want') if w is not None):.2f} mV")
        print(f"   `back` at the store laden, a need {err(of('ritual'), 2)}: {[round(x, 2) for x in of('ritual')]}")
        print(f"   units found {err(of('units'))};  in use over the last 24 needs {err(of('use'))}: {of('use')}")
        if "gone" in c[0]:
            print(f"   no useless sense asked for from need {of('gone')}: {err([g for g in of('gone') if g is not None])};  one still asked for at the end: {sum(bool(u) for u in of('useless'))};  the three needed still: {sum(n == 3 for n in of('needed'))}")

    has = lambda *names: all(n in cells for n in names)
    by48 = lambda name: sum(x["six"] is not None and x["six"] <= 48 for x in cells[name])
    say = lambda k, ok, text: print(f"{k}. {'PASSES' if ok else 'MISSES'}  {text}")
    print()
    if has("A", "B"):
        say(1, by48("A") >= 10 and by48("B") <= 3, f"six in a row by need 48: A {by48('A')} of {len(cells['A'])} (10), B {by48('B')} of {len(cells['B'])} (3 at most)")
        a, b = ({x["seed"]: x["acts"] for x in cells[n]} for n in "AB")
        d = np.array([a[s] - b[s] for s in a if s in b], float)
        say(2, d.mean() < -2 * d.std(ddof=1) / len(d) ** .5, f"acts of A less B's, seed by seed: {err(d, 0)}")
    if has("A"):
        free, whole = sum(not x["useless"] for x in cells["A"]), sum(x["needed"] == 3 for x in cells["A"])
        say(3, free >= 11 and whole == len(cells["A"]), f"A at the end: no useless sense asked for in {free} (11), the three needed heard in {whole} (all)")
    if has("C", "D"):
        c, d = (sum(bool(x["useless"]) for x in cells[n]) for n in "CD")
        say(4, c <= 1 and d >= 2, f"a useless sense still asked for after the coincidence: C {c} (1 at most), D {d} (2 at least)")
    if has("E"):
        six, want, free = sum(x["six"] is not None for x in cells["E"]), max(x["want"] for x in cells["E"]), sum(not x["useless"] for x in cells["E"])
        say(5, six == 0 and want <= 2.5 and free >= 10, f"without reward: six in a row in {six} (0), the highest want {want:.2f} mV (2.5), no useless sense asked for in {free} (10)")
    if has("F", "A"):
        f, a = {x["seed"]: x["six"] for x in cells["F"]}, {x["seed"]: x["six"] for x in cells["A"]}
        both = [(f[s], a[s]) for s in f if f[s] and a.get(s)]
        late = np.array([x - y for x, y in both], float)
        say(6, by48("F") >= 5 and late.mean() <= 6, f"four sides: six in a row by need 48 in {by48('F')} (5 of 6), held first {err(late)} needs later than in A on the same seeds (6 at most)")
    if has("A", "B", "F"):
        four, all_heard = {n: sum(x["use"] == 4 for x in cells[n]) for n in "AF"}, np.mean([x["use"] for x in cells["B"]])
        say(7, four["A"] >= 11 and four["F"] >= 5 and all_heard >= 20, f"four units in use over the last 24 needs: A {four['A']} (11), F {four['F']} (5 of 6); B {all_heard:.1f} of them (20 or more)")
    if has("G"):
        g = {x["seed"]: x["six"] for x in cells["G"]}
        for n in (m for m in "AF" if m in cells):
            late = np.array([x["six"] - g[x["seed"]] for x in cells[n] if x["six"] and g.get(x["seed"])], float)
            print(f"   the price of the useless senses in {n}: held {err(late)} needs later than with none, on {len(late)} seeds")


if __name__ == "__main__":
    main(sys.argv[1:])
