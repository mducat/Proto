"""What every scene uses: the registry of scenes, the benches, the recordings of rates and weights, the page."""

import base64
import json
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Callable

import brian2 as b2
import numpy as np

from ... import LIFConfig
from ...motifs import Bench


@dataclass(frozen=True)
class Scene:
    """A scene of the page: `fn(seed, bin_ms)` (with `gpu`, also `fn(seed, bin_ms, gpu=True)`) gives its runs."""

    name: str
    experiment: int
    gpu: bool
    fn: Callable

    def __call__(self, seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
        return self.fn(seed, bin_ms, gpu=True) if gpu and self.gpu else self.fn(seed, bin_ms)


SCENES: list[Scene] = []  # in the order they are registered; `scenes()` sorts them by experiment


def scene(experiment: int, gpu: bool = False, name: str | None = None):
    """Register a scene of experiment L`experiment` (`gpu`: it can run on the GPU), named after its function
    without `scenario_`."""
    def register_(fn):
        SCENES.append(Scene(name or fn.__name__.removeprefix("scenario_"), experiment, gpu, fn))
        return fn
    return register_


def scenes() -> list[Scene]:
    """Every scene, by experiment (stable within one)."""
    return sorted(SCENES, key=lambda s: s.experiment)


def make_bench(circuit, c: LIFConfig, seed: int, gpu: bool):
    """A `Bench`, or with `gpu` a `GpuBench` (proto.lif.sim.gpu), which has the methods the scenarios call."""
    if gpu:
        from ...sim.gpu import GpuBench
        return GpuBench(circuit, c, seed)
    return Bench(circuit, c, seed)


def synapses_of(bench, sources: str | list[str], targets: list[str]) -> list[tuple]:
    """The plastic synapses from some populations to others: (Brian2 object, indices), to read them fast; on a
    GpuBench, (the bench, indices)."""
    sources = [sources] if isinstance(sources, str) else sources
    if hasattr(bench, "plastic_synapses"):
        idx = bench.plastic_synapses(sources, targets)
        return [(bench, idx)] if len(idx) else []
    out = []
    for obj in bench.objects.values():
        if isinstance(obj, b2.Synapses) and "learning" in obj.variables:
            i, j = np.asarray(obj.i), np.asarray(obj.j)
            to, of = np.zeros(len(j), bool), np.zeros(len(i), bool)
            for name in targets:
                tgt = bench.slices[name]
                to |= (j >= tgt.start) & (j < tgt.stop)
            for name in sources:
                src = bench.slices[name]
                of |= (i >= src.start) & (i < src.stop)
            idx = np.flatnonzero(of & to)
            if len(idx):
                out.append((obj, idx))
    return out


def mean_weights(track: dict[str, list[tuple]]) -> dict[str, float]:
    """Mean weight (mV) of each set of synapses found by `synapses_of`, reading each object once."""
    read = {}
    out = {}
    for label, found in track.items():
        parts = []
        for obj, idx in found:
            if id(obj) not in read:
                read[id(obj)] = obj.plastic_weights() if hasattr(obj, "plastic_weights") else np.asarray(obj.w[:] / b2.mV)
            parts.append(read[id(obj)][idx])
        out[label] = round(float(np.concatenate(parts).mean()), 3)
    return out


def record(bench: Bench, populations: list[str], schedule: list[tuple[str, dict, float]], bin_ms: float,
           track: dict[str, list[tuple]] | None = None, every: float = 20.0) -> dict:
    """Run a schedule of (label, inputs on with their drive, duration) and bin every population's spikes, from
    the bench's time at the start (times on the page count from there). An input named "learning" turns the
    rule of the plastic synapses on (`Bench.learning`) for its phase. With `track` ({label: synapses from
    `synapses_of`}), their mean weight is sampled every `every` ms (and at the end of each phase), under
    "weights", with the times of the samples."""
    phases = []
    on: set[str] = set()
    since, learning = bench.t, False
    weights = {label: [w] for label, w in mean_weights(track or {}).items()}
    sampled = [0.0]
    for label, inputs, duration in schedule:
        inputs = dict(inputs)
        learn = inputs.pop("learning", None) is not None
        for name in on - set(inputs):
            bench.set(name, False)
        for name, drive in inputs.items():
            bench.set(name, True, drive)
        if learn != learning:
            bench.learning(learn)
            learning = learn
        on = set(inputs)
        start = bench.t
        if track:  # in pieces of `every` ms (the last one shorter), the weights read after each
            left = duration
            while left > 1e-6:
                bench.run(min(every, left))
                left -= every
                for name, w in mean_weights(track).items():
                    weights[name].append(w)
                sampled.append(round(bench.t - since, 1))
        else:
            bench.run(duration)
        phases.append({"label": label, "start": start - since, "end": bench.t - since,
                       "inputs": sorted(on | ({"learning"} if learn else set()))})
    if learning:
        bench.learning(False)
    end = bench.t - since
    edges = np.arange(0.0, end + bin_ms, bin_ms)
    rates = {}
    for name in populations:
        times = bench.spike_times(name) - since
        counts, _ = np.histogram(times[times >= 0], edges)
        rates[name] = np.round(counts / bench.sizes[name] / (bin_ms / 1000.0), 1).tolist()
    data = {"bin": bin_ms, "end": end, "phases": phases, "rates": rates}
    if track:
        data["weights"] = {"times": sampled, "series": weights}
    return data


def counted(times: np.ndarray, edges: np.ndarray) -> np.ndarray:
    """The number of `times` (in order) in each bin of `edges`, as `np.histogram` counts them (a bin holds its left
    edge, the last one its right edge too), without sorting them again: for thousands of populations."""
    at = np.searchsorted(times, edges, "left")
    at[-1] = np.searchsorted(times, edges[-1], "right")
    return np.diff(at)


def counts_of(bench, name: str, edges: np.ndarray) -> np.ndarray:
    """A population's spikes in each bin of `edges`: from the bench's own counts when it keeps only those
    (`sim.gpu._Copy.keep_only`), else from its spikes."""
    if hasattr(bench, "counts"):
        return bench.counts(name, edges)
    return counted(bench.spike_times(name), edges)


def packed_rates(bench: Bench, populations: list[str], since: float, end: float, bin_ms: float = 20.0) -> dict:
    """Every population's rate, for the blueprint card's activity: per bin of `bin_ms`, in Hz rounded and capped
    at 255, one byte a bin, in base64; silent populations are left out (read as 0)."""
    edges = np.arange(0.0, end + bin_ms, bin_ms)
    rates = {}
    for name in populations:
        counts = counts_of(bench, name, edges + since)
        hz = np.minimum(255, np.round(counts / bench.sizes[name] / (bin_ms / 1000.0))).astype(np.uint8)
        if hz.any():
            rates[name] = base64.b64encode(hz.tobytes()).decode("ascii")
    return {"bin": bin_ms, "n": len(edges) - 1, "rates": rates}


def _experiment(name: str):
    """An experiment's module of experiments/lif/<family>/, for its circuits and settings."""
    import importlib.util

    from ....experiments import lif_path, on_path

    on_path()  # the experiments it imports, by name
    spec = importlib.util.spec_from_file_location(name, lif_path(name))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _deflate(raw: bytes) -> str:
    import zlib

    return base64.b64encode(zlib.compress(raw, 6)).decode("ascii")


def with_names(run: dict, entries) -> dict:
    """A run with what the page derives from it as it is drawn, not kept with it: the short names and groups of its
    circuit's parts (`view.names`, from the entries of its folder), and its leaks by family."""
    from ...lang.viewer.rates import leak_families
    from ..names import named

    graph = run.get("blueprint")
    if graph:
        run = {**run, "blueprint": {**graph, "short": named(graph, entries)}}
    if run.get("windows"):
        run = {**run, "windows": [{**w, "families": leak_families(w["leaks"])} for w in run["windows"]]}
    return run


ASSETS = ("blueprint.css", "page.css", "blueprint.js", "replay.js", "page.js", "scenes.js")  # each at its /*NAME_EXT*/


def write_page(data: dict, out: Path) -> None:
    """The page with its data compressed, which it inflates as it opens: the data as JSON (deflate, then base64), and
    each run's activity apart, every population's bytes one after the other in the order of its `names` (`packed`:
    the index of its blob); `data["names"]`, the entries of `view.names`, is read here. A page of L78 held 119 MB of activity as base64 a population and 10 MB of blueprint: 38 MB
    and 1 MB so (most bins repeat)."""
    blobs, runs = [], []
    for r in data.get("runs", []):
        r = with_names(r, data.get("names") or ())
        a = r.get("activity") or {}
        if a.get("rates"):
            names = list(a["rates"])
            blobs.append(_deflate(b"".join(base64.b64decode(a["rates"][n]) for n in names)))
            r = {**r, "activity": {**{k: v for k, v in a.items() if k != "rates"}, "rates": {}, "names": names,
                                   "packed": len(blobs) - 1}}
        runs.append(r)
    data = {k: v for k, v in data.items() if k != "names"}  # read above
    data = {"deflated": _deflate(json.dumps({**data, "runs": runs}, separators=(",", ":")).encode("utf-8")),
            "blobs": blobs}

    here = resources.files("proto.lif.view")
    template = here.joinpath("motifs.html").read_text(encoding="utf-8")
    for name in ASSETS:
        template = template.replace(f"/*{name.upper().replace('.', '_')}*/", here.joinpath(name).read_text(encoding="utf-8"))
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(template.replace("/*DATA*/null", payload), encoding="utf-8")
