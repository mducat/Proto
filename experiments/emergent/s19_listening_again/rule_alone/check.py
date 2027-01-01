"""The rule replayed on the acts of a run of this bench, against the demands the circuit had after each of them.

    python check.py ROWS.json [...]"""
import json
import sys

KEEN = 3.0                                                        # mV: under a third of what it starts at, a demand drives nothing
ACTS = "go take back use".split()
SENSES = ("at the thing", "at the store", "in hand", "which thing", "which side")


def replay(acts):
    """After each act, the senses each act asks for, by the rule; and the acts that failed unforeseen."""
    asks, last = {(k, q): True for k in range(4) for q in range(5)}, {}
    for n, k, place, holds, thing, side, works in acts:
        now, blamed = (place == 1, place == 2, bool(holds), thing, side), []
        if works:
            if k in last:
                for q in range(5):
                    if now[q] != last[k][q]:
                        asks[k, q] = False
            last[k] = now
        elif k in last and not any(asks[k, q] and now[q] != last[k][q] for q in range(5)):
            blamed = [q for q in range(5) if now[q] != last[k][q]]
            for q in blamed:
                asks[k, q] = True
        yield n, k, works, dict(asks), blamed


for path in sys.argv[1:]:
    for condition, rows in json.load(open(path))["rows"].items():
        for r in rows:
            acts, got = [], {}
            for label, _, value, *_ in r["trace"]:
                pass
            for x in r["trace"]:
                if x[0] == "act":
                    acts.append(tuple(int(v) for v in x[1].split()) + (bool(x[3]),))
                elif x[0].split()[0] in ("first", "again"):
                    word, k, q = x[0].split()
                    got[word, int(x[1]), int(k), int(q)] = x[3]
            wrong, kept, gone, back, surprises = [], [], [], [], []
            for n, k, works, asks, blamed in replay(acts):
                if blamed:
                    surprises.append(n)
                for (a, q), wanted in asks.items():
                    mv = max(got["first", n, a, q], got["again", n, a, q])
                    (kept if wanted else gone).append(mv)
                    if (mv > KEEN) != wanted:
                        wrong.append((n, ACTS[a], SENSES[q], round(got["first", n, a, q], 2), round(got["again", n, a, q], 2), "asked for by the rule" if wanted else "not by the rule"))
                    if q in blamed and a == k:
                        back.append(got["again", n, a, q])
            print(f"seed {r['seed']}: {len(acts)} acts, {sum(a[-1] for a in acts)} worked, {len(surprises)} failed unforeseen (acts {surprises}); {len(kept) + len(gone)} demands read, {len(wrong)} off the rule")
            print(f"  asked for: {min(kept):.2f} mV at the least; given up: {max(gone, default=0):.2f} at the most; asked for again: {' '.join(f'{b:.1f}' for b in back)}")
            for w in wrong[:12]:
                print("  ", w)
