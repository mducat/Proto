"""python rise.py W0,W1,W2,W3 (from the root): the wired bench, worths frozen at these weights; `better` in 100 ms bins from each situation's onset (CPU). BEFORE in the environment."""
import sys,os,warnings; warnings.simplefilter("ignore")
import dataclasses, numpy as np
os.environ.update(NEEDS_MET="1")
W=[float(x) for x in sys.argv[1].split(",")]
from proto.lif.view.motifs import common
from proto.lif.lang.viewer import rates
make=common.make_bench
def patched(whole,c,seed,gpu):
    ps=[]
    n=0
    for q in whole.projections:
        if q.name.startswith("sight_") and q.target=="worth" and "rewarded" in q.name: q=dataclasses.replace(q,weight=W[int(q.name.split("_")[1])]); n+=1
        ps.append(q)
    assert n==4
    return make(dataclasses.replace(whole,projections=type(whole.projections)(ps)),c,seed,gpu)
common.make_bench=patched
b,net,logic,reads,end=rates.run_one("experiments/emergent/s07_learned_errand/1_bench","wired",0,False)
def st(n):
    t=b.spike_times(n); return np.sort(np.asarray(getattr(t,"t",t),float))
be,wo=st("better"),st("worth")
out=[]
for s in range(4):
    t=st(f"held_in_{s}"); o=t[0]
    out.append(f"  into {s} ({W[s-1] if s else '-'}>{W[s]}): better "+" ".join(f"{len(be[(be>=o+a)&(be<o+a+100)])/10:.0f}" for a in range(0,1000,100))+"   worth "+" ".join(f"{len(wo[(wo>=o+a)&(wo<o+a+100)])/10:.0f}" for a in (0,200,400,800)))
print("BEFORE",os.environ.get("BEFORE","as written"),W); print("\n".join(out))
