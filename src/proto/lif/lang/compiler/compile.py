"""A circuit's folder compiled: `compile_net(folder, condition)` gives `(config, net, logic)`, `build(folder)` an
`Experiment`'s `build`. The language: this package's docstring."""

from __future__ import annotations

import ast
import dataclasses
import hashlib
import re
from pathlib import Path

from ...config import LIFConfig
from ...net import Net, several  # noqa: F401 (`several`: imported from here before)
from .logic import BOTH, GATE, And, Logic, Mark, Not, Or, Ref, any_of
from .logic import _expr as as_expr
from .names import Array, Decoding, Encoding, Weighted, Module, State, Vec, Scope, _first_name, _is_array, _nearest, _signals, _vec, check_homonyms
from .parse import _defined, _Names, expand_files, translate
from .values import Count, _merge, _strip, read_values

# Python's functions a `.net` may call; any other name is a population (`set`, `copy`, `input` included)
FUNCTIONS = {"range", "len", "min", "max", "abs", "int", "float", "list", "sorted", "enumerate", "zip", "print"}
FIRM_HOLD = 200.0  # under it, a gate written `while` in a file whose `&` is a conjunction by a veto (no `gate conjunctions`) may not have a held source
STRONG_HOLD = 90.0  # a gate's hold that keeps a state's rate (about 200 Hz) shut (`Logic.check`: up to ~230 Hz)
LATCH_KEYS = {"w_recurrent", "slow", "size", "w_set", "w_reset", "w_ei", "w_ie", "p"}


CACHE = Path(__file__).resolve().parents[5] / ".cache" / "compiled"  # circuits compiled, by what they were made from
CACHE_KEEP = 60  # the most recent kept (a circuit of L83's size takes 17 MB)


def compile_net(folder, condition: str | None = None, config: LIFConfig | None = None):
    """The circuit of `folder` (its `circuit.net`, `.consts`, `.params`) for `condition`: (config, net, logic).
    Kept in `.cache/compiled` under what it is made from (`_cache_key`): compiled again only when a file of the
    experiments, the code or a variable a `?NAME` reads has changed (`LIF_COMPILE_CACHE=0`: always)."""
    import os
    import pickle

    from ..viewer.page import resolve

    folder = resolve(str(folder))
    if config is not None or os.environ.get("LIF_COMPILE_CACHE") == "0" or not _in_experiments(folder):
        return _compile_net(folder, condition, config)  # a folder elsewhere may use folders the key does not read
    import warnings

    path = CACHE / f"{_cache_key(folder, condition)}.pkl"
    if path.exists():
        try:
            with open(path, "rb") as f:
                out, said = pickle.load(f)
            os.utime(path)
            for message, category in said:  # what compiling it warned (a pinned folder changed, its copy used)
                warnings.warn(message, category, stacklevel=2)
            return out
        except Exception:  # a file half written, or of an older shape: compiled again
            pass
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        out = _compile_net(folder, condition, config)
    said = [(str(w.message), w.category) for w in caught]
    for message, category in said:
        warnings.warn(message, category, stacklevel=2)
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        with open(tmp, "wb") as f:
            pickle.dump((out, said), f, protocol=pickle.HIGHEST_PROTOCOL)
        os.replace(tmp, path)
        for old in sorted(CACHE.glob("*.pkl"), key=lambda p: p.stat().st_mtime)[:-CACHE_KEEP]:
            old.unlink(missing_ok=True)
    except Exception:  # the cache is a convenience: a circuit that cannot be kept is compiled each time
        pass
    return out


def _in_experiments(folder) -> bool:
    try:
        Path(folder).resolve().relative_to(Path(__file__).resolve().parents[5] / "experiments")
        return True
    except ValueError:
        return False


def _cache_key(folder: Path, condition) -> str:
    """A hash of the folder (one of `experiments/`), and of what a compilation reads: every file of `experiments/` (the
    libraries and their pinned copies), the code of `proto` (the compiler, the motifs, the perception a protocol may show), the condition,
    and the environment variables a `?NAME` of those files names."""
    import hashlib
    import os

    root = Path(__file__).resolve().parents[5]
    h = hashlib.sha256(repr((Path(folder).resolve().as_posix(), condition)).encode())  # which circuit, which condition
    texts = []
    for place in (root / "experiments", root / "src" / "proto"):
        for f in sorted(place.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and f.suffix not in (".pyc", ".pyd", ".c", ".html"):
                data = f.read_bytes()
                h.update(f.relative_to(place).as_posix().encode() + b"\0" + data + b"\0")
                if f.suffix in (".net", ".consts", ".params"):
                    texts.append(data.decode("utf-8", "replace"))
    names = sorted({m for t in texts for m in re.findall(r"\?([A-Za-z_]\w*)", t)})
    h.update(repr([(n, os.environ.get(n)) for n in names]).encode())
    return h.hexdigest()[:24]


def _compile_net(folder: Path, condition: str | None = None, config: LIFConfig | None = None):
    path = folder / "circuit.net"
    lines, origins, _, files = expand_files(path)
    code = translate("\n".join(lines))
    from .values import printing_once

    with printing_once():
        env = _values(folder, condition)
    tree = ast.parse(code, str(path))
    known = set(env) | _defined(tree, arguments=False) | FUNCTIONS | set(_helpers(None, None))
    program = compile(ast.fix_missing_locations(_Names(known).visit(tree)), str(path), "exec")
    names = None
    for dry in (True, False):  # first the names, then the circuit
        c = config or LIFConfig()
        net = Net(c)
        net.even = env.get("WIRING") == "even"  # each neuron of a projection's target with the same number of synapses
        net.by_lot = env.get("WIRING_BY_LOT", "")  # but onto these targets (a pattern): a pool that recruits by its lot
        detect = env.get("DETECT", {"on": 8.0, "tonic": 12.0, "silence": 8.0})
        L = Logic(net, detect={k: float(v) for k, v in detect.items()})
        scope = Scope(net, L, env["_roles"], env.get("_defaults"))
        scope.dry = dry
        scope.only = []  # `only "part", ...`: a bench, the circuit cut down to those parts (`compiler.bench`)
        scope.where = _where(path, lines, origins)
        scope.line = _line(path, origins)
        scope.files = files
        L.where = scope.where
        if names is not None:
            scope.made, modules, scope.inside, scope.definers, scope.shared, scope.homonyms = names
            for module in modules.values():
                scope.modules[module.name] = Module(scope, module.name, module.count, [])
                scope.modules[module.name].names = module.names
        try:
            exec(program, {**env, **_helpers(scope, L)})
        except Exception as error:  # the line of the file it comes from, in a file used by this one
            frame = next((f for f in reversed(_traceback(error)) if f.filename == str(path)), None)
            if frame is not None and frame.lineno <= len(origins) and origins[frame.lineno - 1][0] != str(path):
                where, n = origins[frame.lineno - 1]
                error.add_note(f"at {where}, line {n}: {lines[frame.lineno - 1].strip()}")
            raise
        if dry:
            check_homonyms(scope)
            names = (scope.made, scope.modules, scope.inside, scope.definers, scope.shared, scope.homonyms)
    _finish(scope)
    L.origins = scope.origins
    L.used = scope.used
    L.modules = scope.module_of
    L.module_clears = scope.module_clears
    L.axes = _axes(scope)
    # each `use "folder" @ shape` was checked as it was expanded (`proto.lif.lang.experiments.pins`)
    _check_names(scope)
    _lesions(scope)
    _warn_sources(scope)
    _warn_sizes(scope)
    if scope.only:
        from .bench import carve

        carve(net, scope.only, c, L)
    return c, net, L


def _where(path: Path, lines: list[str], origins: list[tuple[str, int]]):
    """A function giving the `.net` line being run, as (file, line, its text, its loop variables and their values),
    or None outside the file: the frame of the translated file nearest the call."""
    import sys

    filename = str(path)

    def where():
        f = sys._getframe(1)
        while f is not None and f.f_code.co_filename != filename:
            f = f.f_back
        if f is None or f.f_lineno > len(origins):
            return None
        file, n = origins[f.f_lineno - 1]
        variables = {k: v for k, v in f.f_locals.items() if type(v) is int and k.islower() and not k.startswith("_")}
        return file, n, _strip(lines[f.f_lineno - 1]).strip(), variables

    return where


def _line(path: Path, origins: list[tuple[str, int]]):
    """`_where`, as (file, line) alone: asked at each name defined, or read in a module by its name."""
    import sys

    filename = str(path)

    def line():
        f = sys._getframe(1)
        while f is not None and f.f_code.co_filename != filename:
            f = f.f_back
        return origins[f.f_lineno - 1] if f is not None and f.f_lineno <= len(origins) else None

    return line


def _axes(scope: Scope) -> dict[str, list[str]]:
    """The letter each index of an array stands by, for the view: `k` a module's copy (and any count of copies),
    else the first letter of what the array counts (`object : OBJECTS` o, `unit : UNITS` u)."""
    copies = {count for stem, (_, count) in scope.axis_counts.items() if stem in scope.modules}

    def letter(count: str) -> str | None:
        words = re.findall(r"[A-Za-z]+", count)
        return None if not words else "k" if count in copies else words[-1][0].lower()

    axes = {stem: ["k"] for module in scope.modules.values() for stem in module.names}
    for stem, (inside, count) in scope.axis_counts.items():
        if stem not in scope.modules:
            axes[stem] = (["k"] if inside else []) + [letter(count)]
    return axes


def _traceback(error: BaseException) -> list:
    import traceback

    return traceback.extract_tb(error.__traceback__)


def shape_of(folder) -> str:
    """The shape a `use "folder" @ ...` pins: the folder's circuit compiled alone, with no condition. For one that
    declares `switches`, a hash of that shape and of its statements, so that a pin also covers the parts that are off."""
    from ...circuit import shape
    from .parse import switched

    files = sorted(Path(folder).glob("circuit.*"))  # compiled once per process while its files stay as they are (a
    key = (str(Path(folder).resolve()), tuple((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in files))
    if key not in _shapes:  # report compiles each condition, and each `use` of the folder asks again)
        import os

        kept = None
        if os.environ.get("LIF_COMPILE_CACHE") != "0" and _in_experiments(folder):  # and kept with the circuits
            kept = CACHE / f"shape_{_cache_key(Path(folder), None)}.txt"
            if kept.exists():
                _shapes[key] = kept.read_text(encoding="utf-8").strip()
                return _shapes[key]
        found = shape(compile_net(folder)[1].circuit())
        text = switched((Path(folder) / "circuit.net").read_text(encoding="utf-8"))
        _shapes[key] = found if text is None else hashlib.sha256((found + "\n" + text).encode()).hexdigest()[:len(found)]
        if kept is not None:
            try:
                CACHE.mkdir(parents=True, exist_ok=True)
                kept.write_text(_shapes[key] + "\n", encoding="utf-8")
            except OSError:
                pass
    return _shapes[key]


_shapes: dict[tuple, str] = {}


def _values(folder: Path, condition) -> dict:
    from ...perception import glyphs  # images a protocol can show (L82)

    env: dict = {"condition": condition, "matrix": lambda file, key: _matrix(folder, file, key), "glyphs": glyphs}
    read_values(folder / "circuit.consts", env)
    for name, value in list(env.items()):  # a count of the consts is iterated as its range
        if type(value) is int:
            env[name] = Count(value)
    read_values(folder / "circuit.params", env)
    env.setdefault("_roles", {})
    return env


def _matrix(folder: Path, file: str, key: str):
    """`matrix("eye.npz", "in_exc")` in a `.consts`: an array of a file of the folder (`weights(xs, M)`). A library,
    whose consts are read from the folder of the experiment that uses it, names the file from `experiments/`
    (`matrix("lif/12_rules/l82_kinds_seen/eye.npz", "in")`)."""
    import numpy as np

    from ..experiments.ids import renamed

    path = Path(folder) / file
    if not path.exists():
        for parent in Path(folder).resolve().parents:
            if parent.name == "experiments" and (found := next((parent / f for f in (file, renamed(file))
                                                                if (parent / f).exists()), None)):
                path = found
                break
    with np.load(path) as data:
        return data[key]


def _materialize(scope: Scope, expr, name: str, values: dict, inside: set | None = None) -> str:
    """An expression as one population: itself if it is one, else the motifs it stands for (`L.let`), any OR of
    several inside a gate made first (`{name}_any`, added to `inside` if given)."""
    L = scope.L
    e = as_expr(expr)
    if isinstance(e, Ref):
        return e.pop
    every = e.terms if isinstance(e, And) else (e,)
    marks = tuple(t for t in every if isinstance(t, Mark))
    terms = tuple(t for t in every if not isinstance(t, Mark))
    both = any(m.kind == "both" for m in marks)
    positive = [t for t in terms if not isinstance(t, Not)]
    if len(positive) == 2:
        made = []
        for i, t in enumerate(terms):
            if isinstance(t, Or) and len(t.items) > 1 and not isinstance(t, Not) and not (both and t is positive[1]):
                made.append(Ref(L.let(f"{name}_any" + (str(i) if i else ""), t)))
                if inside is not None:
                    inside.add(made[-1].pop)
            else:
                made.append(t)
        e = And(tuple(made) + marks)
    gate = {k: v for k, v in values.items() if k not in ("w", "veto", "slow")}
    if len(positive) == 2 and both:
        # a conjunction by a veto: a role's gate values (a state's `write=`) do not apply, only its NOT's own
        gate = {k: values[k] for k in ("tonic", "silence") if k in values}
    elif len(positive) == 2 and isinstance(positive[0], Ref):
        source, hold = positive[0].pop, gate.get("w_hold", 4.0)
        scope.gate_sources.append((name, source, hold))
        if marks and (source in scope.states or source in scope.registers) and hold < FIRM_HOLD:
            raise SyntaxError(f"{name}: `{e.text()}` is a gate whose source {source} is held (a state or a register's "
                              f"item, about 200 Hz for long): it leaks. Write `a & b` (a conjunction by a veto), put "
                              f"the brief signal on the left of `while`, or give the gate a hold of {FIRM_HOLD:g} or "
                              f"more.")
    return str(L.let(name, e, w=values.get("w"), slow=values.get("slow", False), veto=values.get("veto"), **gate))


def _names(projections: list) -> list[str]:
    return [p.name for p in projections]


def _parts_of_let(name: str, created: list, inside: set) -> dict[str, list[str]]:
    """What a `let` made, by named part, each projection by the role its maker gave it (`Projection.role`): a gate's
    `source` (with the wires of an OR made inside it, `inside`), `opener`, `hold`, `veto`; an OR's `inputs` and
    `veto`; a NOT's `tonic` and `inputs`; `inner` for the rest (the NOT a conjunction by a veto makes of its right
    operand)."""
    parts: dict[str, list[str]] = {}
    for p in created:
        if p.target in inside:
            part = "source"
        elif p.target == name or p.role == "opener":
            part = p.role or "inner"
        else:
            part = "inner"
        parts.setdefault(part, []).append(p.name)
    return parts


def _target_stem(target) -> str:
    """The stem a target of a `+=`, `floor` or `until` is named by: an array's, a pattern's taken from one."""
    if isinstance(target, (Array, Vec)) and getattr(target, "stem", None):
        return target.stem
    return str(target)


def _target_role(scope: Scope, target) -> str:
    """The role of what a `+=`, `floor` or `until` acts on: its name, in the module being written; a homonym's, where
    it was made, so that `landing += x` in `in token:` does not take the values of a library's `token.landing`."""
    stem = _target_stem(target)
    if stem in scope.homonyms and getattr(target, "home", None) is not None:
        return f"{target.home}.{stem}" if target.home else stem
    return scope.role(stem)


def _lanes(scope: Scope, target) -> list[str]:
    """The populations a write or a `+=` reaches: a state's latches (by name), a register's input relays."""
    names = _signals(target)
    return [scope.registers.get(n, n) for n in names]


def _helpers(scope: Scope | None, L: Logic | None) -> dict:
    """The functions the translated `.net` calls."""
    if scope is None:
        return dict.fromkeys(["_BOTH", "_GATE", "_L", "_N", "_D", "_any", "_slow", "_encode", "_decode", "_permute", "_unpermute",
                              "_opts", "_module", "_enter", "_names", "_input", "_relay", "_state", "_register",
                              "_write", "_let", "_until", "_hold", "_drive", "_floor", "_wta", "_encode_into",
                              "_decode_into", "_lesion", "_balance", "_rewarded", "_punished", "_unmarked", "_scaled", "_free", "_atleast", "_axis", "_only", "_bind", "_unbind", "_weights", "_ring",
                              "_agents", "_channel"])
    net, dry = scope.net, scope.dry

    def one(x) -> str:
        names = _signals(x)
        if len(names) != 1:
            raise ValueError(f"expected one population, got {len(names)}")
        return names[0]

    def define(stem, index):
        return scope.define(stem, index)

    def declare(make, items):
        for stem, index, count in items:
            for i in ([None] if count is None else range(int(count))):
                name = define(stem, index if i is None else index + (i,))
                if not dry:
                    make(name)

    def size_of(stem):
        """A bus's or an input's size from `size=` on its role (L82's eye), else the motifs' 20."""
        return int(scope.roles.get(scope.role(stem), {}).get("size", 20))

    def declare_buses(items):
        for stem, index, count in items:
            for i in ([None] if count is None else range(int(count))):
                name = define(stem, index if i is None else index + (i,))
                if not dry:
                    L.relay(name, size_of(stem))

    def make_input(name, size=20):
        L.source(name, size)
        if name == "tonic":
            L.tonic = name

    def input_drive(stem):
        """An input's drive when on (mV), from `drive=` (mV) or `rate=` (Hz) on its role, else on `default input`;
        None: the bench's own (`INPUT_DRIVE`, 25 mV)."""
        from ...sim import drive_for

        for where, given in ((scope.role(stem), scope.roles.get(scope.role(stem), {})),
                             ("default input", scope.defaults.get("input", {}))):
            if "drive" in given and "rate" in given:
                raise ValueError(f"{where}: give an input's drive (mV) or its rate (Hz), not both")
            if "drive" in given:
                return float(given["drive"])
            if "rate" in given:
                return drive_for(float(given["rate"]))
        return None

    def declare_inputs(items):
        for stem, index, count in items:
            for i in ([None] if count is None else range(int(count))):
                name = define(stem, index if i is None else index + (i,))
                if not dry:
                    make_input(name, size_of(stem))
                    if (mv := input_drive(stem)) is not None:
                        net.drives[name] = mv

    def module(name, count, clears):
        scope.define_at("", name)  # a module's name hides a population's of that name, and a module's of another file
        m = scope.modules.get(name) or Module(scope, name, count, clears)
        m.clears, m.count = clears, int(count)
        scope.modules[name] = m
        return m

    def state(stem, size, until, clears):
        lanes = [define(stem, () if size is None else (u,)) for u in ([None] if size is None else range(int(size)))]
        if dry:
            return
        role = scope.role(stem)
        module_clears = scope.copy[-1][0].clears if scope.copy else []
        if scope.copy and not clears and module_clears:  # the module's clears, for the blueprint
            scope.module_clears.setdefault(scope.copy[-1][0].name, [one(c) for c in module_clears])
        s = State(role, lanes, until, [one(c) for c in (clears or module_clears)],
                  scope.values(role, None, kind="state"))
        s.copy = scope.copy[-1][1] if scope.copy else None
        s.origin = scope.where()
        s.part = net.current_part  # made last, in the part it is declared in
        s.module = (scope.copy[-1][0].name, scope.copy[-1][0].count, scope.copy[-1][1]) if scope.copy else None
        for lane in lanes:
            scope.states[lane] = s
        scope.state_list.append(s)

    def own_name(stem):
        """A register's or a selector's populations are named by the motif, `{name}_{k}`: its name here, the copy's number first inside a module; (name, that number in a tuple, the stem)."""
        if not scope.copy:
            return stem, (), stem
        module, k = scope.copy[-1]
        module.names.add(stem)
        return f"{stem}_{k}", (k,), stem

    def register(stem, count, clears, inline):
        role, stem, copy, at = scope.role(stem), *own_name(stem)
        for k in range(int(count)):
            scope.record(at, copy + (k,), f"{stem}_{k}")
            scope.record(f"{at}_in", copy + (k,), f"{stem}_in_{k}")
        if dry:
            return
        values = scope.values(role, inline, kind="register")
        motif = {k: v for k, v in values.items() if k not in ("clear", "write", "relay", "decode", "veto", "held")}
        items, relays = L.register(stem, int(count), **motif)
        for item, relay in zip(items, relays):
            scope.registers[str(item)] = str(relay)
        if values.get("held"):  # each item's own slow self-excitation, on top of the register's (holds it longer)
            before = net.mark()
            for item in items:
                L.drive(item, item, values["held"], slow=True)
            scope.cut(f"{role}.held", copy[0] if copy else None, _names(net.since(before)))
        before = net.mark()
        for item in items:
            for c in clears:
                L.until(item, one(c), values["clear"])
        scope.cut(f"{role}.clear", copy[0] if copy else None, _names(net.since(before)))
        scope.register_values[stem], scope.register_roles[stem] = values, role  # for writes into it

    def write(target, source, inline):
        if dry:
            return None
        lanes = _signals(target)
        first = lanes[0]
        if first in scope.states:  # a state
            s = scope.states[first]
            values = _merge(s.values, inline or {})
            scope.note(s.role, {k: v for k, v in values.items() if k in ("write", "relay", "encode")})
            if isinstance(source, Encoding):
                before = net.mark()
                encode_onto(source, [f"{lane}_in" for lane in lanes], values["encode"], s, lanes)
                scope.cut(f"{s.role}.write", s.copy, _names(net.since(before)))
                return None
            exprs = _broadcast(source, len(lanes))
            gate = _merge(values.get("write", {}))
            for i, (lane, e) in enumerate(zip(lanes, exprs)):
                signal = _materialize(scope, e, scope.fresh(lane), gate) if not isinstance(as_expr(e), Ref) \
                    else as_expr(e).pop
                s.writers[s.lanes.index(lane)].append(signal)
            return None
        if first in scope.registers:  # a register's items
            stem = re.sub(r"_\d+$", "", first)
            values = _merge(scope.register_values[stem], inline or {})
            stem = scope.register_roles[stem]
            scope.note(stem, {k: v for k, v in values.items() if k in ("write", "relay", "decode", "veto")})
            relays = [scope.registers[n] for n in lanes]
            copy = scope.copy[-1][1] if scope.copy else None
            if isinstance(source, Decoding):
                before = net.mark()
                vetoes = L.decode(source.units, source.codes, relays, values["decode"], values["veto"])
                scope.cut(f"{stem}.decode", None, [p.name for p in net.since(before) if p.role == "decode"])
                scope.cut(f"{stem}.veto", None, vetoes)
                return vetoes
            before = net.mark()
            for relay, e in zip(relays, _broadcast(source, len(relays))):
                signal = _materialize(scope, e, scope.fresh(relay), _merge(values.get("write", {})))
                L.drive(relay, signal, values["relay"])
            scope.cut(f"{stem}.write", copy, _names(net.since(before)))
            return None
        raise ValueError(f"{first} is no state or register: write into it with += or declare it")

    def encode_onto(enc, relays, w, s, lanes):
        for lane in lanes:
            s.relayed[s.lanes.index(lane)] = True
        L.encode(enc.sources, enc.codes, relays, w)

    def drive(target, source, inline):
        if dry:
            return None
        before = net.mark()
        drive_(target, source, inline)
        role = _target_role(scope, target)
        scope.cut(f"{role}.{_first_name(source)}", scope.copy[-1][1] if scope.copy else None, _names(net.since(before)))
        return None

    def drive_(target, source, inline):
        stem = _target_stem(target)
        if stem not in scope.made:  # a target the file never declares nor defines: a typo, say
            _undefined(scope, stem, f"`{stem} += ...`")
        targets = _lanes(scope, target)
        role = _target_role(scope, target)
        edge = f"{role}.{_first_name(source)}"
        values = scope.values([edge, role], inline, required=False, kind="drive")
        if "w" not in values:
            raise KeyError(f"no weight for `{role} += ...`: give `{edge} : w=...` (this edge) or `{role} : w=...` "
                           f"(every input of {role}) in circuit.params")
        if isinstance(source, Encoding):
            return L.encode(source.sources, source.codes, targets, values["w"])
        if isinstance(source, Decoding):
            return L.decode(source.units, source.codes, targets, values["w"], values["veto"])
        if isinstance(source, Weighted):
            return L.weights(source.sources, source.values, targets, values["w"])
        if _is_array(source):  # every population of an array, summed or unit by unit
            source = _vec(source)
        exprs = source.lanes if isinstance(source, Vec) else _broadcast(source, len(targets))
        if len(targets) == 1 and len(exprs) > 1:  # a pattern summed into one population
            targets = targets * len(exprs)
        if len(targets) != len(exprs):
            raise ValueError(f"{len(exprs)} units onto {len(targets)} populations")
        for t, e in zip(targets, exprs):
            if isinstance(as_expr(e), And) and "gate" not in values:  # a gate made with the motif's defaults
                raise KeyError(f"no gate values for `{role} += ...`: give `{edge} : gate=..., w=...` in "
                               f"circuit.params")
            signal = as_expr(e).pop if isinstance(as_expr(e), Ref) else \
                _materialize(scope, e, scope.fresh(t), _merge(values.get("gate", {})))
            L.drive(t, signal, values["w"], values.get("slow", False), facilitate=values.get("facilitate"),
                    depress=values.get("depress"), p=values.get("p", 0.5))
        return None

    def let(name, expr, inline):
        if dry:
            return None
        stem = re.sub(r"(_\d+)+$", "", name) if not scope.copy else _stem_of(name, scope)
        if isinstance(expr, Vec):
            raise ValueError(f"{name}: a pattern is written into a state (<-) or added to an array (+=)")
        e = as_expr(expr)
        every = e.terms if isinstance(e, And) else (e,)
        both = any(isinstance(t, Mark) and t.kind == "both" for t in every)
        positive = [t for t in every if not isinstance(t, (Not, Mark))]
        kind = "and" if len(positive) == 2 and both else "gate" if len(positive) == 2 else "any" if positive else "not"
        values = scope.values(scope.role(stem), inline, required=False, kind=kind)
        if kind == "gate" and not {k for k in values if k not in ("veto", "w", "slow")}:
            raise KeyError(f"no gate values for {scope.role(stem)!r}: give them in circuit.params")
        before, inside = net.mark(), set()
        out = _materialize(scope, e, name, values, inside)
        copy = scope.copy[-1][1] if scope.copy else None
        for part, names in _parts_of_let(name, net.since(before), inside).items():
            scope.cut(f"{scope.role(stem)}.{part}", copy, names)
        return out

    def floor(target, inline):
        if dry:
            return None
        role = _target_role(scope, target)
        values = scope.values(role, inline, required=False, kind="floor")
        before = net.mark()
        for t in _signals(target):
            L.floor(t, values.get("w", values.get("floor")))
        scope.cut(f"{role}.floor", scope.copy[-1][1] if scope.copy else None, _names(net.since(before)))
        return None

    def until(target, cond, inline):
        if dry:
            return None
        role = _target_role(scope, target)
        o = scope.values([f"{role}.until", role], inline, required=False, kind="until")
        w = o.pop("w", None) or o.pop("clear")
        before = net.mark()
        out = L.until(one(target), cond if not isinstance(cond, Array) else one(cond), w, **o)
        scope.cut(f"{role}.until", scope.copy[-1][1] if scope.copy else None, _names(net.since(before)))
        return out

    def balance(target, source, inline):
        """`x until y balanced`: inhibition of `x` by `y` whose weight is learned, by inhibitory plasticity, toward a
        rate of `x` (`motifs.balance`). Values: `w` (mV at the start), `rate` (Hz), `eta` and `w_max` (mV), `tau`
        (ms), `p`, by the edge `x.y`, then `x`."""
        if dry:
            return None
        role = _target_role(scope, target)
        edge = f"{role}.{_first_name(source)}"
        values = scope.values([edge, role], inline, required=False, kind="until")
        values.pop("size", None)
        needed, known = {"w", "rate", "eta", "w_max"}, {"w", "rate", "eta", "w_max", "tau", "p"}
        if needed - set(values) or set(values) - known:
            raise KeyError(f"`{role} until {_first_name(source)} balanced` takes {sorted(known)} ({sorted(needed)} "
                           f"needed), given in circuit.params as `{edge} : w=..., rate=..., eta=..., w_max=...`; "
                           f"it has {sorted(values)}")
        before = net.mark()
        for t in _signals(target):
            L.balance(t, one(source), **values)
        scope.cut(f"{role}.{_first_name(source)}", scope.copy[-1][1] if scope.copy else None, _names(net.since(before)))
        return None

    def rewarded(target, source, gate, inline):
        """`x += y rewarded by r`: excitation of `x` by `y` whose weight is learned from a late reward, `r`
        (`motifs.reward`). Values: `w` (mV at the start), `eta`, `cost`, `w_max` (mV), `trace`, `tau` (ms), `p`, by
        the edge `x.y`, then `x`. An array on both sides is all to all: which of `y` drives which of `x` is what is
        learned."""
        if dry:
            return None
        role = _target_role(scope, target)
        edge = f"{role}.{_first_name(source)}"
        values = scope.values([edge, role], inline, required=False, kind="until")
        values.pop("size", None)
        needed = {"w", "eta", "cost", "w_max", "trace"}
        known = needed | {"tau", "p", "ripen", "burst"}
        if needed - set(values) or set(values) - known:
            raise KeyError(f"`{role} += {_first_name(source)} rewarded by ...` takes {sorted(known)} ({sorted(needed)} "
                           f"needed), given in circuit.params as `{edge} : w=..., eta=..., ...`; it has {sorted(values)}")
        before = net.mark()
        for y in _signals(source):
            for t in _signals(target):
                L.rewarded(t, y, one(gate), **values)
        scope.cut(f"{role}.{_first_name(source)}", scope.copy[-1][1] if scope.copy else None, _names(net.since(before)))
        return None

    def bind(target, source, gate, clears, inline):
        """`layer <~ port when writing cleared by wipe`: from `port` onto each population of `layer`, synapses that
        start at 0 and are written whole while `port`, the population and `writing` fire together (`motifs.bind`),
        erased by `wipe` (several: an OR of them, made here). Values: `w` (mV once written), `p`, `window` (ms),
        `slow`, `after` (ms), by the edge `layer.port`, then `layer`, then `default bind`."""
        if dry:
            return None
        stem = _target_stem(target)
        if stem not in scope.made:
            _undefined(scope, stem, f"`{stem} <~ ...`")
        role = _target_role(scope, target)
        edge = f"{role}.{_first_name(source)}"
        values = scope.values([edge, role], inline, required=False, kind="bind")
        values.pop("size", None)  # the population's own, where the values come from its role
        if "w" not in values:
            raise KeyError(f"no weight for `{role} <~ ...`: give `{edge} : w=...` in circuit.params (the weight of "
                           f"a synapse once written, mV)")
        unknown = set(values) - {"w", "p", "window", "slow", "after", "veto", "inhibit"}
        if unknown:
            raise KeyError(f"{edge}: a bound synapse takes w, p, window, slow, after, veto and inhibit, not {sorted(unknown)}")
        port, opener = one(source), one(gate)
        copy = scope.copy[-1][1] if scope.copy else None
        wipes = [one(c) for c in clears]
        if len(wipes) > 1:
            wipe = str(L.let(scope.fresh(f"{port}_wipe"), any_of(wipes)))
        else:
            wipe = wipes[0] if wipes else ""
        before = net.mark()
        for t in _lanes(scope, target):
            named = {"name": f"{port}_traces_{t}"} if values.get("after") else {}   # beside the links of `port` onto `t`
            if values.get("veto"):   # beside links of `port` onto `t` that excite
                named = {"name": f"{port}_holds_{t}_until_written"}
            if values.get("inhibit"):   # beside links of `port` onto `t` that excite
                named = {"name": f"{port}_holds_{t}_once_written"}
            if values.get("slow") and f"{port}_binds_{t}" in {p.name for p in net._wires}:   # beside fast ones
                named = {"name": f"{port}_binds_slowly_{t}"}
            L.bind(t, port, opener, values["w"], wipe, **{k: v for k, v in values.items() if k != "w"}, **named)
        scope.cut(f"{role}.bind", copy, _names(net.since(before)))
        return None

    def unbind(target, source, clears):
        """`layer <~ port cleared by wipe`, with no `when`: one more clear for the synapses a `<~` written before it
        made (a library's, to which an experiment adds what erases a link): the projections take an OR of the clear
        they had and of these. A circuit without the line is as it was."""
        if dry:
            return None
        port = one(source)
        wires = {p.name: i for i, p in enumerate(net._wires)}
        mine = [f"{port}_binds_{t}" for t in _lanes(scope, target)]
        missing = [n for n in mine if n not in wires or not net._wires[wires[n]].gate]
        if missing:
            raise KeyError(f"`{_target_stem(target)} <~ {port} cleared by ...`: no synapses written by "
                           f"`{_target_stem(target)} <~ {port} when ...` before this line")
        had = sorted({net._wires[wires[n]].clear for n in mine} - {""})
        wipe = str(L.let(scope.fresh(f"{port}_wipe"), any_of(had + [one(c) for c in clears])))
        for n in mine:
            net._wires[wires[n]] = dataclasses.replace(net._wires[wires[n]], clear=wipe)
        net._joined = None
        return None

    def scaled(target, source, by, inline):
        """`x <~ y scaled by m`: while `m` fires, what the synapses an `x <~ y when g` wrote transmit is multiplied by
        `by` (a neuromodulator's action on them; a library's synapses, too). Their writing is as it was. Value, in the
        line: `by`. A circuit without the line is as it was."""
        if dry:
            return None
        values = dict(inline or {})
        if set(values) != {"by"}:
            raise KeyError(f"`... scaled by ...` takes `: by=...`, not {sorted(values)}")
        wires = {p.name: i for i, p in enumerate(net._wires)}
        for y in _signals(source):
            for t in _signals(target):
                made = [wires[n] for n in (f"{y}_binds_{t}", f"{y}_binds_slowly_{t}", f"{y}_traces_{t}") if n in wires]
                made = [i for i in made if not net._wires[i].scaler]       # all that `y` has onto `t`, whatever its kind
                if not made:
                    raise KeyError(f"`{t} <~ {y} scaled by ...`: no synapses of `{t} <~ {y} when ...` before this line, "
                                   "or scaled already")
                for i in made:
                    rule = dataclasses.replace(net._wires[i].synapse, scale=float(values["by"]))
                    model, on_pre, _, _ = rule.code()
                    net._wires[i] = dataclasses.replace(net._wires[i], scaler=one(by), synapse=rule, model=model,
                                                        on_pre=on_pre)
        net._joined = None
        return None

    def punished(target, source, by, inline):
        """`x += y punished by p`: what takes from the synapses an `x += y rewarded by r` made before (a library's, to
        which an experiment adds a punishment). Value, in the line: `dip` (mV) (`motifs.reward`).
        A circuit without the line is as it was."""
        if dry:
            return None
        values = dict(inline or {})
        if set(values) != {"dip"}:
            raise KeyError(f"`... punished by ...` takes `: dip=...`, not {sorted(values)}")
        wires = {p.name: i for i, p in enumerate(net._wires)}
        for y in _signals(source):
            for t in _signals(target):
                i = wires.get(f"{y}_rewarded_{t}")
                if i is None or net._wires[i].clear:
                    raise KeyError(f"`{t} += {y} punished by ...`: no synapses of `{t} += {y} rewarded by ...` before "
                                   "this line, or punished already")
                rule = dataclasses.replace(net._wires[i].synapse, dip=float(values["dip"]))
                net._wires[i] = dataclasses.replace(net._wires[i], clear=one(by), synapse=rule, model=rule.code()[0])
        net._joined = None
        return None

    def unmarked(target, source, by, inline):
        """`x += y unmarked by e`: each spike of `e` puts to zero the marks of the synapses an `x += y rewarded by r` made
        before (`motifs.reward`): what is paid after it no longer reaches what was done before it. A circuit without
        the line is as it was."""
        if dry:
            return None
        if inline:
            raise KeyError(f"`... unmarked by ...` takes no value, not {sorted(inline)}")
        wires = {p.name: i for i, p in enumerate(net._wires)}
        for y in _signals(source):
            for t in _signals(target):
                i = wires.get(f"{y}_rewarded_{t}")
                if i is None or net._wires[i].ender:
                    raise KeyError(f"`{t} += {y} unmarked by ...`: no synapses of `{t} += {y} rewarded by ...` before "
                                   "this line, or unmarked already")
                net._wires[i] = dataclasses.replace(net._wires[i], ender=one(by))
        net._joined = None
        return None

    def atleast(name, n, source, inline, *others):
        """`x = atleast(n, xs) | y`: a population `x` that sums `xs` (a `+=`) against a floor (the tonic input), so
        that n of them firing together fire it and fewer do not: as tuned by its floor, which the compiler does not
        derive from n (`bus x`, `x floor`, `x += xs` written in one line); each `| y` an input that fires it alone
        (`x += y`, its weight above the floor)."""
        stem = _stem_of(name, scope) if scope.copy else re.sub(r"(_\d+)+$", "", name)
        role = scope.role(stem)
        if dry:
            return None
        lanes = len(source.lanes) if isinstance(source, Vec) else len(_signals(source)) if _is_array(source) else 1
        if not 0 < int(n) <= lanes:
            raise ValueError(f"{stem} = atleast({n}, ...): {lanes} inputs")
        values = scope.values(role, inline, required=False, kind="atleast")
        if "floor" not in values:
            raise KeyError(f"no floor for `{stem} = atleast(...)`: give `{role} : floor=...` in circuit.params")
        L.relay(name)
        L.atleast[name] = int(n)
        L._say(name, f"atleast {int(n)}")
        before = net.mark()
        L.floor(name, values["floor"])
        scope.cut(f"{role}.floor", scope.copy[-1][1] if scope.copy else None, _names(net.since(before)))
        drive(scope.ref(stem), source, None)
        for other in others:
            drive(scope.ref(stem), other, None)
        return None

    def wta(stem, inputs, inline):
        name, copy, _ = own_name(stem)
        for k in range(len(_signals(inputs))):
            scope.record(stem, copy + (k,), f"{name}_{k}")
        if dry:
            return None
        before = net.mark()
        L.wta(name, _signals(inputs), **scope.values(scope.role(stem), inline, kind="wta"))
        made = net.since(before)  # cut points: the competition (each one's inhibition), the self-excitation
        scope.cut(f"{scope.role(stem)}.competition", copy[0] if copy else scope.copy, [p.name for p in made if p.role == "competition"])
        scope.cut(f"{scope.role(stem)}.self", copy[0] if copy else scope.copy, [p.name for p in made if p.role == "self"])
        return None

    def ring(stem, count, start, stop):
        """`ring x : N started by a stopped by b`: N phases that follow one another in a ring, one at a time, each
        ended by its own synapses running down (`motifs.phase_ring`, L33's clock). `hold` (mV, one value or one per
        phase) says how long a phase lasts; `a` sets the first phase, also while another runs (the ring starts
        again from it); `b` silences them all. Its cut points: `x.forward` (what carries the next phase on) and
        `x.hold` (what holds it off)."""
        if scope.copy:
            raise ValueError("a ring is declared outside modules")
        for k in range(int(count)):
            scope.record(stem, (k,), f"{stem}_{k}")
        if dry:
            return
        values = dict(scope.values(stem, None, kind="ring"))
        if "hold" not in values:
            raise KeyError(f"no hold for `ring {stem}`: give `{stem} : hold=...` in circuit.params")
        hold = values.pop("hold")
        holds = [float(h) for h in hold] if isinstance(hold, (list, tuple)) else [float(hold)] * int(count)
        if len(holds) != int(count):
            raise ValueError(f"ring {stem}: {int(count)} phases, {len(holds)} holds")
        before = net.mark()
        L.ring(stem, holds, one(start), one(stop), **values)
        made = net.since(before)
        scope.cut(f"{stem}.forward", None, [p.name for p in made if p.role == "forward"])
        scope.cut(f"{stem}.hold", None, [p.name for p in made if p.role == "hold"])

    helpers = {
        "_BOTH": BOTH, "_GATE": GATE, "_L": L, "_N": scope.ref, "_D": define, "_free": _free, "_atleast": atleast,
        "_axis": lambda stem, count: scope.axis_counts.__setitem__(stem, (bool(scope.copy), count)),
        "_any": lambda *xs: any_of(_signals(list(xs))), "_slow": lambda e: Or(e.items, True),
        "_encode": lambda xs, codes: Encoding(_signals(xs), list(codes)),
        "_weights": lambda xs, values: Weighted(_signals(xs), values),
        "_decode": lambda xs, codes: Decoding(_signals(xs), list(codes)),
        "_permute": lambda v, key: _permute(_vec(v), key, inverse=False),
        "_unpermute": lambda v, key: _permute(_vec(v), key, inverse=True),
        "_opts": _merge, "_module": module, "_enter": scope.enter,
        "_names": lambda stem, template: scope.templates.__setitem__(stem, template),
        "_input": lambda *items: declare_inputs(items), "_relay": lambda *items: declare_buses(items),
        "_state": state, "_register": register, "_write": write, "_let": let, "_until": until,
        "_hold": lambda name, set_, reset, o: None if dry else L.hold(name, set=one(set_), reset=one(reset),
                                                                      **(o or {})),
        "_drive": drive, "_floor": floor, "_wta": wta, "_ring": ring,
        "_encode_into": lambda xs, codes, ys, o: None if dry else L.encode(_signals(xs), list(codes), _signals(ys),
                                                                           o["w"]),
        "_decode_into": lambda xs, codes, ys, o: [] if dry else L.decode(_signals(xs), list(codes), _signals(ys),
                                                                          o["w"], o["veto"]),
        "_lesion": lambda name, *items: None if dry else scope.lesions.append((name, items)),
        "_agents": lambda *names: None if dry else net.agents.extend(names),
        "_channel": lambda heard, said, o: None if dry else net.channels.append((heard, said, float(o["w"]))),
        "_only": lambda *names: None if dry else scope.only.extend(names),
        "_bind": bind, "_balance": balance, "_rewarded": rewarded,
        "_unbind": unbind, "_punished": punished, "_unmarked": unmarked, "_scaled": scaled,
    }

    def tracked(fn):
        """`fn`, each population it makes kept with the line that made it (`Scope.origins`)."""
        def run(*args, **kwargs):
            if dry:
                return fn(*args, **kwargs)
            before = net.mark()
            out = fn(*args, **kwargs)
            made = net.populations_since(before)
            if made:
                origin = scope.where()
                for p in made:
                    scope.origins.setdefault(p.name, origin)
                    if scope.copy:
                        scope.module_of.setdefault(p.name, (scope.copy[-1][0].name, scope.copy[-1][0].count,
                                                            scope.copy[-1][1]))
            return out
        return run

    for name in ("_input", "_relay", "_state", "_register", "_write", "_let", "_until", "_hold", "_drive", "_floor",
                 "_wta", "_atleast", "_encode_into", "_decode_into", "_bind", "_unbind", "_scaled", "_ring"):
        helpers[name] = tracked(helpers[name])
    return helpers


def _free(*counts):
    """The values a line's free indices take (`index r : RELATIONS`): every combination, the last fastest."""
    import itertools

    return itertools.product(*(range(int(c)) for c in counts))


def _stem_of(name: str, scope: Scope) -> str:
    """The stem a name was defined with (`recruited_3` -> `recruited`)."""
    for stem, made in scope.made.items():
        if name in made.values():
            return stem
    return re.sub(r"(_\d+)+$", "", name)


def _broadcast(source, n: int) -> list:
    """`source` as `n` expressions: a pattern's units, or one expression repeated."""
    if isinstance(source, Vec):
        if len(source.lanes) != n:
            raise ValueError(f"a pattern of {len(source.lanes)} units written into {n}")
        return source.lanes
    if _is_array(source):
        return _broadcast(_vec(source), n)
    return [source] * n


def _permute(v: Vec, key, inverse: bool) -> Vec:
    """`permute`: unit u goes to unit key[u]; `unpermute`: unit u comes from unit key[u]."""
    key = list(key)
    if inverse:
        return Vec([v.lanes[key[u]] for u in range(len(key))])
    out = [None] * len(key)
    for u, lane in enumerate(v.lanes):
        out[key[u]] = lane
    return Vec(out)


def _finish(scope: Scope) -> None:
    """The states, once everything is written into them: a latch a lane, set by its one writer or through a relay
    (`{lane}_in`) when it has several, an encoding, or `relay` in its values; then its floor, clears and until."""
    L = scope.L
    for s in scope.state_list:
        L.where = lambda s=s: s.origin
        before = scope.net.mark()
        _finish_state(scope, s)
        for p in scope.net.populations_since(before):
            scope.origins.setdefault(p.name, s.origin)
            if s.module:
                scope.module_of.setdefault(p.name, s.module)
    L.where = scope.where


def _finish_state(scope: Scope, s) -> None:
    L = scope.L
    values = s.values
    latch = {k: v for k, v in values.items() if k in LATCH_KEYS}
    reset, others = (s.clears[0], s.clears[1:]) if s.clears else (None, [])
    if reset is None:
        raise ValueError(f"state {s.role} is cleared by nothing: give its module or itself `cleared by`")
    net = scope.net
    with L.part(getattr(s, "part", None) or "the states, made once everything is written into them"):
        for i, lane in enumerate(s.lanes):
            writers = s.writers[i]
            if not writers and not s.relayed[i]:
                raise ValueError(f"nothing writes {lane}")
            before = net.mark()
            if len(writers) == 1 and not s.relayed[i] and "relay" not in values:
                L.hold(lane, set=writers[0], reset=reset, **latch)
            else:
                relay = f"{lane}_in"
                L.relay(relay)
                for w in writers:
                    L.drive(relay, w, values["relay"])
                L.hold(lane, set=relay, reset=reset, **latch)
            for p in net.since(before):  # the latch's own parts; what sets it and its relay's inputs, its write
                part = p.role if p.role in ("recurrent", "reset", "inhibition") else "write"
                scope.cut(f"{s.role}.{part}", s.copy, [p.name])
        for lane in s.lanes:
            if "floor" in values:
                before = net.mark()
                L.floor(lane, values["floor"])
                scope.cut(f"{s.role}.floor", s.copy, _names(net.since(before)))
            before = net.mark()
            for c in others:
                L.until(lane, c, values["clear"])
            scope.cut(f"{s.role}.clear", s.copy, _names(net.since(before)))
        if s.until is not None:
            for lane in s.lanes:
                before = net.mark()
                gate = _materialize(scope, s.until, f"{lane}_until", _merge(values["until"]))
                L.until(lane, gate, values["until_w"])
                scope.cut(f"{s.role}.until", s.copy, _names(net.since(before)))


def _undefined(scope: Scope, stem: str, where: str) -> None:
    """An error for a name used and never defined, with the nearest names the file defines."""
    near = _nearest(stem, sorted(scope.made))
    raise NameError(f"`{stem}` is used ({where}) but never defined"
                    + (f"; did you mean {' or '.join(f'`{n}`' for n in near)}?" if near else
                       "; declare it (input, bus, state, register) or define it (x = ...)"))


def _check_names(scope: Scope) -> None:
    """Every name the circuit uses is a population it makes: else an error naming it, where it is used, and the
    nearest names the file does define (a typo, `leave` for `left`)."""

    circuit = scope.net.circuit()
    made = {p.name for p in circuit.populations}
    missing: dict[str, list[str]] = {}
    for p in circuit.projections:
        for end in (p.source, p.target, p.gate, p.clear, p.scaler, p.ender):
            if end and end not in made:
                missing.setdefault(end, []).append(p.name)
    if not missing:
        return
    stems = sorted(set(scope.made) | {re.sub(r"(_\d+)+$", "", n) for n in made})
    lines = []
    for name, uses in missing.items():
        stem = re.sub(r"(_\d+)+$", "", name)
        near = _nearest(stem, stems)
        lines.append(f"`{stem}` is used but never defined (as {name}, in {uses[0]}"
                     + (f" and {len(uses) - 1} more" if len(uses) > 1 else "") + ")"
                     + (f"; did you mean {' or '.join(f'`{n}`' for n in near)}?" if near else
                        "; declare it (input, bus, state, register) or define it (x = ...)"))
    raise NameError("\n".join(lines))


def _warn_sources(scope: Scope) -> None:
    """A warning for each gate whose source is a state or a register's item, under a hold weaker than `STRONG_HOLD`:
    they fire fast (about 200 Hz) and for long, and a gate holds a source shut only up to a rate its values set
    (`--check`: a hold of 30 about 50 Hz, of 90 about 230 Hz), so such a gate leaks. Once a role (the name without
    its numbers)."""
    import warnings

    told = set()
    for gate, source, hold in scope.gate_sources:
        kind = "a state" if source in scope.states else "a register's item" if source in scope.registers else None
        role = re.sub(r"\d+", "", gate)
        if hold >= STRONG_HOLD:
            continue
        if kind and role not in told:
            told.add(role)
            warnings.warn(f"{gate}: its source {source} is {kind}, which fires fast and long (about 200 Hz): the gate "
                          f"leaks unless its hold is strong. Put the brief signal on the left (`brief while held`), "
                          f"or check the gate's values with --check.", stacklevel=2)


def _warn_sizes(scope: Scope) -> None:
    """A warning for each `size=` in the values that its population did not take: a conjunction by a veto
    (`a & b`) or an `any(...)` has 20 neurons whatever its values say (S10.3 ran on relays of 20 thought to be of 40)."""
    import warnings

    told = set()
    for name, size in scope.net.sizes().items():
        role = re.sub(r"(_\d+)+$", "", name)
        given = scope.roles.get(role, {}).get("size")
        if given is not None and int(given) != size == 20 and role not in told:
            told.add(role)
            warnings.warn(f"{role}: size={int(given)} is not taken, it has {size} neurons (an input, a `bus` and a "
                          f"population take one; a conjunction by a veto and an `any(...)` do not).", stacklevel=2)


def _lesions(scope: Scope) -> None:
    """Each `lesion "condition": ...` declared: a path to named cut points (`slot.seen.recurrent`, every copy;
    `slot[1].seen.recurrent`, one; `reached.veto`; `token.match.current`, an edge; `slot.seen`, all its parts), or a
    list of projections (`decode(...) as vetoes`)."""
    for condition, items in scope.lesions:
        for item in items:
            if not isinstance(item, str):  # a list of projections
                scope.net.lesion(condition, *item)
                continue
            m = re.fullmatch(r"(\w+)(?:\[(\d+)\])?((?:\.\w+)*)", item)
            if not m:
                raise SyntaxError(f"lesion {condition!r}: not a path: {item!r}")
            key, copy = m.group(1) + m.group(3), int(m.group(2)) if m.group(2) else None
            found = [n for k, entries in scope.cuts.items() if k == key or k.startswith(key + ".")
                     for c, n in entries if copy is None or c == copy]
            if not found:
                near = sorted(k for k in scope.cuts if k.split(".")[0] == m.group(1))
                raise KeyError(f"lesion {condition!r}: nothing at {item!r}; cut points of {m.group(1)!r}: "
                               + (", ".join(near) or "none"))
            scope.net.lesion(condition, *found)


class build:
    """An experiment's `build(condition)` from a circuit's folder: (config, circuit). An object, not a closure, so
    that it can be sent to the processes that run the jobs on Brian2."""

    def __init__(self, folder):
        self.folder = str(folder)
        self.compiled = {}  # condition: (net, logic) of the last call, for a run as logic (--lite) not to compile again

    def __getstate__(self):  # sent to Brian2's processes without what was compiled
        return {"folder": self.folder, "compiled": {}}

    def __call__(self, condition: str):
        c, net, logic = compile_net(self.folder, condition)
        self.compiled[condition] = (net, logic)
        return c, net.network(condition)
