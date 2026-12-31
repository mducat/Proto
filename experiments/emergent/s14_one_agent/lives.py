"""S14's lives read against the bars of its doc (docs/experiments/emergent/s14_one_agent.md), from kept rows. No run.

    python lives.py ROWS.json [ROWS.json ...] [--base "as S11"] [--first ROWS.json@condition]

For each condition, over its lives: mean ± standard error, and beside the base (`--base`, same seeds) the difference
seed by seed. Bar 1 (`learned`, and the same judged by its cause), bar 2 (`after`), bar 3 (the right wants' weights
from six needs after the order holds to the end: their slope a need, and the order lost again), bar 7 (what the
situations of the errand are worth at the last need, in the order a learned need passes them), bar 8 (what must not
move). `--first`: the needs these lives share with other kept lives of the same seeds (S11.3's, of 24 needs),
compared need by need."""
import collections
import json
import statistics as st
import sys

import numpy as np

LAST, CAP, HIGH = 6, 5.9, 3.5
STILL = ("taught", "sent", "known", "tries", "repeats", "hand_right", "fumbles", "kept", "found")


def se(xs):
    return st.stdev(xs) / len(xs) ** 0.5 if len(xs) > 1 else 0.0


def ms(xs, f="%.2f"):
    xs = [x for x in xs if x is not None]
    return (f + " ± " + f.replace("+", "")) % (st.mean(xs), se(xs)) + ("" if len(xs) > 1 else " (1)") if xs else "-"


def good(acts, met, i):
    a, m = acts[i:i + LAST], met[i:i + LAST]
    return len(a) == LAST and all(m) and np.mean(a) <= 4.5


class Life:
    def __init__(self, row):
        self.seed, self.m = row["seed"], row["measures"]
        by = collections.defaultdict(list)
        for kind, label, expected, got in (t[:4] for t in row["trace"]):
            by[kind].append((label, expected, got))
        self.by = by
        self.met = [bool(g) for _, _, g in by["met"]]
        self.acts = [g for _, _, g in by["acts"]]
        self.role = [g for _, _, g in by["role"]]
        self.seconds = [g for _, _, g in by["seconds"]]
        self.refused = [t - int(m) for (_, _, t), m in zip(by["tries"], self.met)]
        self.unnamed = collections.Counter()               # needs with a store's question that named another thing or nothing
        for label, expected, got in by["sent"]:
            n, what = str(label).split()
            if what == "store" and got != expected:
                self.unnamed[int(n)] += 1
        self.choices = []                                  # (need, acts done, unit, want)
        for (label, _, unit), (_, _, want) in zip(by["unit"], by["choice"]):
            n, a = (int(x) for x in str(label).split())
            self.choices.append((n, a, unit, want))
        self.weight = collections.defaultdict(dict)        # (need, acts done) -> want -> paid + unpaid weight, in the unit that stood
        for kind in by:
            if kind.startswith(("worth ", "spare ")):
                c = int(kind.split()[1])
                for label, _, got in by[kind]:
                    key = tuple(int(x) for x in str(label).split())
                    self.weight[key][c] = self.weight[key].get(c, 0.0) + (got or 0.0)
        self.worth = collections.defaultdict(dict)         # need -> unit -> its worth as the need ends
        for kind in by:
            if kind.startswith("now v "):
                for label, _, got in by[kind]:
                    self.worth[int(label)][int(kind.split()[2])] = got or 0.0
        self.n = len(self.met)
        firsts = [i for i in range(self.n - LAST + 1) if good(self.acts, self.met, i)]
        self.after = firsts[0] if firsts else None          # 0-based: the need from which six in a row are good
        self.learned = good(self.acts, self.met, max(0, self.n - LAST))

    def by_cause(self):
        """`learned` read again on the last six needs with no key refused and no store's question unnamed."""
        clean = [i for i in range(self.n) if not self.refused[i] and not self.unnamed[i]][-LAST:]
        return len(clean) == LAST and all(self.met[i] for i in clean) and np.mean([self.acts[i] for i in clean]) <= 4.5

    def errand(self, since=0):
        """The (unit, want) of each of the four acts of a need done in four, the commonest over such needs."""
        seqs = collections.defaultdict(list)
        for n, a, unit, want in self.choices:
            seqs[n].append((a, unit, want))
        runs = [tuple((u, w) for _, u, w in sorted(s)) for n, s in seqs.items()
                if n >= since and self.met[n] and self.acts[n] == 4 and not self.refused[n] and len(s) == 4]
        if not runs:
            return None
        return [collections.Counter(r[k] for r in runs).most_common(1)[0][0] for k in range(4)]

    def slopes(self):
        """mV a need: the slope of each right want's weight on its unit, from six needs after the order holds to the end."""
        if self.after is None or self.n - (self.after + LAST) < 8:
            return None
        steps = self.errand(self.after)
        if steps is None:
            return None
        out = []
        for unit, want in steps:
            xs, ys = [], []
            for n in range(self.after + LAST, self.n):
                got = [self.weight[n, a].get(want) for nn, a, u, _ in self.choices if nn == n and u == unit and (n, a) in self.weight]
                got = [g for g in got if g is not None]
                if got:
                    xs.append(n), ys.append(np.mean(got))
            out.append(float(np.polyfit(xs, ys, 1)[0]) if len(xs) >= 8 else None)
        return out

    def slips(self):
        """Needs after the order holds that are not met or take over six acts; and the order lost at the end."""
        if self.after is None:
            return None
        late = range(self.after + LAST, self.n)
        return sum(1 for n in late if not self.met[n] or self.acts[n] > 6), len(late)

    def worths(self):
        """What the units a learned need passes are worth as the last need ends, in the errand's order."""
        steps = self.errand(self.after or 0)
        if steps is None or not self.worth:
            return None
        end = self.worth[max(self.worth)]
        return [end.get(u) for u, _ in steps]


def table(name, lives, base):
    print(f"\n===== {name}: {len(lives)} lives, seeds {[x.seed for x in lives]}, {lives[0].n} needs")
    pairs = {x.seed: x for x in base} if base and base is not lives else {}

    def line(title, f, fmt="%.2f"):
        xs = [f(x) for x in lives]
        out = f"  {title:34s} {ms(xs, fmt):>16s}"
        if pairs and all(x.seed in pairs for x in lives):
            ds = [a - b for a, b in ((f(x), f(pairs[x.seed])) for x in lives) if a is not None and b is not None]
            if ds:
                big = " *" if se(ds) and abs(st.mean(ds)) > 2 * se(ds) else ""
                out += f"   against the base {ms(ds, '%+.2f')}{big} ({sum(d > 0 for d in ds)} higher, {sum(d < 0 for d in ds)} lower of {len(ds)})"
        print(out)

    print("  bar 1, the order at the end:")
    print(f"    learned (last six needs met, 4.5 acts or fewer): {sum(x.learned for x in lives)} lives of {len(lives)}"
          f"; judged by its cause (no key refused, no store unnamed): {sum(bool(x.by_cause()) for x in lives)} of {len(lives)}")
    for x in lives:
        if not x.learned:
            tail = range(x.n - LAST, x.n)
            print(f"      seed {x.seed}: last six needs acts {[x.acts[i] for i in tail]}, met {[int(x.met[i]) for i in tail]}, "
                  f"refused {[x.refused[i] for i in tail]}, stores unnamed {[x.unnamed[i] for i in tail]}")
    print("  bar 2, the need the order holds from:")
    print(f"    after: {ms([x.after + 1 for x in lives if x.after is not None], '%.1f')} ({sum(x.after is not None for x in lives)} lives of {len(lives)} hold it at some time)"
          f"   by life {[None if x.after is None else x.after + 1 for x in lives]}")
    print("  bar 3, kept from six needs after the order holds:")
    low, lost, read = 0, 0, 0
    for x in lives:
        sl, slips = x.slopes(), x.slips()
        if sl is None:
            print(f"    seed {x.seed:3d}: not read (the order holds from {None if x.after is None else x.after + 1})")
            continue
        read += 1
        least = min((s for s in sl if s is not None), default=None)
        low += least is not None and least < -0.05
        lost += not x.learned
        print(f"    seed {x.seed:3d}: slopes of the four right wants {['-' if s is None else round(s, 3) for s in sl]} mV a need; "
              f"{slips[0]} needs of {slips[1]} not met or over six acts; order at the end {'held' if x.learned else 'LOST'}")
    print(f"    {low} lives of {read} with a right want under -0.05 mV a need; the order lost again in {lost} of {read}")
    least = [min(s for s in x.slopes() if s is not None) for x in lives if x.slopes() and any(s is not None for s in x.slopes())]
    print(f"    the lowest slope of a life: {ms(least, '%+.3f')} mV a need")
    print("  bar 7, the worths along the errand at the last need (mV):")
    rising, capped, got = 0, 0, 0
    cols = []
    for x in lives:
        w = x.worths()
        if w is None or any(v is None for v in w):
            print(f"    seed {x.seed:3d}: not read")
            continue
        got += 1
        up = all(b > a for a, b in zip(w, w[1:])) and w[-1] >= HIGH
        rising += up
        capped += sum(v >= CAP for v in w) >= 3
        cols.append(w)
        print(f"    seed {x.seed:3d}: {[round(v, 2) for v in w]} {'rising' if up else 'not rising'}; all units over 1 mV: "
              f"{sorted((u, round(v, 1)) for u, v in x.worth[max(x.worth)].items() if v > 1)}")
    if cols:
        print(f"    in order, the last at {HIGH} mV or more: {rising} lives of {got}; three or more at the cap: {capped} of {got}; "
              f"means {', '.join(ms([c[k] for c in cols]) for k in range(4))}")
    print("  bar 8, what must not move, and the rest:")
    for k in STILL:
        line(k, lambda x, k=k: x.m.get(k))
    line("needs met", lambda x: float(sum(x.met)), "%.1f")
    line("needs met, 1 to 24", lambda x: float(sum(x.met[:24])), "%.1f")
    if lives[0].n > 24:
        line("needs met, 25 on", lambda x: float(sum(x.met[24:])), "%.1f")
        line("acts a need met, 25 on", lambda x: float(np.mean([a for a, m in zip(x.acts[24:], x.met[24:]) if m])) if any(x.met[24:]) else None)
        line("seconds a need met, 25 on", lambda x: float(np.mean([s for s, m in zip(x.seconds[24:], x.met[24:]) if m])) if any(x.met[24:]) else None, "%.1f")
        line("keys refused, 25 on", lambda x: float(sum(x.refused[24:])), "%.1f")
        line("stores unnamed, 25 on", lambda x: float(sum(v for n, v in x.unnamed.items() if n >= 24)), "%.1f")
    line("acts a need met, last six", lambda x: x.m.get("acts"))
    line("seconds a need met, last six", lambda x: x.m.get("seconds"), "%.1f")
    line("keys refused after need 3", lambda x: float(sum(x.refused[3:])), "%.1f")
    line("acts, needs 1 to 3", lambda x: float(np.mean(x.acts[:3])), "%.1f")
    line("seconds, needs 1 to 3", lambda x: float(np.mean(x.seconds[:3])), "%.1f")
    for k, title in (("charged", "worse after a key's drop (Hz)"),):
        if any(x.m.get(k) is not None for x in lives):
            line(title, lambda x, k=k: x.m.get(k), "%.1f")
    for kind, title in (("paid", "better at the reward (Hz)"), ("end worse", "worse at the reward (Hz)"), ("no better", "better after a key's drop (Hz)")):
        if any(x.by.get(kind) for x in lives):
            line(title, lambda x, kind=kind: float(np.mean([g or 0.0 for _, _, g in x.by[kind]])) if x.by.get(kind) else None, "%.1f")


def first(lives, other, name):
    print(f"\n===== the needs shared with {name}, need by need (role, met, acts)")
    theirs = {x.seed: x for x in other}
    for x in lives:
        y = theirs.get(x.seed)
        if y is None:
            continue
        n = min(x.n, y.n)
        same = [i for i in range(n) if (x.role[i], x.met[i], x.acts[i]) == (y.role[i], y.met[i], y.acts[i])]
        differs = next((i for i in range(n) if i not in same), None)
        print(f"  seed {x.seed:3d}: {len(same)} needs of {n} the same" + ("" if differs is None else
              f"; first other at need {differs + 1} (acts {x.acts[differs]} for {y.acts[differs]}, seconds {x.seconds[differs]:.1f} for {y.seconds[differs]:.1f})"))


def main():
    args, base, shared = sys.argv[1:], "as S11", None
    if "--base" in args:
        base = args.pop(args.index("--base") + 1)
        args.remove("--base")
    if "--first" in args:
        shared = args.pop(args.index("--first") + 1)
        args.remove("--first")
    conds = collections.OrderedDict()
    for path in args:
        for cond, rows in json.load(open(path, encoding="utf-8"))["rows"].items():
            conds.setdefault(cond, []).extend(Life(r) for r in rows)
    for cond, lives in conds.items():
        table(cond, lives, conds.get(base))
    if shared:
        path, cond = shared.split("@")
        other = [Life(r) for r in json.load(open(path, encoding="utf-8"))["rows"][cond]]
        for name, lives in conds.items():
            print(f"\n[{name}]", end="")
            first(lives, other, shared)


if __name__ == "__main__":
    main()
