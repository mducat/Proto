"""A page of an experiment written as text: one seed run with its protocol, each condition a tab, showing the
phases (which inputs were on), each read with the answer expected and the answer given, the circuit drawn as a
blueprint lit by its activity over time, and the rates by line. It is the motif viewer's page
(`proto.lif.view.motifs`), filled from a circuit's folder.

    .venv\\Scripts\\python -m proto.lif.lang view experiments/playground
    .venv\\Scripts\\python -m proto.lif.lang view L62 --until 12000 --gpu

`--until` keeps the first ms of the run (a long run makes a heavy page); `--only` picks conditions. The page goes to results/traces/, laid out by family as experiments/ (`results/traces/lif/08_tokens/l62_s0.html`), unless `--out` says otherwise;
`--open` opens it in the browser.
Run from PowerShell for Brian2 (Cython).

Each condition's run is kept in results/traces/cache/, under a key made of what decides it (the folder's text files
with those of the libraries they use and the environment's values they read, the condition, the seed, `--until`,
`--bin`, `--activity-bin`, the simulator, `--motifs`, and the shape of the data kept; the code that runs and records
it is not in the key, since other work edits it all the time: a run kept under other code is used with a warning): asked again, the page is drawn from the
cache in seconds, with the page's code as it is now; the page's data is kept whole too, so that nothing is
compiled then. `--fresh` runs again (and keeps the new run); `--no-cache` neither reads nor keeps.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import time
from pathlib import Path

CACHE = Path("results") / "traces" / "cache"
FORMAT = 2  # the shape of the data kept: raised when what is recorded changes (a new key for every run)
# the code a run's data depends on (what is simulated and how it is recorded), by path under src/proto. It is not in
# the key (other work edits it all the time, and a run kept would never be found again): a run kept under other code
# is used with a warning, and `--fresh` runs it again. The page's own code (`proto.lif.view`: motifs.html, page.js, blueprint.js,
# replay.js...) draws the data kept, as it is when the page is asked.
CODE = ["lif/sim", "lif/lang/compiler", "lif/lang/runner", "lif/lang/viewer/view.py", "lif/lang/viewer/replay.py",
        "lif/lang/viewer/graph.py", "lif/lang/viewer/timeline.py", "lif/lang/viewer/rates.py",
        "lif/view/motifs/common.py", "lif/circuit.py", "lif/motifs.py", "lif/config.py"]


def _code_digest() -> str:
    root = Path(__file__).resolve().parents[3]  # src/proto
    h = hashlib.sha256()
    for name in CODE:
        path = root / name
        for f in sorted(path.rglob("*.py")) if path.is_dir() else [path]:
            if f.is_file():
                h.update(f.relative_to(root).as_posix().encode() + b"|" + f.read_bytes())
    return h.hexdigest()


def _sources(folder: Path) -> dict[str, str]:
    """The text files a folder's circuit is made of: its own and those of every folder it `use`s, through the
    libraries, with the copy kept at a pin beside the folder pinned (which of the two is read depends on both)."""
    from ..compiler.values import find_folder
    from ..experiments.pins import kept

    found, todo = {}, [Path(folder)]
    while todo:
        here = todo.pop()
        for f in sorted(here.glob("circuit.*")):
            if f.suffix not in (".net", ".protocol", ".params", ".consts") or f.as_posix() in found:
                continue
            found[f.as_posix()] = text = f.read_text(encoding="utf-8")
            for m in re.finditer(r'^\s*use\s+"([^"]+)"(?:\s*@\s*(\w+))?', text, re.M):
                try:
                    todo.append(find_folder(here, m.group(1), m.group(2), f.suffix[1:]))
                except (FileNotFoundError, ValueError):
                    pass
                if m.group(2) and (copy := kept(f.suffix[1:], m.group(2))) is not None:
                    todo.append(copy)
    return found


USE = re.compile(r'\s*use\s+"([^"]+)"(?:\s*@\s*(\w+))?\s*(#.*)?')


def expand_values(path: Path, seen: tuple = ()) -> str:
    """A `.consts` or `.params` file with each `use "folder" @ pin` replaced by the file it reads, between two
    comments: the copy kept at that pin (`experiments/.pins`), which reads as the folder did when it was pinned, or
    the folder itself when nothing is pinned. A file met twice is read once, as the compiler does."""
    from ..compiler.values import find_folder
    from ..experiments.pins import ROOT, kept

    def shown(f: Path) -> str:
        try:
            return f.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            return f.as_posix()

    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = USE.fullmatch(line)
        if not m:
            out.append(line)
            continue
        pinned = kept(path.suffix[1:], m.group(2)) if m.group(2) else None
        used = (pinned or find_folder(path.parent, m.group(1))) / path.name
        if used.resolve() in seen:
            out.append(f"# {line.strip()}: read above")
            continue
        seen += (used.resolve(),)
        out.append(f"# ---- {line.strip()}: {shown(used)}")
        out += (expand_values(used, seen) if used.exists() else f"# (no {path.name} there)").splitlines()
        out.append(f"# ---- end of {m.group(1)}")
    return "\n".join(out)


def flat_cached(folder: Path) -> str:
    """`viewer.flat`'s view of the circuit, kept in the cache under the text of its files and of the view's code: it
    compiles the circuit (half a minute for L101), and a page drawn again from the cache should not."""
    from . import flat

    code = Path(flat.__file__).read_bytes() + Path(__file__.replace("view.py", "../compiler/parse.py")).read_bytes()
    key = hashlib.sha256(json.dumps(_sources(Path(folder)), sort_keys=True).encode() + code).hexdigest()[:20]
    kept = CACHE / f"{Path(folder).name}_flat_{key}.net"
    if kept.is_file():
        return kept.read_text(encoding="utf-8")
    text = flat.flat_view(folder)
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(text, encoding="utf-8")
    return text


def expanded_sources(folder: Path) -> dict[str, str]:
    """The experiment's files as written (`circuit.net`, `.protocol`, `.params`, `.consts`, in that order), each
    that `use`s another preceded by itself with its uses expanded."""
    from ..compiler.parse import expand
    from ..runner.protocol import expand as expand_protocol

    order = [".net", ".protocol", ".params", ".consts"]
    files = sorted(folder.glob("circuit.*"), key=lambda f: order.index(f.suffix) if f.suffix in order else 9)
    out = {}
    for f in files:
        text = f.read_text(encoding="utf-8")
        if f.suffix not in order or f.suffix != ".net" and not any(USE.fullmatch(line) for line in text.splitlines()):
            out[f.name] = text
            continue
        if f.suffix == ".net":
            lines, origins, _ = expand(f)
            wide = "\n".join(lines) if any(o[0] != str(f) for o in origins) else None
            if wide:  # the circuit and its libraries as one block, by population (`viewer.flat`)
                out[f"{f.name}, one block (flat)"] = flat_cached(folder)
        elif f.suffix == ".protocol":
            wide = expand_protocol(f)
        else:
            wide = expand_values(f)
        if wide and wide != text:
            out[f"{f.name}, uses expanded"] = wide
        out[f.name] = text
    return out


def cache_key(folder, condition: str, seed: int, until, bin_ms: float, gpu: bool, motifs: bool,
              activity_bin: float = 100.0) -> str:
    """The key of a run kept, read from the files alone (compiling takes longer than drawing the page): the text of
    the circuit's files and of the libraries it uses, the environment's values they read (`?NAME`), the condition, the
    seed, the options, and the shape of the data kept (`FORMAT`); not the code (`CODE`)."""
    files = _sources(Path(folder))
    names = sorted({n for text in files.values() for n in re.findall(r"\?([A-Za-z_]\w*)", text)})
    text = json.dumps({"files": files, "environment": {n: os.environ.get(n) for n in names}, "condition": condition,
                       "seed": int(seed), "until": until, "bin": bin_ms, "activity_bin": activity_bin, "gpu": gpu if gpu in ("lite", "gates") else bool(gpu), "motifs": bool(motifs),
                       "format": FORMAT}, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:20]



def _load(kept: Path, what: str):
    """A run (or a page's data) kept, with a warning when the code that made it has changed since."""
    made = kept.with_suffix(".code")
    if made.is_file() and made.read_text(encoding="utf-8").strip() != _code_digest():
        print(f"{what}: from the cache, made before the code that simulates and records changed (--fresh runs again)")
    else:
        print(f"{what}: from the cache ({kept.as_posix()})")
    with gzip.open(kept, "rt", encoding="utf-8") as f:
        return json.load(f)


def _keep(kept: Path, data) -> None:
    kept.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(kept, "wt", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"), default=_plain)
    kept.with_suffix(".code").write_text(_code_digest(), encoding="utf-8")


def _phases(events: list, end: float) -> list[tuple[str, dict, float]]:
    """The events of a schedule as phases (label, the inputs on with their drive, ms), as the motif viewer runs them:
    a phase wherever the inputs on change. An event's `on` may be the input's drive (mV)."""
    from ...sim import INPUT_DRIVE, _on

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
    from ...live import AllRecorded, play_live

    since = bench.t
    live = spec.live((condition, seed))
    kept = AllRecorded(bench)  # the whole run shown, the waits ended as in the experiment's run

    def advance(ms: float) -> None:
        if until is not None and bench.t - since >= until - 1e-6:
            raise _Enough
        step(ms if until is None else min(ms, until - (bench.t - since)))

    gpu = hasattr(getattr(bench, "net", None), "_flush")
    if gpu:  # the waits' populations tapped as they come (`rates.run_one`), not every spike brought back at each tick
        from ...sim.gpu import listen

        step, hear = listen(bench.net, [bench])
    else:
        step, hear = bench.run, lambda k, name, since: bench.spike_times(name)
    try:
        play_live([live], [kept], advance, lambda k, name, since: kept.heard(hear(k, name, since)))
    except _Enough:
        pass
    if gpu:
        bench.net._flush(only_if_full=False)
    end = bench.t - since
    return live.run.events, end, live.info


def _recorded(bench, names: list[str], schedule: list, since: float, end: float, bin_ms: float) -> dict:
    """What `record` gives, for a run already made: the phases of `schedule` (`_phases`); no population's rate as
    a trace (the page shows the activity on the blueprint: `packed_rates`)."""
    phases, t = [], 0.0
    for label, inputs, duration in schedule:
        phases.append({"label": label, "start": t, "end": t + duration, "inputs": sorted(inputs)})
        t += duration
    return {"bin": bin_ms, "end": end, "phases": phases, "rates": {}}


def record_run(folder, condition: str, seed: int, until: float | None = None, bin_ms: float = 10.0,
               gpu: bool = False, motifs: bool = False, cache: bool = True, fresh: bool = False,
               activity_bin: float = 100.0) -> dict:
    """One condition run on one seed with its protocol, as a run of the motif viewer's page; its blueprint a node per
    statement of `circuit.net` (`proto.lif.lang.viewer.graph`), or per motif (`motifs`)."""
    from ...view.motifs.common import make_bench, packed_rates, record
    from ..compiler.compile import compile_net
    from ..runner.protocol import _loaded_protocol

    kept = None
    if cache:  # the run kept, if it was made with all that decides it as it is now
        key = cache_key(folder, condition, seed, until, bin_ms, gpu, motifs, activity_bin)
        kept = CACHE / f"{Path(folder).name}_{condition}_s{seed}_{key}.json.gz".replace(" ", "_")
        if kept.is_file() and not fresh:
            return _load(kept, condition)
    spec = _loaded_protocol(str(folder))  # read once for the page's conditions
    clock = [time.perf_counter()]  # where a page's time goes, printed: compile, simulation, the page's data
    c, net, logic = compile_net(folder, condition)
    circuit = net.network(condition)  # the circuit once per agent when the net has agents (`agents "a", "b"`)
    kinds = net.network_kinds()
    if gpu == "lite":  # as logic: a boolean per population (`proto.lif.sim.lite`), each on firing one spike a step
        from ...sim.lite import LiteCopy, LiteNet

        bench = LiteCopy(LiteNet.from_compiled(net, logic, condition))
    elif gpu == "gates":  # as its gates (`proto.lif.sim.gates`): each node on firing one spike a step, as lite
        from ...sim.gates import GateCopy, GateNet

        bench = GateCopy(GateNet.from_compiled(net, logic, condition))
    else:
        bench = make_bench(circuit, c, seed, gpu)
    bench.learning(False)
    since = bench.t
    names = [p.name for p in circuit.populations]
    if hasattr(bench, "keep_only") and not os.environ.get("PROTO_KEEP_ALL"):  # on the GPU: every spike only of what the protocol reads (its reads, waits,
        # displays and links, its inputs); of the rest, the counts in bins of `bin_ms` the page draws (`sim.gpu`).
        # L113's whole run kept every spike: 36 GB
        read = set(spec.reads)
        if "stored_map" not in (Path(folder) / "circuit.protocol").read_text(encoding="utf-8"):
            # `unit_k_u` and `link_k_j` are kept for a triage's causes (`runner.triage.stored_map`): not read here,
            # and a token's held units fire all run long
            read = {n for n in read if not re.fullmatch(r"(unit|link)_\d+(_\d+)*", n)}
        bench.keep_only([n for n in names if n in read or kinds.get(n) == "input"], bin_ms)
    clock.append(time.perf_counter())
    if spec.waits:  # the protocol waits on the network: run as it goes, its events known once run
        events, end, info = _run_live(spec, bench, condition, seed, until)
        data = _recorded(bench, names, _phases(events, end), since, end, bin_ms)
    else:
        events, end, info = spec.schedule((condition, seed))
        end = min(end, until) if until else end
        data = record(bench, [], _phases(events, end), bin_ms)  # no trace of every population: `activity` below
    clock.append(time.perf_counter())
    inputs = [n for n in names if kinds.get(n) == "input"]
    # the activity is shown on the blueprint (`activity`), not as a trace of every population (the page's first card
    # draws `rates` only for runs without a blueprint): left out, which makes the page smaller
    data["rates"] = {}
    # in bins of `activity_bin` (100 ms by default): the blueprint shows how the circuit behaves as a whole, not each
    # spike, and a long run's page stays light (L78's: 119 MB of activity in bins of 20 ms, 8 MB in bins of 100)
    from .graph import statement_graph

    data["blueprint"], data["blueprint_lesion"] = net.graph() if motifs else statement_graph(net, logic), condition
    reads = [r for r in info["reads"] if "window" not in r or r["window"][1] <= end]
    trace = spec.measure(bench, {"reads": reads})["trace"] if reads else []
    answers = "; ".join(f"{kind}{f' ({label})' if label else ''}: {'none' if want is None else want} expected, "
                        f"{'none' if got is None else got} given" for kind, label, want, got, *_ in trace)
    expect = (f"{len(reads)} reads in the first {end:.0f} ms" + (f": {answers}" if answers else "")) if reads else \
        "no read in this window"
    if info.get("world") or info.get("displays") or events:  # the replay's card: the agent in its world (`world`,
        # `display`), and the inputs given (every protocol)
        from .replay import replay_data

        data["replay"] = replay_data(bench, {**info, "reads": reads}, trace, data["end"],
                                     spec.name or Path(folder).name, condition, seed, events)
    # a run of several agents is shown as one tab per agent: its own circuit's blueprint, activity and rates by line,
    # under its circuit's names; the replay (the world, the displays, the inputs) is the run's, shared
    views = [(a, _AgentView(bench, a)) for a in net.agents] or [(None, bench)]
    one = net.circuit(condition)
    neurons = sum(p.size for p in one.populations)
    runs = []
    for agent, view in views:
        activity = packed_rates(view, [p.name for p in one.populations], since, data["end"], activity_bin)
        lines_, windows = rate_windows(view, net, logic, since, data["end"], reads, trace)
        runs.append({"name": condition if agent is None else f"{condition} · {agent}", "group": spec.name or Path(folder).name,
                     "summary": f"{len(one.populations)} populations, {neurons} neurons, {len(one.projections)} "
                                f"projections" + (f" for agent {agent} of {len(views)}" if agent else "")
                                + f" ({Path(folder).as_posix()}, seed {seed})"
                                + (", run as logic (--lite: a boolean per population, 200 Hz when on)" if gpu == "lite"
                                   else ", run as its gates (--gates: one node per operator, 200 Hz when on)"
                                   if gpu == "gates" else ""),
                     "inputs": [n for n in inputs if agent is None or n.startswith(agent + "_")],
                     "expect": expect, **data, "activity": activity, "lines": lines_, "windows": windows}
                    | ({"agent": agent} if agent else {}))
    out = runs if net.agents else runs[0]
    clock.append(time.perf_counter())
    built, ran, drawn = (b - a for a, b in zip(clock, clock[1:]))
    print(f"{condition}: {data['end'] / 1000:.0f} s simulated, {sum(p.size for p in circuit.populations)} neurons; "
          f"compile {built:.0f} s, simulation {ran:.0f} s ({ran / max(data['end'] / 1000, 1e-9):.2f} s a simulated s), "
          f"page data {drawn:.0f} s", flush=True)
    if kept is not None:
        _keep(kept, out)
    return out


class _AgentView:
    """One agent's populations in a run of several (`a_found`), under the names of its own circuit (`found`), with
    the methods of a bench the page's rates read."""

    def __init__(self, bench, agent: str):
        self._bench, self._prefix = bench, agent + "_"
        self.sizes = {n[len(self._prefix):]: size for n, size in bench.sizes.items() if n.startswith(self._prefix)}

    @property
    def t(self) -> float:
        return self._bench.t

    def spike_times(self, name: str):
        return self._bench.spike_times(self._prefix + name)

    def rate(self, name: str, start: float, end: float) -> float:
        return self._bench.rate(self._prefix + name, start, end)

    def counts(self, name: str, edges):
        from ...view.motifs.common import counts_of

        return counts_of(self._bench, self._prefix + name, edges)


def _plain(x):
    """A value JSON does not know (a number of numpy's) as Python's."""
    return x.item() if hasattr(x, "item") else x.tolist() if hasattr(x, "tolist") else str(x)


def short_note(main: bool, until: float | None) -> str:
    """What a page leaves out of its protocol, said on the page and in the index: '' for a whole page."""
    parts = (["main condition only"] if main else []) + ([f"first {until / 1000:.0f} s"] if until else [])
    return ", ".join(parts)


def draw(folder: Path, runs: list[dict], sources: dict, seed: int, out: Path, short: str = "") -> None:
    """The page of runs made or kept, with the page's code, the folder's description and its parts' names as they are
    now."""
    from ...view.motifs.common import write_page
    from ...view.names import of_folder
    from ..experiments.ids import description_of, id_of, title_of

    write_page({"seed": seed, "runs": runs, "sources": sources, "names": of_folder(folder), "id": id_of(folder),
                "heading": title_of(folder) or folder.name, "description": description_of(folder), "short": short,
                "meta": f"{folder.as_posix()}, seed {seed}. The circuit and its protocol are written as text "
                        f"(proto.lif.lang): their files are under Sources."}, out)


def main(argv: list[str] | None = None) -> None:
    from ..runner.protocol import _loaded_protocol

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang view")
    parser.add_argument("folder")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--until", type=float, default=None, help="ms of the run to show (default: all of it)")
    parser.add_argument("--bin", type=float, default=10.0, help="ms per bin of the rates")
    parser.add_argument("--activity-bin", type=float, default=100.0,
                        help="ms per bin of the activity the blueprint shows (100: the whole behaviour, a light page)")
    parser.add_argument("--only", default=None, help="conditions, comma-separated")
    parser.add_argument("--all", action="store_true",
                        help="every condition of the protocol (by default the main one only, the protocol's first)")
    parser.add_argument("--main", action="store_true", help=argparse.SUPPRESS)  # the default since 2026-12-17
    parser.add_argument("--gpu", action="store_true", help="run on the GPU (proto.lif.sim.gpu)")
    parser.add_argument("--lite", action="store_true", help="run as logic, a boolean per population (proto.lif.sim.lite)")
    parser.add_argument("--gates", action="store_true", help="run as its gates, one node per operator (proto.lif.sim.gates)")
    parser.add_argument("--motifs", action="store_true", help="the blueprint a node per motif, not per statement")
    parser.add_argument("--out", default=None)
    parser.add_argument("--open", action="store_true", help="open the page in the browser once written")
    parser.add_argument("--fresh", action="store_true", help="run again, though the run is in the cache")
    parser.add_argument("--no-cache", action="store_true", help="neither read nor keep the run in the cache")
    parser.add_argument("--cached-only", action="store_true",
                        help="draw the page again from the cache with the page's code as it is now; exit 3, running "
                             "nothing, when the run is not kept")
    args = parser.parse_args(argv)
    args.main = not args.all
    from ..experiments.ids import pages_folder, short_marker, stem
    from .page import resolve

    args.folder = str(resolve(args.folder))
    from ..experiments.ids import gate_only

    if gate_only(Path(args.folder)):  # a gate experiment runs only as its gates
        args.gates, args.lite = True, False
    if args.lite:
        args.gpu = "lite"
    if args.gates:
        args.gpu = "gates"
    began = time.perf_counter()
    out = Path(args.out or pages_folder(Path(args.folder)) / f"{stem(Path(args.folder))}_s{args.seed}{'_gates' if args.gates else '_lite' if args.lite else ''}.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    folder = Path(args.folder)
    # the page's runs kept, under the key of its runs with the conditions asked: asked again, nothing is run; the
    # sources are read again from the files (their uses expanded: a few seconds), so that the page shows them as they
    # are and as the code now expands them
    kept = None
    if not args.no_cache:
        key = cache_key(folder, f"page {args.only!r} {args.main}", args.seed, args.until, args.bin, args.gpu, args.motifs,
                        args.activity_bin)
        kept = CACHE / f"{folder.name}_page_s{args.seed}_{key}.json.gz"
    if args.cached_only and (kept is None or not kept.is_file()):
        print(f"{folder.as_posix()}: no run kept for this page, nothing drawn")
        raise SystemExit(3)
    if kept is not None and kept.is_file() and not args.fresh:
        data = _load(kept, "the page's data")
        runs, sources = data["runs"], expanded_sources(folder)  # drawn from the files as they are now, not kept
    else:
        spec = _loaded_protocol(args.folder)
        conditions = args.only.split(",") if args.only else spec.conditions[:1] if args.main else spec.conditions
        made = [record_run(args.folder, condition, args.seed, args.until, args.bin, args.gpu, args.motifs,
                           cache=not args.no_cache, fresh=args.fresh, activity_bin=args.activity_bin)
                for condition in conditions]
        runs = [r for m in made for r in (m if isinstance(m, list) else [m])]  # several agents: a tab each
        sources = expanded_sources(folder)
        if kept is not None:
            _keep(kept, {"runs": runs, "sources": sources})
    short = short_note(False, args.until)  # the main condition alone is the default, not a short page
    draw(folder, runs, sources, args.seed, out, short)
    marker = short_marker(out)  # read by `pages`' index
    if short:
        marker.write_text(short, encoding="utf-8")
    elif marker.is_file():
        marker.unlink()
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")
    if args.open:
        import webbrowser

        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
