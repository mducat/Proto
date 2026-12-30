"""scan.py 'K=V ...' ...: 25 settings of better and of worse in each, on changes of every size; spikes a cell a change"""
import os
import sys

import numpy as np
from multiprocessing import Pool
W=[1.5,2,2.5,3.5,4.5,6];UB=[.46,.47,.48,.49,.50];UF=[.5,1.2,2,3,4.5]
def one(a):
    os.environ.update(dict(x.split("=") for x in a.split()))
    from proto.lif.lang.viewer.rates import run_one
    N=150; end=300+1000*N
    b,*_=run_one(os.path.dirname(os.path.abspath(__file__)),"as is",0,False,end,[],{})
    B=10; e=np.arange(0,end+1,B); c=lambda n:np.histogram(b.spike_times(n),e)[0]/b.sizes[n]
    s=np.array([c(f"sight_{i}") for i in range(6)]); T=lambda n:30+100*n
    k=[int(np.argmax(s[:,T(n)+30:T(n)+98].sum(1))) for n in range(N)]
    lv=lambda x:" ".join("%.0f"%np.mean([x[T(n)+50:T(n)+98].mean()*100 for n in range(1,N) if k[n]==i]) for i in range(6))
    D=np.array([W[k[n]]-W[k[n-1]] for n in range(1,N)])
    out={"a":a,"k":k,"rates":{n:lv(c(n)) for n in("worth","now","lately")}}
    for q in("better","worse"):
        out[q]=[]
        for j in range(25):
            x=c(f"{q}_{j}"); out[q].append(([float(x[T(n)-2:T(n)+50].sum()) for n in range(1,N)],float(np.mean([x[T(n)+60:T(n)+98].mean()*100 for n in range(1,N)]))))
    return out,D.tolist()
if __name__=="__main__":
    with Pool(3,maxtasksperchild=1) as p: R=list(p.imap(one,sys.argv[1:]))
    for o,D in R:
        k=o["k"]; print("==",o["a"],o["rates"])
        up=[n for n in range(1,150) if k[n]>k[n-1]]; dn=[n for n in range(1,150) if k[n]<k[n-1]]
        def by(v,ix):
            g={}
            for n in ix: g.setdefault((min(k[n],k[n-1]),max(k[n],k[n-1])),[]).append(v[n-1])
            return {x:np.mean(y) for x,y in g.items()}
        rows=[]
        for i in range(25):
            vb,rb=o["better"][i]; bu,bd=by(vb,up),by(vb,dn)
            for j in range(25):
                vw,rw=o["worse"][j]; wu,wd=by(vw,up),by(vw,dn); P=[x for x in bu if x in wd]
                net=np.array([bu[x]+bd[x]-wu[x]-wd[x] for x in P]); pay=np.array([bu[x] for x in P])
                rows.append((abs(net).mean()+50*max(0,max(rb,rw)-.3),i,j,net.mean(),net.std(ddof=1)/len(P)**.5,pay.mean(),wu and np.mean([wd[x] for x in P]),rb,rw,{str(x):(round(bu[x]),round(wd[x])) for x in sorted(P)}))
        rows.sort(key=lambda r:r[0])
        for r in rows[:6]: print(f"  better {UB[r[1]//5]}/{UF[r[1]%5]} worse {UB[r[2]//5]}/{UF[r[2]%5]} net there and back {r[3]:+.1f} +- {r[4]:.1f} of {r[5]:.1f} paid, {r[6]:.1f} taken; rest {r[7]:.2f} {r[8]:.2f}")
        print("   by pair (paid, taken):",rows[0][-1])
        print("   better .50/.5 with worse:"," ".join(f"{UB[r[2]//5]}/{UF[r[2]%5]}:{r[3]:+.1f}({r[8]:.1f})" for r in sorted(rows,key=lambda r:r[2]) if r[1]==20))
