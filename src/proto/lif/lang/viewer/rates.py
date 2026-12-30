"""The firing rates of a circuit written as text, on one seed's run, beside the lines that made them, and the gates
that leak. The notation (`a & b`, `any(...)`) says nothing of rates; a gate is an AND only while its source stays
under what its hold holds back, which only a run shows.

    .venv\\Scripts\\python -m proto.lif.lang rates L64 --read 3 --gpu
    .venv\\Scripts\\python -m proto.lif.lang rates FOLDER --read 3 --trace ch_ask,fresh,ask_0 --gpu

- each line of the `.net` files with the populations it made and their mean rates over the window (copies folded:
  the lowest, the median and the highest, `rel_now_{r}_w{k}  0 / 0 / 340 Hz  (x8)`);
- the leaks: each gate whose output fires while its opener is silent, with its source's rate then and its hold
  (`rel_now_0_w1  relays 340 Hz while first_1 < 2 Hz; source rel_1_0 at 260 Hz, hold 4`);
- with `--trace`, the rates of some populations in bins over the window;
- the populations the protocol watches (`watch`) where they fire outside their windows (`allow`, `expect`);
- the protocol's expectations (`expect ...`), each met or failed, with what was seen: a failed one names the
  window to look at (`--window t0:t1`).

The window: a read of the protocol (`--read n`, its window), `--window t0:t1` in ms, or the whole run.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np

SILENT = 2.0  # Hz: an opener under this is shut
LEAK = 5.0  # Hz: a gate firing above this while shut leaks


def run_one(folder, condition: str | None, seed: int, gpu: bool, until: float | None = None,
            expects: list | None = None, keep: dict | None = None, checkpoint: float | None = None):
    """One condition of a folder run on one seed with its protocol, every spike kept: (bench, net, logic, reads, end).
    The protocol's expectations, checked, are added to `expects` where one is given; `keep` is given the protocol
    (`spec`), the condition, the schedule's `info` (reads, expectations, windows allowed) and its `events`. With
    `checkpoint` (ms, on the GPU), the state at that time is saved, or loaded if saved before (`runner.checkpoint`).
    `gpu="lite"`: as logic, one boolean per population (`proto.lif.sim.lite`); as its gates with `LITE_GATES=1`."""
    from ...view.motifs.common import make_bench as _make

    def make_bench(whole, c, seed, gpu):
        if gpu == "lite":
            import os

            from ...sim.lite import LiteCopy, LiteNet

            if os.environ.get("LITE_GATES"):  # as its gates (`timeline --gates`, `proto.lif.sim.gates`)
                from ...sim.gates import GateCopy, GateNet

                return GateCopy(GateNet.from_folder(folder, condition))
            return LiteCopy(LiteNet.from_folder(folder, condition))
        return _make(whole, c, seed, gpu)
    from ..compiler.compile import compile_net
    from ..experiments.ids import gate_only
    from ..runner.protocol import check, protocol

    if gate_only(Path(folder)):  # a gate experiment runs only as its gates
        import os

        os.environ["LITE_GATES"], gpu, checkpoint = "1", "lite", None
    spec = protocol(folder)
    condition = condition or spec.conditions[0]
    c, net, logic = compile_net(folder, condition)
    whole = net.network(condition)  # every agent's copy, joined by the channels, as a run builds them
    if spec.waits and checkpoint is not None:
        raise ValueError("checkpoints are for fixed schedules: this protocol waits on the network")
    if spec.waits:  # a protocol that waits on the network: run as it goes, every spike kept
        from ...live import AllRecorded, play_live

        bench = make_bench(whole, c, seed, gpu)
        bench.learning(False)
        live = spec.live((condition, seed))

        kept = AllRecorded(bench)
        if gpu and gpu != "lite":  # the waits' populations tapped as they come, as the experiment's run does, not every spike read
            from ...sim.gpu import listen  # again at each tick

            advance, hear = listen(bench.net, [bench])
        else:
            advance, hear = bench.run, lambda k, name, since: bench.spike_times(name)
        end = play_live([live], [kept], advance, lambda k, name, since: kept.heard(hear(k, name, since)), stop=until)
        if gpu and gpu != "lite":
            bench.net._flush(only_if_full=False)
        if expects is not None:
            expects += [check(bench, e, spec.populations) for e in live.info["expects"] if e["window"][1] <= end]
        if keep is not None:
            keep.update(spec=spec, condition=condition, info=live.info, events=live.run.events, start=0.0)
        return bench, net, logic, [r for r in live.info["reads"] if "window" in r and r["window"][1] <= end], end
    events, end, info = spec.schedule((condition, seed))
    end = min(end, until) if until else end
    bench = make_bench(whole, c, seed, gpu)
    bench.learning(False)
    events = [(0.0, "recording", True)] + [e for e in events if e[1] != "recording" and e[0] < end]
    if checkpoint is None:
        bench.play(sorted(events, key=lambda e: e[0]), end)
    else:
        from ..runner.checkpoint import play

        at, loaded = play(bench, net.circuit(condition), c, seed, sorted(events, key=lambda e: e[0]), end, checkpoint,
                          f"{Path(folder).name}_{condition}_{seed}".replace(" ", "_"))
        print(f"(simulated from {at:.0f} ms: {'the checkpoint saved before' if loaded else 'checkpoint saved'}; "
              f"read from there on)")
        info = {**info, "expects": [e for e in info.get("expects", []) if e["window"][0] >= at],
                "reads": [r for r in info["reads"] if "window" not in r or r["window"][0] >= at]}
    if expects is not None:
        expects += [check(bench, e, spec.populations) for e in info.get("expects", []) if e["window"][1] <= end]
    if keep is not None:
        keep.update(spec=spec, condition=condition, info=info, events=events,
                    start=0.0 if checkpoint is None else at)
    return bench, net, logic, info["reads"], end


def binned(bench, name: str, t0: float, t1: float, ms: float = 10.0) -> np.ndarray:
    edges = np.arange(t0, t1 + ms / 2, ms)
    from ...view.motifs.common import counts_of

    return counts_of(bench, name, edges) / bench.sizes[name] / (ms / 1000)


def lines(logic, sizes) -> list[dict]:
    """Each line of the `.net` files that made populations (those in `sizes`), in file order, with its populations
    folded into groups of copies: {"file", "n", "text", "groups": [{"label", "members": [names]}]}."""
    from .fold import _fold, _indexed, _short

    by_line: dict[tuple, list] = {}
    for name, origin in logic.origins.items():
        if origin is not None and name in sizes:
            by_line.setdefault(origin[:3], []).append((name, origin))
    files = list(dict.fromkeys(file for file, _, _ in by_line))
    out = []
    for (file, n, text), made in sorted(by_line.items(), key=lambda kv: (files.index(kv[0][0]), kv[0][1])):
        groups: dict[str, list] = {}
        for name, origin in made:
            groups.setdefault(_fold(name), []).append((name, "", origin))
        out.append({"file": _short(file), "n": n, "text": text.strip(),
                    "groups": [{"label": _indexed(m, logic.axes)[0], "members": [name for name, _, _ in m]}
                               for m in groups.values()]})
    return out


def group_rates(bench, found: list[dict], t0: float, t1: float) -> list[list[float]]:
    """Each group's rates over [t0, t1], in the order of `lines`: [lowest, median, highest] over its copies."""
    out = []
    for line in found:
        for g in line["groups"]:
            r = [bench.rate(name, t0, t1) for name in g["members"]]
            out.append([round(float(min(r)), 1), round(float(np.median(r)), 1), round(float(max(r)), 1)])
    return out


def rates_by_line(bench, logic, t0: float, t1: float) -> str:
    """Each line of the files with the populations it made and their rates over [t0, t1]."""
    found = lines(logic, bench.sizes)
    rates = iter(group_rates(bench, found, t0, t1))
    out = []
    for line in found:
        shown = []
        for g in line["groups"]:
            lo, mid, hi = next(rates)
            n = len(g["members"])
            shown.append(f"{g['label']} {lo:.0f}" if n == 1 else f"{g['label']} {lo:.0f}/{mid:.0f}/{hi:.0f} (x{n})")
        out.append(f"{line['file']}:{line['n']}  {line['text']}\n    " + ", ".join(shown) + "  Hz")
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


def leak_families(found: list) -> list[dict]:
    """The leaks (`leaks`, or a page's rows of the same shape) by family, the gates of one name but for its indices:
    {"name": "match_k_wj", "rows": [their places in `found`], "top": the highest rate}, the worst family first. An
    index all of them share stays a number (`taken_k_w0`)."""
    families: dict[tuple, list[int]] = {}
    for i, row in enumerate(found):
        pieces = re.split(r"(\d+)", row[0])
        families.setdefault(tuple(pieces[0::2]), []).append(i)
    out = []
    for words, rows in families.items():
        numbers = [re.findall(r"\d+", found[i][0]) for i in rows]
        letters = iter("kjnmpq" + "x" * len(words))
        name = words[0]
        for at, word in enumerate(words[1:]):
            same = {n[at] for n in numbers}
            name += (same.pop() if len(same) == 1 else next(letters)) + word
        out.append({"name": name, "rows": rows, "top": max(found[i][1] for i in rows)})
    return sorted(out, key=lambda f: -f["top"])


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
    parser.add_argument("--checkpoint", type=float, default=None,
                        help="ms: save the state there the first time, go on from it the next (GPU)")
    parser.add_argument("--no-lines", action="store_true", help="only the leaks (and the trace)")
    args = parser.parse_args(argv)

    from .page import resolve

    args.folder = str(resolve(args.folder))
    until = None
    if args.window:
        t0, t1 = (float(x) for x in args.window.split(":"))
        until = t1
    expects: list = []
    kept: dict = {}
    bench, net, logic, reads, end = run_one(args.folder, args.condition, args.seed, args.gpu, until, expects, kept,
                                            args.checkpoint)
    if args.read is not None:
        read = reads[args.read]
        t0, t1 = read["window"]
        print(f"read {args.read}: {read['kind']} {read.get('label') or ''}, {read['expected']} expected, "
              f"{t0:.0f} to {t1:.0f} ms")
    elif not args.window:
        t0, t1 = kept["start"], end
    print(f"{Path(args.folder).as_posix()}, seed {args.seed}, rates over {t0:.0f} to {t1:.0f} ms\n")
    if not args.no_lines:
        print(rates_by_line(bench, logic, t0, t1) + "\n")
    found = leaks(bench, net, t0, t1)
    print(f"leaks ({len(found)} gates firing above {LEAK:g} Hz while their opener is under {SILENT:g} Hz):")
    for gate, out, opener, source, rate, hold in found:
        print(f"  {gate}  relays {out:.0f} Hz while {opener} is shut; source {source} at {rate:.0f} Hz, "
              f"hold {hold if hold is not None else '?'}")
    if expects:
        bad = [e for e in expects if not e["ok"]]
        print(f"\nexpectations: {len(expects) - len(bad)} of {len(expects)} met")
        for e in expects if len(expects) <= 20 else bad:
            print(f"  {'ok  ' if e['ok'] else 'FAIL'} line {e['line']}: {e['text']}, {e['window'][0]:.0f} to "
                  f"{e['window'][1]:.0f} ms" + (f", {e['label']}" if e["label"] is not None else "") + f": {e['detail']}")
    if kept["spec"].watched:
        from ..runner.protocol import outside

        found = outside(bench, kept["spec"], kept["info"], end)
        print(f"\noutside their windows ({len(found)} stretches of {', '.join(kept['spec'].watched)} over 10 Hz "
              f"where no expectation or `allow` has them):")
        for f in found[:40]:
            print(f"  {f['name']}  {f['rate']:.0f} Hz from {f['t0']:.0f} to {f['t1']:.0f} ms, {f['context']}")
        if len(found) > 40:
            print(f"  ... and {len(found) - 40} more")
    if args.trace:
        print("\n" + trace(bench, [n.strip() for n in args.trace.split(",")], t0, t1))


if __name__ == "__main__":
    main()
