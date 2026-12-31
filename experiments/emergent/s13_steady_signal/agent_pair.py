"""The agent with the repaired signal against S08's, seed by seed (`results/s13_2_agent_{rec,s08}_*_gpu.json`): the need the order holds from, the needs lost, the acts of the life, the strongest wrong want on the four situations' own
units at the end, their worths, and `better` after the right act of each situation from need 24 on, and after the wrong ones. Run from the root of the repository."""
import json,glob,numpy as np
from collections import Counter,defaultdict
R={0:0,1:1,2:0,3:2,4:2,5:3}
def lives(tag): return {r["seed"]:r for f in sorted(glob.glob(f"results/s13_2_agent_{tag}_?_gpu.json")) for rows in json.load(open(f,encoding="utf8"))["rows"].values() for r in rows}
def m(r):
    A=[];W=defaultdict(dict)
    for k,l,_,g,*_ in r["trace"]:
        if k=="choice":A.append([int(l.split()[0]),g,None,None,None])
        elif k in("pattern","case","rise act") and A:A[-1][{"pattern":2,"case":3,"rise act":4}[k]]=g
        elif k.startswith("now "):W[tuple(k.split()[1:])][int(l)]=g
    met=[not q["failed"] for q in r["questions"] if q["kind"]=="met"];n=len(met);c=Counter(a[0] for a in A)
    fi=next((i for i in range(n-5) if all(met[i:i+6]) and np.mean([c[j] for j in range(i,i+6)])<=4.5),np.nan)
    own={p:Counter(u for _,u in {(a[0],a[3]) for a in A if a[2]==p and a[3] is not None}).most_common(1)[0][0] for p in {a[2] for a in A if a[2] in(0,1,4,5)}}
    last=lambda u,b:W[str(u),str(b)][max(W[str(u),str(b)])]
    wrong=max(last(u,b) for p,u in own.items() for b in range(4) if b!=R[p])
    v={p:W["v",str(u)][max(W["v",str(u)])] for p,u in own.items() if W["v",str(u)]}
    # signal after right steps once the order holds, and after wrong acts
    st=defaultdict(list)
    for a in A:
        if a[0]>=24 and a[4] is not None: st[("right" if a[1]==R[a[2]%6] else "wrong",a[2])].append(a[4])
    un=[a[4] for a in A if a[1]!=R[(a[2] or 0)%6] and a[4] is not None]
    return dict(first=fi,lost=n-sum(met),acts=len(A),wrong=wrong,v0=v.get(0,np.nan),v1=v.get(1,np.nan),v4=v.get(4,np.nan),v5=v.get(5,np.nan),after_go=np.mean(st["right",0] or [np.nan]),after_take=np.mean(st["right",1] or [np.nan]),after_back=np.mean(st["right",4] or [np.nan]),wrong_better=np.mean(un),wrong_over5=sum(x>5 for x in un))
a,b=lives("rec"),lives("s08")
A={s:m(r) for s,r in a.items()};B={s:m(r) for s,r in b.items()}
e=lambda v:f"{np.nanmean(v):.2f} ± {np.nanstd(v,ddof=1)/len(v)**.5:.2f}"
for k in A[0]: print(f"{k:12s} S13 {e([A[s][k] for s in A])}   S08 {e([B[s][k] for s in A])}   paired {e([A[s][k]-B[s][k] for s in A])}")
