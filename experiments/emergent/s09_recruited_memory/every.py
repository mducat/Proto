"""`python every.py SEEDS ["BY=2 REL_IN=2 FROM=0.9 FROM_SHOWN=0.9" ...] [--gpu N]` (from the root): 3_silent's store (as written, or at each setting
given) with one fact, two and six; every thing asked for every relation, and for none. Questions answered as they should, means and standard
errors over the seeds (a life's questions of a kind are averaged first)."""
import sys

import numpy as np

from proto.lif.lang.runner import tune
from proto.lif.lang.viewer.page import resolve

if __name__ == "__main__":
    args = sys.argv[1:]
    gpu = args.pop(args.index("--gpu") + 1) if "--gpu" in args else "auto"
    args = [a for a in args if a != "--gpu"]
    if args[0].startswith("report:"):
        seeds = list(range(*map(int, args[0].split(":")[1:])))
    else:
        seeds = tune.seeds_of(args[0])
    asked, stores = [*args[1:]] or [""], {"one fact": ("1", "2"), "two facts": ("1", "1"), "six facts": ("0", "1")}
    folder = resolve("experiments/emergent/s09_recruited_memory/3_silent")
    settings = [{**dict(kv.split("=") for kv in a.split()), "NEEDS_MET": "0", "ONE_FACT": one, "EVERY": every}
                for a in asked for one, every in stores.values()]
    told = [tune._call(str(folder), s, ["recruited"], [], None, True) for s in settings]
    store = tune.STORE / f"{folder.name}.jsonl"
    rows = iter(tune.gather(folder, settings, told, ["recruited"], seeds, gpu, tune.protocol_print(folder), store, tune.load(store), False))
    kinds = ("has", "lacks", "bare", "alone")
    print(f"seeds {seeds}\n{'setting':42}{'store':12}" + "".join(f"{k:>18}" for k in kinds) + "   seeds with a wrong answer")
    for a in asked:
        for name in stores:
            of = next(rows)
            got = {k: np.array([of["recruited", s][k] for s in seeds], float) for k in kinds}
            says = [f"{np.nanmean(v):.3f} ± {np.nanstd(v, ddof=1) / len(v) ** 0.5:.3f}" if np.isfinite(v).any() else "" for v in got.values()]
            print(f"{a or 'as written':42}{name:12}" + "".join(f"{x:>18}" for x in says) + "   "
                  + ",".join(str(s) for n, s in enumerate(seeds) if any(v[n] < 1 for v in got.values())))
