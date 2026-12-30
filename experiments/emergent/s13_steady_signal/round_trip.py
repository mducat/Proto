"""What each situation that comes pays, in one life played on the GPU with its spikes.

    python round_trip.py CONDITION SEED END_MS FROM_NEED TO_NEED

For each act: the units of the situations that light (ms from the choice), the worth then, and the spikes a cell of `better` and `worse` fires over the 600 ms from each."""
import os
import re
import sys
from pathlib import Path

import numpy as np

cond,seed,end,a,z=sys.argv[1],*map(int,sys.argv[2:6]); os.environ.setdefault("NEEDS_MET","48"); os.environ["WEIGH"]="0"
from proto.lif.lang.viewer.rates import run_one
b,*_=run_one(str(Path(__file__).parent / "1_bench"),cond,seed,True,end,[],{})
B=10; e=np.arange(0,end+1,B); r=lambda n:np.histogram(b.spike_times(n),e)[0]/b.sizes[n]/(B/1000)
R={n:r(n) for n in("better","worse","reward","new_question","worth","now","lately","moving","arrived","gained")}
aims=np.array([r(f"aims_{i}") for i in range(4)]); go=np.array([r(f"go_{i}") for i in range(4)])
S=sorted((n for n in b.sizes if re.fullmatch(r"sight_\d+",n)),key=lambda n:int(n.split("_")[1])); si=np.array([r(n) for n in S])
rise=lambda x,th,g:[(t,k) for t in range(20,x.shape[1]) for k in np.where((x[:,t]>th)&~(x[:,t-g:t]>th).any(1))[0]]
ch=rise(aims,60,20); lit=rise(np.apply_along_axis(lambda v:np.convolve(v,np.ones(2)/2,"same"),1,si),40,10)
nq=R["new_question"]>30; st=[t for t in range(20,len(nq)) if nq[t] and not nq[t-20:t].any()]; need=lambda t:sum(s<=t for s in st)-1
for (t,k),(u,_) in zip(ch,ch[1:]+[(len(e)-60,0)]):
    if not a<=need(t)<=z: continue
    here=[(x,s) for x,s in lit if t-15<=x<u-15]; parts=[]
    for (x,s),(y,_) in zip(here,here[1:]+[(u-15,0)]):
        w=R["worth"][min(x+15,len(e)-1):max(x+16,min(y,x+60))].mean()
        parts.append(f"{(x-t)*B:+d} u{s} worth {w:.0f}Hz: better {R['better'][x:min(y,x+60)].sum()*.01:.1f} worse {R['worse'][x:min(y,x+60)].sum()*.01:.1f}")
    print(f"n{need(t)} {t*B/1000:6.1f}s -> {k} | "+" ; ".join(parts)+f" | whole act: better {R['better'][t:u].sum()*.01:.1f}")
