"""One job (condition, seed) of an experiment written as text, on Brian2 or on the GPU, kept for a comparison of the two
simulators on that seed: what the protocol read and scored (doors opened, rule read, ...), its measures, and the
spikes of every population, counted in each read's window and over all the time recorded.

A seed draws the same synapses on both simulators but not the same noise, and a protocol that waits on the network
(`wait until`) moves on when the network does: the runs part within a second, and their reads' windows fall at
different times. So the comparison is by read (the n-th read of a kind and label on each), not by spike.

Run from the project root, in PowerShell (Brian2 compiles with MSVC there):
    .venv\\Scripts\\python experiments/lif/08_tokens/crosscheck_seed.py run L84.2 seen 0 brian2 results/scratch/l84_seen_0_brian2.npz
    .venv\\Scripts\\python experiments/lif/08_tokens/crosscheck_seed.py run L84.2 seen 0 gpu results/scratch/l84_seen_0_gpu.npz
    .venv\\Scripts\\python experiments/lif/08_tokens/crosscheck_seed.py compare results/scratch/l84_seen_0_brian2.npz results/scratch/l84_seen_0_gpu.npz
"""

import json
import sys
import time

import numpy as np

from proto.experiments import on_path

on_path()


def intervals(events: list) -> list[tuple[float, float]]:
    """The spans (ms) the recording was on, from a run's events (`recording` switches)."""
    marks = sorted(((t, bool(on)) for t, name, on in events if name == "recording"), key=lambda m: m[0])
    spans, start, on = [], 0.0, True  # a bench starts recording
    for t, now in marks:
        if now and not on:
            start = t
        elif on and not now and t > start:
            spans.append((start, t))
        on = now
    return spans


class Drained:
    """A Brian2 bench whose spike monitor is emptied after each tick, so that a long run holds a few GB rather than
    every spike (L84.2 on seed 0: about 2.5 billion spikes recorded, 28 GB when it was stopped): each population's
    spikes counted in bins of BIN ms, and the spikes themselves kept only for the populations the protocol reads or
    waits on (`kept`). A population not kept gives its rate from the bins, and its spikes as the bins' centres."""

    BIN = 10.0

    def __init__(self, bench, names: list[str], kept: set[str], end: float):
        self._bench, self._names = bench, names
        self._monitor = bench.objects["spikes"]
        self._index = {n: k for k, n in enumerate(names)}
        starts = np.array([bench.slices[n].start for n in names])
        self._order = np.argsort(starts)
        self._starts = starts[self._order]
        self.bins = np.zeros((len(names), int(end / self.BIN) + 2), np.uint16)
        self._kept = {self._index[n] for n in kept if n in self._index}
        self._spikes = {k: [] for k in self._kept}
        self._cache = {}
        self._ms, self._said, self._began = 0.0, 0.0, time.time()

    def run(self, ms: float) -> None:
        self._bench.run(ms)
        self._ms += ms
        if self._ms - self._said >= 5000.0:  # a long run says where it is
            self._said = self._ms
            print(f"{self._ms / 1000:.0f} s simulated in {(time.time() - self._began) / 60:.0f} min", file=sys.stderr, flush=True)
        monitor = self._monitor
        index = np.asarray(monitor.i)
        if not len(index):
            return
        import brian2 as b2

        times = np.asarray(monitor.t / b2.ms)
        pop = self._order[np.searchsorted(self._starts, index, side="right") - 1]
        where = np.minimum((times / self.BIN).astype(np.int64), self.bins.shape[1] - 1)
        cells, n = np.unique(pop * self.bins.shape[1] + where, return_counts=True)
        self.bins.flat[cells] += n.astype(np.uint16)
        for k in np.unique(pop):
            if k in self._kept:
                self._spikes[k].append(times[pop == k].astype(np.float32))
                self._cache.pop(k, None)
        monitor.resize(0)
        monitor.variables["N"].set_value(0)

    def spike_times(self, name: str) -> np.ndarray:
        k = self._index[name]
        if k not in self._kept:
            counts = self.bins[k]
            return np.repeat((np.arange(len(counts)) + 0.5) * self.BIN, counts.astype(np.int64))
        if k not in self._cache:
            parts = self._spikes[k]
            self._cache[k] = np.concatenate(parts).astype(np.float64) if parts else np.zeros(0)
        return self._cache[k]

    def rate(self, name: str, start: float, end: float) -> float:
        times = self.spike_times(name)
        count = np.count_nonzero((times >= start) & (times < end))
        return count / self._bench.sizes[name] / ((end - start) / 1000.0)

    def __getattr__(self, name):
        return getattr(self._bench, name)


def all_spikes(bench, names: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Every spike recorded: its population's index in `names`, and its time (ms)."""
    from proto.lif.motifs import Bench

    if isinstance(bench, Bench) and bench.slices is not None:  # Brian2, one monitor for the merged network
        import brian2 as b2

        monitor = bench.objects["spikes"]
        index, times = np.asarray(monitor.i), np.asarray(monitor.t / b2.ms)
        starts = np.array([bench.slices[n].start for n in names])
        order = np.argsort(starts)
        where = np.searchsorted(starts[order], index, side="right") - 1
        return order[where], times
    pops, times = [], []
    for k, name in enumerate(names):
        t = bench.spike_times(name)
        pops.append(np.full(len(t), k, np.int32))
        times.append(t)
    return np.concatenate(pops), np.concatenate(times)


def run(folder: str, condition: str, seed: int, sim: str, out: str) -> None:
    from proto.lif.lang.runner.protocol import experiment as from_folder
    from proto.lif.live import play_live

    experiment = from_folder(folder)
    job = (condition, seed)
    c, circuit = experiment.build(condition)
    names = [p.name for p in circuit.populations]
    sizes = np.array([p.size for p in circuit.populations])
    live = experiment.live(job)
    from proto.lif.lang.runner.protocol import _loaded_protocol

    spec = _loaded_protocol(str(experiment.schedule.folder))
    t, bins = time.time(), None  # bins: spikes by population and Drained.BIN ms, where not every spike was kept
    if sim in ("brian2", "brian2-full"):  # brian2-full: every spike kept in the monitor (a short run only)
        from proto.lif.motifs import Bench

        raw = Bench(circuit, c, seed=seed)
        raw.learning(False)
        bench = Drained(raw, names, set(spec.reads) | set(spec.watched), 400_000.0) if sim == "brian2" else raw
        end = play_live([live], [bench], bench.run, lambda k, name, since: bench.spike_times(name))
        bins = bench.bins if sim == "brian2" else None
    else:
        from proto.lif.sim.gpu import GpuBatch, listen

        batch = GpuBatch([(circuit, seed)], c)
        bench = batch.copies[0]
        bench.learning(False)
        read = set(spec.reads) | set(spec.watched)
        bench.keep_only([n for n in names if n in read], Drained.BIN)  # as Drained: every spike of L75 held over 12 GB
        advance, times = listen(batch.net, batch.copies)
        end = play_live([live], [bench], advance, times)
        batch.net._flush(only_if_full=False)
        bins = batch.net._bins[:, [batch.net.copies[0]["pops"][n] for n in names]].T
    took = time.time() - t
    measures = experiment._measure(bench, live.info, condition)
    spans = intervals(live.run.events)
    reads = [r for r in live.info["reads"] if "window" in r]
    counts = np.zeros((len(reads), len(names)), np.int64)  # spikes of each population in each read's window
    if bins is not None:  # from the bins (the windows fall on them: the protocol's times are in tens of ms)
        for i, r in enumerate(reads):
            t0, t1 = r["window"]
            counts[i] = bins[:, int(round(t0 / Drained.BIN)):int(round(t1 / Drained.BIN))].sum(axis=1)
        total = bins.sum(axis=1, dtype=np.int64)
    else:
        pop, at = all_spikes(bench, names)
        for i, r in enumerate(reads):
            t0, t1 = r["window"]
            inside = (at >= t0) & (at < t1)
            counts[i] = np.bincount(pop[inside], minlength=len(names))
        total = np.bincount(pop, minlength=len(names))
    keep = {k: v for k, v in measures.items() if k not in ("questions", "expects")}
    meta = {"folder": folder, "condition": condition, "seed": seed, "sim": sim, "seconds": took, "end": end,
            "measures": keep, "spans": spans,
            "reads": [{"kind": r["kind"], "label": str(r["label"]), "stem": r["stem"], "window": r["window"]}
                      for r in reads],
            "questions": [{k: v for k, v in q.items() if k in ("label", "failed", "causes")}
                          for q in measures.get("questions", [])]}
    np.savez_compressed(out, names=np.array(names), sizes=sizes, counts=counts, total=total,
                        meta=np.array(json.dumps(meta, default=str)))
    print(f"{sim} {condition} seed {seed}: {took / 60:.1f} min, {end / 1000:.1f} s simulated, {int(total.sum())} spikes recorded")
    for row in keep["trace"]:
        print("  ", row)


def compare(a_path: str, b_path: str) -> None:
    a, b = np.load(a_path), np.load(b_path)
    ma, mb = json.loads(str(a["meta"])), json.loads(str(b["meta"]))
    assert list(a["names"]) == list(b["names"]), "not the same circuit"
    names, sizes = list(a["names"]), a["sizes"]
    print(f"{ma['folder']} \"{ma['condition']}\" seed {ma['seed']}: {ma['sim']} ({ma['seconds'] / 60:.0f} min, "
          f"{ma['end'] / 1000:.1f} s simulated) against {mb['sim']} ({mb['seconds'] / 60:.1f} min, "
          f"{mb['end'] / 1000:.1f} s simulated)\n")

    print("What the protocol read and scored (kind, label, expected, got, onset ms):")
    ta, tb = ma["measures"]["trace"], mb["measures"]["trace"]
    same = 0
    for i in range(max(len(ta), len(tb))):
        ra = ta[i] if i < len(ta) else None
        rb = tb[i] if i < len(tb) else None
        agree = ra is not None and rb is not None and ra[:4] == rb[:4]
        same += agree
        print(f"  {'=' if agree else '!'} {str(ra):<55} {rb}")
    print(f"  the same {same} of {max(len(ta), len(tb))}\n")

    print("Measures:")
    for key, va in ma["measures"].items():
        if key != "trace":
            print(f"  {key:<12} {va!s:>10} {mb['measures'].get(key)!s:>10}")

    # the reads matched by (kind, label, n-th of that pair) on each simulator
    def keyed(reads):
        seen, out = {}, {}
        for i, r in enumerate(reads):
            k = (r["kind"], r["label"])
            seen[k] = seen.get(k, 0) + 1
            out[(*k, seen[k])] = i
        return out

    ka, kb = keyed(ma["reads"]), keyed(mb["reads"])
    common = [k for k in ka if k in kb]
    if common:
        windows(a, b, ma, mb, ka, kb, common, names, sizes)
    over_all(a, b, ma, mb, sizes)


def windows(a, b, ma, mb, ka, kb, common, names, sizes) -> None:
    """Each population's rate in the window of each read found on both simulators."""
    ms = lambda reads, i: reads[i]["window"][1] - reads[i]["window"][0]
    ra = np.array([a["counts"][ka[k]] / sizes / (ms(ma["reads"], ka[k]) / 1000) for k in common])
    rb = np.array([b["counts"][kb[k]] / sizes / (ms(mb["reads"], kb[k]) / 1000) for k in common])
    active = (ra > 1) | (rb > 1)  # a population above 1 Hz in a read's window on either
    print(f"\nSpikes in the windows of the {len(common)} reads found on both ({len(ka)} and {len(kb)}): "
          f"{int(active.sum())} (population, window) pairs above 1 Hz on either")
    both = (ra > 20) & (rb > 20)
    one = ((ra > 20) ^ (rb > 20))
    print(f"  firing (above 20 Hz) on both: {int(both.sum())}, on one only: {int(one.sum())} "
          f"(of {int(((ra > 20) | (rb > 20)).sum())})")
    x, y = ra[active], rb[active]
    print(f"  rate correlation {np.corrcoef(x, y)[0, 1]:.3f}; mean rate {x.mean():.1f} against {y.mean():.1f} Hz; "
          f"median |difference| {np.median(np.abs(x - y)):.1f} Hz")
    worst = np.argsort(-np.abs(ra - rb), axis=None)[:12]
    print("  largest differences (read, population, Hz on each):")
    for flat in worst:
        i, p = np.unravel_index(flat, ra.shape)
        print(f"    {common[i]!s:<40} {names[p]:<28} {ra[i, p]:7.1f} {rb[i, p]:7.1f}")


def over_all(a, b, ma, mb, sizes) -> None:
    """Each population's rate over all the time recorded."""
    da = sum(t1 - t0 for t0, t1 in ma["spans"]) / 1000
    db = sum(t1 - t0 for t0, t1 in mb["spans"]) / 1000
    oa, ob = a["total"] / sizes / da, b["total"] / sizes / db
    on = (oa > 0.5) | (ob > 0.5)
    print(f"\nOver all the time recorded ({da:.1f} s and {db:.1f} s): {int(on.sum())} populations above 0.5 Hz on "
          f"either, rate correlation {np.corrcoef(oa[on], ob[on])[0, 1]:.3f}, mean {oa[on].mean():.2f} against "
          f"{ob[on].mean():.2f} Hz, spikes {int(a['total'].sum())} against {int(b['total'].sum())}")
    ratio = (oa[on] + 0.5) / (ob[on] + 0.5)
    print(f"  ratio of rates (+0.5 Hz): median {np.median(ratio):.2f}, within a factor 1.5: "
          f"{np.mean((ratio > 1 / 1.5) & (ratio < 1.5)):.2f}, within 2: {np.mean((ratio > 0.5) & (ratio < 2)):.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6])
    else:
        compare(sys.argv[2], sys.argv[3])
