"""Settings that are silent between situations of equal worth and pay nothing over a step there and back: 25 of `better` by 25 of `worse`, the best first. python dead_zone.py"""
import os

import numpy as np
from multiprocessing import Pool
UB=[.49,.505,.52,.54,.56];UF=[.5,1.2,2,3,4.5]
def one(a):
    os.environ.update(dict(x.split("=") for x in a.split()))
    from proto.lif.lang.viewer.rates import run_one
    N=150 if "LOW=2" not in a else 40; os.environ["CHANGES"]=str(N); end=300+1000*N
    b,*_=run_one(os.path.dirname(os.path.abspath(__file__)),"as is",0,False,end,[],{})
    e=np.arange(0,end+1,10); c=lambda n:np.histogram(b.spike_times(n),e)[0]/b.sizes[n]; T=lambda n:30+100*n
    s=np.array([c(f"sight_{i}") for i in range(6)]); k=[int(np.argmax(s[:,T(n)+30:T(n)+98].sum(1))) for n in range(N)]
    V={q:np.array([[c(f"{q}_{j}")[T(n)-2:T(n)+60].sum() for n in range(1,N)] for j in range(25)]) for q in("better","worse")}
    return a,k,V
if __name__=="__main__":
    A=["LOW=0","LOW=1","LOW=2 LEVEL=0.7","LOW=2 LEVEL=2","LOW=2 LEVEL=4"]
    with Pool(3,maxtasksperchild=1) as p: R=p.map(one,A,chunksize=1)
    rows=[]
    for i in range(25):
        for j in range(25):
            x=[];o=[]
            for a,k,V in R:
                vb,vw=V["better"][i],V["worse"][j]
                if "LOW=2" in a: x.append((vb.mean(),vw.mean(),(vb-vw).std(ddof=1))); continue
                g={}
                for n in range(1,len(k)):
                    if k[n]!=k[n-1]: g.setdefault((min(k[n],k[n-1]),max(k[n],k[n-1])),{}).setdefault(k[n]>k[n-1],[]).append((vb[n-1],vw[n-1]))
                P=[(np.mean(y[True],0),np.mean(y[False],0),z) for z,y in g.items() if len(y)==2]
                net=np.array([u[0]+w[0]-u[1]-w[1] for u,w,_ in P]); o.append((net.mean(),abs(net).mean(),np.mean([u[0] for u,w,_ in P]),np.mean([u[0] for u,w,z in P if z[1]-z[0]==1])))
            rows.append((sum(m[1]/max(m[2],1) for m in o)+.15*sum(max(0,t[0]-.7)+max(0,t[1]-.7) for t in x),i,j,o,x))
    rows.sort(key=lambda r:r[0])
    for r in rows[:14]: print(f"better {UB[r[1]//5]}/{UF[r[1]%5]} worse {UB[r[2]//5]}/{UF[r[2]%5]} | ordinary net {r[3][0][0]:+.1f} of {r[3][0][2]:.1f} (one step {r[3][0][3]:.1f}) | low net {r[3][1][0]:+.1f} of {r[3][1][2]:.1f} (one step {r[3][1][3]:.1f}) | equal: "+" ; ".join(f"{b:.1f} {w:.1f} sd {s:.1f}" for b,w,s in r[4]))
