"""Runs of S15's bench kept cell by cell: the spikes of the store's areas over the windows the protocol reads (the cells recruited
with a token, those firing when a fact is written, those lit at an ask, a hop), with the row a run of the same seed measures.
A trace, not an experiment: nothing is tuned here, and the rows are those `run` gives for the same conditions and seeds.

    python kept.py FOLDER "CONDITION;CONDITION" SEEDS OUT_PREFIX       (SEEDS: 0,1 or 0:8; a GPU; one batch)

Per condition and seed: OUT_<condition>_<seed>.npz (per area its spikes as steps and cells) and .json (the row's measures and
trace, and every read's kind, label and window). Read by sets.py."""
import gc, json, os, sys, time, traceback
import numpy as np

folder, conds, out = sys.argv[1], [c.strip() for c in sys.argv[2].split(";") if c.strip()], sys.argv[4]
seeds = list(range(*map(int, sys.argv[3].split(":")))) if ":" in sys.argv[3] else [int(x) for x in sys.argv[3].split(",")]
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)   # a machine just rented has no results/ yet

from proto.lif.lang.runner.protocol import experiment
from proto.lif.sim.gpu import GpuBatch

AREAS = ["shown", "current", "link_on", "link_back"]
e = experiment(folder)
built = {c: e.build(c) for c in conds}
jobs = [(c, s) for c in conds for s in seeds]
plans = [e.schedule(job) for job in jobs]
batch = GpuBatch([(built[c][1], s) for c, s in jobs], built[conds[0]][0])
for copy in batch.copies:
    copy.learning(False)
    copy.watch([n for n in dict.fromkeys([*e.reads, *AREAS]) if n in copy.sizes])
print("%d copies, %d neurons each, %.0f s the longest" % (len(jobs), sum(p.size for p in built[conds[0]][1].populations), max(end for _, end, _ in plans) / 1000), flush=True)
t0 = time.time()
batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
batch.net._flush(only_if_full=False)
print("played in %.1f min" % ((time.time() - t0) / 60), flush=True)

for copy, (_, _, info), (cond, seed) in zip(batch.copies, plans, jobs):
    stem = "%s_%s_%d" % (out, cond.replace(" ", "_"), seed)
    try:
        keep = {"dt": np.array(copy.config.dt)}
        steps, bounds = copy.net.stretches()
        for area in AREAS:
            where = copy._global(area)
            n = where.stop - where.start
            ts, cs = [], []
            for s, bound in zip(steps, bounds):
                lo, hi = bound[where.start], bound[where.stop]
                ts.append(np.asarray(s[lo:hi]).astype(np.int32))
                cs.append(np.repeat(np.arange(n, dtype=np.int32), np.diff(bound[where.start:where.stop + 1])))
            keep["steps_" + area] = np.concatenate(ts) if ts else np.zeros(0, np.int32)
            keep["cells_" + area] = np.concatenate(cs) if cs else np.zeros(0, np.int32)
            keep["n_" + area] = np.array(n)
        np.savez_compressed(stem + ".npz", **keep)
        del keep
    except Exception:
        traceback.print_exc(); sys.stderr.flush()
    try:
        reads = [[str(r.get("kind")), str(r.get("label")), [float(x) for x in r["window"]], str(r.get("stem"))] for r in info["reads"] if "window" in r]
        row = e._measure(copy, info, cond)
        json.dump({"seed": seed, "condition": cond, "measures": {k: v for k, v in row.items() if k not in ("trace", "questions", "expects")},
                   "trace": row.get("trace"), "reads": reads}, open(stem + ".json", "w"), default=str)
        print("%-34s seed %2d: %s" % (cond, seed, "  ".join("%s %.2f" % (k, v) for k, v in row.items() if isinstance(v, float))), flush=True)
    except Exception:
        traceback.print_exc(); sys.stderr.flush()
    copy._times = {}
    gc.collect()
del batch
gc.collect()
