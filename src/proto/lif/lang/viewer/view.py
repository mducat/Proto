"""A page of an experiment written as text: one seed run with its protocol, each condition a tab, showing the
rate of its populations over time, the phases (which inputs were on), each read with the answer expected and the
answer given, and the circuit drawn as a blueprint lit by its activity. It is the motif viewer's page
(`proto.viewers.motifs`), filled from a circuit's folder.

    .venv\\Scripts\\python -m proto.lif.lang view experiments/playground
    .venv\\Scripts\\python -m proto.lif.lang view L62 --until 12000 --gpu

`--until` keeps the first ms of the run (a long run makes a heavy page); `--only` picks conditions; `--all` shows
every population, where by default the holds of the gates, the inhibition of the latches and the competition are left
out, and so are populations that never pass 5 Hz. The page goes to results/traces/ unless `--out` says otherwise;
`--open` opens it in the browser.
Run from PowerShell for Brian2 (Cython).
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

INNER = ("gate's hold", "latch's inhibition", "competition")


def _phases(events: list, end: float) -> list[tuple[str, dict, float]]:
    """The events of a schedule as phases (label, the inputs on with their drive, ms), as the motif viewer runs them:
    a phase wherever the inputs on change. An event's `on` may be the input's drive (mV)."""
    from ....lif.motifs import INPUT_DRIVE, _on

    events = sorted(((t, name, on) for t, name, on in events if name != "recording" and t < end),
                    key=lambda e: e[0])
    changes = sorted({t for t, _, _ in events if t < end} | {0.0, end})
    on, out, pending = {}, [], list(events)
    for t, t_next in zip(changes, changes[1:]):
        while pending and pending[0][0] <= t:
            _, name, state = pending.pop(0)
            state, mv = _on(state, INPUT_DRIVE)
            if state:
                on[name] = mv
            else:
                on.pop(name, None)
        shown = sorted(set(on) - {"tonic"})
        out.append((", ".join(shown) if shown else "nothing shown", dict(on), t_next - t))
    return out


def rate_windows(bench, net, logic, since: float, end: float, reads: list, trace: list) -> tuple[list, list]:
    """The rates by line and the leaks (`proto.lif.lang.viewer.rates`) over the whole run and over each read's window, for
    the page's card of rates: (lines, windows), each window {"label", "t0", "t1" (ms from the run's start),
    "rates" (each group's lowest, median, highest, in the order of `lines`), "leaks"}."""
    from .rates import group_rates, leaks, lines

    found = lines(logic, bench.sizes)
    spans = [("the whole run", 0.0, end)]
    for k, read in enumerate(reads):
        if "window" not in read:  # a score: what the protocol saw, not a window of the run
            continue
        t0, t1 = read["window"]
        got = trace[k][3] if k < len(trace) else None
        label = read.get("label") or ""
        spans.append((f"read {k}: {read['kind']}{f' ({label})' if label else ''}, {read['expected']} expected, "
                      f"{'none' if got is None else got} given", t0, t1))
    windows = []
    for label, t0, t1 in spans:
        if t1 <= t0:
            continue
        windows.append({"label": label, "t0": round(t0, 1), "t1": round(t1, 1),
                        "rates": group_rates(bench, found, since + t0, since + t1),
                        "leaks": [[g, round(out), o, s, round(r), h] for g, out, o, s, r, h
                                  in leaks(bench, net, since + t0, since + t1)]})
    return found, windows


class _Enough(Exception):
    """The run has reached the ms the page shows (`--until`)."""


def _run_live(spec, bench, condition: str, seed: int, until: float | None) -> tuple[list, float, dict]:
    """A protocol that waits on the network (`wait until`) run on `bench` as the simulation goes
    (`proto.lif.live.play_live`, as `Experiment` runs it), up to `until` ms if given: (its events, the end, the
    reads)."""
    from ...live import play_live

    since = bench.t
    live = spec.live((condition, seed))

    def advance(ms: float) -> None:
        if until is not None and bench.t - since >= until - 1e-6:
            raise _Enough
        bench.run(ms if until is None else min(ms, until - (bench.t - since)))

    try:
        play_live([live], [_AllRecorded(bench)], advance, lambda k, name: bench.spike_times(name))
    except _Enough:
        pass
    end = bench.t - since
    return live.run.events, end, live.info


class _AllRecorded:
    """A bench whose recording the protocol does not turn off: the page shows the whole run, not only the waits."""

    def __init__(self, bench):
        self._bench = bench

    def recording(self, on: bool) -> None:
        pass

    def __getattr__(self, name):
        return getattr(self._bench, name)


def _recorded(bench, names: list[str], schedule: list, since: float, end: float, bin_ms: float) -> dict:
    """What `record` gives, for a run already made: the phases of `schedule` (`_phases`) and every population's
    rate in bins of `bin_ms`."""
    import numpy as np

    phases, t = [], 0.0
    for label, inputs, duration in schedule:
        phases.append({"label": label, "start": t, "end": t + duration, "inputs": sorted(inputs)})
        t += duration
    edges = np.arange(0.0, end + bin_ms, bin_ms)
    rates = {}
    for name in names:
        times = bench.spike_times(name) - since
        counts, _ = np.histogram(times[times >= 0], edges)
        rates[name] = np.round(counts / bench.sizes[name] / (bin_ms / 1000.0), 1).tolist()
    return {"bin": bin_ms, "end": end, "phases": phases, "rates": rates}


def record_run(folder, condition: str, seed: int, until: float | None = None, bin_ms: float = 10.0,
               gpu: bool = False, every: bool = False, motifs: bool = False) -> dict:
    """One condition run on one seed with its protocol, as a run of the motif viewer's page; its blueprint a node per
    statement of `circuit.net` (`proto.lif.lang.viewer.graph`), or per motif (`motifs`)."""
    from ....viewers.motifs.common import make_bench, packed_rates, record
    from ..compiler.compile import compile_net
    from ..runner.protocol import protocol

    spec = protocol(folder)
    c, net, logic = compile_net(folder, condition)
    circuit = net.circuit(condition)
    bench = make_bench(circuit, c, seed, gpu)
    bench.learning(False)
    since = bench.t
    names = [p.name for p in circuit.populations]
    if spec.waits:  # the protocol waits on the network: run as it goes, its events known once run
        events, end, info = _run_live(spec, bench, condition, seed, until)
        data = _recorded(bench, names, _phases(events, end), since, end, bin_ms)
    else:
        events, end, info = spec.schedule((condition, seed))
        end = min(end, until) if until else end
        data = record(bench, names, _phases(events, end), bin_ms)
    inputs = [n for n in names if net.kinds.get(n) == "input"]
    keep = {n for n in names if every or (n in inputs or (net.kinds.get(n) not in INNER
                                                          and max(data["rates"][n], default=0) > 5))}
    data["rates"] = {n: r for n, r in data["rates"].items() if n in keep}
    data["activity"] = packed_rates(bench, names, since, data["end"])
    data["kinds"] = {n: net.kinds.get(n, "?") for n in data["rates"]}
    from .graph import statement_graph

    data["blueprint"], data["blueprint_lesion"] = net.graph() if motifs else statement_graph(net, logic), condition
    reads = [r for r in info["reads"] if "window" not in r or r["window"][1] <= end]
    trace = spec.measure(bench, {"reads": reads})["trace"] if reads else []
    answers = "; ".join(f"{kind}{f' ({label})' if label else ''}: {'none' if want is None else want} expected, "
                        f"{'none' if got is None else got} given" for kind, label, want, got, *_ in trace)
    expect = (f"{len(reads)} reads in the first {end:.0f} ms" + (f": {answers}" if answers else "")) if reads else \
        "no read in this window"
    data["lines"], data["windows"] = rate_windows(bench, net, logic, since, data["end"], reads, trace)
    neurons = sum(p.size for p in circuit.populations)
    return {"name": condition, "group": spec.name or Path(folder).name,
            "summary": f"{len(circuit.populations)} populations, {neurons} neurons, {len(circuit.projections)} "
                       f"projections ({Path(folder).as_posix()}, seed {seed})",
            "inputs": inputs, "expect": expect, **data}


def main(argv: list[str] | None = None) -> None:
    from ....viewers.motifs.common import write_page
    from ..runner.protocol import protocol

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang view")
    parser.add_argument("folder")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--until", type=float, default=None, help="ms of the run to show (default: all of it)")
    parser.add_argument("--bin", type=float, default=10.0, help="ms per bin of the rates")
    parser.add_argument("--only", default=None, help="conditions, comma-separated")
    parser.add_argument("--gpu", action="store_true", help="run on the GPU (proto.lif.sim.gpu)")
    parser.add_argument("--all", action="store_true", help="every population, the inner ones and the silent too")
    parser.add_argument("--motifs", action="store_true", help="the blueprint a node per motif, not per statement")
    parser.add_argument("--out", default=None)
    parser.add_argument("--open", action="store_true", help="open the page in the browser once written")
    args = parser.parse_args(argv)
    from ..experiments.ids import description_of, label, stem
    from .page import resolve

    args.folder = str(resolve(args.folder))
    spec = protocol(args.folder)
    conditions = args.only.split(",") if args.only else spec.conditions
    began = time.perf_counter()
    runs = [record_run(args.folder, condition, args.seed, args.until, args.bin, args.gpu, args.all, args.motifs)
            for condition in conditions]
    out = Path(args.out or Path("results") / "traces" / f"{stem(Path(args.folder))}_s{args.seed}.html")
    from ..compiler.parse import expand

    folder = Path(args.folder)
    lines, origins, _ = expand(folder / "circuit.net")
    expanded = {"circuit.net, uses expanded": "\n".join(lines)} if any(o[0] != str(folder / "circuit.net")
                                                                       for o in origins) else {}
    sources = expanded | {f.name: f.read_text(encoding="utf-8") for f in sorted(folder.glob("circuit.*"),
               key=lambda f: [".net", ".protocol", ".params", ".consts"].index(f.suffix)
               if f.suffix in (".net", ".protocol", ".params", ".consts") else 9)}
    write_page({"seed": args.seed, "runs": runs, "sources": sources, "description": description_of(folder), "title": f"{label(folder)}: "
                f"{folder.as_posix()}", "meta": f"Seed {args.seed} · each condition a tab · the circuit and its "
                f"protocol written as text (proto.lif.lang), their files below"}, out)
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")
    if args.open:
        import webbrowser

        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
