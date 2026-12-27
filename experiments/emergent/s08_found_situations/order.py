"""`python order.py FILE_gpu.json ...`: for each rewarded life, the need from which each pattern's first want stays right, by the body's senses (0 on the
way or nowhere, 1 at the thing, 2 at the store; + 3 with it in hand), and how often it is right before that, a pattern of the same body senses known or not."""
import collections
import json
import sys

import numpy as np

for f in sys.argv[1:]:
    rows=json.load(open(f,encoding="utf8"))["rows"]
    for r in rows["recruited"]:
        V=[];cur=None
        for x in r["trace"]:
            if x[0]=="choice": cur=[*map(int,x[1].split()),x[3],None]; V.append(cur)
            if x[0]=="pattern" and cur: cur[3]=x[3]
        first=[];pre=None
        for n,s,w,p in V:
            if (n,p)!=pre: first.append((n,p,w==s))
            pre=(n,p)
        by=collections.defaultdict(list)
        for n,p,ok in first: by[p].append((n,ok))
        # need from which a pattern's first want stays right
        m={p:next((v[i][0]+1 for i in range(len(v)) if all(o for _,o in v[i:])),None) for p,v in by.items()}
        out={}
        for body in sorted({p%6 for p in m}): out[body]=sorted(m[p] for p in m if p%6==body and m[p])
        print(f[23:-9],r["seed"],"need each pattern is right for good, by body senses:",out)
        with_,without=[],[]
        for n,p,ok in first:
            if m[p] and n+1<m[p]:
                (with_ if any(m[q] and m[q]<=n+1 for q in m if q!=p and q%6==p%6) else without).append(ok)
        r["c"]=(np.mean(with_) if with_ else np.nan,np.mean(without) if without else np.nan,len(with_),len(without)); print("    right first while not yet known: sibling known %.2f (%d), none known %.2f (%d)"%(r["c"][0],r["c"][2],r["c"][1],r["c"][3]))
