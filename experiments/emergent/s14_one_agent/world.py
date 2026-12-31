"""What S11.3's kept report lives say of the world S13's signal would meet: refusals by need, seconds a need, time by situation,
the worths under S08's signal. And the same for S13.2's kept lives (S08's world, wired store). No run.
usage: world.py ROWS@condition [S13ROWS ...]"""
import json, sys, collections, statistics as st
def se(xs):
    return (st.stdev(xs) / len(xs) ** 0.5) if len(xs) > 1 else 0.0
def ms(xs):
    return "%.1f ± %.1f" % (st.mean(xs), se(xs)) if xs else "-"
STRETCH = [(0, 1), (1, 3), (3, 6), (6, 12), (12, 24), (24, 48)]
def stretch(n):
    for a, b in STRETCH:
        if a <= n < b:
            return (a, b)
path, cond = sys.argv[1].split("@")
rows = json.load(open(path))["rows"][cond]
print("== S11.3's agent, %s, %d lives" % (cond, len(rows)))
ref = collections.defaultdict(lambda: collections.Counter())      # seed -> stretch -> refusals
secs = collections.defaultdict(lambda: collections.Counter())     # seed -> need -> ms in acts
by_sit = collections.defaultdict(lambda: collections.defaultdict(list))   # stretch -> situation -> ms of one act
after_ref = collections.Counter()
worths = collections.defaultdict(list)
for r in rows:
    last = None            # (need, situation, want) of the choice before
    cur = None
    w = {}
    for t in r["trace"]:
        k = t[0]
        if k == "choice":
            need, sit = (int(x) for x in str(t[1]).split())
            want = t[3]
            if last and last[0] == need and last[1] == 3 and last[2] == 3 and last[3] == "came" and sit != 3:
                ref[r["seed"]][stretch(need)] += 1
                after_ref[sit] += 1
            cur = [need, sit, want, None]
        elif k == "act ms" and cur:
            f = str(t[1]).split()
            cur[3] = f[3]
            secs[r["seed"]][cur[0]] += t[3]
            by_sit[stretch(cur[0])][cur[1]].append(t[3])
            last = tuple(cur)
        elif k.startswith("worth ") and cur:
            w[int(k.split()[1])] = t[3]
    for i, v in w.items():
        worths[i].append(v)
print("refusals a life (use at the store with a key, then the hand empty), by stretch of needs:")
for a, b in STRETCH[:5]:
    xs = [ref[r["seed"]][(a, b)] for r in rows]
    print("   needs %2d to %2d: %s   (in all %d, lives with one or more: %d)" % (a + 1, b, ms(xs), sum(xs), sum(1 for x in xs if x)))
print("   the situation after a refusal:", dict(after_ref))
print("seconds in acts a need, by stretch:")
for a, b in STRETCH[:5]:
    xs = [st.mean([secs[r["seed"]][n] for n in range(a, b)]) / 1000 for r in rows]
    print("   needs %2d to %2d: %s" % (a + 1, b, ms(xs)))
print("ms of one act by the situation it is chosen in (needs 13 to 24): " + "; ".join("%d: %.0f (n %d)" % (s, st.mean(v), len(v)) for s, v in sorted(by_sit[(12, 24)].items())))
print("ms of one act by the situation it is chosen in (needs 1 to 3):   " + "; ".join("%d: %.0f (n %d)" % (s, st.mean(v), len(v)) for s, v in sorted(by_sit[(1, 3)].items())))
print("worths at the last choice read, S08's signal: " + "; ".join("%d: %s" % (i, ms(v)) for i, v in sorted(worths.items())))
for p in sys.argv[2:]:
    d = json.load(open(p))
    print("==", p, list(d.keys())[:8])
    rr = d["rows"] if "rows" in d else d
    for c, rs in rr.items():
        print("   condition", c, "lives", len(rs), "seeds", [x["seed"] for x in rs])
        kinds = collections.Counter(t[0] for x in rs for t in x["trace"])
        print("   kinds:", dict(kinds))
        print("   sample:", [t for t in rs[0]["trace"] if t[0] not in ("stands",)][:24])
