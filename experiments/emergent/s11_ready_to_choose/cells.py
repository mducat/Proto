"""Lives of S11's agent kept cell by cell: the spikes of the store's four areas, of the signal that pays a want and of what drives an
ask and a note, and at the end the bound synapses by pair of populations. A trace, not an experiment: nothing is measured or tuned
here, and the lives are those a run of the same seeds gives.

    python cells.py FOLDER CONDITION SEEDS OUT_PREFIX       (SEEDS: 4,6,9; a GPU; env NEEDS_MET=0 for the showing and its checks alone)

Per seed: OUT_seed.npz (per population its spikes as steps and cells), OUT_seed_syn.npz (the bound synapses: "w A>B" their cells in A
and in B, "v A>B" their weights) and OUT_seed.json (the row's measures and trace, and every read's kind, label and window).
Read by slow_facts.py (what makes a fact slow to light)."""
import gc, json, os, sys, time, traceback
import numpy as np

os.environ.setdefault("LIT", "1")
os.environ.setdefault("NEEDS_MET", "24")
folder, cond, seeds, out = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], sys.argv[4]
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)   # a machine just rented has no results/ yet

from proto.lif.lang.runner.protocol import experiment
from proto.lif.live import play_live
from proto.lif.sim.gpu import GpuBatch, listen
from proto.memory import tree_memory


def held(what):
    try: print("  [%s] %s: this process holds %.2f GB" % (time.strftime("%H:%M:%S"), what, tree_memory(os.getpid())), flush=True)
    except Exception: print("  [%s] %s" % (time.strftime("%H:%M:%S"), what), flush=True)


AREAS = ["shown", "current", "link_on", "link_back"]
EXTRA = ["better", "worse", "worth", "before", "lately", "reward", "nothing_came", "felt"]   # the signal that pays a want, cell by cell too
# ... and what drives an ask and a note (small populations): which of them was missing when a hop failed
import re
SIGNALS = re.compile(r"(relation|inverse|need|need_now|feature|beat|note|aims)_\d+|kind_cue|new_link|write_link|naming_first|naming_second|naming_note|cueing|wipe_shown|wipe_current|wipe_links|answered|begun|kick|querying|lull|renewed|on_pool|back_pool|on_brake|on_used|shown_pool|current_pool|one_stands|fresh|writing|facing|minding|seeking|kin|clear_link|clear_shown|clear_current|new_question|fact_lit|found|known_already|disowned")
e = experiment(folder)
config, circuit = e.build(cond)
jobs = [(cond, s) for s in seeds]
lives = [e.live(j) for j in jobs]
batch = GpuBatch([(circuit, s) for s in seeds], config)
for copy in batch.copies:
    copy.learning(False)
    copy.watch([n for n in dict.fromkeys([*e.reads, *AREAS, *EXTRA, *(x for x in copy.sizes if SIGNALS.fullmatch(x))]) if n in copy.sizes])
advance, times = listen(batch.net, batch.copies)
held("built")
t0 = time.time()
play_live(lives, batch.copies, advance, times)
batch.net._flush(only_if_full=False)
print("played in %.1f min" % ((time.time() - t0) / 60), flush=True)
held("played")

for copy, live, (_, seed) in zip(batch.copies, lives, jobs):
    try:  # the spikes of each area, cell by cell
        keep = {"dt": np.array(copy.config.dt)}
        steps, bounds = copy.net.stretches()
        for area in [*AREAS, *(x for x in EXTRA if x in copy.sizes), *(x for x in copy.sizes if SIGNALS.fullmatch(x))]:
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
            del ts, cs
            if area in AREAS or area in EXTRA:
                print("seed %d %s: %d cells, %d spikes kept" % (seed, area, n, len(keep["steps_" + area])), flush=True)
        np.savez_compressed("%s_%d.npz" % (out, seed), **keep)
        del keep
        gc.collect()
        held("seed %d, spikes saved" % seed)
    except Exception:
        traceback.print_exc(); sys.stderr.flush()
    try:  # the bound synapses as they stand, by pair of populations (sorted by pair: no mask a pair)
        net, keep = copy.net, {}
        a, b = copy._range("bind")
        pre = (np.asarray(net.host["bind"][0][a:b]) - copy.offset).astype(np.int32)
        post = (np.asarray(net.host["bind"][1][a:b]) - copy.offset).astype(np.int32)
        w = net.bound_weights(a, b).get().astype(np.float32)
        names = sorted(copy.slices, key=lambda name: copy.slices[name].start)
        starts = np.array([copy.slices[name].start for name in names])
        code = (np.searchsorted(starts, pre, side="right") - 1).astype(np.int64) * len(names) + (np.searchsorted(starts, post, side="right") - 1)
        order = np.argsort(code, kind="stable")
        code = code[order]
        cuts = np.flatnonzero(np.diff(code)) + 1
        listing = []
        for lo, hi in zip(np.r_[0, cuts], np.r_[cuts, len(code)]):
            i, j = divmod(int(code[lo]), len(names))
            mine = order[lo:hi]
            key = "%s>%s" % (names[i], names[j])
            keep["w " + key] = np.stack([pre[mine] - copy.slices[names[i]].start, post[mine] - copy.slices[names[j]].start]).astype(np.int32)
            keep["v " + key] = w[mine]
            listing.append((key, int(hi - lo), int((w[mine] > 0.05).sum())))
        np.savez_compressed("%s_%d_syn.npz" % (out, seed), **keep)
        print("seed %d: %d bound synapses in %d pairs; (pair, synapses, written over 0.05 mV) of the areas: %s"
              % (seed, len(code), len(listing), [x for x in listing if x[0].split(">")[0] in AREAS and x[0].split(">")[1] in AREAS]), flush=True)
        del keep, pre, post, w, code, order
        gc.collect()
        held("seed %d, synapses saved" % seed)
    except Exception:
        traceback.print_exc(); sys.stderr.flush()
    reads = []
    try:  # the row as a report measures it, and where each read lies in time
        reads = [[str(r.get("kind")), str(r.get("label")), [float(x) for x in r["window"]], str(r.get("stem"))] for r in live.info["reads"] if "window" in r]
        json.dump({"seed": seed, "reads": reads}, open("%s_%d.json" % (out, seed), "w"), default=str)
        row = e._measure(copy, live.info, cond)
        json.dump({"seed": seed, "measures": {k: v for k, v in row.items() if k != "trace"}, "trace": row.get("trace"), "reads": reads}, open("%s_%d.json" % (out, seed), "w"), default=str)   # a row holds its measures by name beside its trace
        print("seed %d kept: %d reads, measures and trace" % (seed, len(reads)), flush=True)
    except Exception:
        traceback.print_exc(); sys.stderr.flush()
    copy._times = {}  # the times `_measure` put together, a float a spike
    gc.collect()
    held("seed %d done" % seed)
del batch
gc.collect()
