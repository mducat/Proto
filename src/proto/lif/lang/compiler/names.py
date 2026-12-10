"""What a compiled `.net` has made: its modules, the arrays and patterns its names stand for, its states, and
the copy of a module being written (`Scope`)."""

from __future__ import annotations

import re

from ...net import Net
from .logic import And, Logic, Or, Ref, Sig
from .logic import _expr as as_expr
from .values import _merge

class Module:
    """A module copied `count` times, cleared by `clears`; `names` are what it defines (this copy's inside its
    `in` blocks)."""

    def __init__(self, scope: "Scope", name: str, count: int, clears: list):
        self.scope, self.name, self.count, self.clears, self.names = scope, name, int(count), clears, set()

    def __getattr__(self, stem):  # token.rec: every copy's rec
        if stem.startswith("_"):
            raise AttributeError(stem)
        return Array(self.scope, stem, ())

    def __getitem__(self, k):  # token[j].link: copy j's
        return View(self.scope, (int(k),), None)

    def before(self, k):  # token[<k]
        return View(self.scope, (), lambda j: j < k)

    def after(self, k):  # token[>k]
        return View(self.scope, (), lambda j: j > k)

    def but(self, k):  # token[!=k]
        return View(self.scope, (), lambda j: j != k)


class View:
    def __init__(self, scope, prefix, keep):
        self.scope, self.prefix, self.keep = scope, prefix, keep

    def __getattr__(self, stem):
        if stem.startswith("_"):
            raise AttributeError(stem)
        return Array(self.scope, stem, self.prefix, self.keep)


class Vec:
    """A pattern: one expression a unit. Combined with a signal, unit by unit (`recruited & feature`: a gate a
    unit, `recruited` the source of each); with a pattern of the same size, unit with unit."""

    def __init__(self, lanes: list):
        self.lanes = list(lanes)
        self.stem = None  # the array it was taken from, if it was (`code[TO]`): names a `+=`'s role

    def _with(self, other, op):
        if isinstance(other, Vec) or _is_array(other):
            other = _vec(other)
            if len(other.lanes) != len(self.lanes):
                raise ValueError(f"patterns of {len(self.lanes)} and {len(other.lanes)} units combined")
            return Vec([op(a, b) for a, b in zip(self.lanes, other.lanes)])
        return Vec([op(a, other) for a in self.lanes])

    def __and__(self, other):
        return self._with(other, lambda a, b: as_expr(a) & b)

    def __rand__(self, other):
        return Vec([as_expr(other) & a for a in self.lanes])

    def __or__(self, other):
        return self._with(other, lambda a, b: as_expr(a) | b)

    def __ror__(self, other):
        return Vec([as_expr(other) | a for a in self.lanes])

    def __invert__(self):
        return Vec([~as_expr(a) for a in self.lanes])


def _is_array(x) -> bool:
    return isinstance(x, Array) and x.is_array()


def _vec(x) -> Vec:
    return x if isinstance(x, Vec) else Vec([Sig(n, x.scope.net) for n in x.members()])


class Array:
    """Populations of one stem whose indices start with `prefix` (and whose next index `keep` keeps): one
    population once every index is given, or an array (a pattern) to index further or to take whole."""

    def __init__(self, scope, stem, prefix, keep=None):
        self.scope, self.stem, self.prefix, self.keep = scope, stem, tuple(prefix), keep

    def members(self) -> list[str]:
        n = len(self.prefix)
        made = self.scope.made.get(self.stem, {})
        return [name for index, name in sorted(made.items())
                if index[:n] == self.prefix and len(index) > n and (self.keep is None or self.keep(index[n]))]

    def is_array(self) -> bool:
        made = self.scope.made.get(self.stem, {})
        return self.keep is not None or (self.prefix not in made and bool(self.members()))

    def __getitem__(self, index):
        if isinstance(index, list):  # a list of indices: a pattern of those units, in that order (`code[TO]`)
            out = Vec([Sig(self[i].signal(), self.scope.net) for i in index])
            out.stem = self.stem
            return out
        index = index if isinstance(index, tuple) else (index,)
        return Array(self.scope, self.stem, self.prefix + tuple(int(i) for i in index))

    def __iter__(self):
        return iter([Sig(n, self.scope.net) for n in self.members()])

    def before(self, k):  # kept[<k]: the populations of the array numbered below k
        return Array(self.scope, self.stem, self.prefix, lambda j: j < k)

    def after(self, k):  # kept[>k]: the populations of the array numbered above k
        return Array(self.scope, self.stem, self.prefix, lambda j: j > k)

    def but(self, k):  # kept[!=k]: all but number k
        return Array(self.scope, self.stem, self.prefix, lambda j: j != k)

    def signal(self) -> str:
        made = self.scope.made.get(self.stem, {})
        if self.prefix in made:
            return made[self.prefix]
        if not self.is_array():  # not made yet: named as it will be
            return self.scope.name(self.stem, self.prefix)
        raise ValueError(f"{self.stem}{list(self.prefix) or ''} is an array: index it, or take any() of it")

    def _operand(self):
        return _vec(self) if self.is_array() else Sig(self.signal(), self.scope.net)

    def __and__(self, other):
        return self._operand() & other

    def __rand__(self, other):
        return other & self._operand()

    def __or__(self, other):
        return self._operand() | other

    def __ror__(self, other):
        return other | self._operand()

    def __invert__(self):
        return ~self._operand()


class Encoding:
    """`encode(xs, CODES)`: each of `xs` onto the units of its code (no neurons until it is written somewhere)."""

    def __init__(self, sources: list[str], codes: list):
        self.sources, self.codes = sources, [tuple(c) for c in codes]


class Weighted:
    """`weights(xs, M)`: `xs` onto the units of what it is written into, by the matrix M (`Logic.weights`)."""

    def __init__(self, sources: list[str], values):
        self.sources, self.values = sources, values


class Decoding:
    """`decode(pattern, CODES)`: each code's item excited by its units and vetoed by the others."""

    def __init__(self, units: list[str], codes: list):
        self.units, self.codes = units, [tuple(c) for c in codes]


class State:
    """A state being written: its latches (one a lane), what writes each, made at the end."""

    def __init__(self, role: str, lanes: list[str], until, clears: list[str], values: dict):
        self.role, self.lanes, self.until, self.clears, self.values = role, lanes, until, clears, values
        self.copy = None  # the copy of the module that declared it
        self.origin = None  # the line that declared it (`Scope.where`)
        self.writers: list[list[str]] = [[] for _ in lanes]  # signals that set each latch
        self.relayed = [False] * len(lanes)  # written by an encoding: through a relay whatever the rest


class Scope:
    """What the compiled file has made: populations by stem and indices, modules, states, registers, the copy
    being written. The file runs twice: a first time to learn its names (`dry`), then to build."""

    def __init__(self, net: Net, L: Logic, roles: dict, defaults: dict | None = None):
        self.net, self.L, self.roles = net, L, roles
        self.defaults = defaults or {}  # a kind of statement (gate, state, ...) -> its values unless its role's say
        self.where = lambda: None  # the `.net` line being run: (file, line, text, its loop variables)
        self.origins: dict[str, tuple] = {}  # a population -> the line that made it (`where`)
        self.used: dict[tuple, dict] = {}  # (file, line) -> the values each role gave it, for the blueprint
        self.module_of: dict[str, tuple] = {}  # a population made in a module -> (its name, its count, its copy)
        self.module_clears: dict[str, list] = {}  # a module -> what clears its states (`module token : 8, cleared by x`)
        self.axis_counts: dict[str, tuple] = {}  # an array declared -> (inside a module, what it counts, as written)
        self.dry = True
        self.made: dict[str, dict[tuple, str]] = {}
        self.templates: dict[str, str] = {}
        self.copy: list[tuple[Module, int]] = []
        self.modules: dict[str, Module] = {}
        self.states: dict[str, State] = {}  # by population name of each lane, and by role
        self.state_list: list[State] = []
        self.registers: dict[str, str] = {}  # an item's name -> its input relay
        self.register_values: dict[str, dict] = {}
        self.counts: dict[str, int] = {}
        self.cuts: dict[str, list[tuple]] = {}  # a named cut point (`slot.seen.recurrent`) -> (copy, projection)
        self.gate_sources: list[tuple] = []  # (gate, its source), for the warning of a fast source
        self.lesions: list[tuple] = []  # (condition, paths or lists of projections), made once the circuit is

    def cut(self, key: str, copy, names: list[str]) -> None:
        """Projections made under a named cut point, by the copy of the module that made them (None outside)."""
        if names:
            self.cuts.setdefault(key, []).extend((copy, n) for n in names)

    # names

    def name(self, stem: str, index: tuple) -> str:
        if stem in self.templates:
            return self.templates[stem].format(*index)
        return stem + "".join(f"_{i}" for i in index)

    def ref(self, stem: str) -> Array:
        """A name read: this copy's if the module being written defines it, else every population of the stem."""
        if self.copy and stem in self.copy[-1][0].names:
            module, k = self.copy[-1]
            return Array(self, stem, (k,))
        return Array(self, stem, ())

    def role(self, stem: str) -> str:
        return f"{self.copy[-1][0].name}.{stem}" if self.copy else stem

    def define(self, stem: str, index: tuple) -> str:
        """A name defined: inside an `in` block, the module's, with the copy's number first."""
        if self.copy:
            module, k = self.copy[-1]
            module.names.add(stem)
            index = (k,) + index
        index = tuple(int(i) for i in index)
        name = self.name(stem, index)
        self.made.setdefault(stem, {})[index] = name
        return name

    def values(self, role: str | list, inline: dict | None, required: bool = True, kind: str | None = None) -> dict:
        """A role's values (`circuit.params`), over the default values of its kind (`default gate : ...`), changed
        by those written on the line. `role` a list: the first of them `circuit.params` gives (an edge, then its
        target)."""
        roles = [role] if isinstance(role, str) else role
        given = next((r for r in roles if r in self.roles), None)
        base = self.defaults.get(kind, {}) if kind else {}
        if given is not None or inline is not None or base:
            merged = _merge(base, self.roles.get(given, {}), inline or {})
            self.note(given if given is not None else f"default {kind}" if base and inline is None else roles[0], merged)
            return merged
        if required:
            raise KeyError(f"no values for {roles[0]!r}: give them in circuit.params (`{roles[0]} : ...`"
                           + (f", or `default {kind} : ...`)" if kind else ")"))
        return {}

    def note(self, role: str, values: dict) -> None:
        """Keep the values `role` gave the `.net` line being run (`used`), for the blueprint."""
        o = None if self.dry else self.where()
        if o is not None and values:
            self.used.setdefault((o[0], o[1]), {})[role] = values

    def fresh(self, base: str) -> str:
        """A new name for a gate made inside a write or a `+=`: `{target}_w0`, `{target}_w1`, ..."""
        n = self.counts.get(base, 0)
        self.counts[base] = n + 1
        return f"{base}_w{n}"

    def enter(self, module: Module):
        for k in range(module.count):
            self.copy.append((module, k))
            try:
                yield k
            finally:
                self.copy.pop()


def _signals(x) -> list[str]:
    """Populations of `x`: a signal, an array taken whole, or a list or generator of them."""
    if isinstance(x, Array):
        made = x.scope.made.get(x.stem, {})
        if x.prefix in made and x.keep is None:
            return [made[x.prefix]]
        members = x.members()
        return members if members or x.keep is not None else [x.scope.name(x.stem, x.prefix)]  # not made yet
    if isinstance(x, str):
        return [str(x)]
    if isinstance(x, Vec):
        return [str(as_expr(lane).pop) for lane in x.lanes]
    out = []
    for item in x:
        out += _signals(item)
    return out


def _first_name(x) -> str:
    """The stem of the first population an expression reads (the source of a gate): names a `+=`'s role."""
    if isinstance(x, Array):
        return x.stem
    if isinstance(x, Vec):
        return _first_name(x.lanes[0])
    if isinstance(x, (Encoding, Decoding)):
        return "encode" if isinstance(x, Encoding) else "decode"
    if isinstance(x, Weighted):  # `weights(xs, M)`: named by its sources, as `hidden.pixel`
        return re.sub(r"(_\d+)+$", "", str(x.sources[0]))
    e = as_expr(x)
    while not isinstance(e, Ref):
        e = e.terms[0] if isinstance(e, And) else e.items[0] if isinstance(e, Or) else e.of
    return re.sub(r"(_\d+)+$", "", str(e.pop))
