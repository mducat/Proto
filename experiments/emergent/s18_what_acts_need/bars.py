"""S18's bars on the rows of a cell: bars.py [--needs 96] [--play 8] ROWS.json ...     (the files of one condition are read together, each life cut at its first `needs`; S13's rows are read too)

Per life: six needs in a row, all met in 4.5 acts or fewer on average, from which need; whether the last six are; the last 24 needs met in their four right acts; needs met, acts, choices at the dead end (at the store empty-handed); the units its choices were made on.
In a condition with "play" the needs are counted from the first that is paid, the acts of the play given apart.
What is heard: for each sense, the acts that still ask for it at the end, and the need from which it is no longer heard.
The rule replayed on the acts of the life (what each would give up if the circuit followed it to the letter): the demands, read after each need, that are not as it says; and the acts made where one sense only, of those they still
asked for, was as it never was when they worked, not tried so before: what step 2's push favours, and what chance alone brings without it.
An act worked if the world says so, not the senses: after a need given up the body can stand by the thing, or hold it, while its senses, cleared, say nowhere (a `take` then works all the same: 2 of the first 4 lives).
The ritual: over the second half, the `back` made at the store with the thing in hand before `use`, a need (none is right)."""
import json
import sys
from collections import defaultdict

import numpy as np

ACTS, SENSES = ("go", "take", "back", "use"), ("at the thing", "at the store", "in hand", "which thing", "which side", "side 2", "side 3", "side 4", "side 5", "side 6", "side 7", "side 8")
args = sys.argv[1:]
take = lambda name, other: int(args.pop(args.index(name) + 1)) if name in args else other
N, PLAY = take("--needs", 96), take("--play", 8)
err = lambda v, d=1: "-" if not len(v) else f"{np.mean(v):.{d}f}" + (f" ± {np.std(v, ddof=1) / len(v) ** .5:.{d}f}" if len(v) > 1 else "")
cells = defaultdict(list)


def replay(choices, asks, end):
    """The rule on a life's acts, (need, want, pattern, whether it worked) in order: (the demands read that are not as it says, how many were read), the acts where one sense only told something: (need, want, sense, it worked or not)."""
    many = 1 + max(q for a in asks.values() for _, q in a)             # the senses: three of the body's, the thing, and a side or more
    ask, seen, settled, told, wrong, read_, at = {(k, q): True for k in range(4) for q in range(many)}, {}, set(), [], [], 0, 0
    for n, k, p, works in choices + [(end, None, None, False)]:
        while at < n:                                                  # the needs over before this act
            at += 1
            wrong += [(at, ACTS[a], SENSES[q]) for (a, q), w in asks.get(at, {}).items() if (w > 3) != ask[a, q]]
            read_ += len(asks.get(at, {}))
        if k is None or p is None:
            continue
        now = (p % 6 in (1, 4), p % 6 in (2, 5), p % 6 >= 3, p // 6 % 3) + tuple(p // (18 * 2 ** j) % 2 for j in range(many - 4))
        odd = [q for q in range(many) if ask[k, q] and now[q] not in seen[k][q]] if k in seen else []
        if len(odd) == 1 and (k, odd[0]) not in settled:
            told.append((n, ACTS[k], SENSES[odd[0]], works))
            settled |= set() if works else {(k, odd[0])}
        if works:
            ask |= {(k, q): False for q in odd}
            for q in range(many):
                seen.setdefault(k, [set() for _ in range(many)])[q].add(now[q])
    return (wrong, read_), told


for f in (a for a in args if not a.startswith("--")):
    for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
        cells[condition] += rows

for condition, rows in cells.items():
    lives, skip = [], PLAY if "play" in condition else 0
    for r in sorted(rows, key=lambda r: r["seed"]):
        acts, met, choices, asks = {}, {}, [], defaultdict(dict)
        for kind, label, _, got, *_ in r["trace"]:
            word = kind.split()
            if kind == "acts":
                acts[int(label)] = got
            elif kind == "met":
                met[int(label)] = bool(got)
            elif kind == "choice":
                choices.append([int(label.split()[0]), got, None, None])
            elif kind in ("pattern", "case") and choices:
                choices[-1][2 if kind == "pattern" else 3] = got
            elif word[0] == "hears":
                asks[int(label)][int(word[1]), int(word[2])] = got     # mV, after that many needs
        paid = [n for n in sorted(acts) if skip <= n < skip + N]
        good = [i + 1 for i in range(len(paid) - 5) if all(met[n] for n in paid[i:i + 6]) and np.mean([acts[n] for n in paid[i:i + 6]]) <= 4.5]
        mine = [c for c in choices if paid[0] <= c[0] <= paid[-1]]
        half = [c for c in mine if c[0] >= paid[len(paid) // 2] and c[2] is not None and c[2] % 6 == 5]
        life = dict(seed=r["seed"], six=good[0] if good else None, order=bool(good) and good[-1] == len(paid) - 5, last=sum(met[n] and acts[n] == 4 for n in paid[-24:]), met=sum(met[n] for n in paid),
                    acts=sum(acts[n] for n in paid), play=sum(acts[n] for n in acts if n < skip), dead=sum(c[2] is not None and c[2] % 6 == 2 for c in mine), units=len({c[3] for c in choices if c[0] <= paid[-1] and c[3] is not None}),
                    ritual=sum(c[1] == 2 for c in half) / (len(paid) - len(paid) // 2))
        if asks:
            end = max(n for n in asks if n <= paid[-1] + 1)
            on = lambda n, q: [ACTS[k] for k in range(4) if asks[n].get((k, q), 0) > 3]       # a third of a demand drives nothing
            life["asked"] = {q: on(end, q) for q in range(len(SENSES)) if (0, q) in asks[end]}
            after = [(d[2] if d[0] == c[0] else None) for c, d in zip(choices, choices[1:] + [[None] * 4])]                # the pattern of the need's next choice (none: its last act)
            did = lambda c, then: c[1] in (0, 2) or (c[1] == 1 and then is not None and c[2] % 6 < 3 <= then % 6) or (c[1] == 3 and then is None and met[c[0]])
            life["wrong"], life["told"] = replay([(c[0], c[1], c[2], did(c, then)) for c, then in zip(choices, after) if c[0] <= paid[-1] and c[2] is not None], {n: a for n, a in asks.items() if n <= end}, end)
            life["deaf"] = {q: next(n for n in sorted(asks) if all(not on(m, q) for m in asks if n <= m <= end)) for q, who in life["asked"].items() if not who}
        lives.append(life)
    of = lambda k: [x[k] for x in lives]
    print(f"== {condition}, {len(lives)} lives (seeds {of('seed')}), {len(paid)} needs" + (f" after {skip} of play ({err(of('play'), 0)} acts)" if skip else ""))
    print(f"   six in a row by need 48: {sum(bool(s) and s <= 48 for s in of('six'))} of {len(lives)}, from need {of('six')} ({err([s for s in of('six') if s])});  the order at the end {sum(of('order'))} of {len(lives)}")
    print(f"   last 24 in four acts {err(of('last'))}: {of('last')};  needs met {err(of('met'))}: {of('met')}")
    print(f"   acts {err(of('acts'), 0)}: {of('acts')};  at the dead end {err(of('dead'), 0)};  units {err(of('units'), 0)} (most {max(of('units'))});  `back` before `use`, a need {err(of('ritual'), 2)}: {[round(x, 2) for x in of('ritual')]}")
    if "asked" not in lives[0]:
        continue
    for q, name in enumerate(SENSES):
        if q in lives[0]["asked"]:
            print(f"   {name:13s} heard at the end in {sum(bool(x['asked'][q]) for x in lives)} of {len(lives)}, asked for by {[' '.join(x['asked'][q]) or '-' for x in lives]}; no longer heard from need {[x['deaf'].get(q) for x in lives]}")
    useless = [q for q in lives[0]["asked"] if q > 2]
    never = [x["seed"] for x in lives if any(x["asked"].get(q) for q in useless)]
    lost = [x["seed"] for x in lives if not all(x["asked"][q] for q in range(3))]
    late = [max((x["deaf"][q] for q in useless if q in x["deaf"]), default=None) for x in lives]
    print(f"   a sense it needs lost: seeds {lost};  a useless one still heard: seeds {never};  the useless ones all gone by need 10: {sum(x['seed'] not in never and l is not None and l <= 10 for x, l in zip(lives, late))} of {len(lives)}, from need {late}")
    print(f"   demands not as the rule says: {[len(x['wrong'][0]) for x in lives]} of {[x['wrong'][1] for x in lives]} read" + "".join(f"; seed {x['seed']}: first {x['wrong'][0][0]}" for x in lives if x["wrong"][0]))
    print(f"   acts where one sense only told something: {err([len(x['told']) for x in lives])}: {[len(x['told']) for x in lives]}, of which worked {[sum(t[3] for t in x['told']) for x in lives]}; the last at need {[max((t[0] + 1 for t in x['told']), default=None) for x in lives]}")
