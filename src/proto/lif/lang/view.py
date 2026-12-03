"""A page of an experiment written as text: one seed run with its protocol, each condition a tab, showing the
rate of its populations over time, the phases (which inputs were on), each read with the answer expected and the
answer given, and the circuit drawn as a blueprint lit by its activity. It is the motif viewer's page
(`proto.viewers.motifs`), filled from a circuit's folder.

    .venv\\Scripts\\python -m proto.lif.lang.view experiments/playground
    .venv\\Scripts\\python -m proto.lif.lang.view experiments/lif/08_tokens/l62 --until 12000 --gpu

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
    a phase wherever the inputs on change."""
    events = sorted((t, name, on) for t, name, on in events if name != "recording" and t < end)
    changes = sorted({t for t, _, _ in events if t < end} | {0.0, end})
    on, out, pending = set(), [], list(events)
    for t, t_next in zip(changes, changes[1:]):
        while pending and pending[0][0] <= t:
            _, name, state = pending.pop(0)
            (on.add if state else on.discard)(name)
        shown = sorted(on - {"tonic"})
        out.append((", ".join(shown) if shown else "nothing shown", {name: 25.0 for name in on}, t_next - t))
    return out


def record_run(folder, condition: str, seed: int, until: float | None = None, bin_ms: float = 10.0,
               gpu: bool = False, every: bool = False) -> dict:
    """One condition run on one seed with its protocol, as a run of the motif viewer's page."""
    from ...viewers.motifs.common import make_bench, packed_rates, record
    from .compile import compile_net
    from .protocol import protocol

    spec = protocol(folder)
    c, net, _ = compile_net(folder, condition)
    circuit = net.circuit(condition)
    events, end, info = spec.schedule((condition, seed))
    end = min(end, until) if until else end
    bench = make_bench(circuit, c, seed, gpu)
    bench.learning(False)
    since = bench.t
    names = [p.name for p in circuit.populations]
    data = record(bench, names, _phases(events, end), bin_ms)
    inputs = [n for n in names if net.kinds.get(n) == "input"]
    keep = {n for n in names if every or (n in inputs or (net.kinds.get(n) not in INNER
                                                          and max(data["rates"][n], default=0) > 5))}
    data["rates"] = {n: r for n, r in data["rates"].items() if n in keep}
    data["activity"] = packed_rates(bench, names, since, data["end"])
    data["kinds"] = {n: net.kinds.get(n, "?") for n in data["rates"]}
    data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
    reads = [r for r in info["reads"] if r["window"][1] <= end]
    trace = spec.measure(bench, {"reads": reads})["trace"] if reads else []
    answers = "; ".join(f"{kind}{f' ({label})' if label else ''}: {'none' if want is None else want} expected, "
                        f"{'none' if got is None else got} given" for kind, label, want, got, *_ in trace)
    expect = (f"{len(reads)} reads in the first {end:.0f} ms" + (f": {answers}" if answers else "")) if reads else \
        "no read in this window"
    neurons = sum(p.size for p in circuit.populations)
    return {"name": condition, "group": spec.name or Path(folder).name,
            "summary": f"{len(circuit.populations)} populations, {neurons} neurons, {len(circuit.projections)} "
                       f"projections ({Path(folder).as_posix()}, seed {seed})",
            "inputs": inputs, "expect": expect, **data}


def main(argv: list[str] | None = None) -> None:
    from ...viewers.motifs.common import write_page
    from .protocol import protocol

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang.view")
    parser.add_argument("folder")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--until", type=float, default=None, help="ms of the run to show (default: all of it)")
    parser.add_argument("--bin", type=float, default=10.0, help="ms per bin of the rates")
    parser.add_argument("--only", default=None, help="conditions, comma-separated")
    parser.add_argument("--gpu", action="store_true", help="run on the GPU (proto.lif.sim.gpu)")
    parser.add_argument("--all", action="store_true", help="every population, the inner ones and the silent too")
    parser.add_argument("--out", default=None)
    parser.add_argument("--open", action="store_true", help="open the page in the browser once written")
    args = parser.parse_args(argv)
    spec = protocol(args.folder)
    conditions = args.only.split(",") if args.only else spec.conditions
    began = time.perf_counter()
    runs = [record_run(args.folder, condition, args.seed, args.until, args.bin, args.gpu, args.all)
            for condition in conditions]
    out = Path(args.out or Path("results") / "traces" / f"{Path(args.folder).name}_s{args.seed}.html")
    from .parse import expand

    folder = Path(args.folder)
    lines, origins, _ = expand(folder / "circuit.net")
    expanded = {"circuit.net, uses expanded": "\n".join(lines)} if any(o[0] != str(folder / "circuit.net")
                                                                       for o in origins) else {}
    sources = expanded | {f.name: f.read_text(encoding="utf-8") for f in sorted(folder.glob("circuit.*"),
               key=lambda f: [".net", ".protocol", ".params", ".consts"].index(f.suffix)
               if f.suffix in (".net", ".protocol", ".params", ".consts") else 9)}
    write_page({"seed": args.seed, "runs": runs, "sources": sources, "title": f"{spec.name or folder.name}: "
                f"{folder.as_posix()}", "meta": f"Seed {args.seed} · each condition a tab · the circuit and its "
                f"protocol written as text (proto.lif.lang), their files below"}, out)
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")
    if args.open:
        import webbrowser

        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
