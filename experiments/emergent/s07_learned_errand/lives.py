"""S07's lives from the files a run keeps: `python lives.py FILE.json ...`. A line per life (needs met, learned, locked, acts over the needs met of the last six,
the right want first in the first five needs > in the last six, situations whose heaviest want leads by 1 mV, right or wrong, acts of each need, x if unmet)
with its weights (situation by want) and worths; then a line per condition, mean ± standard error; the difference with `unpaid`, seed by seed; the tries."""
import sys,json,re,collections,numpy as np
def lives(f):
    d=json.load(open(f,encoding="utf8"))
    if isinstance(d,list):
        for r in d: yield json.dumps(r["setting"]),r["condition"],r["seed"],[(x["kind"],x["label"],x["got"]) for x in r["reads"]]
    else:
        rows=d["rows"]; 
        for c,rs in rows.items():
            for r in rs: yield "",c,r.get("seed"),[(x[0],x[1],x[3]) for x in r["trace"]] if "trace" in r else r
def m(v): v=np.array(v,float); return f"{v.mean():.2f} ± {v.std(ddof=1)/len(v)**.5:.2f}" if len(v)>1 else f"{v.mean():.2f}" if len(v) else "-"
G=collections.OrderedDict()
for f in sys.argv[1:]:
    for st,c,s,R in lives(f):
        g=lambda k:[x[2] for x in R if x[0]==k]
        acts,met=g("acts"),g("met"); N=len(acts)
        W={x[0]:x[2] for x in R if x[0][:2] in ("w ","v ")}
        w=[[float(W.get(f"w {a} {b}") or 0) for b in range(4)] for a in range(4)]
        right=sum(np.argmax(x)==a and sorted(x)[-1]-sorted(x)[-2]>=1 for a,x in enumerate(w)); wrong=sum(np.argmax(x)!=a and sorted(x)[-1]-sorted(x)[-2]>=1 for a,x in enumerate(w))
        vis=[];was=None
        for k,l,got in R:
            if k!="choice": continue
            n,a=map(int,l.split())
            if (n,a)!=was: vis.append((n,a,[]))
            vis[-1][2].append(got); was=(n,a)
        ok=[b for a,b in zip(acts[-6:],met[-6:]) ]
        late=[v for v in vis if v[0]>=N-6]
        fr=lambda V:np.mean([v[2][0]==v[1] for v in V]) if V else np.nan
        A=[a for a,b in zip(acts[-6:],met[-6:]) if b]
        L=dict(met=sum(met),n=N,learned=all(met[-6:]) and np.mean(acts[-6:])<=4.5,locked=not any(met[-6:]),acts=np.mean(A) if A else np.nan,first=fr(late),first0=fr([v for v in vis if v[0]<5]),w=w,way=g("on the way"),list=list(zip(acts,met)),right=right,wrong=wrong,vis=vis)
        G.setdefault((st,c),[]).append((s,L))
        print(st,c,s,f"met {sum(met)}/{N}",f"learned {int(L['learned'])} locked {int(L['locked'])} acts {L['acts']:.1f} first {L['first0']:.2f}>{L['first']:.2f} right {right} wrong {wrong}","acts"," ".join(f"{int(a)}{'' if b else 'x'}" for a,b in zip(acts,met)))
        print("     w"," | ".join(" ".join(f"{x:.1f}" for x in r) for r in w)," v"," ".join(f"{float(W.get(f'v {a}') or 0):.1f}" for a in range(4)))
print()
for (st,c),L in G.items():
    x=lambda k:[l[k] for _,l in L if l[k]==l[k]]
    print(f"{st:45s} {c:7s} n {len(L)} learned {sum(x('learned'))} locked {sum(x('locked'))} met {m(x('met'))} acts {m(x('acts'))} first {m(x('first0'))} > {m(x('first'))} right {m(x('right'))} wrong {m(x('wrong'))}")
def corr(x, y):
    """The slope of y over x with its error, and the correlation."""
    x, y = np.array(x, float), np.array(y, float)
    if len(x) < 4 or x.std() == 0 or y.std() == 0:
        return "-"
    b = np.cov(x, y)[0, 1] / x.var(ddof=1)
    rest = y - y.mean() - b * (x - x.mean())
    return f"{b:+.2f} ± {(rest @ rest / (len(x) - 2) / ((x - x.mean()) @ (x - x.mean()))) ** .5:.2f} (r {np.corrcoef(x, y)[0, 1]:+.2f}, n {len(x)})"
for (st, c), L in G.items():
    after = [next((i + 1 for i in range(l["n"] - 5) if all(b for _, b in l["list"][i:i + 6]) and np.mean([a for a, _ in l["list"][i:i + 6]]) <= 4.5), None) for _, l in L]
    gone = [i + 1 for _, l in L for i, (_, b) in enumerate(l["list"]) if not b]
    walk = [np.mean(l["way"][-6:]) for _, l in L]            # s: the mean walk of a life's last six needs, the shortest where the order is learned
    print(f"{st:45s} {c:7s} learned from need {m([a for a in after if a])}; needs given up {len(gone)}, at ranks {sorted(gone)}")
    if c not in ("wired", "frozen", "unpaid"):
        print(" " * 54 + "lead of the right want by situation, mV: " + "; ".join(m([l["w"][a][a] - max(x for b, x in enumerate(l["w"][a]) if b != a) for _, l in L]) for a in range(4)))
        print(" " * 54 + f"against the walk of the life (s): acts, last six {corr(walk, [l['acts'] for _, l in L])}; first need learned {corr([w for w, a in zip(walk, after) if a], [a for a in after if a])}")
base = {s: l for (st, c), L in G.items() if c == "unpaid" for s, l in L}
for (st, c), L in G.items():
    pairs = [(l, base[s]) for s, l in L if s in base]
    if c != "unpaid" and len(pairs) > 1:
        print(f"{st:45s} {c:7s} against unpaid, seed by seed (n {len(pairs)}): " + "; ".join(
            f"{name} {m([a[k] - b[k] for a, b in pairs if a[k] == a[k] and b[k] == b[k]])}" for name, k in (("right want first", "first"), ("acts", "acts"), ("needs met", "met"))))
if len(G)<=6:
    for (st,c),L in G.items():
        for nm,sel in (("early",lambda n:n<5),("late",lambda n:n>=5)):
            t=collections.Counter(); one=collections.Counter()
            for _,l in L:
                for n,a,ch in l["vis"]:
                    if sel(n):
                        one[a]+=1
                        for g in ch: t[a,g]+=1
            print(c,nm,{a:[t[a,b] for b in range(4)] for a in range(4)},"visits",dict(sorted(one.items())))
