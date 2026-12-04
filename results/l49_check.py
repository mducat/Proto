"""L49's statistical check: 'pulsed' and 'L45' on report seeds 100-107, per seed, to JSON lines.
Usage: python l49_check.py brian2|gpu OUT.jsonl  (run from the project root)"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
os.environ.setdefault("L49_SEEDS", "8")
sys.path.insert(0, "experiments/lif/06_memory")
import l49_lif_pulsed_registers as l49
from proto.lif import motifs

# On Brian2, keep spikes only over the windows the measures read, as the GPU does. Experiment.run drops the
# "recording" events, so the monitor keeps every spike of a 5-minute run (several GB a job), and a monitor's
# `active` set inside a run does nothing (Brian2 fixes the objects it runs at the start of a run). So the run is
# split at the recording events, each a separate network.run, with Bench.play's own event handling (a network
# operation every 50 ms) kept across them, and the plastic synapses' postsynaptic side on throughout if learning
# ever turns on, as in Bench.play. The monitor does not act on the network, so the run is the same.
import brian2 as b2

def play_recorded(bench, events, end, every=50.0):
    pending = sorted([e for e in events if e[1] != "recording"], key=lambda e: e[0])
    marks = sorted([(t, on) for t, name, on in events if name == "recording"], key=lambda e: e[0])
    if any(name == "learning" and on for _, name, on in pending):
        bench.learning(False)
        for obj in bench.objects.values():
            if isinstance(obj, b2.Synapses) and "learning" in obj.variables and hasattr(obj, "post"):
                obj.post.active = True
    start = bench.t

    @b2.network_operation(dt=every * b2.ms, when="start")
    def apply(t):
        now = float(t / b2.ms) - start
        while pending and pending[0][0] <= now + 1e-6:
            _, name, on = pending.pop(0)
            bench.learning(on, pathway=False) if name == "learning" else bench.set(name, on)

    bench.network.add(apply)
    for until, record in marks + [(end, None)]:
        if until > bench.t - start + 1e-6:
            bench.network.run((until - (bench.t - start)) * b2.ms)
        if record is not None:
            bench.recording(record)
    bench.network.remove(apply)

def run_brian2(job, end_at=None):
    condition, seed = job
    c, circuit = l49.build(condition)
    bench = motifs.Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = l49.schedule(job)
    if end_at is not None:  # a test: the unsplit run and this one on the first end_at ms
        return bench, events, end_at
    play_recorded(bench, events, end)
    return l49.measure(bench, info)

JOBS = [(c, s) for c in ("pulsed", "L45") for s in l49.SEEDS]

def keep(job, r):
    return {"condition": job[0], "seed": job[1], **{k: r[k] for k in l49.KEYS}}

if __name__ == "__main__":
    which, out = sys.argv[1], sys.argv[2]
    done = set()
    if os.path.exists(out):
        done = {(d["condition"], d["seed"]) for d in map(json.loads, open(out))}
    jobs = [j for j in JOBS if j not in done]
    if which == "gpu":
        os.environ.setdefault("L49_GPU", "8")
        rows = l49.EXPERIMENT.run_gpu(jobs)
        with open(out, "a") as f:
            for j, r in zip(jobs, rows):
                f.write(json.dumps(keep(j, r)) + "\n")
    else:
        with ProcessPoolExecutor(int(os.environ.get("WORKERS", "4"))) as pool:
            futures = {pool.submit(run_brian2, j): j for j in jobs}
            for f in as_completed(futures):
                j = futures[f]
                with open(out, "a") as fh:
                    fh.write(json.dumps(keep(j, f.result())) + "\n")
                print("done", j, flush=True)
