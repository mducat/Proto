"""The need a bench life's order holds from (six in a row met, 4.5 acts or fewer on average), whether the last six keep it, the needs lost and the slips from the seventh need after. bench_holds.py ROWS.json [CONDITION]"""
import json,sys,numpy as np
from collections import Counter,defaultdict
R={0:0,1:1,2:0,3:2,4:2,5:3}
def read(f,only=None):
  d=json.load(open(f,encoding="utf8"))["rows"]
  for cond,rows in d.items():
    if only and cond!=only: continue
    F=[]
    for r in rows:
        c=Counter();met={};w=defaultdict(dict);un=[]
        for k,l,_,g,*_ in r["trace"]:
            if k=="choice":c[int(l.split()[0])]+=1
            elif k=="met":met[int(l)]=g
            elif k.startswith("now "):w[tuple(k.split()[1:])][int(l)]=g
        n=len(met);acts=[c[i] for i in range(n)];m=[met[i] for i in range(n)]
        fi=next((i for i in range(n-5) if all(m[i:i+6]) and np.mean(acts[i:i+6])<=4.5),np.nan)
        end=all(m[-6:]) and np.mean(acts[-6:])<=4.5
        slips=[(i,acts[i],m[i]) for i in range(n) if not np.isnan(fi) and i>=fi+6 and (acts[i]>4 or not m[i])]
        F.append(fi);print(cond,r["seed"],"holds",fi,"end",end,"lost",[i for i in range(n) if not m[i]],"slips",slips)
    print(cond,"holds from %.1f ± %.1f"%(np.nanmean(F),np.nanstd(F,ddof=1)/len(F)**.5))
read(sys.argv[1],*(sys.argv[2:]))
