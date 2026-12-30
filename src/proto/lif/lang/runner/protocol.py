"""A circuit's protocol, `circuit.protocol`: what is shown to the circuit and when, what is read and what counts.

    experiment L62T                         # its name, which names its environment (L62T_GPU, L62T_ONLY, ...)
    conditions "bound", "one key", "no veto"
    extra "no floor"                        # conditions a report leaves out: run with --all, or named by --only
    contrast one: "bound", "one key"        # what the run is for: it may stop before its last seed once this
                                            # difference is established, seed by seed (`Experiment.main`)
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
the wait. In a loop of waits on the same populations a wait looks back to the end of the one before (a walk's
moves); `wait until dead, declined within WINDOW from now` looks at nothing from before it starts: for trials that
follow one another, where a latch of this trial set before its wait (a question declined) would end the wait before
it began and set the schedule's clock back (L113). Such a protocol is run as the simulation goes (`proto.lif.live`),
its reads reading the spikes of its waits (and of wherever it turns `recording` on itself):

        wait until found, dead within WINDOW
        read answer at onset of found over waited above 20 as kind expect goal

`score x as kind expect y label z` counts what the protocol itself saw as a read that gave `x` (`correct(kind)` the
share equal to `y`, `mean(kind)` the mean of the `x` scored, a number): where a world left the agent, say.

`read rate of clash over 500 as "margin" label d` reads a rate (Hz over the last ms; a stem's populations summed)
where a read gives which population fires: a number, for `mean(kind)`. `reads(kind)` gives a measure every read of a
kind, in order, as (label, expected, got): what a protocol needs to work out a share among the trials another read
picks out (the answers right among those the network was sure of), with functions of its own (L113).

An expectation says what a population should do over the last ms, and a run names those that failed (its line, seed,
time, the population at fault and its rate, or when it started to fire), rather than leave it to a trace:

        expect run, found, dead silent over 100     # each under 5 Hz over the last 100 ms (`below 2`: under 2)
        expect found holds over WINDOW label d      # holds (50 Hz over 100 ms, as `wait until`) somewhere in it
        expect ask fires over 200 above 30          # over 30 Hz (10 unless given); `ask` a stem: one of ask_0, ...
        expect "token_*_at" fires over 100          # a pattern: one of the populations it matches

A stem or a pattern fires (or holds) if one of its populations does, and is silent if all are. They do not change
the run (their windows are recorded, as a read's are); `measure kept = expected()` is the share met.

Leaks: `watch run, found, current` names populations that should fire only in their windows, those of their `expect
... fires` and `holds` and those an `allow` opens (`allow found, dead for WINDOW + 500`: from now, for that long).
`proto.lif.lang rates` runs one seed with every spike kept and lists each stretch of 50 ms bins where a watched
population fires above 10 Hz outside its windows, with the read or expectation it falls in or follows (`outside`).

Lines that are none of these are Python, run as they are (assignments, `for`, `if`, lists over several lines); a
name nothing defines is an input or a population (`object[o]` is `object_3`). The consts and the values of the
circuit (`circuit.consts`, `circuit.params`: counts, durations) are in scope, and `seed` and `condition` in
`schedule`. `use "L67.1"` on a line of its own brings in what that experiment's protocol defines (its constants and
functions, not its header nor its schedule). `protocol(folder)` gives what an `Experiment` takes: its name, schedule, measure, conditions, keys,
seeds.
"""

from __future__ import annotations

import ast
import difflib
import fnmatch
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from ..compiler.parse import _defined
from ..compiler.values import _strip
from .triage import HELPERS

FUNCTIONS = {"range", "len", "min", "max", "abs", "int", "float", "list", "tuple", "sorted", "enumerate", "zip",
             "print", "None", "True", "False", "str", "bool", "set", "dict", "any", "all", "sum", "round", "map", "reversed",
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


def _statement(s: str, line: int = 0) -> str:
    if m := re.fullmatch(r"experiment\s+(\S+)", s):
        return f'_experiment("{m.group(1)}")'
    if m := re.fullmatch(r"conditions\s+(.+)", s):
        return f"_conditions([{m.group(1)}])"
    if m := re.fullmatch(r'extra\s+(".+)', s):
        return f"_extra([{m.group(1)}])"
    if m := re.fullmatch(r'contrast\s+(\w+)\s*:\s*(".+)', s):
        return f'_contrast("{m.group(1)}", [{m.group(2)}])'
    if m := re.fullmatch(r"seeds\s+(.+)", s):
        return f"_seeds({m.group(1)})"
    if m := re.fullmatch(r'judge\s+(".+)', s):
        return f"_judge([{m.group(1)}])"
    if m := re.fullmatch(r"question(?:\s+(?!=)(.+))?", s):
        return f"_question({m.group(1) or 'None'})"
    if m := CAUSE.fullmatch(s):
        return f"_cause({m.group(1)}, {m.group(2)!r}, {m.group(3) or 'None'}, {line}, locals())"
    if m := re.fullmatch(r"measure\s+(\w+)\s*=\s*(.+)", s):
        return f'_measure("{m.group(1)}", lambda: {m.group(2)})'
    if m := re.fullmatch(r"agent\s+(.+)", s):  # what follows is done to this agent, and read from it
        return f"_agent({m.group(1)})"
    if m := re.fullmatch(r"(rest|rouse)\s+(?![=(])(.+)", s):  # an agent that only waits is not computed (GPU)
        return f"_rest({m.group(2)}, {m.group(1) == 'rest'})"
    if re.fullmatch(r"schedule\s*:", s):
        return "def _schedule():"
    if m := re.fullmatch(r"on\s+(.+?)" + AT, s):
        return f"_switch([{', '.join(_names(m.group(1)))}], True{_at(m)})"
    if m := re.fullmatch(r"off\s+(.+)", s):
        return f"_switch([{', '.join(_names(m.group(1)))}], False)"
    if m := re.fullmatch(r"pulse\s+(.+?)\s+for\s+(.+?)\s+after\s+(.+)", s):  # later, whatever happens meanwhile
        return f"_pulse([{', '.join(_names(m.group(1)))}], {m.group(2)}, after={m.group(3)})"
    if m := re.fullmatch(r"pulse\s+(.+?)\s+for\s+(.+?)" + AT, s):
        return f"_pulse([{', '.join(_names(m.group(1)))}], {m.group(2)}{_at(m)})"
    if m := re.fullmatch(r"wait\s+until\s+(.+?)\s+within\s+(.+?)(\s+from\s+now)?", s):
        return (f"waited, which = _until([{', '.join(_names(m.group(1)))}], {m.group(2)}"
                + (", fresh=True)" if m.group(3) else ")"))
    if m := re.fullmatch(r"wait\s+(.+)", s):
        return f"_wait({m.group(1)})"
    if m := re.fullmatch(r"read\s+(\S+)\s+at onset of\s+(\S+)\s+over\s+(.+?)(?:\s+above\s+(.+?))?\s+as\s+(.+?)"
                         r"\s+expect\s+(.+?)(?:\s+label\s+(.+))?", s):
        above = m.group(4) or "0"
        return (f"_read({m.group(1)}, {m.group(3)}, {above}, {m.group(5)}, {m.group(6)}, {m.group(7) or 'None'}, "
                f"onset={m.group(2)})")
    if m := re.fullmatch(r"read\s+rate\s+of\s+(\S+)\s+over\s+(.+?)\s+as\s+(.+?)(?:\s+label\s+(.+))?", s):
        return f"_read({m.group(1)}, {m.group(2)}, 0, {m.group(3)}, None, {m.group(4) or 'None'}, rate=True)"
    if m := re.fullmatch(r"read\s+weight\s+(now\s+)?of\s+(\S+)\s+onto\s+(\S+)\s+as\s+(.+?)(?:\s+label\s+(.+))?", s):
        return (f"_weight({m.group(2)}, {m.group(3)}, {m.group(4)}, {m.group(5) or 'None'}"
                + (", now=True)" if m.group(1) else ")"))
    if m := re.fullmatch(r"score\s+(.+?)\s+as\s+(.+?)\s+expect\s+(.+?)(?:\s+label\s+(.+))?", s):
        return f"_score({m.group(1)}, {m.group(2)}, {m.group(3)}, {m.group(4) or 'None'})"
    if m := re.fullmatch(r"read\s+(\S+)\s+over\s+(.+?)(?:\s+above\s+(.+?))?\s+as\s+(.+?)\s+expect\s+(.+?)"
                         r"(?:\s+label\s+(.+))?", s):
        above = m.group(3) or "0"
        return f"_read({m.group(1)}, {m.group(2)}, {above}, {m.group(4)}, {m.group(5)}, {m.group(6) or 'None'})"
    if m := WORLD.fullmatch(s):
        return f'_world("{m.group(1)}", {m.group(2)}, dict({m.group(3) or ""}))'
    if m := LINKS.fullmatch(s):
        # the keys, identities, relations and stores are the circuit's constants: read from the protocol's
        # module scope, so that a name of the schedule (L95's `KEY`, a thing shown) does not shadow them
        return (f"_links([{', '.join(_names(m.group(1)))}], {m.group(2)}, {m.group(3)!r}, {m.group(4)!r}, "
                f"{m.group(5)!r}, [{', '.join(_names(m.group(6) or ''))}], {m.group(7) or 'None'}, "
                f"{m.group(8) or 'None'})")
    if m := DISPLAY.fullmatch(s):
        return (f'_display({m.group(1)}, "{m.group(2)}", {m.group(4) or "None"}, {m.group(5) or "None"}, '
                f'{m.group(3) or "None"})')
    if m := re.fullmatch(r"watch\s+(.+)", s):
        return f"_watch([{', '.join(_names(m.group(1)))}])"
    if m := re.fullmatch(r"allow\s+(.+?)\s+for\s+(.+)", s):
        return f"_allow([{', '.join(_names(m.group(1)))}], {m.group(2)}, {line})"
    if m := EXPECT.fullmatch(s):
        rate = m.group(5) or "None"
        return (f'_expect([{', '.join(_names(m.group(1)))}], "{m.group(2)}", {m.group(3)}, {rate}, '
                f'{m.group(6) or "None"}, {s!r}, {line}' + (f", cause={m.group(7)})" if m.group(7) else ")"))
    return s  # Python


EXPECT = re.compile(r"expect\s+(.+?)\s+(fires|silent|holds)\s+over\s+(.+?)(?:\s+(above|below)\s+(.+?))?"
                    r"(?:\s+label\s+(.+?))?(?:\s+cause\s+(.+))?")
CAUSE = re.compile(r"""cause\s+(f?"[^"]*"|f?'[^']*')\s+if\s+(.+?)(?:\s+over\s+(.+))?""")  # triage (`runner.triage`)


# a replay (`viewer.replay`): what the world holds, as the protocol's own bookkeeping has it, and what to show of
# the network; neither changes the run
WORLD = re.compile(r"world\s+(\w+)\s+(.+?)(?:\s+with\s+(.+))?")
DISPLAY = re.compile(r"display\s+(\S+)\s+as\s+(flag|one|set|image)(?:\s+width\s+(\S+))?(?:\s+label\s+(.+?))?"
                     r"(?:\s+names\s+(.+))?")

# the links the tokens write, decoded for a replay's card: the layers (or buses) a link's pattern appears on while
# a token's writer fires, the keys that permute an identity by its relation, the identities (`proto.lif.lang.viewer.replay.links`)
LINKS = re.compile(r"display\s+(.+?)\s+as\s+links\s+by\s+(\S+)\s+keys\s+(.+?)\s+ids\s+(.+?)(?:\s+relations\s+(.+?))?"
                   r"(?:\s+cleared\s+by\s+(.+?))?(?:\s+label\s+(.+?))?(?:\s+names\s+(.+))?")

USE = re.compile(r'use\s+"([^"]+)"\s*(#.*)?')
HEADER = re.compile(r'(experiment|conditions|seeds|measure|contrast)\b|(extra|judge)\s+"')


def expand(path: Path, seen: tuple = ()) -> str:
    """A `circuit.protocol` with each `use "L67.1"` line replaced by what that experiment's protocol defines: its
    constants and functions, not its header (experiment, conditions, seeds, measures) nor its schedule."""
    from ..compiler.values import find_folder

    path = Path(path)
    if path.resolve() in seen:
        raise RecursionError(f"{path} uses itself")
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = USE.fullmatch(line)
        if not m:
            out.append(line)
            continue
        skipping = False
        for inner in expand(find_folder(path.parent, m.group(1)) / "circuit.protocol", seen + (path.resolve(),)).splitlines():
            if skipping and (not inner.strip() or inner[0] in " \t"):
                continue
            skipping = bool(re.fullmatch(r"schedule\s*:\s*(#.*)?", inner))
            if not skipping and not HEADER.match(inner):
                out.append(inner)
    return "\n".join(out)


def translate(source: str) -> str:
    """`circuit.protocol` as Python, line for line; the lines inside brackets opened above are left as they are."""
    out, depth = [], 0
    for n, raw in enumerate(source.splitlines(), 1):
        line = _strip(raw)
        body = line.lstrip()
        indent = line[:len(line) - len(body)]
        out.append(line if depth > 0 or not body else indent + _statement(body, n))
        depth += sum(line.count(c) for c in "([{") - sum(line.count(c) for c in ")]}")
    return "\n".join(out)


class _Names(ast.NodeTransformer):
    def __init__(self, known: set[str]):
        self.known = known

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load) and node.id not in self.known:
            return ast.copy_location(ast.Call(ast.Name("_Name", ast.Load()), [ast.Constant(node.id)], []), node)
        return node


def referenced(tree: ast.AST, names: list[str], more: tuple[str, ...] = ()) -> list[str]:
    """The populations among `names` that a protocol may read, from its code (`tree`, its names made `_Name` calls):
    those it names (`found`, or `answer` for `answer_0`, `answer_1_2`...), and those a text of its own names (a
    pattern, `"token_*_at"`; a name passed as text to a function; a cause's condition, which is text; an f-string,
    its values taken as `*`), or `more` does. More than it reads (its inputs, any word of a text that is a
    population's name), never less unless a name is built some other way: the spikes a run on the GPU keeps."""
    words, patterns = set(more), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_Name":
            words.add(node.args[0].value)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            words.update(re.findall(r"[A-Za-z_]\w*", node.value))
            patterns.update(w for w in node.value.split() if any(c in w for c in "*?["))
        elif isinstance(node, ast.JoinedStr):
            patterns.add("".join(v.value if isinstance(v, ast.Constant) else "*" for v in node.values))
    def stems(name):  # answer_1_2: itself, answer_1, answer
        yield name
        while m := re.fullmatch(r"(.+)_\d+", name):
            name = m.group(1)
            yield name
    patterns = [p for p in patterns if re.fullmatch(r"[\w*?\[\]!-]+", p)]
    return [n for n in names if any(s in words for s in stems(n)) or any(fnmatch.fnmatchcase(n, p) for p in patterns)]


@dataclass
class Run:
    """One seed's run being written: the events, the clock, the reads."""

    seed: int
    events: list = field(default_factory=list)
    t: float = 0.0
    reads: list = field(default_factory=list)
    expects: list = field(default_factory=list)
    allowed: list = field(default_factory=list)
    causes: list = field(default_factory=list)  # `cause ... if`: conditions evaluated once the run is over (triage)
    questions: list = field(default_factory=list)  # `question`: where each starts
    seq: int = 0  # the order of the reads, expectations and causes, for a triage without `question`
    scope: dict = field(default_factory=dict)  # the schedule's names, where a cause's condition is evaluated
    world: list = field(default_factory=list)  # `world`: what the world holds, as it changes (a replay)
    displays: list = field(default_factory=list)  # `display`: what a replay shows of the network

    def mark(self, record: dict) -> dict:
        """A read, expectation or cause, with its question (0 before the first) and its place in the run."""
        self.seq += 1
        return record | {"q": len(self.questions), "seq": self.seq, "t": self.t}


@dataclass
class Protocol:
    """What a `circuit.protocol` declares, and what an `Experiment` takes from it."""

    name: str = ""
    conditions: list = field(default_factory=list)
    extra: list = field(default_factory=list)  # conditions a report's run leaves out (`extra "..."`)
    contrasts: list = field(default_factory=list)  # (measure, condition, condition): `contrast past: "a", "b"`
    reads: list = field(default_factory=list)  # the populations the protocol may read (`referenced`)
    seeds: object = None
    measures: dict = field(default_factory=dict)
    program: object = None
    scope: dict = field(default_factory=dict)
    populations: dict = field(default_factory=dict)  # a stem read -> how many populations it has (`answer_0`, ...);
    # a name that is not a stem is read as one population, which answers 0 if it fires
    drives: dict = field(default_factory=dict)  # an input's drive when on (mV), as `circuit.params` gives it
    waits: bool = False  # the protocol waits on the network (`wait until`): it is run as the simulation goes
    watched: dict = field(default_factory=dict)  # the populations `watch` names (a dict: in order, once each)
    judged: list = field(default_factory=list)  # the read kinds whose failure fails a question (`judge`; all if none)
    triaged: bool = False  # it has questions or causes: its measure gives each question's causes (`runner.triage`)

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
        run.scope = scope
        exec(self.program, scope)
        scope["_schedule"]()
        info = {"reads": run.reads} | ({"allowed": run.allowed} if run.allowed else {})
        info |= {k: v for k, v in (("causes", run.causes), ("questions", run.questions), ("world", run.world),
                                   ("displays", run.displays)) if v}
        if not run.expects and not run.causes:
            return run.events, run.t, info
        events = recorded(run.events, [e["window"] for e in run.expects + run.causes])
        return events, run.t, info | ({"expects": run.expects} if run.expects else {})

    def played(self, job, draw: int | None = None) -> Run:
        """One (condition, seed) with no network: every `wait until` runs to its end or, with `draw` (which one: a
        number), is answered by chance (`Drawn`). What the protocol does on each of its branches, with nothing simulated: a name that is not
        one, an input turned on (`compiler.lint`); two protocols that should do the same compared."""
        condition, seed = job
        run = Run(seed)
        scope = dict(self.scope)
        scope.update(_runtime(run, self.drives, Drawn(run, draw)))
        scope.update({"seed": seed, "condition": condition})
        run.scope = scope
        exec(self.program, scope)
        scope["_schedule"]()
        return run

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
            if "weight" in read:  # `read weight of x onto y`: the mean weight of the synapses (mV)
                source, target = read["weight"]
                results.append((read["kind"], None, float(bench.weights([source], [target])[0, 0]), read["label"]))
                times.append(None)
                continue
            t0, t1 = read["window"]
            stem = read["stem"]
            names = [f"{stem}_{i}" for i in range(self.populations[stem])] if stem in self.populations else [stem]
            has = getattr(bench, "sizes", names)
            names = [n for n in names if n in has] or names  # a condition whose circuit has fewer of them than the first's
            at = None
            if read.get("onset"):  # the answer at the onset of a population held, or none if it never holds
                at = _onset(bench, read["onset"], t0, t1)
                rates = [bench.rate(name, at - 50, at + 20) for name in names] if at is not None else [0.0]
            else:
                rates = [bench.rate(name, t0, t1) for name in names]
            if read.get("rate"):  # `read rate of`: the rate itself (Hz; a stem's populations summed), not which one
                results.append((read["kind"], None, float(sum(rates)), read["label"]))
                times.append(None)
                continue
            got = int(np.argmax(rates)) if max(rates) > read["above"] else None
            results.append((read["kind"], read["expected"], got, read["label"]))
            times.append(None if at is None else at - t0)
        checked = [check(bench, e, self.populations) for e in info.get("expects", [])]
        values = {}
        for key, fn in self.measures.items():
            _current.clear()
            _current.extend(results)
            _times.clear()
            _times.extend(times)
            _checked.clear()
            _checked.extend(checked)
            values[key] = fn()
        if checked:
            values["expects"] = checked
        if self.triaged:
            from .triage import questions

            values["questions"] = questions(self, bench, info, results, checked)
        return values | {"trace": [(kind, label, expected, got) + ((None if ms is None else int(ms)),)
                                   for (kind, expected, got, label), ms in zip(results, times)]}


_current: list = []  # the reads being measured, for `correct` and `wrong`
_times: list = []  # their onsets (ms from the start of their window), for `time`
_checked: list = []  # the expectations checked, for `expected`

FIRES, SILENT = 10.0, 5.0  # Hz over an expectation's window: above for `fires`, under for `silent`, unless given
EVERY = 50.0  # ms: the tick on which the benches apply the events


def recorded(events: list, windows: list) -> list:
    """`events` with recording also on over each window (ms), where the protocol's own switches and reads had it off:
    the recording each tick of the benches as the events give it (the bench starts recording, the last event of a tick
    wins), or on in a window, as events at the ticks where it changes."""
    tick = lambda t: float(np.ceil((t - 1e-6) / EVERY) * EVERY)
    marks = sorted(((tick(t), bool(on)) for t, name, on in events if name == "recording"), key=lambda m: m[0])
    spans = [(tick(a), tick(b)) for a, b in windows]
    out = [e for e in events if e[1] != "recording"]
    state, was, i = True, True, 0
    for t in sorted({0.0} | {t for t, _ in marks} | {x for span in spans for x in span}):
        while i < len(marks) and marks[i][0] <= t:
            state = marks[i][1]
            i += 1
        on = state or any(a <= t < b for a, b in spans)
        if on != was:
            out.append((t, "recording", on))
            was = on
    return out


def _members(bench, name: str, populations: dict) -> list[str]:
    """The populations a name of an expectation stands for: itself, a stem's (`answer`: answer_0, ...), or a
    pattern's (`token_*_at`)."""
    if name in bench.sizes:
        return [name]
    if name in populations:
        return [f"{name}_{i}" for i in range(populations[name])]
    found = sorted(fnmatch.filter(bench.sizes, name)) if any(c in name for c in "*?[") else []
    if not found:
        near = difflib.get_close_matches(name, list(bench.sizes) + list(populations), 3)
        raise ValueError(f"expect: no population {name!r}" + (f" (nearest: {', '.join(near)})" if near else ""))
    return found


def _first_above(bench, name: str, t0: float, t1: float, hz: float) -> float | None:
    """The start of the first 50 ms of [t0, t1] where a population fires above `hz`, or None."""
    for a in np.arange(t0, t1 - 1e-6, EVERY):
        if bench.rate(name, a, min(a + EVERY, t1)) > hz:
            return float(a)
    return None


def check(bench, e: dict, populations: dict) -> dict:
    """An expectation checked on a run: `e` with `ok` and `detail`, what was seen (the population at fault, its rate,
    when it started to fire)."""
    t0, t1 = e["window"]
    faults, seen = [], []
    for name in e["names"]:
        members = _members(bench, name, populations)
        rates = {m: bench.rate(m, t0, t1) for m in members}
        top = max(rates, key=rates.get)
        if e["how"] == "fires":
            hz = FIRES if e["rate"] is None else e["rate"]
            (seen if rates[top] > hz else faults).append(f"{top} {rates[top]:.0f} Hz" + ("" if rates[top] > hz else
                                                                                       f" (not over {hz:g})"))
        elif e["how"] == "silent":
            hz = SILENT if e["rate"] is None else e["rate"]
            loud = sorted((m for m in members if rates[m] >= hz), key=lambda m: -rates[m])
            for m in loud[:3]:
                at = _first_above(bench, m, t0, t1, hz)
                faults.append(f"{m} {rates[m]:.0f} Hz" + ("" if at is None else f" from {at:.0f} ms")
                              + (f" (and {len(loud) - 3} more)" if len(loud) > 3 and m == loud[2] else ""))
            if not loud:
                seen.append(f"{top} {rates[top]:.0f} Hz")
        else:  # holds
            onsets = {m: _onset(bench, m, t0, t1) for m in members}
            held = [m for m in members if onsets[m] is not None]
            if held:
                m = min(held, key=onsets.get)
                seen.append(f"{m} holds at {onsets[m]:.0f} ms")
            else:
                faults.append(f"{top} never holds ({rates[top]:.0f} Hz)")
    return {**e, "ok": not faults, "detail": "; ".join(faults or seen)}


LEAK_BIN = 50.0  # ms: the bins in which a watched population is looked at outside its windows


def outside(bench, spec: "Protocol", info: dict, end: float, hz: float = FIRES) -> list[dict]:
    """Each stretch of `LEAK_BIN` bins where a watched population (`watch`) fires above `hz` outside its windows (its
    expectations `fires` and `holds`, and `allow`), on a run that kept every spike: {"name", "t0", "t1", "rate" (Hz,
    over the stretch), "context" (the read or expectation it falls in, or the last one before it)}, in order of time."""
    windows: dict[str, list] = {}
    for e in info.get("expects", []):
        if e["how"] in ("fires", "holds"):
            for n in e["names"]:
                for m in _members(bench, n, spec.populations):
                    windows.setdefault(m, []).append(e["window"])
    for a in info.get("allowed", []):
        for n in a["names"]:
            for m in _members(bench, n, spec.populations):
                windows.setdefault(m, []).append(a["window"])
    edges = np.append(np.arange(0.0, end - 1e-6, LEAK_BIN), end)
    found = []
    for name in spec.watched:
        for m in _members(bench, name, spec.populations):
            counts = np.histogram(bench.spike_times(m), edges)[0]
            rate = counts / bench.sizes[m] / (np.diff(edges) / 1000)
            free = np.array([not any(s < b and a < t for s, t in windows.get(m, [])) for a, b in zip(edges, edges[1:])])
            loud = free & (rate > hz)
            k = 0
            while k < len(loud):
                if not loud[k]:
                    k += 1
                    continue
                j = k
                while j + 1 < len(loud) and loud[j + 1]:
                    j += 1
                t0, t1 = float(edges[k]), float(edges[j + 1])
                found.append({"name": m, "t0": t0, "t1": t1,
                              "rate": float(counts[k:j + 1].sum() / bench.sizes[m] / ((t1 - t0) / 1000)),
                              "context": _context(info, t0)})
                k = j + 1
    return sorted(found, key=lambda f: (f["t0"], f["name"]))


def _context(info: dict, t: float) -> str:
    """The read or expectation whose window holds `t`, or the last one that ended before it."""
    spans = [(r["window"], f"read {r['kind']}" + (f" {r['label']}" if r["label"] is not None else ""))
             for r in info.get("reads", []) if "window" in r]
    spans += [(e["window"], f"line {e['line']} {e['text']}" + (f" {e['label']}" if e["label"] is not None else ""))
              for e in info.get("expects", [])]
    inside = [what for (a, b), what in spans if a <= t < b]
    if inside:
        return "during " + inside[-1]
    before = [(b, what) for (a, b), what in spans if b <= t]
    return "after " + max(before, key=lambda x: x[0])[1] if before else "before any read"


def expected(*texts: str) -> float:
    """The share of the expectations met (of those whose statement holds one of `texts`; all with none given), NaN
    without any."""
    met = [e["ok"] for e in _checked if not texts or any(t in e["text"] for t in texts)]
    return float(np.mean(met)) if met else np.nan

def _onset(bench, name: str, t0: float, t1: float) -> float | None:
    """The time a population first holds above 50 Hz over 100 ms, in [t0, t1] (`proto.lif.live.hold`), or None."""
    from ...live import hold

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


def reads(kind: str) -> list[tuple]:
    """What the reads of `kind` gave, in the order they were made: (label, expected, got) each, for a measure a
    protocol works out itself over its trials (a share among the trials another read picks out, a curve)."""
    return [(label, expected, got) for k, expected, got, label in _current if k == kind]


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
    `{prefix}_SEEDS=tuning`, the first n with `{prefix}_N=n`. `{prefix}_SEEDS=a:b` or `a,b,c`: those seeds, for
    tracing on seeds no setting was tuned on (never the report seeds, which are the default). `{prefix}_SEEDS=report:a:b`:
    those of the report seeds, for a second report on seeds the first did not use (`run` still asks for --report)."""
    from ...config import MORE_REPORT_SEEDS, REPORT_SEEDS, TUNING_SEEDS

    asked = os.environ.get(f"{prefix}_SEEDS", "")
    if asked.startswith("report:"):
        a, b = (int(x) for x in asked.split(":")[1:])
        if not any(set(range(a, b)) <= set(held) for held in (REPORT_SEEDS, MORE_REPORT_SEEDS)):
            raise SystemExit(f"{asked}: not all report seeds of one set ({REPORT_SEEDS[0]} to {REPORT_SEEDS[-1]}, or "
                             f"{MORE_REPORT_SEEDS[0]} to {MORE_REPORT_SEEDS[-1]})")
        seeds = list(range(a, b))
    elif asked and asked != "tuning":
        from .tune import seeds_of

        seeds = seeds_of(asked)
    else:
        seeds = TUNING_SEEDS if asked == "tuning" else REPORT_SEEDS
    return seeds[:int(os.environ[f"{prefix}_N"])] if os.environ.get(f"{prefix}_N") else seeds


def _plain(value):
    """A value of a protocol as JSON holds it: numbers, texts, lists and dicts of them (keys as text)."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set, np.ndarray)):
        return [_plain(v) for v in value]
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return float(value)
    return None if value is None else str(value)


WEIGH = "weigh"  # the event of a `read weight now`: the read, answered by the bench at that time (`proto.lif.live`)


def _runtime(run: Run, drives: dict | None = None, live: "Live | None" = None) -> dict:
    """The protocol's statements writing one seed's run. An input on is an event (t, name, on), `on` its drive in mV
    where the statement (`at`) or the circuit (`drives`, from `circuit.params`) gives one, else True (the bench's)."""
    from ...sim import drive_for

    drives = drives or {}

    def drive(n, mv):
        return float(mv) if mv is not None else drives.get(str(n), True)

    who = [""]  # the agent spoken to (`agent "a"`, in a run of several): what its populations' names start with

    def agent(name):
        who[0] = f"{name}_" if name else ""

    def of(n):
        return str(n) if str(n) in ("recording", "learning") else who[0] + str(n)

    recording = [True]  # as a bench starts: whether the protocol has recording on

    def switch(names, on, mv=None):
        run.events += [(run.t, of(n), drive(n, mv) if on else False) for n in names]
        if "recording" in names:
            recording[0] = on

    def pulse(names, ms, mv=None, after=0):
        for n in names:
            run.events += [(run.t + after, of(n), drive(n, mv)),
                           (run.t + after + ms, of(n), False)]

    def rest(name, on):
        run.events.append((run.t, f"rest {name}_", bool(on)))

    def wait(ms):
        run.t += ms

    def read(stem, over, above, kind, expected, label, onset=None, rate=False):
        if live is None:  # run as it goes, a read reads what the waits recorded: it cannot record the past
            run.events += [(run.t - over, "recording", True), (run.t, "recording", False)]
        run.reads.append(run.mark({"window": (run.t - over, run.t), "stem": of(stem), "above": above, "kind": kind,
                                   "expected": None if expected is None else int(expected), "label": label,
                                   "onset": None if onset is None else of(onset)} | ({"rate": True} if rate else {})))

    def weight(source, target, kind, label, now=False):  # as it stands when the run ends, or at this moment
        run.reads.append(run.mark({"weight": (of(source), of(target)), "kind": kind, "expected": None, "label": label}))
        if now:
            if live is None:
                raise RuntimeError("`read weight now` is for a run that goes as the network does (with a `wait until`)")
            run.events.append((run.t, WEIGH, run.reads[-1]))

    def score(got, kind, expected, label):
        run.reads.append(run.mark({"got": got, "kind": kind, "expected": expected, "label": label}))

    def expect(names, how, over, rate, label, text, line, cause=None):
        run.expects.append(run.mark({"window": (run.t - over, run.t), "names": [of(n) for n in names], "how": how,
                                     "rate": None if rate is None else float(rate), "label": label, "text": text,
                                     "line": line, "cause": None if cause is None else str(cause)}))

    def question(label):
        run.questions.append({"label": None if label is None else str(label), "t": run.t})

    def cause(text, expr, over, line, env):
        from .triage import snapshot

        start = run.questions[-1]["t"] if run.questions else 0.0
        run.causes.append(run.mark({"window": (run.t - over, run.t) if over is not None else (start, run.t),
                                    "text": str(text), "expr": expr, "line": line, "env": snapshot(env),
                                    "scope": run.scope}))

    def world(kind, ident, fields):
        run.world.append({"t": run.t, "kind": kind, "id": _plain(ident),
                          "fields": {k: _plain(v) for k, v in fields.items()}})

    def display(stem, kind, label, names, width=None):
        if not any(d["stem"] == of(stem) for d in run.displays):
            run.displays.append({"stem": of(stem), "kind": kind,
                                 "label": str(label) if label is not None else str(stem), "names": _plain(names)}
                                | ({"width": int(width)} if width is not None else {}))

    def links(layers, writer, keys, ids, relations, clears, label, names):
        constant = lambda text: None if text is None else eval(text, dict(run.scope))
        keys, ids, relations = constant(keys), constant(ids), constant(relations)
        stores = run.scope.get("STORE_OF")
        if not any(d["kind"] == "links" and d["stem"] == of(writer) and d["layers"] == [of(x) for x in layers]
                   for d in run.displays):
            run.displays.append({"kind": "links", "stem": of(writer), "writer": str(writer), "layers": [of(x) for x in layers],
                                 "keys": _plain(keys), "ids": _plain(ids), "relations": _plain(relations),
                                 "clears": [of(x) for x in clears], "names": _plain(names),
                                 "stores": _plain(stores) if stores is not None and len(layers) > 1 else None,
                                 "label": (str(label) if label is not None else "links")
                                          + (f" (agent {who[0][:-1]})" if who[0] else "")})

    def allow(names, ms, line):
        run.allowed.append({"window": (run.t, run.t + ms), "names": [of(n) for n in names], "line": line})

    def until(names, ms, fresh=False):
        if live is None:
            raise RuntimeError("`wait until` waits on the network: only a run as it goes has one")
        t0, mine = run.t, not recording[0]  # recorded over the wait, unless the protocol records already
        if mine:
            run.events.append((t0, "recording", True))
        live.fresh = fresh  # `from now`: nothing from before this wait counts, whatever the wait before was on
        which = live.wait([of(n) for n in names], t0, t0 + ms)
        if mine:
            run.events.append((run.t, "recording", False))
        return run.t - t0, None if which is None else Name(which[len(who[0]):])

    return {"_switch": switch, "_pulse": pulse, "_wait": wait, "_read": read, "_until": until, "_score": score, "_weight": weight, "_expect": expect,
            "_agent": agent, "_rest": rest, "_allow": allow, "_hz": drive_for, "_question": question, "_cause": cause,
            "_world": world, "_display": display, "_links": links,
            "now": lambda: run.t,  # the clock, in ms: a world that moves at its own pace (L99)
            "draw": lambda *key: np.random.default_rng((run.seed, *key))}


class Drawn:
    """In place of a network, for a protocol that waits on one: each wait ends on one of its populations, somewhere
    in its window, or runs out. How readily each population answers is drawn once a run, so that over the draws each
    branch is the common one now and then. No `draw`: every wait runs out."""

    MOST = 20000  # waits answered; the rest run out (a `while True` that only a wait ends)

    def __init__(self, run: Run, draw: int | None):
        self.run, self.rng = run, None if draw is None else np.random.default_rng((run.seed, draw))
        self.ready: dict[str, float] = {}  # by stem: `go`, for go_0 to go_3
        self.answered = 0

    def wait(self, names: list[str], t0: float, until: float) -> str | None:
        self.run.t = until
        if self.rng is None or not names or self.answered >= self.MOST:
            return None
        self.answered += 1
        stems = [re.sub(r"(_\d+)+$", "", n) for n in names]
        for stem in stems:
            if stem not in self.ready:
                self.ready[stem] = float(self.rng.beta(0.5, 0.5))
        weights = np.array([self.ready[s] / stems.count(s) for s in stems])
        if self.rng.random() >= 1 - np.prod([1 - self.ready[s] for s in dict.fromkeys(stems)]):
            return None
        which = names[int(self.rng.choice(len(names), p=weights / weights.sum()))]
        self.run.t = t0 + (until - t0) * float(self.rng.uniform(0.05, 0.95))
        return which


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
        self.names = None  # the populations the last wait was on: the next looks back only if it is on the same
        self.fresh = False  # the wait under way was written `from now`: it does not look back
        self.done = False
        self.error: BaseException | None = None
        self._turn = threading.Semaphore(0)  # the schedule's turn
        self._back = threading.Semaphore(0)  # the runner's
        scope = dict(spec.scope)
        scope.update(_runtime(self.run, spec.drives, self))
        scope.update({"seed": seed, "condition": condition})
        self.run.scope = scope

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
        return {"reads": self.run.reads, "expects": self.run.expects, "allowed": self.run.allowed,
                "causes": self.run.causes, "questions": self.run.questions, "world": self.run.world,
                "displays": self.run.displays}


def protocol(folder) -> Protocol:
    """The protocol of a circuit's folder (`circuit.protocol`, with its `.consts` and `.params`), and the number of
    populations of each stem it reads (from the circuit of its first condition)."""
    from ..compiler.compile import _values, compile_net
    from ..viewer.page import resolve

    folder = resolve(str(folder))
    path = folder / "circuit.protocol"
    spec = Protocol()
    code = translate(expand(path))
    scope = _values(folder, None)
    header = {"_experiment": lambda name: setattr(spec, "name", name),
              "_conditions": lambda names: setattr(spec, "conditions", list(names)),
              "_extra": lambda names: spec.extra.extend(names),
              "_contrast": lambda key, names: spec.contrasts.append((key, *names)),
              "_seeds": lambda prefix: setattr(spec, "seeds", _seeds(prefix)),
              "_measure": lambda key, fn: spec.measures.__setitem__(key, fn),
              "correct": correct, "mean": mean, "reads": reads, "wrong": wrong, "time": time, "expected": expected, "_Name": Name,
              "_watch": lambda names: spec.watched.update(dict.fromkeys(str(n) for n in names)), "np": np,
              "_judge": lambda kinds: spec.judged.extend(kinds), **HELPERS}
    tree = ast.parse(code, str(path))
    known = (set(scope) | set(header) | set(_runtime(Run(0))) | _defined(tree) | FUNCTIONS
             | {"seed", "condition", "locals"})
    tree = ast.fix_missing_locations(_Names(known).visit(tree))
    spec.program = compile(tree, str(path), "exec")
    spec.waits = "_until(" in code
    spec.triaged = any(f in code for f in ("_question(", "_cause(", ", cause="))
    spec.scope = {**scope, **header}
    exec(spec.program, {**spec.scope, **_runtime(Run(0)), "seed": 0, "condition": None})  # the declarations
    for key, *names in spec.contrasts:
        if key not in spec.measures or len(names) != 2 or set(names) - set(spec.conditions):
            raise ValueError(f"contrast {key}: {', '.join(map(repr, names))}: a measure, then two of the conditions")
    _, net, _ = compile_net(folder, spec.conditions[0] if spec.conditions else None)
    spec.drives = dict(net.drives)
    for p in net.circuit().populations:
        if m := re.fullmatch(r"(.+)_(\d+)", p.name):
            spec.populations[m.group(1)] = max(spec.populations.get(m.group(1), 0), int(m.group(2)) + 1)
    single = dict(spec.populations)
    for a in net.agents:  # each agent's, under its name
        spec.populations |= {f"{a}_{stem}": n for stem, n in single.items()}
    # a cause's helpers read `unit_k` and `link_k` unless told other names (`triage.stored_map`)
    spec.reads = referenced(tree, [p.name for p in net.circuit().populations], ("unit", "link"))
    if net.agents:
        spec.reads = [f"{a}_{name}" for a in net.agents for name in spec.reads]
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
    from ...experiment import Experiment
    from ..compiler.compile import build

    from ..viewer.page import resolve

    from ..experiments.ids import gate_only

    folder = str(resolve(str(folder)))
    spec = _loaded_protocol(folder)
    return Experiment(spec.name, build(folder), _Step(folder, "schedule"), _Step(folder, "measure"),
                      tuple(spec.conditions), tuple(spec.keys), spec.seeds, extra=tuple(spec.extra), contrasts=tuple(spec.contrasts),
                      reads=tuple(spec.reads),
                      live=_Step(folder, "live") if spec.waits else None, gates_only=gate_only(Path(folder)))
