"""`python leads.py SEEDS "BY=1 REL_IN=1 FROM=1.8" ... [--gpu N]` (from the root): the store alone of 3_silent at each setting, with one fact
of a relation (ONE_FACT=1) and with the six (0). `known`: questions that have an answer, named right; `silent`: those that have none, nothing
named. Means and standard errors over the seeds; the rows are kept in results/tuning/3_silent.jsonl (runner.tune) and not played twice."""
import sys

import numpy as np

from proto.lif.lang.runner import tune
from proto.lif.lang.viewer.page import resolve

if __name__ == "__main__":
    args = sys.argv[1:]
    gpu = args.pop(args.index("--gpu") + 1) if "--gpu" in args else "auto"
    args = [a for a in args if a != "--gpu"]
    seeds, asked = tune.seeds_of(args[0]), args[1:]
    folder = resolve("experiments/emergent/s09_recruited_memory/3_silent")
    settings = [{**dict(kv.split("=") for kv in a.split()), "NEEDS_MET": "0", "ONE_FACT": one} for a in asked for one in ("1", "0")]
    told = [tune._call(str(folder), s, ["recruited"], [], None, True) for s in settings]
    store = tune.STORE / f"{folder.name}.jsonl"
    rows = tune.gather(folder, settings, told, ["recruited"], seeds, gpu, tune.protocol_print(folder), store, tune.load(store), False)

    def says(values, questions):
        return f"{np.nanmean(values):.3f} ± {np.nanstd(values, ddof=1) / len(values) ** 0.5:.3f} of {questions * len(values)}"

    print(f"seeds {seeds}\n{'setting':42}{'one fact: known':>26}{'one fact: silent':>26}{'six facts: known':>26}   seeds that lose a known fact")
    for n, a in enumerate(asked):
        one, six = ([rows[2 * n + k]["recruited"][s] for s in seeds] for k in (0, 1))
        known = [[(r["taught"] + r["kept"]) / 2 for r in of] for of in (one, six)]
        print(f"{a:42}{says(known[0], 4):>26}{says([r['silent'] for r in one], 8):>26}{says(known[1], 12):>26}   "
              + ",".join(str(s) for s, x, y in zip(seeds, *known) if min(x, y) < 1))
