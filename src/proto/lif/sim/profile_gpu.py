"""Time the GPU simulator's kernels on an experiment's batch, without a profiler (Nsight is not installed on every
machine): each kernel of one step in `every` is bracketed by CUDA events; the steps are launched one by one (no CUDA
graph), and a run of the same length with the graphs gives the time the experiment actually takes.

Run from the project root, in PowerShell:
    .venv\\Scripts\\python -m proto.lif.sim.profile_gpu l52b_lif_selected_storage_walk --copies 8 --ms 20000
"""

import argparse
import importlib
import os
import time

import numpy as np

from proto.experiments import on_path

from . import gpu


def _batch(experiment, condition: str, copies: int):
    jobs = [(condition, seed) for seed in list(experiment.seeds)[:copies]]
    plans = [experiment.schedule(job) for job in jobs]
    batch = gpu.GpuBatch([(experiment.build(c)[1], seed) for c, seed in jobs], experiment.build(experiment.conditions[0])[0])
    for copy in batch.copies:
        copy.learning(False)
        if experiment.watch:
            copy.watch(experiment.watch)
    return batch, [events for events, _, _ in plans]


class _Timed:
    """A kernel, its launches bracketed by CUDA events while `state["on"]`."""

    def __init__(self, kernel, name: str, state: dict):
        self.kernel, self.name, self.state = kernel, name, state

    def __call__(self, *args):
        if not self.state["on"]:
            return self.kernel(*args)
        start, end = gpu.cp.cuda.Event(), gpu.cp.cuda.Event()
        start.record()
        self.kernel(*args)
        end.record()
        self.state["events"].append((self.name, start, end))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("module")
    parser.add_argument("--copies", type=int, default=8)
    parser.add_argument("--ms", type=float, default=20000.0)
    parser.add_argument("--every", type=int, default=20, help="time one step in this many")
    parser.add_argument("--condition", default=None)
    args = parser.parse_args()
    on_path()
    if os.path.isdir(args.module):  # a folder written as text (`proto.lif.lang`)
        from proto.lif.lang.viewer.page import resolve
        from proto.lif.lang.runner.protocol import experiment as of_folder

        experiment = of_folder(str(resolve(args.module)))
    else:
        experiment = importlib.import_module(args.module).EXPERIMENT
    condition = args.condition or experiment.conditions[0]
    cp = gpu.cp

    t = time.perf_counter()
    batch, events = _batch(experiment, condition, args.copies)
    net = batch.net
    built = time.perf_counter() - t
    print(f"{args.module}, {condition}, {args.copies} copies: {net.n} neurons, "
          f"{len(net.f['post']) + len(net.d['post']) + len(net.p['post'])} synapses "
          f"({len(net.p['post'])} plastic), built in {built:.1f} s")

    # with the graphs, as the experiment runs
    cp.cuda.Device().synchronize()
    t = time.perf_counter()
    gpu._play(net, batch.copies, events, args.ms, 50.0)
    cp.cuda.Device().synchronize()
    graphs = time.perf_counter() - t
    steps = int(round(args.ms / net.config.dt))
    print(f"with graphs: {graphs:.2f} s for {args.ms / 1000:.1f} s simulated, {1e6 * graphs / steps:.1f} us a step")

    # the same stretch again, from where it is (the same kind of activity), launched step by step and timed
    state = {"on": False, "events": [], "k": 0}
    for name in ("_neurons", "_pre", "_post", "_advance"):
        setattr(net, name, _Timed(getattr(net, name), name.strip("_"), state))
    launch = net._launch

    def timed_launch():
        state["k"] += 1
        state["on"] = state["k"] % args.every == 0
        launch()

    net._launch = timed_launch
    gpu.GRAPHS = False
    t = time.perf_counter()
    gpu._play(net, batch.copies, [[(tm - args.ms, name, on) for tm, name, on in mine if tm >= args.ms] for mine in events],
              args.ms, 50.0)
    cp.cuda.Device().synchronize()
    stepwise = time.perf_counter() - t
    print(f"step by step: {stepwise:.2f} s, {1e6 * stepwise / steps:.1f} us a step (launches included)")

    times: dict[str, list[float]] = {}
    for name, start, end in state["events"]:
        times.setdefault(name, []).append(1000.0 * cp.cuda.get_elapsed_time(start, end))
    total = sum(np.mean(v) for v in times.values())
    print(f"{'kernel':10s} {'mean us':>9s} {'median':>9s} {'p90':>9s} {'max':>9s} {'share':>6s}  (over {len(times.get('neurons', []))} steps)")
    for name, v in times.items():
        v = np.array(v)
        print(f"{name:10s} {v.mean():9.1f} {np.median(v):9.1f} {np.percentile(v, 90):9.1f} {v.max():9.1f} "
              f"{v.mean() / total:6.0%}")
    spikes = sum(len(s) for s in net.stretches()[0])
    print(f"spikes recorded: {spikes} ({spikes / (2 * steps):.1f} a step)")


if __name__ == "__main__":
    main()
