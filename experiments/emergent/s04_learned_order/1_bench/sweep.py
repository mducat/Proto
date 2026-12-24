"""python sweep.py OUT [COPIES]: S04.1 with the values of its rule moved by 20 % (learned, reversed), seeds 12 to 19.
From the root of the project; writes OUT.txt and OUT.json."""
import sys,os,time,json,numpy as np
from proto.lif.lang.runner import protocol as PR
from proto.lif.lang.runner.protocol import experiment
from proto.lif.sim.gpu import GpuBatch, listen
from proto.lif.live import play_live
F="experiments/emergent/s04_learned_order/1_bench"; SEEDS=range(12,20); os.environ["QUESTIONS"]="60"
base={"ETA":1e-4,"COST":4e-4,"TRACE":5000,"AFTER":1000,"W0":2,"TIRED":0.05}
V=[("as written",{})]+[(f"{k} {s:+d} %",{k:repr(v*(1+s/100))}) for k,v in base.items() for s in (-20,20)]+[("AFTER 3000",{"AFTER":"3000"})]
jobs=[]
for name,kv in V:
    old=dict(os.environ); os.environ.update(kv); PR._loaded.clear(); e=experiment(F)
    for c in ("learned","reversed"):
        cfg,circ=e.build(c)
        for s in SEEDS: jobs.append((name,c,s,cfg,circ,e.live((c,s))))
    os.environ.clear(); os.environ.update(old)
out=[]; t=time.time(); N=int(sys.argv[2]) if len(sys.argv)>2 else 104
for i in range(0,len(jobs),N):
    J=jobs[i:i+N]; b=GpuBatch([(j[4],j[2]) for j in J],J[0][3])
    for c in b.copies: c.learning(False)
    adv,times=listen(b.net,b.copies); play_live([j[5] for j in J],b.copies,adv,times); b.net._flush(only_if_full=False)
    for j in J:
        r=j[5].run.reads; g=lambda k:[x["got"] for x in r if x.get("kind")==k]
        out.append(dict(value=j[0],condition=j[1],seed=j[2],right=g("right"),own_first=g("own first")))
    json.dump(out,open(sys.argv[1]+".json","w"))
with open(sys.argv[1]+".txt","w",encoding="utf-8") as f:
    print("# S04.1's rule moved: last 25 questions right, mean ± standard error over seeds 12 to 19; lives ending in the rewarded order",file=f)
    for name,_ in V:
        l=[]
        for c in ("learned","reversed"):
            R=[o for o in out if o["value"]==name and o["condition"]==c]; x=np.array([np.mean(o["right"][-25:]) for o in R]); a=[np.mean(o["own_first"][-10:]) for o in R]
            l.append(f"{c} {x.mean():.2f} ± {x.std(ddof=1)/len(x)**.5:.2f}, {sum((v>.8) if c=='learned' else (v<.2) for v in a)} of {len(a)}")
        print(f"{name:12s} "+" | ".join(l),file=f)
    print("wall",round(time.time()-t),file=f)
