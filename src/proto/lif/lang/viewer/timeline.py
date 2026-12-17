"""One seed's run as a text timeline: the inputs the protocol switched, the populations that started and stopped
firing, the reads and the expectations, in order of time, one line per 50 ms bin where something changed. Easier to
read, for a person or an agent, than a raster.

    .venv\\Scripts\\python -m proto.lif.lang timeline L65 --gpu --window 4000:13000
    .venv\\Scripts\\python -m proto.lif.lang timeline L65 --gpu --only "run|found|dead|step|ch_"

      4250 ms  on object_5, relation_1
      4300 ms  + recruited 3 (140 Hz), shown
      4400 ms  off object_5, relation_1; - recruited 3
     12700 ms  read past d4: answer None, 2 expected
     12700 ms  FAIL line 46: expect found holds over WINDOW, d4: found never holds (0 Hz)

A population starts (`+`) in the first bin over 20 Hz and stops (`-`) after two bins under 5 Hz; copies that change in
the same bin are folded (`link 3_1, 3_4`, or `link x24` past six). The circuit's inner populations (a gate's hold
and copies `_w0`, a latch's relay `_in` and inhibition `_inh`) and the inputs are left out: the inputs are shown as
the protocol switched them. `--only` keeps the populations whose name matches a regular expression.
"""

from __future__ import annotations

import os
import argparse
import re
from pathlib import Path

import numpy as np

BIN = 50.0  # ms
ON, OFF = 20.0, 5.0  # Hz: a population starts above ON in a bin, and stops after two bins under OFF
INNER = re.compile(r"(_w\d+(_hold|_any)?|_hold|_inh|_in(_\d+)*|_until(_hold)?|_held)$")


def inputs_of(circuit) -> set[str]:
    """The populations nothing projects onto: the inputs."""
    return {q.name for q in circuit.populations} - {proj.target for proj in circuit.projections}


def shown(names, inputs=(), only: str | None = None) -> list[str]:
    """The populations a timeline shows: not the circuit's inner ones nor the inputs; with `only`, those matching it."""
    keep = [n for n in names if not INNER.search(n) and n not in inputs]
    return [n for n in keep if re.search(only, n)] if only else keep


def states(bench, names: list[str], t0: float, t1: float) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Each population's rate in bins of `BIN` over [t0, t1], and whether it is on in each (started above `ON`,
    stopped after two bins under `OFF`): (edges, {name: (rates, on)})."""
    edges = np.append(np.arange(t0, t1 - 1e-6, BIN), t1)
    widths = np.diff(edges) / 1000
    out = {}
    for name in names:
        rate = (bench.counts(name, edges) if hasattr(bench, "counts") else np.histogram(bench.spike_times(name), edges)[0]) \
            / bench.sizes[name] / widths
        on = np.zeros(len(rate), bool)
        state, quiet = False, 0
        for k, r in enumerate(rate):
            if r > ON:
                state, quiet = True, 0
            elif state and r < OFF:
                quiet += 1
                if quiet >= 2:
                    state = False
            else:
                quiet = 0
            on[k] = state
        out[name] = (rate, on)
    return edges, out


def fold(names: list[str]) -> str:
    """Populations as their stems and indices: `taken 3, link 3_1, 3_4`, `link x24` past six (`TIMELINE_FOLD`: another count)."""
    groups: dict[str, list[str]] = {}
    for n in names:
        m = re.fullmatch(r"(.*?)_(\d+(?:_\d+)*)", n)
        stem, index = (m.group(1), m.group(2)) if m else (n, "")
        groups.setdefault(stem, []).append(index)
    parts = []
    for stem, idx in groups.items():
        idx = [i for i in idx if i]
        parts.append(stem if not idx else f"{stem} x{len(idx)}" if len(idx) > int(os.environ.get("TIMELINE_FOLD", 6)) else f"{stem} {', '.join(idx)}")
    return ", ".join(parts)


def changes(edges: np.ndarray, found: dict) -> dict[float, tuple[list, list]]:
    """The bins where populations start or stop: {time: ([(name, rate) started], [names stopped])}."""
    out: dict[float, tuple[list, list]] = {}
    for name, (rate, on) in found.items():
        was = np.concatenate([[False], on[:-1]])
        for k in np.flatnonzero(on & ~was):
            out.setdefault(float(edges[k]), ([], []))[0].append((name, float(rate[k])))
        for k in np.flatnonzero(~on & was):
            out.setdefault(float(edges[k]), ([], []))[1].append(name)
    return out


def timeline(bench, events: list, info: dict, names: list[str], t0: float, t1: float,
             expects: list | None = None, answers: list | None = None) -> list[tuple[float, str]]:
    """The lines of a timeline over [t0, t1]: (time, text), in order of time; `answers` what each read of
    `info["reads"]` gave (the protocol's measure's trace), where known."""
    lines: list[tuple[float, int, str]] = []
    switched: dict[float, tuple[list, list]] = {}
    for t, name, on in events:
        if name in ("recording", "learning") or not t0 <= t < t1:
            continue
        switched.setdefault(float(np.floor(t / BIN) * BIN), ([], []))[0 if on is not False else 1].append(name)
    for t, (on, off) in switched.items():
        text = "; ".join(x for x in (f"on {', '.join(dict.fromkeys(on))}" if on else "",
                                       f"off {', '.join(dict.fromkeys(off))}" if off else "") if x)
        lines.append((t, 0, text))
    edges, found = states(bench, names, t0, t1)
    for t, (up, down) in changes(edges, found).items():
        up = sorted(up, key=lambda x: -x[1])
        text = []
        if up:
            top = up[0]
            text.append(f"+ {fold([n for n, _ in up])} ({top[1]:.0f} Hz{'' if len(up) == 1 else ' at most'})")
        if down:
            text.append(f"- {fold(sorted(down))}")
        lines.append((t, 1, "; ".join(text)))
    for k, r in enumerate(info.get("reads", [])):
        if "window" in r and t0 <= r["window"][1] <= t1:
            got = f"{r['stem']} {answers[k][3]}, " if answers else ""
            lines.append((r["window"][1], 2, f"read {r['kind']}" + (f" {r['label']}" if r["label"] is not None else "")
                          + f": {got}{r['expected']} expected"))
    for e in expects or []:
        if t0 <= e["window"][1] <= t1 and not e["ok"]:
            lines.append((e["window"][1], 3, f"FAIL line {e['line']}: {e['text']}"
                          + (f", {e['label']}" if e["label"] is not None else "") + f": {e['detail']}"))
    return [(t, text) for t, _, text in sorted(lines, key=lambda x: (x[0], x[1]))]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang timeline", description=__doc__.split("\n\n")[0])
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None, help="the protocol's first by default")
    parser.add_argument("--seed", type=int, default=0, help="a tuning seed by default (0)")
    parser.add_argument("--window", default=None, help="t0:t1 in ms (the run stops at t1)")
    parser.add_argument("--only", default=None, help="a regular expression: the populations shown")
    parser.add_argument("--gpu", action="store_true", help="run on the GPU")
    parser.add_argument("--lite", action="store_true",
                        help="as logic, one boolean per population, on the CPU (proto.lif.sim.lite)")
    parser.add_argument("--gates", action="store_true",
                        help="as its gates, one node per operator, event by event (proto.lif.sim.gates)")
    parser.add_argument("--checkpoint", type=float, default=None,
                        help="ms: save the state there the first time, go on from it the next (GPU)")
    args = parser.parse_args(argv)
    from .page import resolve
    from .rates import run_one

    args.folder = str(resolve(args.folder))
    if args.gates:
        os.environ["LITE_GATES"], args.lite = "1", True
    t0, until = 0.0, None
    if args.window:
        t0, until = (float(x) for x in args.window.split(":"))
    expects: list = []
    kept: dict = {}
    bench, net, _, _, end = run_one(args.folder, args.condition, args.seed, "lite" if args.lite else args.gpu, until, expects, kept,
                                    args.checkpoint)
    t0 = max(t0, kept["start"])
    inputs = {name for _, name, _ in kept["events"]} | inputs_of(net.circuit(kept["condition"]))
    names = shown(bench.sizes, inputs, args.only)
    print(f"{Path(args.folder).as_posix()}, {kept['condition']}, seed {args.seed}, {t0:.0f} to {end:.0f} ms, "
          f"{len(names)} populations\n")
    reads = [r for r in kept["info"].get("reads", []) if "window" not in r or r["window"][1] <= end]
    answers = kept["spec"].measure(bench, {**kept["info"], "reads": reads, "expects": []})["trace"]
    for t, text in timeline(bench, kept["events"], {**kept["info"], "reads": reads}, names, t0, end, expects, answers):
        print(f"{t:8.0f} ms  {text}")


if __name__ == "__main__":
    main()
