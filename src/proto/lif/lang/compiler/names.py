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

    def __getattr__(self, stem):  # token.rec: every copy's rec, and no population of that name made elsewhere
        if stem.startswith("_"):
            raise AttributeError(stem)
        return Array(self.scope, stem, (), home=self.scope.home(self.name, stem))

    def __getitem__(self, k):  # token[j].link: copy j's
        return View(self, (int(k),), None)

    def before(self, k):  # token[<k]
        return View(self, (), lambda j: j < k)

    def after(self, k):  # token[>k]
        return View(self, (), lambda j: j > k)

    def but(self, k):  # token[!=k]
        return View(self, (), lambda j: j != k)


class View:
    def __init__(self, module, prefix, keep):
        self.module, self.prefix, self.keep = module, prefix, keep

    def __getattr__(self, stem):
        if stem.startswith("_"):
            raise AttributeError(stem)
        scope = self.module.scope
        return Array(scope, stem, self.prefix, self.keep, scope.home(self.module.name, stem))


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
    population once every index is given, or an array (a pattern) to index further or to take whole. `home`: only
    those a module made (`token.x`), or, "", those made outside modules; None: every population of the stem."""

    def __init__(self, scope, stem, prefix, keep=None, home=None):
        self.scope, self.stem, self.prefix, self.keep, self.home = scope, stem, tuple(prefix), keep, home

    @property
    def made(self) -> dict[tuple, str]:
        """The populations it is taken from, by their indices."""
        return self.scope.made.get(self.stem, {}) if self.home is None else self.scope.inside.get((self.home, self.stem), {})

    def members(self) -> list[str]:
        n = len(self.prefix)
        made = self.made
        return [name for index, name in sorted(made.items())
                if index[:n] == self.prefix and len(index) > n and (self.keep is None or self.keep(index[n]))]

    def is_array(self) -> bool:
        made = self.made
        return self.keep is not None or (self.prefix not in made and bool(self.members()))

    def __getitem__(self, index):
        if isinstance(index, list):  # a list of indices: a pattern of those units, in that order (`code[TO]`)
            out = Vec([Sig(self[i].signal(), self.scope.net) for i in index])
            out.stem = self.stem
            return out
        index = index if isinstance(index, tuple) else (index,)
        return Array(self.scope, self.stem, self.prefix + tuple(int(i) for i in index), home=self.home)

    def __iter__(self):
        return iter([Sig(n, self.scope.net) for n in self.members()])

    def before(self, k):  # kept[<k]: the populations of the array numbered below k
        return Array(self.scope, self.stem, self.prefix, lambda j: j < k, self.home)

    def after(self, k):  # kept[>k]: the populations of the array numbered above k
        return Array(self.scope, self.stem, self.prefix, lambda j: j > k, self.home)

    def but(self, k):  # kept[!=k]: all but number k
        return Array(self.scope, self.stem, self.prefix, lambda j: j != k, self.home)

    def signal(self) -> str:
        made = self.made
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
        self.line = lambda: None  # the same, as (file, line) only
        self.files: dict = {}  # the files of the expanded circuit (`parse.File`), by path
        self.inside: dict[tuple, dict[tuple, str]] = {}  # (module or "", stem) -> `made`'s, those defined there alone
        self.definers: dict[str, dict[tuple, int]] = {}  # a stem -> {(module or "", file): the first line defining it}
        self.shared: set[str] = set()  # the stems a file of `shared names` defines and another file too
        self.homonyms: set[str] = set()  # the stems defined at two levels by two files, declared `homonyms`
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
        self.register_roles: dict[str, str] = {}  # a register's name -> its role (`held`, `slot.held` for each copy's)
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
        """A name read: this copy's if the module being written defines it, else every population of the stem. A
        homonym (`homonyms x`) is the one the line's own file defines, else the one of the files it uses."""
        module, k = self.copy[-1] if self.copy else (None, None)
        if stem in self.homonyms and not self.dry:
            home = self._nearest_home(stem)
            return Array(self, stem, (k,) if module is not None and home == module.name else (), home=home)
        if module is not None and stem in module.names:
            return Array(self, stem, (k,), home=self.home(module.name, stem))
        return Array(self, stem, ())

    def home(self, module: str, stem: str) -> str | None:
        """Where `module.stem` is looked for: in that module alone; None (every population of the stem, whoever made
        it) in a file of `shared names` or for a name such a file shares, and while the names are being learned."""
        if self.dry or stem in self.shared or self._old_line():
            return None
        if (module, stem) not in self.inside:
            near = _nearest(stem, sorted(s for m, s in self.inside if m == module))
            others = sorted(self.definers.get(stem, {}))
            raise NameError(f"`{module}.{stem}`: the module {module} defines no `{stem}`"
                            + (f"; {' and '.join(_level(m, stem) + ' is' for m, _ in others)} defined"
                               + (f" outside modules: write `{stem}`" if [m for m, _ in others] == [""] else "")
                               if others else "")
                            + (f"; did you mean {' or '.join(f'`{module}.{n}`' for n in near)}?" if near else ""))
        return module

    def _old_line(self) -> bool:
        """Whether the line being run is of a file that declares `shared names`."""
        if not any(f.shared for f in self.files.values()):
            return False
        o = self.line()
        return o is not None and o[0] in self.files and self.files[o[0]].shared

    def _nearest_home(self, stem: str) -> str:
        """The level (a module, or "" outside them) a homonym read by its bare name is taken from: the line's own
        file's, else that of the files it uses, else the only one there is."""
        o = self.line()
        file, found = o[0] if o else None, self.definers[stem]
        for near in ({file}, closure(self.files, file) if file in self.files else set(), {f for _, f in found}):
            if levels := sorted({m for m, f in found if f in near}):
                if len(levels) == 1:
                    return levels[0]
                break
        raise NameError(f"`{stem}` is a homonym, of {' and '.join(_level(m, stem) for m in levels)}: say which "
                        f"(`module.{stem}`)")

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
        self.record(stem, index, name)
        return name

    def record(self, stem: str, index: tuple, name: str) -> None:
        """A population made under a stem and its indices, and which file made it, in which module."""
        module = self.copy[-1][0].name if self.copy else ""
        self.made.setdefault(stem, {})[index] = name
        self.inside.setdefault((module, stem), {})[index] = name
        self.define_at(module, stem)

    def define_at(self, module: str, stem: str) -> None:
        """Keep, while the names are being learned, which line of which file defined a stem (its first) in a module."""
        if self.dry and (o := self.line()) is not None:
            self.definers.setdefault(stem, {}).setdefault((module, o[0]), o[1])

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


def _level(module: str, stem: str) -> str:
    return f"`{module}.{stem}`" if module else f"`{stem}`"


def _nearest(name: str, names: list[str], n: int = 3) -> list[str]:
    """The names nearest `name`: by the start they share, then by their likeness (difflib's ratio), which alone
    ranks short names badly (`leave` is nearer `reached` than `left` by it)."""
    import difflib
    import os

    def score(other):
        return len(os.path.commonprefix([name, other])) / max(len(name), 1) + difflib.SequenceMatcher(None, name, other).ratio()

    return [o for o in sorted(names, key=score, reverse=True) if score(o) >= 0.6][:n]


def closure(files: dict, file: str) -> set[str]:
    """A file and all those it uses, in turn."""
    out, todo = set(), [file]
    while todo:
        f = todo.pop()
        if f not in out:
            out.add(f)
            todo += files[f].uses
    return out


def check_homonyms(scope: Scope) -> None:
    """Once the names are known (the first pass, so that a definition under an `if` that is off does not count): a
    name defined by two files, at any level (`x`, `token.x`, `slot.x`), is an error, so that no circuit takes the
    place of a library's population, its values or its readers in silence. It is allowed when a file that brings the
    two together declares `homonyms x` (two populations at two levels, read apart: `Scope.ref`) or `shared names` (a
    circuit written before this check: `Scope.home`)."""
    reach = {f: closure(scope.files, f) for f in scope.files}
    errors = []
    for stem, found in scope.definers.items():
        places = sorted(found.items(), key=lambda item: (len(reach[item[0][1]]), item[0]))  # a library's before its user's
        for i, ((m1, f1), n1) in enumerate(places):
            for (m2, f2), n2 in places[i + 1:]:
                if f1 == f2:
                    continue
                joining = [f for f, r in reach.items() if f1 in r and f2 in r]
                if any(scope.files[f].shared for f in joining):
                    scope.shared.add(stem)
                    continue
                last = min(joining, key=lambda f: len(reach[f]))  # the one that brings them together
                said = (f"{_level(m1, stem)} ({f1}, line {n1}) and {_level(m2, stem)} ({f2}, line {n2}) are two "
                        f"definitions of one name, in two files")
                if any(stem in scope.files[f].homonyms for f in joining):
                    same = set(scope.inside.get((m1, stem), ())) & set(scope.inside.get((m2, stem), ()))
                    if stem in scope.modules:
                        errors.append(f"{said}, declared `homonyms`, but one is a module: rename one")
                        continue
                    if m1 != m2 and not same:
                        scope.homonyms.add(stem)
                        continue
                    errors.append(f"{said}, declared `homonyms`, but " + (
                        "at one level: they would share their values in circuit.params" if m1 == m2 else
                        f"they would be one population ({scope.name(stem, min(same))})") + ": rename one")
                else:
                    errors.append(f"{said}. Rename one; or take the library's out (`use \"...\" without {stem}`) to "
                                  f"replace it; or, if two populations of one name are meant, at two levels, declare "
                                  f"`homonyms {stem}` in {last}")
    if errors:
        raise NameError("\n".join(errors))


def _signals(x) -> list[str]:
    """Populations of `x`: a signal, an array taken whole, or a list or generator of them."""
    if isinstance(x, Array):
        made = x.made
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
