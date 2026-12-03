"""The firing rates of a circuit written as text, on one seed's run, beside the lines that made them, and the gates
that leak. The notation (`a & b`, `any(...)`) says nothing of rates; a gate is an AND only while its source stays
under what its hold holds back, which only a run shows.

    .venv\\Scripts\\python -m proto.lif.lang.rates experiments/lif/08_tokens/l64 --read 3 --gpu
    .venv\\Scripts\\python -m proto.lif.lang.rates FOLDER --read 3 --trace ch_ask,fresh,ask_0 --gpu

- each line of the `.net` files with the populations it made and their mean rates over the window (copies folded:
  the lowest, the median and the highest, `rel_now_{r}_w{k}  0 / 0 / 340 Hz  (x8)`);
- the leaks: each gate whose output fires while its opener is silent, with its source's rate then and its hold
  (`rel_now_0_w1  relays 340 Hz while first_1 < 2 Hz; source rel_1_0 at 260 Hz, hold 4`);
- with `--trace`, the rates of some populations in bins over the window.

The window: a read of the protocol (`--read n`, its window), `--window t0:t1` in ms, or the whole run.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np

SILENT = 2.0  # Hz: an opener under this is shut
LEAK = 5.0  # Hz: a gate firing above this while shut leaks


def run_one(folder, condition: str | None, seed: int, gpu: bool, until: float | None = None):
    """One condition of a folder run on one seed with its protocol, every spike kept: (bench, net, logic, reads, end)."""
    from ...viewers.motifs.common import make_bench
    from .compile import compile_net
    from .protocol import protocol

    spec = protocol(folder)
    condition = condition or spec.conditions[0]
    c, net, logic = compile_net(folder, condition)
    events, end, info = spec.schedule((condition, seed))
    end = min(end, until) if until else end
    bench = make_bench(net.circuit(condition), c, seed, gpu)
    bench.learning(False)
    events = [(0.0, "recording", True)] + [e for e in events if e[1] != "recording" and e[0] < end]
    bench.play(sorted(events, key=lambda e: e[0]), end)
    return bench, net, logic, info["reads"], end


def binned(bench, name: str, t0: float, t1: float, ms: float = 10.0) -> np.ndarray:
    edges = np.arange(t0, t1 + ms / 2, ms)
    return np.histogram(bench.spike_times(name), edges)[0] / bench.sizes[name] / (ms / 1000)


def rates_by_line(bench, logic, t0: float, t1: float) -> str:
    """Each line of the files with the populations it made and their rates over [t0, t1]."""
    from .logic import _fold, _indexed, _short

    by_line: dict[tuple, list] = {}
    for name, origin in logic.origins.items():
        if origin is not None and name in bench.sizes:
            by_line.setdefault(origin[:3], []).append((name, origin))
    files = list(dict.fromkeys(file for file, _, _ in by_line))
    out = []
    for (file, n, text), made in sorted(by_line.items(), key=lambda kv: (files.index(kv[0][0]), kv[0][1])):
        groups: dict[str, list] = {}
        for name, origin in made:
            groups.setdefault(_fold(name), []).append((name, "", origin))
        shown = []
        for members in groups.values():
            label = _indexed(members, logic.axes)[0]
            r = [bench.rate(name, t0, t1) for name, _, _ in members]
            if len(r) == 1:
                shown.append(f"{label} {r[0]:.0f}")
            else:
                shown.append(f"{label} {min(r):.0f}/{np.median(r):.0f}/{max(r):.0f} (x{len(r)})")
        out.append(f"{_short(file)}:{n}  {text.strip()}\n    " + ", ".join(shown) + "  Hz")
    return "\n".join(out)


def leaks(bench, net, t0: float, t1: float) -> list[tuple]:
    """The gates that fire while their opener is silent, over [t0, t1] in bins of 10 ms: (gate, its rate then, opener,
    source, the source's rate then, the hold's weight), the worst first."""
    holds = {p.target: p.weight for p in net.circuit().projections if p.name.endswith("_held")}
    found = []
    for node in net.nodes:
        if node["motif"] != "gate":
            continue
        gate, source, opener = node["name"], node["inputs"]["source"][0], node["inputs"]["by"][0]
        if gate not in bench.sizes:
            continue
        shut = binned(bench, opener, t0, t1) < SILENT
        if not shut.any():
            continue
        out = binned(bench, gate, t0, t1)[shut].mean()
        if out > LEAK:
            found.append((gate, float(out), opener, source, float(binned(bench, source, t0, t1)[shut].mean()),
                          holds.get(gate)))
    return sorted(found, key=lambda x: -x[1])


def trace(bench, names: list[str], t0: float, t1: float, ms: float = 50.0) -> str:
    lines = ["  ms  " + " ".join(f"{n[-10:]:>10}" for n in names)]
    for a in np.arange(t0, t1, ms):
        lines.append(f"{a - t0:5.0f} " + " ".join(f"{bench.rate(n, a, a + ms):10.0f}" for n in names))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None, help="the protocol's first by default")
    parser.add_argument("--seed", type=int, default=0, help="a tuning seed by default (0)")
    parser.add_argument("--read", type=int, default=None, help="the window of the protocol's read number n")
    parser.add_argument("--window", default=None, help="t0:t1 in ms")
    parser.add_argument("--trace", default=None, help="populations, comma-separated: their rates in bins of 50 ms")
    parser.add_argument("--gpu", action="store_true", help="run on the GPU")
    parser.add_argument("--no-lines", action="store_true", help="only the leaks (and the trace)")
    args = parser.parse_args(argv)

    until = None
    if args.window:
        t0, t1 = (float(x) for x in args.window.split(":"))
        until = t1
    bench, net, logic, reads, end = run_one(args.folder, args.condition, args.seed, args.gpu, until)
    if args.read is not None:
        read = reads[args.read]
        t0, t1 = read["window"]
        print(f"read {args.read}: {read['kind']} {read.get('label') or ''}, {read['expected']} expected, "
              f"{t0:.0f} to {t1:.0f} ms")
    elif not args.window:
        t0, t1 = 0.0, end
    print(f"{Path(args.folder).as_posix()}, seed {args.seed}, rates over {t0:.0f} to {t1:.0f} ms\n")
    if not args.no_lines:
        print(rates_by_line(bench, logic, t0, t1) + "\n")
    found = leaks(bench, net, t0, t1)
    print(f"leaks ({len(found)} gates firing above {LEAK:g} Hz while their opener is under {SILENT:g} Hz):")
    for gate, out, opener, source, rate, hold in found:
        print(f"  {gate}  relays {out:.0f} Hz while {opener} is shut; source {source} at {rate:.0f} Hz, "
              f"hold {hold if hold is not None else '?'}")
    if args.trace:
        print("\n" + trace(bench, [n.strip() for n in args.trace.split(",")], t0, t1))


if __name__ == "__main__":
    main()
