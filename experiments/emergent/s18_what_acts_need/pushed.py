"""When the rule says that an act is to be tried (one sense only, of those it still asks for, is as it never was when it worked, and it has not failed so), is it the one chosen? pushed.py ROWS.json ... [--each]
Per life: the choices with one act or more to be tried, those where one of them was chosen, and each time one was not: the need, the place, the act and the sense, what was chosen instead, and the act's visits to that place before.
Run on lives without the push, it says what chance alone gives."""
import json
import sys
from collections import Counter, defaultdict

ACTS, PLACES = ("go", "take", "back", "use"), ("nowhere", "at the thing", "at the store", "on the way, laden", "at the thing, laden", "at the store, laden")
SENSES = ("at the thing", "at the store", "in hand", "which thing") + tuple(f"side {k}" for k in range(1, 9))
args = sys.argv[1:]
each = "--each" in args and bool(args.remove("--each") or True)
for f in args:
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        total = Counter()
        for r in sorted(rows, key=lambda r: r["seed"]):
            choices, met, many = [], {}, 5
            for kind, label, _, got, *_ in r["trace"]:
                word = kind.split()
                if kind == "choice":
                    choices.append([int(label.split()[0]), got, None])
                elif kind == "pattern" and choices:
                    choices[-1][2] = got
                elif kind == "met":
                    met[int(label)] = bool(got)
                elif word[0] == "hears":
                    many = max(many, int(word[2]) + 1)
            seen, ask, failed, visits, count, missed = {}, {(k, q): True for k in range(4) for q in range(many)}, set(), Counter(), Counter(), []
            for (n, k, p), then in zip(choices, choices[1:] + [[None] * 3]):
                if p is None:
                    continue
                now = (p % 6 in (1, 4), p % 6 in (2, 5), p % 6 >= 3, p // 6 % 3) + tuple(p // (18 * 2 ** j) % 2 for j in range(many - 4))
                odd = {a: [q for q in range(many) if ask[a, q] and now[q] not in seen[a][q]] for a in seen}
                tempting = {a: odd[a][0] for a in odd if len(odd[a]) == 1 and (a, odd[a][0]) not in failed}
                visits[p] += 1
                if tempting:
                    count["pushed"] += 1
                    count["chosen"] += k in tempting
                    if k not in tempting:
                        missed.append(f"need {n + 1}, {PLACES[p % 6]}: {', '.join(f'{ACTS[a]} for {SENSES[q]}' for a, q in tempting.items())}; chosen {ACTS[k]} (visit {visits[p]})")
                after = then[2] if then[0] == n else None
                works = k in (0, 2) or (k == 1 and after is not None and p % 6 < 3 <= after % 6) or (k == 3 and after is None and met[n])
                if works:
                    for q in odd.get(k, []):
                        ask[k, q] = False
                    for q in range(many):
                        seen.setdefault(k, [set() for _ in range(many)])[q].add(now[q])
                elif k in tempting:
                    failed.add((k, tempting[k]))
            total += count
            print(f"{condition}, seed {r['seed']}: {count['chosen']} of {count['pushed']} choices with an act to be tried went to one")
            if each:
                print("".join(f"      {m}\n" for m in missed), end="")
        print(f"{condition}: {total['chosen']} of {total['pushed']}")
