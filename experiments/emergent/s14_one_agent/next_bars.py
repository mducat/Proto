"""S14.2's lives read against the bars of its doc (docs/experiments/emergent/s14_one_agent.md, step 2), from kept rows. No run.

    python next_bars.py ROWS.json [--world S15D_or_S14A_ROWS.json@condition]

Bars N1 to N7, life by life, then the two faults S18's report met (2027-01-01):
  slips   a useless sense an act still asks for at the end, though it worked with two values of it or more (S18's seed 330: the rule failed).
          One it still asks for and never worked with a second value of is a belief left untried, not a slip.
  shared  a unit that choices were made on in two situations of the body, twice or more in each (S18's seed 325: one unit for two places)."""
import collections
import json
import statistics as st
import sys

KEEN, NEEDS, TO_OPEN = 3, 48, 3
WANTS = ["be at the thing", "hold it", "be at the store", "the store opened"]
SENSES = ["at the thing", "at the store", "a key in hand", "which thing is wanted", "the side"]
BODY = ["nowhere", "at the thing", "at the store"]


def ms(xs):
    xs = [x for x in xs if x is not None]
    return "-" if not xs else f"{st.mean(xs):.2f} ± {st.stdev(xs) / len(xs) ** 0.5:.2f} (n {len(xs)})" if len(xs) > 1 else f"{xs[0]:.2f} (n 1)"


def body(p):
    return BODY[int(p) % 3] + (", a key in hand" if p >= 3 else "")


def lives(path, condition):
    return {r["seed"]: r for r in json.load(open(path, encoding="utf-8"))["rows"][condition]}


def faults(row):
    by = collections.defaultdict(dict)
    for kind, label, _, got in (t[:4] for t in row["trace"]):
        by[kind][str(label)] = got
    met, role = ({int(n): g for n, g in by[k].items()} for k in ("met", "role"))
    last = {}
    for label in by["unit"]:
        n, a = map(int, label.split())
        last[n] = max(a, last.get(n, 0))
    worked = collections.defaultdict(set)                # (act, sense): the values it worked with
    came = {tuple(map(int, l.split()[:2])): (int(l.split()[2]), l.split()[3]) for l in by["act ms"]}
    for label, side in by["side"].items():
        n, a = map(int, label.split())
        if met.get(n) and a == last[n]:
            want = TO_OPEN
        elif (n, a) in came and came[n, a][1] == "came" and came[n, a][0] != TO_OPEN:   # (a key refused is felt and is no success)
            want = came[n, a][0]
        else:
            continue
        worked[want, 4].add(side)
        worked[want, 3].add(role.get(n))
    end = max((int(l) for k in by if k.startswith("hears ") for l in by[k]), default=None)
    slips, untried = [], []
    for k in range(4):
        for q in (3, 4):
            if end is not None and by[f"hears {k} {q}"].get(str(end), 0) > KEEN:
                (slips if len(worked[k, q]) > 1 else untried).append(f"`{WANTS[k]}` asks for {SENSES[q]}")
    stood = collections.defaultdict(collections.Counter)
    for label, p in by["pattern"].items():
        if by["unit"].get(label, -1) >= 0:
            stood[by["unit"][label]][p] += 1
    shared = [f"unit {u}: " + ", ".join(f"{body(p)} {c}" for p, c in s.most_common() if c > 1) for u, s in sorted(stood.items()) if sum(c > 1 for c in s.values()) > 1]
    none = sum(u < 0 for u in by["unit"].values())
    return slips, untried, shared, none


def main(argv):
    world = None
    if "--world" in argv:
        i = argv.index("--world")
        path, condition = argv[i + 1].split("@")
        world, argv = lives(path, condition), argv[:i] + argv[i + 2:]
    found = {}
    for path in argv:
        d = json.load(open(path, encoding="utf-8"))
        print(path, d["circuits"])
        for c, rows in d["rows"].items():
            found.setdefault(c, {}).update({r["seed"]: r for r in rows})
    for c, rows in found.items():
        M = {s: r["measures"] for s, r in sorted(rows.items())}
        col = lambda k: [m.get(k) for m in M.values()]
        print(f"\n## {c}: {len(M)} lives, seeds {list(M)}")
        after = col("after")
        print("N1, N2  the order held from need:", after, "|", sum(a is not None and a + 6 <= NEEDS for a in after), "of", len(M), "|", ms(after))
        print("N3      no useless sense heard from need:", col("deaf"), "|", sum(d is not None and d <= 10 for d in col("deaf")), "of", len(M), "by need 10")
        print("N4      needed senses heard at the end:", col("needed"))
        print("N5      needs met:", col("met_all"), "|", ms(col("met_all")))
        print("N7      written again on their own cells:", ms(col("own")), "| later writings:", sum(x or 0 for x in col("again")), "| named another store:", col("misnamed"))
        print("        units a choice was made on:", col("units_used"))
        for s, r in sorted(rows.items()):
            slips, untried, shared, none = faults(r)
            print(f"  seed {s}: choices with no unit {none} | slips {slips or 'none'} | never tried {untried or 'none'} | shared {shared or 'none'}")
        if world:
            both = [s for s in M if s in world]
            print(f"N6      against the world without the two senses, seed by seed ({len(both)} lives):")
            for k in ("taught", "hand_right", "tries", "repeats", "after", "acts"):
                pairs = [(M[s].get(k), world[s]["measures"].get(k)) for s in both]
                print(f"          {k}: {ms([a - b for a, b in pairs if a is not None and b is not None])}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
