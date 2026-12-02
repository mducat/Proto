"""A circuit's folder compiled: `compile_net(folder, condition)` gives `(config, net, logic)`, `build(folder)` an
`Experiment`'s `build`. The language: this package's docstring."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from ..config import LIFConfig
from ..net import Net
from .logic import And, Logic, Not, Or, Ref, any_of
from .logic import _expr as as_expr
from .names import Array, Decoding, Encoding, Module, State, Vec, World, _first_name, _is_array, _signals, _vec
from .parse import _defined, _Names, translate
from .values import Count, _merge, read_values

# Python's functions a `.net` may call; any other name is a population (`set`, `copy`, `input` included)
FUNCTIONS = {"range", "len", "min", "max", "abs", "int", "float", "list", "sorted", "enumerate", "zip", "print"}
LATCH_KEYS = {"w_recurrent", "slow", "size", "w_set", "w_reset", "w_ei", "w_ie", "p"}


def compile_net(folder, condition: str | None = None, config: LIFConfig | None = None):
    """The circuit of `folder` (its `circuit.net`, `.consts`, `.params`) for `condition`: (config, net, logic)."""
    folder = Path(folder)
    path = folder / "circuit.net"
    code = translate(path.read_text(encoding="utf-8"))
    scope = _values(folder, condition)
    tree = ast.parse(code, str(path))
    known = set(scope) | _defined(tree) | FUNCTIONS | set(_helpers(None, None))
    program = compile(ast.fix_missing_locations(_Names(known).visit(tree)), str(path), "exec")
    names = None
    for dry in (True, False):  # first the names, then the circuit
        c = config or LIFConfig()
        net = Net(c)
        detect = scope.get("DETECT", {"on": 8.0, "tonic": 12.0, "silence": 8.0})
        L = Logic(net, detect={k: float(v) for k, v in detect.items()})
        world = World(net, L, scope["_roles"])
        world.dry = dry
        if names is not None:
            world.made, modules = names
            for module in modules.values():
                world.modules[module.name] = Module(world, module.name, module.count, [])
                world.modules[module.name].names = module.names
        exec(program, {**scope, **_helpers(world, L)})
        if dry:
            names = (world.made, world.modules)
    _finish(world)
    return c, net, L


def _values(folder: Path, condition) -> dict:
    scope: dict = {"condition": condition}
    read_values(folder / "circuit.consts", scope)
    for name, value in list(scope.items()):  # a count of the consts is iterated as its range
        if type(value) is int:
            scope[name] = Count(value)
    read_values(folder / "circuit.params", scope)
    scope.setdefault("_roles", {})
    return scope


def _materialize(world: World, expr, name: str, values: dict) -> str:
    """An expression as one population: itself if it is one, else the motifs it stands for (`L.let`), any OR of
    several inside a gate made first (`{name}_any`)."""
    L = world.L
    e = as_expr(expr)
    if isinstance(e, Ref):
        return e.pop
    terms = e.terms if isinstance(e, And) else (e,)
    positive = [t for t in terms if not isinstance(t, Not)]
    if len(positive) == 2:
        made = []
        for i, t in enumerate(terms):
            if isinstance(t, Or) and len(t.items) > 1 and not isinstance(t, Not):
                made.append(Ref(L.let(f"{name}_any" + (str(i) if i else ""), t)))
            else:
                made.append(t)
        e = And(tuple(made))
    gate = {k: v for k, v in values.items() if k not in ("w", "veto", "slow")}
    return str(L.let(name, e, w=values.get("w"), slow=values.get("slow", False), veto=values.get("veto"), **gate))


def _lanes(world: World, target) -> list[str]:
    """The populations a write or a `+=` reaches: a state's latches (by name), a register's input relays."""
    names = _signals(target)
    return [world.registers.get(n, n) for n in names]


def _helpers(world: World | None, L: Logic | None) -> dict:
    """The functions the translated `.net` calls."""
    if world is None:
        return dict.fromkeys(["_L", "_N", "_D", "_any", "_slow", "_encode", "_decode", "_permute", "_unpermute",
                              "_opts", "_module", "_enter", "_names", "_input", "_relay", "_state", "_register",
                              "_write", "_let", "_until", "_hold", "_drive", "_floor", "_wta", "_encode_into",
                              "_decode_into", "_lesion"])
    net, dry = world.net, world.dry

    def one(x) -> str:
        names = _signals(x)
        if len(names) != 1:
            raise ValueError(f"expected one population, got {len(names)}")
        return names[0]

    def define(stem, index):
        return world.define(stem, index)

    def declare(make, items):
        for stem, index, count in items:
            for i in ([None] if count is None else range(int(count))):
                name = define(stem, index if i is None else index + (i,))
                if not dry:
                    make(name)

    def make_input(name):
        L.source(name)
        if name == "tonic":
            L.tonic = name

    def module(name, count, clears):
        m = world.modules.get(name) or Module(world, name, count, clears)
        m.clears, m.count = clears, int(count)
        world.modules[name] = m
        return m

    def state(stem, size, until, clears):
        lanes = [define(stem, () if size is None else (u,)) for u in ([None] if size is None else range(int(size)))]
        if dry:
            return
        role = world.role(stem)
        module_clears = world.copy[-1][0].clears if world.copy else []
        s = State(role, lanes, until, [one(c) for c in (clears or module_clears)], world.values(role, None))
        for lane in lanes:
            world.states[lane] = s
        world.state_list.append(s)

    def register(stem, count, clears, inline):
        if world.copy:
            raise ValueError("a register is declared outside modules")
        for k in range(int(count)):
            world.made.setdefault(stem, {})[(k,)] = f"{stem}_{k}"
            world.made.setdefault(f"{stem}_in", {})[(k,)] = f"{stem}_in_{k}"
        if dry:
            return
        values = world.values(stem, inline)
        motif = {k: v for k, v in values.items() if k not in ("clear", "write", "relay", "decode", "veto")}
        items, relays = L.register(stem, int(count), **motif)
        for item, relay in zip(items, relays):
            world.registers[str(item)] = str(relay)
        for item in items:
            for c in clears:
                L.until(item, one(c), values["clear"])
        world.register_values[stem] = values  # for writes into it

    def write(target, source, inline):
        if dry:
            return None
        lanes = _signals(target)
        first = lanes[0]
        if first in world.states:  # a state
            s = world.states[first]
            values = _merge(s.values, inline or {})
            if isinstance(source, Encoding):
                return encode_onto(source, [f"{lane}_in" for lane in lanes], values["encode"], s, lanes)
            exprs = _broadcast(source, len(lanes))
            gate = _merge(values.get("write", {}))
            for i, (lane, e) in enumerate(zip(lanes, exprs)):
                signal = _materialize(world, e, world.fresh(lane), gate) if not isinstance(as_expr(e), Ref) \
                    else as_expr(e).pop
                s.writers[s.lanes.index(lane)].append(signal)
            return None
        if first in world.registers:  # a register's items
            stem = re.sub(r"_\d+$", "", first)
            values = _merge(world.register_values[stem], inline or {})
            relays = [world.registers[n] for n in lanes]
            if isinstance(source, Decoding):
                return L.decode(source.units, source.codes, relays, values["decode"], values["veto"])
            for relay, e in zip(relays, _broadcast(source, len(relays))):
                signal = _materialize(world, e, world.fresh(relay), _merge(values.get("write", {})))
                L.drive(relay, signal, values["relay"])
            return None
        raise ValueError(f"{first} is no state or register: write into it with += or declare it")

    def encode_onto(enc, relays, w, s, lanes):
        for lane in lanes:
            s.relayed[s.lanes.index(lane)] = True
        L.encode(enc.sources, enc.codes, relays, w)

    def drive(target, source, inline):
        if dry:
            return None
        targets = _lanes(world, target)
        role = world.role(target.stem if isinstance(target, Array) else str(target))
        values = world.values(f"{role}.{_first_name(source)}", None, required=False) or world.values(role, None, False)
        values = _merge(values, inline or {})
        if isinstance(source, Encoding):
            return L.encode(source.sources, source.codes, targets, values["w"])
        if isinstance(source, Decoding):
            return L.decode(source.units, source.codes, targets, values["w"], values["veto"])
        exprs = source.lanes if isinstance(source, Vec) else _broadcast(source, len(targets))
        if len(targets) == 1 and len(exprs) > 1:  # a pattern summed into one population
            targets = targets * len(exprs)
        if len(targets) != len(exprs):
            raise ValueError(f"{len(exprs)} units onto {len(targets)} populations")
        for t, e in zip(targets, exprs):
            signal = as_expr(e).pop if isinstance(as_expr(e), Ref) else \
                _materialize(world, e, world.fresh(t), _merge(values.get("gate", {})))
            L.drive(t, signal, values["w"], values.get("slow", False))
        return None

    def let(name, expr, inline):
        if dry:
            return None
        stem = re.sub(r"(_\d+)+$", "", name) if not world.copy else _stem_of(name, world)
        values = world.values(world.role(stem), inline, required=False)
        if isinstance(expr, Vec):
            raise ValueError(f"{name}: a pattern is written into a state (<-) or added to an array (+=)")
        e = as_expr(expr)
        positive = [t for t in (e.terms if isinstance(e, And) else (e,)) if not isinstance(t, Not)]
        if len(positive) == 2 and not {k for k in values if k not in ("veto", "w", "slow")}:
            raise KeyError(f"no gate values for {world.role(stem)!r}: give them in circuit.params")
        return _materialize(world, e, name, values)

    def floor(target, inline):
        if dry:
            return None
        role = world.role(target.stem if isinstance(target, Array) else str(target))
        values = _merge(world.values(role, None, required=False), inline or {})
        for t in _signals(target):
            L.floor(t, values.get("w", values.get("floor")))
        return None

    def until(target, cond, inline):
        if dry:
            return None
        role = world.role(target.stem if isinstance(target, Array) else str(target))
        o = _merge(world.values(role, None, required=False), inline or {})
        w = o.pop("w", None) or o.pop("clear")
        return L.until(one(target), cond if not isinstance(cond, Array) else one(cond), w, **o)

    def wta(stem, inputs, inline):
        for k in range(len(_signals(inputs))):
            world.made.setdefault(stem, {})[(k,)] = f"{stem}_{k}"
        if dry:
            return None
        L.wta(stem, _signals(inputs), **world.values(world.role(stem), inline))
        return None

    return {
        "_L": L, "_N": world.ref, "_D": define,
        "_any": lambda *xs: any_of(_signals(list(xs))), "_slow": lambda e: Or(e.items, True),
        "_encode": lambda xs, codes: Encoding(_signals(xs), list(codes)),
        "_decode": lambda xs, codes: Decoding(_signals(xs), list(codes)),
        "_permute": lambda v, key: _permute(_vec(v), key, inverse=False),
        "_unpermute": lambda v, key: _permute(_vec(v), key, inverse=True),
        "_opts": _merge, "_module": module, "_enter": world.enter,
        "_names": lambda stem, template: world.templates.__setitem__(stem, template),
        "_input": lambda *items: declare(make_input, items), "_relay": lambda *items: declare(L.relay, items),
        "_state": state, "_register": register, "_write": write, "_let": let, "_until": until,
        "_hold": lambda name, set_, reset, o: None if dry else L.hold(name, set=one(set_), reset=one(reset),
                                                                      **(o or {})),
        "_drive": drive, "_floor": floor, "_wta": wta,
        "_encode_into": lambda xs, codes, ys, o: None if dry else L.encode(_signals(xs), list(codes), _signals(ys),
                                                                           o["w"]),
        "_decode_into": lambda xs, codes, ys, o: [] if dry else L.decode(_signals(xs), list(codes), _signals(ys),
                                                                          o["w"], o["veto"]),
        "_lesion": lambda name, links: None if dry else net.lesion(name, *links),
    }


def _stem_of(name: str, world: World) -> str:
    """The stem a name was defined with (`recruited_3` -> `recruited`)."""
    for stem, made in world.made.items():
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


def _finish(world: World) -> None:
    """The states, once everything is written into them: a latch a lane, set by its one writer or through a relay
    (`{lane}_in`) when it has several, an encoding, or `relay` in its values; then its floor, clears and until."""
    L = world.L
    for s in world.state_list:
        values = s.values
        latch = {k: v for k, v in values.items() if k in LATCH_KEYS}
        reset, others = (s.clears[0], s.clears[1:]) if s.clears else (None, [])
        if reset is None:
            raise ValueError(f"state {s.role} is cleared by nothing: give its module or itself `cleared by`")
        with L.part("the states, made once everything is written into them"):
            for i, lane in enumerate(s.lanes):
                writers = s.writers[i]
                if not writers and not s.relayed[i]:
                    raise ValueError(f"nothing writes {lane}")
                if len(writers) == 1 and not s.relayed[i] and "relay" not in values:
                    L.hold(lane, set=writers[0], reset=reset, **latch)
                else:
                    relay = f"{lane}_in"
                    L.relay(relay)
                    for w in writers:
                        L.drive(relay, w, values["relay"])
                    L.hold(lane, set=relay, reset=reset, **latch)
            for lane in s.lanes:
                if "floor" in values:
                    L.floor(lane, values["floor"])
                for c in others:
                    L.until(lane, c, values["clear"])
            if s.until is not None:
                for lane in s.lanes:
                    gate = _materialize(world, s.until, f"{lane}_until", _merge(values["until"]))
                    L.until(lane, gate, values["until_w"])


class build:
    """An experiment's `build(condition)` from a circuit's folder: (config, circuit). An object, not a closure, so
    that it can be sent to the processes that run the jobs on Brian2."""

    def __init__(self, folder):
        self.folder = str(folder)

    def __call__(self, condition: str):
        c, net, _ = compile_net(self.folder, condition)
        return c, net.circuit(condition)
