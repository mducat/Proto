"""Seconds a need in S13.2's kept lives (S08's world, wired store) against S11.3's, and refusals a life after need 3. No run."""
import json, sys, collections, statistics as st
def se(xs):
    return (st.stdev(xs) / len(xs) ** 0.5) if len(xs) > 1 else 0.0
def ms(xs):
    return "%.1f ± %.1f" % (st.mean(xs), se(xs)) if xs else "-"
lives = []
for p in sys.argv[2:]:
    d = json.load(open(p))
    for c, rs in d["rows"].items():
        lives += rs
print("S13.2 recruited: %d lives, seeds %s" % (len(lives), [r["seed"] for r in lives]))
for a, b in ((0, 1), (1, 3), (3, 6), (6, 12), (12, 24), (24, 48)):
    s, ac = [], []
    for r in lives:
        secs = [t[3] for t in r["trace"] if t[0] == "seconds"]
        acts = [t[3] for t in r["trace"] if t[0] == "acts"]
        s.append(st.mean(secs[a:b])); ac.append(st.mean(acts[a:b]))
    print("   needs %2d to %2d: seconds a need %s, acts a need %s" % (a + 1, b, ms(s), ms(ac)))
tot = [sum(t[3] for t in r["trace"] if t[0] == "seconds") for r in lives]
print("   seconds a life of 48 needs: %s; of its first 24: %s" % (ms(tot), ms([sum([t[3] for t in r["trace"] if t[0] == "seconds"][:24]) for r in lives])))
path, cond = sys.argv[1].split("@")
rows = json.load(open(path))["rows"][cond]
late, per = [], []
for r in rows:
    last, n_late, secs, acts = None, 0, [], []
    for t in r["trace"]:
        if t[0] == "choice":
            need, sit = (int(x) for x in str(t[1]).split())
            if last and last[0] == need and last[1] == 3 and last[2] == 3 and sit != 3 and need >= 3:
                n_late += 1
            last = (need, sit, t[3])
    late.append(n_late)
    secs = [t[3] for t in r["trace"] if t[0] == "seconds"]
    acts = [t[3] for t in r["trace"] if t[0] == "acts"]
    per.append((secs, acts))
print("S11.3 agent: refusals after need 3, by life:", late, "mean", ms(late))
for a, b in ((0, 1), (1, 3), (3, 6), (6, 12), (12, 24)):
    print("   needs %2d to %2d: seconds a need %s, acts a need %s" % (a + 1, b, ms([st.mean(s[a:b]) for s, _ in per]), ms([st.mean(x[a:b]) for _, x in per])))
