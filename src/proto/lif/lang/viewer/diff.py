"""Two runs compared: which populations diverge first, and when. A seed that succeeds against one that fails, a
circuit before and after an edit (two folders), a condition against another, or a knob changed (`--b NAME=value`,
an environment variable read by `?NAME` in the values).

    .venv\\Scripts\\python -m proto.lif.lang diff L65@0 L65@1 --gpu
    .venv\\Scripts\\python -m proto.lif.lang diff L65 L65 --b L65_VETO=3 --gpu --window 4000:13000
    .venv\\Scripts\\python -m proto.lif.lang diff L65:tokens L65:"no search" --gpu

A side is a folder (any name `resolve` takes), with `:condition` (the protocol's first by default) and `@seed` (0 by
default). Each is run once with every spike kept; the populations a timeline shows (`viewer.timeline`: not the inner
ones nor the inputs, `--only` a regular expression) are compared bin by bin (50 ms), each on or off as the timeline
reads it. Printed: the inputs the protocols switch differently, the first bins where populations differ (on in one
run, off in the other, with their rates), and how many populations differ in all.

    first divergences (126 populations of 879 differ):      # L65, tokens against "no search", seed 0
      4650 ms  address x9, ask 0, 1, 2: on in B (177 Hz at most), off in A (0 Hz at most)
"""

from __future__ import annotations

import argparse
import os
import re
from contextlib import contextmanager
from pathlib import Path

import numpy as np


def side(text: str) -> tuple[str, str | None, int]:
    """`FOLDER[:condition][@seed]` as (folder, condition or None, seed)."""
    m = re.fullmatch(r"(.+?)(?::([^\\/]+?))?(?:@(\d+))?", text)  # a condition holds no slash: D:/dev is a path
    return m.group(1), m.group(2), int(m.group(3) or 0)


@contextmanager
def environment(settings: list[str]):
    """Environment variables set (`NAME=value`) for a block, then put back."""
    old = {}
    for kv in settings:
        name, value = kv.split("=", 1)
        old[name] = os.environ.get(name)
        os.environ[name] = value
    try:
        yield
    finally:
        for name, value in old.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def run(folder, condition, seed, gpu, until, settings, checkpoint=None):
    """One side run with every spike kept: (bench, events, populations shown)."""
    from .rates import run_one
    from .timeline import inputs_of

    with environment(settings):
        kept: dict = {}
        bench, net, _, _, end = run_one(folder, condition, seed, gpu, until, None, kept, checkpoint)
        inputs = {name for _, name, _ in kept["events"]} | inputs_of(net.circuit(kept["condition"]))
    return bench, kept, end, inputs


def inputs_differ(a: list, b: list) -> list[str]:
    """The input events of one run and not the other, as lines (time, input, on), the first ten."""
    def own(events):
        return {(round(t, 3), name, on) for t, name, on in events if name not in ("recording", "learning")}

    ea, eb = own(a), own(b)
    out = [f"{t:8.0f} ms  {name} {'on' if on is not False else 'off'} in {'A' if x in ea else 'B'} only"
           for x in sorted(ea ^ eb) for t, name, on in [x]]
    return out


def divergences(bench_a, bench_b, names: list[str], t0: float, t1: float) -> list[dict]:
    """Each population's first bin where it is on in one run and off in the other: {"name", "t", "on" ("A" or
    "B"), "rate_a", "rate_b"}, in order of time."""
    from .timeline import states

    edges, sa = states(bench_a, names, t0, t1)
    _, sb = states(bench_b, names, t0, t1)
    out = []
    for name in names:
        (ra, oa), (rb, ob) = sa[name], sb[name]
        differ = np.flatnonzero(oa != ob)
        if len(differ):
            k = int(differ[0])
            out.append({"name": name, "t": float(edges[k]), "on": "A" if oa[k] else "B",
                        "rate_a": float(ra[k]), "rate_b": float(rb[k])})
    return sorted(out, key=lambda d: (d["t"], d["name"]))


def grouped(found: list[dict]) -> list[str]:
    """The divergences as lines, those of one bin and one direction folded (`address 7, 9, 10`), with the highest
    rate on the side where they are on."""
    from .timeline import fold

    groups: dict[tuple, list] = {}
    for d in found:
        groups.setdefault((d["t"], d["on"]), []).append(d)
    out = []
    for (t, on), ds in groups.items():
        off = "B" if on == "A" else "A"
        hi = max(d["rate_" + on.lower()] for d in ds)
        lo = max(d["rate_" + off.lower()] for d in ds)
        many = len(ds) > 1
        out.append(f"{t:8.0f} ms  {fold(sorted(d['name'] for d in ds))}: on in {on} ({hi:.0f} Hz{' at most' if many else ''}), "
                   f"off in {off} ({lo:.0f} Hz{' at most' if many else ''})")
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang diff", description=__doc__.split("\n\n")[0])
    parser.add_argument("a", help="FOLDER[:condition][@seed]")
    parser.add_argument("b", help="FOLDER[:condition][@seed]")
    parser.add_argument("--a", dest="env_a", action="append", default=[], help="NAME=value set for A only")
    parser.add_argument("--b", dest="env_b", action="append", default=[], help="NAME=value set for B only")
    parser.add_argument("--window", default=None, help="t0:t1 in ms (the runs stop at t1)")
    parser.add_argument("--only", default=None, help="a regular expression: the populations compared")
    parser.add_argument("--first", type=int, default=15, help="how many divergences to print")
    parser.add_argument("--gpu", action="store_true", help="run on the GPU")
    parser.add_argument("--checkpoint", type=float, default=None,
                        help="ms: each side's state saved there the first time, gone on from the next (GPU)")
    args = parser.parse_args(argv)
    from .page import resolve
    from .timeline import shown

    t0, until = 0.0, None
    if args.window:
        t0, until = (float(x) for x in args.window.split(":"))
    runs = []
    for text, settings in ((args.a, args.env_a), (args.b, args.env_b)):
        folder, condition, seed = side(text)
        runs.append((Path(resolve(folder)), seed, settings, *run(str(resolve(folder)), condition, seed, args.gpu,
                                                                 until, settings, args.checkpoint)))
    (fa, seed_a, set_a, bench_a, kept_a, end_a, in_a), (fb, seed_b, set_b, bench_b, kept_b, end_b, in_b) = runs
    end = min(end_a, end_b)
    t0 = max(t0, kept_a["start"], kept_b["start"])
    for name, (folder, seed, settings, kept) in (("A", (fa, seed_a, set_a, kept_a)), ("B", (fb, seed_b, set_b, kept_b))):
        print(f"{name}: {folder.as_posix()}, {kept['condition']}, seed {seed}" + (f", {' '.join(settings)}" if settings else ""))
    names = [n for n in shown(bench_a.sizes, in_a | in_b, args.only) if n in bench_b.sizes]
    print(f"compared over {t0:.0f} to {end:.0f} ms, {len(names)} populations\n")
    differ = inputs_differ([e for e in kept_a["events"] if t0 <= e[0] < end],
                           [e for e in kept_b["events"] if t0 <= e[0] < end])
    if differ:
        print(f"inputs switched differently ({len(differ)} events):")
        print("\n".join(differ[:10]) + ("\n  ..." if len(differ) > 10 else "") + "\n")
    found = divergences(bench_a, bench_b, names, t0, end)
    print(f"first divergences ({len(found)} populations of {len(names)} differ):")
    for line in grouped(found)[:args.first]:
        print(line)
    if not found:
        print("  none: the two runs are on and off in the same bins")


if __name__ == "__main__":
    main()
