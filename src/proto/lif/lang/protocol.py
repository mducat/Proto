"""A circuit's protocol, `circuit.protocol`: what is shown to the circuit and when, what is read and what counts.

    experiment L62T                         # its name, which names its environment (L62T_GPU, L62T_ONLY, ...)
    conditions "bound", "one key", "no veto"
    seeds "L62"                             # the report seeds, or the tuning ones with L62_SEEDS=tuning; L62_N: n
    measure one = correct("one")            # the share of the reads of kind "one" that gave the answer expected
    measure wrong = wrong()                 # the share of reads that gave an answer, and not the one expected

    def show(o, r):                         # a function of the protocol
        pulse object[o] for SHOW            # an input on for SHOW ms, from now (the clock does not move)
        wait SHOW + GAP                     # the clock moves on

    schedule:                               # one seed's run, for one condition
        on tonic                            # an input on (`off` to switch it off), from now to the end
        off recording                       # spikes are kept only over the reads
        for trial in TRIALS:
            rng = draw(62, trial)           # a generator of its own, keyed by the seed and these numbers
            x, a = rng.choice(OBJECTS, 2, replace=False)
            show(x, None)
            read answer over 100 above 20 as "one" expect a     # the last 100 ms: the most active of answer[i],
                                                                # or none under 20 Hz, against the answer expected
            read answer at onset of found over WINDOW as "two" expect b   # the answer when `found` first holds
                                                                # (50 Hz over 100 ms) in the last WINDOW ms, or none
    measure time = time("two")              # the mean onset of the reads of that kind answered right (ms)

A protocol may wait on the network: `wait until found, dead within WINDOW` waits until one of these populations
holds (50 Hz over 100 ms, as `read ... at onset of` reads it), at most WINDOW ms, and sets `waited` to the time it
waited and `which` to the population that held (the first to, by its onset), or None; the spikes are recorded over
the wait. Such a protocol is run as the simulation goes (`proto.lif.live`),
its reads reading the spikes of its waits (and of wherever it turns `recording` on itself):

        wait until found, dead within WINDOW
        read answer at onset of found over waited above 20 as kind expect goal

`score x as kind expect y label z` counts what the protocol itself saw as a read that gave `x` (`correct(kind)` the
share equal to `y`, `mean(kind)` the mean of the `x` scored, a number): where a world left the agent, say.

Lines that are none of these are Python, run as they are (assignments, `for`, `if`, lists over several lines); a
name nothing defines is an input or a population (`object[o]` is `object_3`). The consts and the values of the
circuit (`circuit.consts`, `circuit.params`: counts, durations) are in scope, and `seed` and `condition` in
`schedule`. `protocol(folder)` gives what an `Experiment` takes: its name, schedule, measure, conditions, keys,
seeds.
"""

from __future__ import annotations

import ast
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .parse import _defined
from .values import _strip

FUNCTIONS = {"range", "len", "min", "max", "abs", "int", "float", "list", "tuple", "sorted", "enumerate", "zip",
             "print", "None", "True", "False", "str", "set", "dict", "any", "all", "sum", "round", "map", "reversed",
             "isinstance"}


class Name(str):
    """An input or a population of the protocol: `object[3]` is `object_3`."""

    def __getitem__(self, index):
        index = index if isinstance(index, tuple) else (index,)
        return Name(self + "".join(f"_{int(i)}" for i in index))


def _names(text: str) -> list[str]:
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        depth += ch in "([{"
        depth -= ch in ")]}"
        if ch == "," and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    return [p.strip() for p in parts + [text[start:]] if p.strip()]


AT = r"(?:\s+at\s+(.+?)\s*(mV|Hz))?"  # `on x at 35 mV`, `pulse x for SHOW at 80 Hz`: the drive of an input on


def _at(m) -> str:
    """The drive of `on` or `pulse` as a last argument: none (the circuit's own), mV, or `_hz(...)` for a rate."""
    value, unit = m.group(m.re.groups - 1), m.group(m.re.groups)
    return "" if value is None else f", {value}" if unit == "mV" else f", _hz({value})"


def _statement(s: str) -> str:
    if m := re.fullmatch(r"experiment\s+(\S+)", s):
        return f'_experiment("{m.group(1)}")'
    if m := re.fullmatch(r"conditions\s+(.+)", s):
        return f"_conditions([{m.group(1)}])"
    if m := re.fullmatch(r"seeds\s+(.+)", s):
        return f"_seeds({m.group(1)})"
    if m := re.fullmatch(r"measure\s+(\w+)\s*=\s*(.+)", s):
        return f'_measure("{m.group(1)}", lambda: {m.group(2)})'
    if re.fullmatch(r"schedule\s*:", s):
        return "def _schedule():"
    if m := re.fullmatch(r"on\s+(.+?)" + AT, s):
        return f"_switch([{', '.join(_names(m.group(1)))}], True{_at(m)})"
    if m := re.fullmatch(r"off\s+(.+)", s):
        return f"_switch([{', '.join(_names(m.group(1)))}], False)"
    if m := re.fullmatch(r"pulse\s+(.+?)\s+for\s+(.+?)" + AT, s):
        return f"_pulse([{', '.join(_names(m.group(1)))}], {m.group(2)}{_at(m)})"
    if m := re.fullmatch(r"wait\s+until\s+(.+?)\s+within\s+(.+)", s):
        return f"waited, which = _until([{', '.join(_names(m.group(1)))}], {m.group(2)})"
    if m := re.fullmatch(r"wait\s+(.+)", s):
        return f"_wait({m.group(1)})"
    if m := re.fullmatch(r"read\s+(\S+)\s+at onset of\s+(\S+)\s+over\s+(.+?)(?:\s+above\s+(.+?))?\s+as\s+(.+?)"
                         r"\s+expect\s+(.+?)(?:\s+label\s+(.+))?", s):
        above = m.group(4) or "0"
        return (f"_read({m.group(1)}, {m.group(3)}, {above}, {m.group(5)}, {m.group(6)}, {m.group(7) or 'None'}, "
                f"onset={m.group(2)})")
    if m := re.fullmatch(r"score\s+(.+?)\s+as\s+(.+?)\s+expect\s+(.+?)(?:\s+label\s+(.+))?", s):
        return f"_score({m.group(1)}, {m.group(2)}, {m.group(3)}, {m.group(4) or 'None'})"
    if m := re.fullmatch(r"read\s+(\S+)\s+over\s+(.+?)(?:\s+above\s+(.+?))?\s+as\s+(.+?)\s+expect\s+(.+?)"
                         r"(?:\s+label\s+(.+))?", s):
        above = m.group(3) or "0"
        return f"_read({m.group(1)}, {m.group(2)}, {above}, {m.group(4)}, {m.group(5)}, {m.group(6) or 'None'})"
    return s  # Python


def translate(source: str) -> str:
    """`circuit.protocol` as Python, line for line; the lines inside brackets opened above are left as they are."""
    out, depth = [], 0
    for raw in source.splitlines():
        line = _strip(raw)
        body = line.lstrip()
        indent = line[:len(line) - len(body)]
        out.append(line if depth > 0 or not body else indent + _statement(body))
        depth += sum(line.count(c) for c in "([{") - sum(line.count(c) for c in ")]}")
    return "\n".join(out)


class _Names(ast.NodeTransformer):
    def __init__(self, known: set[str]):
        self.known = known

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load) and node.id not in self.known:
            return ast.copy_location(ast.Call(ast.Name("_Name", ast.Load()), [ast.Constant(node.id)], []), node)
        return node


@dataclass
class Run:
    """One seed's run being written: the events, the clock, the reads."""

    seed: int
    events: list = field(default_factory=list)
    t: float = 0.0
    reads: list = field(default_factory=list)


@dataclass
class Protocol:
    """What a `circuit.protocol` declares, and what an `Experiment` takes from it."""

    name: str = ""
    conditions: list = field(default_factory=list)
    seeds: object = None
    measures: dict = field(default_factory=dict)
    program: object = None
    scope: dict = field(default_factory=dict)
    populations: dict = field(default_factory=dict)  # a stem read -> how many populations it has (`answer_0`, ...);
    # a name that is not a stem is read as one population, which answers 0 if it fires
    drives: dict = field(default_factory=dict)  # an input's drive when on (mV), as `circuit.params` gives it
    waits: bool = False  # the protocol waits on the network (`wait until`): it is run as the simulation goes

    @property
    def keys(self) -> list[str]:
        return list(self.measures)

    def schedule(self, job):
        """`Experiment`'s schedule: the events of one (condition, seed), the end, and the reads."""
        condition, seed = job
        run = Run(seed)
        scope = dict(self.scope)
        scope.update(_runtime(run, self.drives))
        scope.update({"seed": seed, "condition": condition})
        exec(self.program, scope)
        scope["_schedule"]()
        return run.events, run.t, {"reads": run.reads}

    def live(self, job) -> "Live":
        """One (condition, seed) as a schedule run as the simulation goes (`proto.lif.live.play_live`)."""
        condition, seed = job
        return Live(self, condition, seed)

    def measure(self, bench, info) -> dict:
        """`Experiment`'s measure: each read's answer (the most active of its populations, or none under its floor),
        then each measure over the reads."""
        results, times = [], []
        for read in info["reads"]:
            if "got" in read:  # a score: what the protocol saw (where the world left the agent), not a read
                results.append((read["kind"], read["expected"], read["got"], read["label"]))
                times.append(None)
                continue
            t0, t1 = read["window"]
            stem = read["stem"]
            names = [f"{stem}_{i}" for i in range(self.populations[stem])] if stem in self.populations else [stem]
            at = None
            if read.get("onset"):  # the answer at the onset of a population held, or none if it never holds
                at = _onset(bench, read["onset"], t0, t1)
                rates = [bench.rate(name, at - 50, at + 20) for name in names] if at is not None else [0.0]
            else:
                rates = [bench.rate(name, t0, t1) for name in names]
            got = int(np.argmax(rates)) if max(rates) > read["above"] else None
            results.append((read["kind"], read["expected"], got, read["label"]))
            times.append(None if at is None else at - t0)
        values = {}
        for key, fn in self.measures.items():
            _current.clear()
            _current.extend(results)
            _times.clear()
            _times.extend(times)
            values[key] = fn()
        return values | {"trace": [(kind, label, expected, got) + ((None if ms is None else int(ms)),)
                                   for (kind, expected, got, label), ms in zip(results, times)]}


_current: list = []  # the reads being measured, for `correct` and `wrong`
_times: list = []  # their onsets (ms from the start of their window), for `time`

def _onset(bench, name: str, t0: float, t1: float) -> float | None:
    """The time a population first holds above 50 Hz over 100 ms, in [t0, t1] (`proto.lif.live.hold`), or None."""
    from ..live import hold

    return hold(bench.spike_times(name), bench.sizes[name], t0, t1)


def time(*kinds: str) -> float:
    """The mean onset (ms from the start of the window) of the reads at an onset that gave the answer expected, of
    those kinds (all with none given; NaN without any)."""
    ms = [t for (k, expected, got, _), t in zip(_current, _times)
          if t is not None and got == expected and got is not None and (not kinds or k in kinds)]
    return float(np.mean(ms)) if ms else np.nan


def correct(kind: str) -> float:
    """The share of the reads of `kind` that gave the answer expected (NaN without any)."""
    hits = [got == expected for k, expected, got, _ in _current if k == kind]
    return float(np.mean(hits)) if hits else np.nan


def mean(kind: str) -> float:
    """The mean of what the reads of `kind` gave, a number the protocol scored (NaN without any)."""
    got = [g for k, _, g, _ in _current if k == kind and g is not None]
    return float(np.mean(got)) if got else np.nan


def wrong(*kinds: str) -> float:
    """The share of the reads (of those kinds; all with none given) that gave an answer, and not the one expected
    (NaN without any)."""
    misses = [got is not None and got != expected for k, expected, got, _ in _current if not kinds or k in kinds]
    return float(np.mean(misses)) if misses else np.nan


def _seeds(prefix: str):
    """An experiment's seeds as the Python experiments read them: the report seeds, the tuning ones with
    `{prefix}_SEEDS=tuning`, the first n with `{prefix}_N=n`."""
    from ..config import REPORT_SEEDS, TUNING_SEEDS

    seeds = TUNING_SEEDS if os.environ.get(f"{prefix}_SEEDS") == "tuning" else REPORT_SEEDS
    return seeds[:int(os.environ[f"{prefix}_N"])] if os.environ.get(f"{prefix}_N") else seeds


def _runtime(run: Run, drives: dict | None = None, live: "Live | None" = None) -> dict:
    """The protocol's statements writing one seed's run. An input on is an event (t, name, on), `on` its drive in mV
    where the statement (`at`) or the circuit (`drives`, from `circuit.params`) gives one, else True (the bench's)."""
    from ..motifs import drive_for

    drives = drives or {}

    def drive(n, mv):
        return float(mv) if mv is not None else drives.get(str(n), True)

    recording = [True]  # as a bench starts: whether the protocol has recording on

    def switch(names, on, mv=None):
        run.events += [(run.t, str(n), drive(n, mv) if on else False) for n in names]
        if "recording" in names:
            recording[0] = on

    def pulse(names, ms, mv=None):
        for n in names:
            run.events += [(run.t, str(n), drive(n, mv)),
                           (run.t + ms, str(n), False)]

    def wait(ms):
        run.t += ms

    def read(stem, over, above, kind, expected, label, onset=None):
        if live is None:  # run as it goes, a read reads what the waits recorded: it cannot record the past
            run.events += [(run.t - over, "recording", True), (run.t, "recording", False)]
        run.reads.append({"window": (run.t - over, run.t), "stem": str(stem), "above": above, "kind": kind,
                          "expected": None if expected is None else int(expected), "label": label,
                          "onset": None if onset is None else str(onset)})

    def score(got, kind, expected, label):
        run.reads.append({"got": got, "kind": kind, "expected": expected, "label": label})

    def until(names, ms):
        if live is None:
            raise RuntimeError("`wait until` waits on the network: only a run as it goes has one")
        t0, mine = run.t, not recording[0]  # recorded over the wait, unless the protocol records already
        if mine:
            run.events.append((t0, "recording", True))
        which = live.wait([str(n) for n in names], t0, t0 + ms)
        if mine:
            run.events.append((run.t, "recording", False))
        return run.t - t0, None if which is None else Name(which)

    return {"_switch": switch, "_pulse": pulse, "_wait": wait, "_read": read, "_until": until, "_score": score, "_hz": drive_for,
            "draw": lambda *key: np.random.default_rng((run.seed, *key))}


class Live:
    """A job's schedule run in a thread of its own, as the simulation goes: it stops at each `wait until`
    (`waiting`: the populations, the start, the latest end) until `go_on(now)` sets its clock and lets it on."""

    def __init__(self, spec: Protocol, condition, seed: int):
        import threading

        self.run = Run(seed)
        self.waiting = None
        self.which = None
        self.since = None  # where the next wait starts to look: just after the onset that ended the last one
        self.last = None  # the population that ended it, which counts again only once it has let go
        self.done = False
        self.error: BaseException | None = None
        self._turn = threading.Semaphore(0)  # the schedule's turn
        self._back = threading.Semaphore(0)  # the runner's
        scope = dict(spec.scope)
        scope.update(_runtime(self.run, spec.drives, self))
        scope.update({"seed": seed, "condition": condition})

        def body():
            self._turn.acquire()
            try:
                exec(spec.program, scope)
                scope["_schedule"]()
            except BaseException as e:  # raised again in the runner
                self.error = e
            self.done, self.waiting = True, None
            self._back.release()

        self._thread = threading.Thread(target=body, daemon=True)
        self._thread.start()

    def wait(self, names: list[str], t0: float, until: float) -> str | None:
        """In the schedule's thread: stop until the runner lets it on; the population that held, or None."""
        self.waiting = (names, t0, until)
        self._back.release()
        self._turn.acquire()
        return self.which

    def go_on(self, now: float, which: str | None = None) -> None:
        """In the runner: the schedule's clock at `now` (`which` the population that held), and on to its next
        wait or its end."""
        if self.done:
            return
        if self.waiting is not None:
            self.run.t = now
            self.which = which
        self.waiting = None
        self._turn.release()
        self._back.acquire()
        if self.error is not None:
            raise self.error

    @property
    def info(self) -> dict:
        return {"reads": self.run.reads}


def protocol(folder) -> Protocol:
    """The protocol of a circuit's folder (`circuit.protocol`, with its `.consts` and `.params`), and the number of
    populations of each stem it reads (from the circuit of its first condition)."""
    from .compile import _values, compile_net
    from .page import resolve

    folder = resolve(str(folder))
    path = folder / "circuit.protocol"
    spec = Protocol()
    code = translate(path.read_text(encoding="utf-8"))
    scope = _values(folder, None)
    header = {"_experiment": lambda name: setattr(spec, "name", name),
              "_conditions": lambda names: setattr(spec, "conditions", list(names)),
              "_seeds": lambda prefix: setattr(spec, "seeds", _seeds(prefix)),
              "_measure": lambda key, fn: spec.measures.__setitem__(key, fn),
              "correct": correct, "mean": mean, "wrong": wrong, "time": time, "_Name": Name, "np": np}
    tree = ast.parse(code, str(path))
    known = set(scope) | set(header) | set(_runtime(Run(0))) | _defined(tree) | FUNCTIONS | {"seed", "condition"}
    tree = ast.fix_missing_locations(_Names(known).visit(tree))
    spec.program = compile(tree, str(path), "exec")
    spec.waits = "_until(" in code
    spec.scope = {**scope, **header}
    exec(spec.program, {**spec.scope, **_runtime(Run(0)), "seed": 0, "condition": None})  # the declarations
    _, net, _ = compile_net(folder, spec.conditions[0] if spec.conditions else None)
    spec.drives = dict(net.drives)
    for p in net.circuit().populations:
        if m := re.fullmatch(r"(.+)_(\d+)", p.name):
            spec.populations[m.group(1)] = max(spec.populations.get(m.group(1), 0), int(m.group(2)) + 1)
    return spec


_loaded: dict[str, Protocol] = {}  # by folder, in each process


def _loaded_protocol(folder: str) -> Protocol:
    if folder not in _loaded:
        _loaded[folder] = protocol(folder)
    return _loaded[folder]


class _Step:
    """A protocol's schedule or measure, by its folder: an object that can be sent to the processes that run the
    jobs on Brian2, which read the protocol again."""

    def __init__(self, folder: str, step: str):
        self.folder, self.step = folder, step

    def __call__(self, *args):
        return getattr(_loaded_protocol(self.folder), self.step)(*args)


def experiment(folder):
    """An `Experiment` from a circuit's folder: its circuit (`circuit.net`) and its protocol (`circuit.protocol`)."""
    from ..experiment import Experiment
    from .compile import build

    from .page import resolve

    folder = str(resolve(str(folder)))
    spec = _loaded_protocol(folder)
    return Experiment(spec.name, build(folder), _Step(folder, "schedule"), _Step(folder, "measure"),
                      tuple(spec.conditions), tuple(spec.keys), spec.seeds,
                      live=_Step(folder, "live") if spec.waits else None)
