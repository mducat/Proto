"""The first event that can have written a want at each pattern of the senses, against the patterns held (locked.py's count), on the rows of the two-senses bench. first_writer.py ROWS.json ..."""
import json,sys,numpy as np
from collections import Counter,defaultdict
R={0:0,1:1,2:0,3:2,4:2,5:3}
rows=[r for f in sys.argv[1:] for some in json.load(open(f,encoding="utf8"))["rows"].values() for r in some]
tab=Counter();samewant=Counter();kinds=Counter();four=[0,0,0,0];lastq=[];perlife=[];useless=defaultdict(list);bypat=Counter();chance=[0,0,0,0]
for r in rows:
    A=[];met={}
    for k,l,_,g,*_ in r["trace"]:
        if k=="choice":A.append(dict(n=int(l.split()[0]),w=g,p=None,b=0.0,paid=False))
        elif k=="pattern":A[-1]["p"]=g
        elif k=="rise act":A[-1]["b"]=g or 0.0
        elif k=="met":met[int(l)]=g
    N=len(met)
    for i,a in enumerate(A):
        if (i+1==len(A) or A[i+1]["n"]!=a["n"]) and met[a["n"]]: a["paid"]=True
    right=lambda a:a["w"]==R[a["p"]%6]
    late=[a for a in A if a["n"]>=N//2];held={}
    for p in {a["p"] for a in late}:
        here=[a for a in late if a["p"]==p];w,k=Counter(a["w"] for a in here).most_common(1)[0]
        if w!=R[p%6] and len(here)>=4 and k>=.9*len(here): held[p]=w
    perlife.append(len(held));first={}
    for i,a in enumerate(A):
        p=a["p"];ev=None
        if p in first: continue
        nx=A[i+1] if i+1<len(A) and A[i+1]["n"]==a["n"] else None
        if right(a) and (a["paid"] or a["b"]>5): ev="right paid"
        elif not right(a) and a["b"]>5: ev="own pay"
        elif not right(a) and nx and nx["p"]!=p and (nx["paid"] or nx["b"]>20): ev="next act, sibling" if nx["p"]%6==p%6 else "next act, elsewhere"
        if ev: first[p]=(ev,a["w"],a["n"])
    for p in {a["p"] for a in A}:
        ev=first.get(p,("none",None,None));tab[ev[0],p in held]+=1
        if ev[0]=="next act, sibling": bypat[p%6,p in held]+=1
        if p in held: samewant[ev[0],ev[1]==held[p]]+=1; kinds[ev[0],p%6,ev[2]//24 if ev[2] is not None else None]+=1
    need=defaultdict(list)
    for a in A: need[a["n"]].append(a)
    q=[0]*8
    for n in range(N):
        if n>=3*N//4:
            ok=len(need[n])==4 and met[n] and all(map(right,need[n]));t=any(a["p"] in held for a in need[n]);four[2*t]+=ok;four[2*t+1]+=1
print("held a life",perlife,sum(perlife))
for e in ("right paid","own pay","next act, sibling","next act, elsewhere","none"): print(f"{e:22s} held {tab[e,True]:3d} of {tab[e,True]+tab[e,False]}")
print("the held want is the one first written:",dict(samewant));print("held by first event, situation, quarter-of-24:",dict(kinds));print("next act at a sibling, by situation:",{k:(bypat[k,True],bypat[k,True]+bypat[k,False]) for k in (0,1,2,3,4,5)})
print("last quarter, four right acts: no held situation touched %d of %d; one touched %d of %d"%tuple(four))
