"""`python redraw.py FILE_gpu.json ...`: the useless acts of the last third of the rewarded lives of 2_distractors."""
import json
import sys

import numpy as np

# useless acts in the last third of the rewarded lives: a `go` made where the body already is (the side is drawn again), against the others; and what `better` gave after
for f in sys.argv[1:]:
    for r in json.load(open(f,encoding="utf8"))["rows"]["recruited"]:
        V=[];cur=None
        for x in r["trace"]:
            if x[0]=="choice": cur=[*map(int,x[1].split()),x[3],None,None]; V.append(cur)
            if x[0]=="pattern" and cur: cur[3]=x[3]
            if x[0]=="rise act" and cur: cur[4]=x[3]
        N=max(v[0] for v in V)+1; red=[];oth=[]
        for i,(n,s,w,p,b) in enumerate(V):
            if n<N*2/3 or w==s: continue
            nxt=V[i+1] if i+1<len(V) and V[i+1][0]==n else None
            stay=(s==1 and w==0) or (s==3 and w==2)
            (red if stay else oth).append((b or 0,nxt is not None and nxt[3]!=p))
        q=lambda L:"%d (side changed %d; `better` when it did %.0f Hz, when not %.0f)"%(len(L),sum(c for _,c in L),np.mean([b for b,c in L if c] or [np.nan]),np.mean([b for b,c in L if not c] or [np.nan]))
        print(f[23:-9],r["seed"],"last third: go again on the spot",q(red),"| other useless",len(oth),"mean better %.0f"%np.mean([b for b,_ in oth] or [np.nan]))
