"""S15.2's rows read life by life, each condition against the base seed by seed.

    python agent.py ROWS.json [ROWS.json ...] [--base "whole fee 3"] [--lit 20]

Per condition: the questions for a store and for a key (along the life, from outside), when a fact lights after its
relation is named (ms, by 25 ms; the share of questions where it never does), the needs met, the order learned; then
the difference from the base, seed by seed, with its standard error and the lives where it is lower or higher.
Several files are merged by seed (a seed read twice keeps its last row).

    python agent.py --same  FILE@condition FILE@condition     two rows files: is each seed's life the same, score for score?
    python agent.py --keys  FILE@condition [...]              each store's key: its questions lost in the life and at the end, and what a wrong answer named
    python agent.py --notes FILE@condition [seed ...]         LIT=1: what stood in `current` and in `shown` as the network wrote a key's fact
    python agent.py --asks  FILE@condition seed need [...]    LIT=1: the same over the last stretches of each question for a key in those needs (counted from 0)
"""
import collections
import json
import sys

import numpy as np

ADDED = ("named", "pool", "hop", "store again", "key again", "wrote", "at hop", "plain", "plain pool", "recalled")   # what S15.2 adds to S11.3's trace


def by_25(cum):
    """{ms before the answer: Hz over that stretch} -> the rate in each step of it."""
    ks = sorted(cum)
    return {k: (cum[k] * k - cum[p] * p) / (k - p) for p, k in zip(ks, ks[1:])}


def onsets(row, lit):
    """Per question answered: {"where", "known", "kind", "right", hop: ms from the relation's line to the pool (None: dark)}."""
    cum = collections.defaultdict(lambda: collections.defaultdict(dict))
    asked = {}
    for kind, label, _, got in (t[:4] for t in row["trace"]):
        if kind in ("named", "pool"):
            number, hop, k = str(label).split()
            cum[number, hop][kind][int(k)] = got or 0.0
        elif kind == "hop":
            number, where, known, what = str(label).split(" ", 3)
            asked[number] = {"where": where, "known": known == "known", "kind": what, "right": bool(got)}
    for (number, hop), both in cum.items():
        named, pool = by_25(both["named"]), by_25(both["pool"])
        on = [k for k in sorted(named, reverse=True) if named[k] >= lit]
        if number in asked and on:
            after = [k for k in sorted(pool, reverse=True) if k <= on[0] and pool[k] >= lit]
            asked[number][hop] = float(on[0] - after[0]) if after else None
            asked[number][hop + " at"] = on[0]
    return asked


def life(row, lit):
    out = dict(row["measures"])
    trace = row["trace"]
    count = collections.Counter()
    for kind, label, expected, got in (t[:4] for t in trace):
        label = str(label)
        if kind in ("sent", "taught", "kept"):
            what = "store" if label.endswith("store") else "key"
            count[f"{kind} {what}"] += 1
            count[f"{kind} {what} wrong"] += got != expected
        elif kind in ("store again", "key again"):
            count[kind] += 1
            count[kind + " wrong"] += got != expected
        elif kind == "met":
            count["needs"] += 1
            count["met"] += bool(got)
        elif kind == "proposed":
            count["proposed"] += 1
    roles, mets, sought = ([t[3] for t in trace if t[0] == k] for k in ("role", "met", "sought"))
    first = {}
    for n, (role, met) in enumerate(zip(roles, mets)):
        if met and role not in first:
            first[role] = n
    out["written again"] = float(sum(bool(sought[n]) for n, role in enumerate(roles) if role in first and n > first[role])) if roles else None
    out["needs met"] = float(count["met"]) if count["needs"] else None
    for kind in ("sent store", "sent key", "taught store", "taught key", "kept store", "kept key", "store again", "key again"):
        out[kind + " n"] = float(count[kind])
        out[kind + " wrong"] = float(count[kind + " wrong"]) if count[kind] else None
        out[kind + " right"] = 1 - count[kind + " wrong"] / count[kind] if count[kind] else None
    outside = count["taught store"] + count["kept store"] + count["store again"]
    out["store outside right"] = 1 - (count["taught store wrong"] + count["kept store wrong"] + count["store again wrong"]) / outside if outside else None
    told = count["taught key"] if "told" in row.get("condition", "") else 0   # asked for a key nobody told, the store should name nothing
    keys = told + count["kept key"] + count["key again"]
    wrong = (count["taught key wrong"] if told else 0) + count["kept key wrong"] + count["key again wrong"]
    out["key outside right"] = 1 - wrong / keys if keys else None
    asked = onsets(row, lit)
    for name, hop, pick in (("store, in the life", "store", lambda a: a["where"] == "near" and a["kind"] == "sent"),
                            ("store, from outside", "store", lambda a: a["where"] == "near" and a["kind"] != "sent"),
                            ("first, key asked", "first", lambda a: a["where"] == "far"),
                            ("key, fact known", "key", lambda a: a["where"] == "far" and a["known"])):
        ms = [a[hop] for a in asked.values() if pick(a) and hop in a]
        lit_ms = [x for x in ms if x is not None]
        out[f"lights {name}"] = float(np.mean(lit_ms)) if lit_ms else None
        out[f"dark {name}"] = float(np.mean([x is None for x in ms])) if ms else None
        out[f"asked {name}"] = float(len(ms))
    return out


def mean_se(xs):
    xs = np.array([x for x in xs if x is not None], float)
    if not len(xs):
        return "      -      "
    if len(xs) == 1:
        return "%8.3f        " % xs[0]
    return "%8.3f ± %-5.3f" % (xs.mean(), xs.std(ddof=1) / np.sqrt(len(xs)))


def same(a, b):
    """Two rows files, `FILE@condition` each: is each seed's life the same, score for score? (What S15.2 adds and S11.3's own
    traces with LIT=1 are left out; kinds one file alone holds are named.)"""
    def lives(arg):
        path, _, cond = arg.partition("@")
        return {r["seed"]: [t[:4] for t in r["trace"]] for r in json.load(open(path, encoding="utf-8"))["rows"][cond]}
    traced = ("lit ", "stood ", "links ", "note ")
    one, two = lives(a), lives(b)
    for seed in sorted(set(one) & set(two)):
        kinds = [set(t[0] for t in x) for x in (one[seed], two[seed])]
        keep = {k for k in kinds[0] & kinds[1] if k not in ADDED and not k.startswith(traced)}
        x, y = ([t for t in tr if t[0] in keep] for tr in (one[seed], two[seed]))
        first = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), None)
        only = sorted(k for k in kinds[0] ^ kinds[1] if k not in ADDED and not k.startswith(traced))
        if first is None and len(x) == len(y):
            print(f"  seed {seed}: the same, {len(x)} entries" + (f"; kinds in one only: {only}" if only else ""))
        else:
            at = first if first is not None else min(len(x), len(y))
            print(f"  seed {seed}: DIFFERENT at entry {at} of {len(x)} and {len(y)}: {x[at] if at < len(x) else None} / {y[at] if at < len(y) else None}")


def watch(arg, seeds):
    """The traces of WATCH=1 for `FILE@condition` and the seeds named: which tokens stood in `current` and in `shown` (Hz, over 5)
    as each fact was told, told again, asked for a key (while its second relation was named), and asked plainly at the end."""
    path, _, cond = arg.partition("@")
    for row in json.load(open(path, encoding="utf-8"))["rows"][cond]:
        if seeds and row["seed"] not in seeds:
            continue
        print(f"\n===== {cond}, seed {row['seed']}")
        cum = collections.defaultdict(lambda: collections.defaultdict(dict))   # (kind, tag) -> (area, span) -> {token: Hz}
        hops, plain, pool = {}, {}, {}
        for kind, label, expected, got in (t[:4] for t in row["trace"]):
            words = str(label).split()
            if kind in ("wrote", "at hop", "plain", "recalled") and len(words) >= 4 and words[-3] in ("current", "shown", "kin"):
                cum[kind, " ".join(words[:-3])][words[-3], int(words[-1])][int(words[-2])] = got or 0.0
            elif kind == "plain":
                plain[str(label)] = (expected, got)
            elif kind == "plain pool":
                pool[str(label)] = got
            elif kind == "hop":
                number, rest = str(label).split(" ", 1)
                hops[number] = (rest, bool(got))
        for (kind, tag), reads in cum.items():
            out = []
            for area in ("current", "shown", "kin"):
                spans = sorted(k for a, k in reads if a == area)
                if not spans:
                    continue
                late = reads[area, spans[-1]]
                if len(spans) > 1:
                    soon = reads[area, spans[0]]
                    rate = {t: (late[t] * spans[-1] - soon[t] * spans[0]) / (spans[-1] - spans[0]) for t in late}
                else:
                    rate = late
                if area == "kin":
                    out.append(f"kind's cells {rate.get(0, 0):.1f} Hz, their pool {rate.get(1, 0):.0f} Hz")
                else:
                    out.append(f"{area} " + (", ".join(f"{t}: {round(v)}" for t, v in sorted(rate.items()) if v > 5) or "nothing"))
            extra = ""
            if kind == "at hop" and tag in hops:
                extra = f"   [{hops[tag][0]}: {'right' if hops[tag][1] else 'WRONG'}]"
            if kind == "plain":
                extra = f"   [expected {plain.get(tag, ('?', '?'))[0]}, named {plain.get(tag, ('?', '?'))[1]}, pool {round(pool.get(tag) or 0)} Hz]"
            print(f"  {kind:7s} {tag:10s} {' | '.join(out)}{extra}")


def told(files):
    """The keys' facts told at the showing (`told` ways, WATCH=1), life by life: was each written from its store's token (the
    token standing in `current` as it was written), how the kind's cells fired then, and the keys' questions lost."""
    for path in files:
        for cond, lives in json.load(open(path, encoding="utf-8"))["rows"].items():
            if "told" not in cond:
                continue
            bad_lives, lost_lives, lines = 0, 0, []
            for row in lives:
                stands, kin, asks, wrong = collections.defaultdict(dict), {}, 0, 0
                for kind, label, expected, got in (t[:4] for t in row["trace"]):
                    words = str(label).split()
                    if kind in ("wrote", "recalled") and len(words) == 5 and words[2] == "current":
                        stands[kind, words[0], int(words[1])][int(words[3])] = got or 0.0
                    elif kind in ("wrote", "recalled") and len(words) == 5 and words[2] == "kin" and words[3] == "0":
                        kin[kind, words[0], int(words[1])] = got or 0.0
                    elif (kind in ("taught", "kept") and str(label).endswith("key")) or kind == "key again":
                        asks += 1
                        wrong += got != expected
                facts = sorted(n for k, w, n in stands if k == "wrote" and w == "fact")[3:]      # the keys' facts: the fourth on
                at = [max(stands["wrote", "fact", n], key=stands["wrote", "fact", n].get) for n in facts]
                off = [a for i, a in enumerate(at) if a != 3 + i]
                bad_lives += bool(off)
                lost_lives += wrong > 2
                lines.append(f"    seed {row['seed']:3d}: written from {at}" + (" WRONG" if off else "") + f"; kind's cells then "
                             + ", ".join(f"{kin.get(('wrote', 'fact', n), 0):.1f}" for n in facts) + " Hz, at the store's recall "
                             + ", ".join(f"{kin.get(('recalled', 'store', i), 0):.1f}" for i in range(3)) + f" Hz; keys' questions lost {wrong} of {asks}")
            print(f"\n===== {cond} ({path}): {bad_lives} lives of {len(lives)} write a key's fact from another token, {lost_lives} lose three questions or more")
            print("\n".join(lines))


def keys(files):
    """The keys' facts, which the network writes itself, store by store: the questions lost in the life (once the key was found)
    and at the end (`kept` and "key again"), what a wrong answer named, and the needs not met after the third."""
    for arg in files:
        path, _, cond = arg.partition("@")
        lost = wrong = asks = facts = late = 0
        named = collections.Counter()
        print(f"\n===== {cond} ({path})")
        for row in json.load(open(path, encoding="utf-8"))["rows"][cond]:
            trace = [t[:4] for t in row["trace"]]
            roles, mets, acts = ([t[3] for t in trace if t[0] == k] for k in ("role", "met", "acts"))
            life_, end, token, need_of = collections.defaultdict(lambda: [0, collections.Counter()]), collections.defaultdict(lambda: [0, collections.Counter()]), {}, {}
            for kind, label, expected, got in trace:
                words = str(label).split()
                if kind == "taught" and words[-1] == "store":
                    token[int(words[0])] = expected
                elif kind == "taught" and words[-1] == "need":
                    need_of[int(words[0])] = expected
                elif kind == "sent" and words[-1] == "key":
                    life_[roles[int(words[0])]][0] += 1
                    life_[roles[int(words[0])]][1][got] += got != expected
                elif (kind == "kept" and words[-1] == "key") or kind == "key again":
                    end[int(words[0])][0] += 1
                    end[int(words[0])][1][got] += got != expected
            lines = []
            for store in sorted(set(life_) | set(end)):
                a, b = life_[store], end[store]
                a_wrong, b_wrong = +a[1], +b[1]                      # the wrong answers only
                facts += store in end
                asks += b[0]
                wrong += sum(b_wrong.values())
                lost += sum(b_wrong.values()) >= 2
                for got, n in a_wrong.items():
                    named["nothing" if got is None else "its own store" if got == token.get(store) else "another store" if got in token.values() else "another thing"] += n
                if a_wrong or b_wrong:
                    lines.append(f"store {store} (token {token.get(store)}): in the life {sum(a_wrong.values())} of {a[0]} {dict(a_wrong)}, at the end {sum(b_wrong.values())} of {b[0]} {dict(b_wrong)}")
            unmet = [(n, acts[n]) for n, met in enumerate(mets) if not met and n >= 3]
            late += len(unmet)
            print(f"  seed {row['seed']:3d}: " + ("; ".join(lines) or "no key's question lost") + (f"; needs not met after the third (need from 0, acts): {unmet}" if unmet else ""))
        print(f"  at the end {wrong} of {asks} questions for a key wrong; keys' facts lost (2 of their 4 last questions or more): {lost} of {facts}; "
              f"in the life a wrong answer named {dict(named)}; needs not met after the third: {late}")


def _stretches(cum, real=None):
    """{span named: {what: Hz over the last span ms}} -> [((from, to) ms before the end, {what: Hz in that stretch})], the earliest first."""
    names = sorted(cum, reverse=True)
    out = []
    for a, b in zip(names, names[1:] + [0]):
        la, lb = (real or {}).get(a, a), (real or {}).get(b, b)
        out.append(((la, lb), {t: (cum[a][t] * la - (cum[b][t] * lb if b else 0.0)) / (la - lb) for t in cum[a]}))
    return out


def _standing(rates):
    return ", ".join(f"{t}: {round(v)}" for t, v in sorted(rates.items()) if v > 5) or "nothing"


def notes(arg, seeds):
    """LIT=1: each writing of a key's fact by the network (the world's yes to a key that was sought): which tokens stood in `current`
    and in `shown` (Hz, over 5) from the store's look, from the key's look, and as the fact was written; the two areas of facts; then
    what the next questions for that key named."""
    path, _, cond = arg.partition("@")
    for row in json.load(open(path, encoding="utf-8"))["rows"][cond]:
        if seeds and row["seed"] not in seeds:
            continue
        trace = [t[:4] for t in row["trace"]]
        roles = [t[3] for t in trace if t[0] == "role"]
        token = {int(str(t[1]).split()[0]): t[2] for t in trace if t[0] == "taught" and str(t[1]).endswith("store")}
        reads = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(dict)))   # need -> what -> span -> {token: Hz}
        asked = collections.defaultdict(list)
        for kind, label, expected, got in trace:
            words = str(label).split()
            if kind.startswith(("note stood", "note lit", "note links")):
                reads[int(words[0])][kind.split()[1]][int(kind.split()[2])][words[1]] = got or 0.0
            elif kind == "sent" and words[-1] == "key":
                asked[int(words[0])].append(got)
        written = collections.Counter()
        print(f"\n===== {cond}, seed {row['seed']}: the stores' tokens {token}")
        for n in sorted(reads):
            store = roles[n]
            written[store] += 1
            later = [(m, asked[m]) for m in sorted(asked) if m > n and roles[m] == store][:3]
            print(f"  need {n}, store {store} (token {token.get(store)}), writing {written[store]}; the next questions for its key named {later}")
            for name, (_, at), (_, shown), (_, links) in zip(("from the store's look", "from the key's look", "as the fact is written"),
                                                             *(_stretches(reads[n][k]) for k in ("stood", "lit", "links"))):
                print(f"      {name:22s} current {_standing(at):16s} | shown {_standing(shown):16s} | facts {links.get('on', 0):4.1f} Hz, their inverses {links.get('back', 0):4.1f} Hz")


def asks(arg, seed, needs):
    """LIT=1: each question for a key answered in the needs named (from 0): which tokens stood in `current` and in `shown` over its
    last stretches (ms before the answer; the lengths are those of LONGER = 1)."""
    path, _, cond = arg.partition("@")
    row = next(r for r in json.load(open(path, encoding="utf-8"))["rows"][cond] if r["seed"] == seed)
    real = {900: 900, 1350: 1479, 2700: 2829, 3200: 3458}
    reads = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(dict)))   # (need, act) -> what -> span -> {token: Hz}
    answers = collections.defaultdict(list)
    for kind, label, expected, got in (t[:4] for t in row["trace"]):
        words = str(label).split()
        if kind.startswith(("stood ", "lit ", "links ")) and len(words) == 3:
            reads[int(words[0]), int(words[1])][kind.split()[0]][int(kind.split()[1])][words[2]] = got or 0.0
        elif kind == "sent" and words[-1] == "key":
            answers[int(words[0])].append(got)
    for n in needs:
        print(f"\n== {cond}, seed {seed}, need {n}: the questions for its key named {answers.get(n)}")
        for (need, act) in sorted(k for k in reads if k[0] == n):
            print(f"  asked at act {act}:")
            for ((a, b), at), (_, shown), (_, links) in zip(*(_stretches(reads[need, act][k], real) for k in ("stood", "lit", "links"))):
                print(f"      {a:4d} to {b:4d} ms before the answer: current {_standing(at):16s} | shown {_standing(shown):16s} | facts {links.get('on', 0):4.1f} Hz, their inverses {links.get('back', 0):4.1f} Hz")


def main():
    args, base, lit, files = sys.argv[1:], "whole fee 3", 20.0, []
    if args and args[0] == "--keys":
        return keys(args[1:])
    if args and args[0] == "--notes":
        return notes(args[1], [int(a) for a in args[2:]])
    if args and args[0] == "--asks":
        return asks(args[1], int(args[2]), [int(a) for a in args[3:]])
    if args and args[0] == "--same":
        return same(args[1], args[2])
    if args and args[0] == "--told":
        return told(args[1:])
    if args and args[0] == "--watch":
        return watch(args[1], [int(a) for a in args[2:]])
    while args:
        a = args.pop(0)
        if a == "--base":
            base = args.pop(0)
        elif a == "--lit":
            lit = float(args.pop(0))
        else:
            files.append(a)
    rows = collections.defaultdict(dict)
    for f in files:
        for cond, lives in json.load(open(f, encoding="utf-8"))["rows"].items():
            for r in lives:
                rows[cond][r["seed"]] = life(dict(r, condition=cond), lit)
    names = ["taught", "before", "seen", "apart", "store outside right", "key outside right", "taught store right", "kept store right", "store again right",
             "kept key right", "key again right", "sent store right", "sent store wrong", "sent store n", "sent key right", "sent key wrong", "sent key n",
             "known", "written again", "needs met", "learned", "after", "found", "seconds",
             "lights store, from outside", "dark store, from outside", "asked store, from outside",
             "lights store, in the life", "dark store, in the life", "asked store, in the life",
             "lights first, key asked", "dark first, key asked", "asked first, key asked",
             "lights key, fact known", "dark key, fact known", "asked key, fact known"]
    for cond in rows:
        seeds = sorted(rows[cond])
        print(f"\n===== {cond}: {len(seeds)} lives (seeds {', '.join(map(str, seeds))})" + ("" if cond == base or base not in rows else f", against `{base}` seed by seed"))
        for name in names:
            mine = [rows[cond][s].get(name) for s in seeds]
            if all(x is None for x in mine):
                continue
            line = f"  {name:28s} {mean_se(mine)}"
            if cond != base and base in rows:
                pairs = [(rows[cond][s].get(name), rows[base][s].get(name)) for s in seeds if s in rows[base]]
                diff = np.array([a - b for a, b in pairs if a is not None and b is not None], float)
                if len(diff) > 1:
                    se = diff.std(ddof=1) / np.sqrt(len(diff))
                    mark = " *" if se > 0 and abs(diff.mean()) > 2 * se else ""
                    line += f"   diff {diff.mean():+8.3f} ± {se:5.3f}  lower in {int((diff < 0).sum())}, higher in {int((diff > 0).sum())} of {len(diff)}{mark}"
            print(line)


if __name__ == "__main__":
    main()
