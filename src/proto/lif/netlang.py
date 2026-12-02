"""The text form of circuits (`.net`, `.params`, `.consts`), compiled to the logic of `proto.lif.logic`.

A circuit is a folder: `circuit.net` (the logic, no values), `circuit.consts` (what changes the graph: counts, codes,
permutations) and `circuit.params` (what changes only quantities: weights, drives, by role). `compile_net(folder,
condition)` reads the three and gives `(config, net, logic)`, as an experiment's `net_of` does; `build(folder)` gives
the `build(condition)` an `Experiment` takes. The design: `docs/design/network_dsl.md`.

`circuit.net`, one statement a line, blocks by indentation:

    part "writing"                          # a named block (`net.part`)
    input tonic, clear_prog                 # inputs (the one named `tonic` drives every NOT)
    input object : OBJECTS                  # an array of inputs, object[0] to object[OBJECTS - 1]
    relay feature : UNITS                   # populations driven only by the wiring
    shown = any(object)                     # an OR of a whole array
    gap = !any(object)                      # a NOR
    feature += encode(object, CODES)        # feature[u] driven by every object whose code has u
    module token : MODULES, cleared by clear_prog
    in token:                               # a block run for each copy, k its number
        state taken                         # a latch, cleared with the module
        state unit : UNITS                  # UNITS latches
        state last until gap & left         # ... also held off while gap & left
        free = !taken                       # this copy's free (free[k] outside), from this copy's taken
        recruited = shown & free & !gap & !any(token[<k].free)   # a gate (the left operand the source), vetoed
        unit <- recruited & feature         # written: one gate a unit (a signal and a pattern combine unit by unit)
        taken <- any(unit) & gap
        link <- permute(writing[r] & identity, KEY[r])   # unit u written into link[KEY[r][u]]
        left = slow(any(token[!=k].recruited))           # the other copies; token[j].link, token.recruited
        match += agent & unit               # one more input, here a gate a unit
        match floor                         # the tonic input against it
    state agent : UNITS cleared by clear_x, clear_prog   # the first clears its latches, the others hold them off
    register reached : MODULES cleared by clear_answer   # one item of MODULES, held
    reached <- decode(address, IDS) as vetoes            # the one identity the address is, or none
    chosen = wta(token.match)               # one of them
    lesion "no veto": vetoes                # projections a condition removes
    def pool(n):                            # a function of statements, called as `pool(8)`

`x[i, j]` is the population `x_i_j`; inside `in token:`, a name the module defines is this copy's, so `unit[u]` is
`unit_k_u`. A state is made once everything is written into it: a latch per unit, set directly by its one writer,
or through a relay `{name}_in` when it has several (or its values say `relay`). Gates made inside a write or a `+=`
are named after their target (`unit_3_5_w0`).

The values of a statement come from `circuit.params`, by role: `token.recruited : GATE, veto=VETO` for what
`recruited = ...` makes in the module `token`, `agent : HOLD, encode=FEATURE, clear=PROG` for a state, `token.match.agent
: gate=TIGHT, w=MATCH` for `match += agent & unit` (the target, then the first name of the source). A line may also
give its values after a colon (`x = a & b : GATE`), which wins. Keys: a gate's (`w_relay`, `w_hold`, ...), `veto`, `w`
(an OR's inputs, a `+=`), `slow`; for a state, a latch's (`w_set`, `w_recurrent`, ...) and `floor`, `relay`, `write`
(the values of its write gates), `until` and `until_w`, `clear`, `encode`; for a register, `motifs.written_register`'s
and `clear`, `write`, `relay`, `decode`, `veto`; for a `+=`, `w`, `gate`.

`circuit.consts` and `circuit.params`: `NAME = value` a line, Python expressions with `condition` (the condition
compiled) in scope, `{key: value}` for a set of values, `a | b` to change some of a set, `x ?NAME` an override from
the environment (a number: the variable's value; a set: `key=value,...`), `use "../other"` that folder's file first;
`role : values` a role's values. A set's values read as `WIRE.floor`.

Older forms still read: `x <- s reset r` (a latch written out), `x until c`, `names w "w{}_{}"`, values after a colon.
"""

from __future__ import annotations

import ast
import os
import re
from pathlib import Path

from .config import LIFConfig
from .logic import And, Expr, Logic, Not, Or, Ref, Sig, any_of
from .logic import _expr as as_expr
from .net import Net

INTEGER_KEYS = {"size", "hold_size"}
# Python's functions a `.net` may call; any other name is a population (`set`, `copy`, `input` included)
FUNCTIONS = {"range", "len", "min", "max", "abs", "int", "float", "list", "sorted", "enumerate", "zip", "print"}
LATCH_KEYS = {"w_recurrent", "slow", "size", "w_set", "w_reset", "w_ei", "w_ie", "p"}


class Count(int):
    """A count of `.consts`: an int that iterates as its range (`for i in OBJECTS`)."""

    def __iter__(self):
        return iter(range(self))


class Values(dict):
    """A set of values; `WIRE.floor` reads `WIRE["floor"]`."""

    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError:
            raise AttributeError(key) from None

    def __or__(self, other):
        return Values({**self, **other})


def _floats(values: dict) -> dict:
    """Integers as floats (weights are floats in the Python experiments, and the fingerprint tells them apart),
    but for sizes; sets inside a set too."""
    out = {}
    for k, v in values.items():
        if isinstance(v, dict):
            v = _floats(v)
        elif isinstance(v, int) and not isinstance(v, bool) and k not in INTEGER_KEYS:
            v = float(v)
        out[k] = v
    return out


def _merge(*sets, **values) -> dict:
    out = {}
    for s in sets:
        out.update(s)
    out.update(values)
    return _floats(out)


# the values files


def _override(value, name: str):
    """`value ?NAME`: a number replaced by the variable's value, a set changed by `key=value,...`."""
    text = os.environ.get(name)
    if isinstance(value, dict):
        return Values(value) | ({kv.split("=")[0]: float(kv.split("=")[1]) for kv in text.split(",")} if text else {})
    return float(text) if text else value


def _bare_keys(line: str) -> str:
    """`{w_relay: 8}` as `{"w_relay": 8}`."""
    return re.sub(r"([{,]\s*)([A-Za-z_]\w*)\s*:", r'\1"\2":', line)


def _atom_start(text: str, end: int) -> int:
    """Where the atom ending just before `end` starts: a bracketed group (with the name called before it), a
    number or a name."""
    i = end
    while i > 0 and text[i - 1] == " ":
        i -= 1
    if i and text[i - 1] in ")}]":
        depth, i = 0, i - 1
        while i >= 0:
            depth += text[i] in ")}]"
            depth -= text[i] in "({["
            if depth == 0:
                break
            i -= 1
    while i > 0 and (text[i - 1].isalnum() or text[i - 1] in "_."):
        i -= 1
    return i


def _overrides(line: str) -> str:
    """Each `atom ?NAME` as `_override(atom, "NAME")`."""
    while (m := re.search(r"\?([A-Za-z_]\w*)", line)):
        start = _atom_start(line, m.start())
        line = f'{line[:start]}_override({line[start:m.start()].rstrip()}, "{m.group(1)}"){line[m.end():]}'
    return line


class _AsValues(ast.NodeTransformer):
    """Every `{...}` of a values file as a `Values`, so that its values read as attributes."""

    def visit_Dict(self, node):
        self.generic_visit(node)
        return ast.Call(ast.Name("Values", ast.Load()), [node], [])


ROLE = re.compile(r"([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)\s*:\s*(.+)")


def read_values(path: Path, scope: dict, seen: set | None = None) -> dict:
    """A `.consts` or `.params` file read into `scope` (and returned), its `use`s first; its roles
    (`token.unit : UNIT, floor=2`) into `scope["_roles"]`."""
    seen = seen if seen is not None else set()
    if not path.exists() or path.resolve() in seen:
        return scope
    seen.add(path.resolve())
    lines, depth = [], 0
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = _strip(raw)
        if depth == 0 and (m := re.fullmatch(r'use\s+"([^"]+)"', line.strip())):
            read_values(path.parent / m.group(1) / path.name, scope, seen)
            line = ""
        elif depth == 0 and (m := ROLE.fullmatch(line.strip())) and "=" not in line.split(":")[0]:
            line = f'_role("{m.group(1)}", {m.group(2)})'
        depth += sum(line.count(c) for c in "([{") - sum(line.count(c) for c in ")]}")
        lines.append(line)
    tree = _AsValues().visit(ast.parse(_overrides(_bare_keys("\n".join(lines))), str(path)))
    scope.setdefault("_override", _override)
    scope.setdefault("Values", Values)
    roles = scope.setdefault("_roles", {})
    scope.setdefault("_role", lambda name, *sets, **values: roles.__setitem__(name, _merge(*sets, **values)))
    exec(compile(ast.fix_missing_locations(tree), str(path), "exec"), scope)
    return scope


# the circuit file: translated line for line into Python


def _strip(line: str) -> str:
    """A line without its comment (a `#` outside quotes)."""
    quote = None
    for i, ch in enumerate(line):
        if ch in "\"'":
            quote = None if quote == ch else quote or ch
        elif ch == "#" and quote is None:
            return line[:i].rstrip()
    return line.rstrip()


def _split_top(text: str, sep: str) -> tuple[str, str | None]:
    """`text` cut at the last `sep` outside brackets and quotes: (before, after), or (text, None)."""
    depth, quote, cut = 0, None, None
    for i, ch in enumerate(text):
        if ch in "\"'":
            quote = None if quote == ch else quote or ch
        elif quote is None:
            depth += ch in "([{"
            depth -= ch in ")]}"
            if depth == 0 and text.startswith(sep, i):
                cut = i
    return (text, None) if cut is None else (text[:cut].rstrip(), text[cut + len(sep):].strip())


def _commas(text: str) -> list[str]:
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        depth += ch in "([{"
        depth -= ch in ")]}"
        if ch == "," and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    return [p.strip() for p in parts + [text[start:]] if p.strip()]


def _expr(text: str) -> str:
    """An expression of the notation as Python: `tok[<k]` and `tok[!=k]` as views of a module, `!` as `~`."""
    text = re.sub(r"\[\s*<\s*([^\]]+?)\s*\]", r".before(\1)", text)
    text = re.sub(r"\[\s*!=\s*([^\]]+?)\s*\]", r".but(\1)", text)
    text = re.sub(r"!(?!=)", "~", text)
    for word in ("any", "slow", "encode", "decode", "permute", "unpermute"):
        text = re.sub(rf"\b{word}\(", f"_{word}(", text)
    return text


def _define(text: str) -> str:
    """A population defined, `x` or `x[i, j]`, as `_D("x", (i, j))`."""
    m = re.fullmatch(r"([A-Za-z_]\w*)\s*(?:\[(.+)\])?", text.strip())
    if not m:
        raise SyntaxError(f"not a name: {text!r}")
    index = f"({_expr(m.group(2))},)" if m.group(2) else "()"
    return f'_D("{m.group(1)}", {index})'


def _opts(text: str | None) -> str:
    return f"_opts({_bare_keys(text)})" if text else "None"


def _clears(text: str | None) -> str:
    return f"[{', '.join(_expr(c) for c in _commas(text))}]" if text else "[]"


def translate(source: str) -> str:
    """`.net` source as Python, line for line (so that errors point at the `.net` line)."""
    out = []
    for raw in source.splitlines():
        line = _strip(raw)
        body = line.lstrip()
        indent = line[:len(line) - len(body)]
        out.append(indent + (_statement(body) if body else ""))
    return "\n".join(out)


def _declared(items: str) -> str:
    """`a, b` or `x : N, y : M` or `x[i]`, as arguments of `_input` and `_relay`: (stem, indices, count or None)."""
    out = []
    for item in _commas(items):
        name, count = _split_top(item, ":")
        out.append(f"({_define(name)[3:-1]}, {_expr(count) if count else 'None'})")
    return ", ".join(out)


def _statement(s: str) -> str:
    if m := re.fullmatch(r'part\s+("[^"]*")\s*:?', s):
        return f"with _L.part({m.group(1)}):"
    if m := re.fullmatch(r"module\s+(\w+)\s*:\s*(.+?)(?:\s*,\s*cleared by\s+(.+))?", s):
        return f'{m.group(1)} = _module("{m.group(1)}", {_expr(m.group(2))}, {_clears(m.group(3))})'
    if m := re.fullmatch(r"in\s+(\w+)\s*:", s):
        return f"for k in _enter({m.group(1)}):"
    if m := re.fullmatch(r"state\s+(\w+)(?:\s*:\s*(\S+))?(?:\s+until\s+(.+?))?(?:\s+cleared by\s+(.+))?", s):
        until = _expr(m.group(3)) if m.group(3) else "None"
        size = _expr(m.group(2)) if m.group(2) else "None"
        return f'_state("{m.group(1)}", {size}, {until}, {_clears(m.group(4))})'
    if m := re.fullmatch(r"register\s+(\w+)\s*:\s*(\S+)(?:\s+cleared by\s+(.+))?", s):
        return f'_register("{m.group(1)}", {_expr(m.group(2))}, {_clears(m.group(3))}, None)'
    if m := re.fullmatch(r'names\s+(\w+)\s+("[^"]*")', s):
        return f'_names("{m.group(1)}", {m.group(2)})'
    if m := re.fullmatch(r"def\s+(\w+)\((.*)\)\s*:", s):
        return f"def {m.group(1)}({m.group(2)}):"
    if m := re.fullmatch(r"for\s+(.+?)\s+in\s+(.+?)\s*:", s):
        return f"for {m.group(1)} in {_expr(m.group(2))}:"
    if m := re.fullmatch(r"if\s+(.+?)\s*:", s):
        return f"if {_expr(m.group(1))}:"
    if m := re.fullmatch(r"(input|relay)\s+(.+)", s):
        return f"_{m.group(1)}({_declared(m.group(2))})"
    if m := re.fullmatch(r'lesion\s+("[^"]*")\s*:\s*(.+)', s):
        return f"_lesion({m.group(1)}, {m.group(2)})"
    if m := re.fullmatch(r"(encode|decode)\((.+)\)\s*->\s*(.+?)\s*:\s*(.+?)(?:\s+as\s+(\w+))?", s):  # older form
        call = f"_{m.group(1)}_into({_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(m.group(4))})"
        return f"{m.group(5)} = {call}" if m.group(5) else call
    s, alias = (s[:m.start()], m.group(1)) if (m := re.search(r"\s+as\s+(\w+)\s*$", s)) else (s, None)
    head, opts = _split_top(s, ":")
    out = None
    if m := re.fullmatch(r"(.+?)\s*<-\s*(.+?)\s+reset\s+(.+)", head):
        out = f"_hold({_define(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s*<-\s*(.+)", head):
        out = f"_write({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s+until\s+(.+)", head):
        out = f"_until({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s*\+=\s*(.+)", head):
        out = f"_drive({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s+floor", head):
        out = f"_floor({_expr(m.group(1))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(\w+)\s*=\s*wta\((.+)\)", head):
        out = f'_wta("{m.group(1)}", {_expr(m.group(2))}, {_opts(opts)})'
    elif m := re.fullmatch(r"(\w+)\s*=\s*register\((.+)\)", head):
        out = f'_register("{m.group(1)}", {_expr(m.group(2))}, [], {_opts(opts)})'
    elif m := re.fullmatch(r"([^=]+?)\s*=\s*(.+)", head):
        out = f"_let({_define(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    elif re.fullmatch(r"\w+\(.*\)", head) and opts is None:  # a function of the file, called
        out = _expr(head)
    if out is None:
        raise SyntaxError(f"not a statement: {s!r}")
    return f"{alias} = {out}" if alias else out


class _Names(ast.NodeTransformer):
    """Every name the translated code reads and does not define, as a population: `_N("taken")`."""

    def __init__(self, known: set[str]):
        self.known = known

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load) and node.id not in self.known:
            return ast.copy_location(ast.Call(ast.Name("_N", ast.Load()), [ast.Constant(node.id)], []), node)
        return node


def _defined(tree) -> set[str]:
    """The names the code defines: assigned, loop variables, functions and their arguments."""
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    names |= {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}
    return names | {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}


# the circuit being compiled


class Module:
    """A module copied `count` times, cleared by `clears`; `names` are what it defines (this copy's inside its
    `in` blocks)."""

    def __init__(self, world: "World", name: str, count: int, clears: list):
        self.world, self.name, self.count, self.clears, self.names = world, name, int(count), clears, set()

    def __getattr__(self, stem):  # token.rec: every copy's rec
        if stem.startswith("_"):
            raise AttributeError(stem)
        return Array(self.world, stem, ())

    def __getitem__(self, k):  # token[j].link: copy j's
        return View(self.world, (int(k),), None)

    def before(self, k):  # token[<k]
        return View(self.world, (), lambda j: j < k)

    def but(self, k):  # token[!=k]
        return View(self.world, (), lambda j: j != k)


class View:
    def __init__(self, world, prefix, keep):
        self.world, self.prefix, self.keep = world, prefix, keep

    def __getattr__(self, stem):
        if stem.startswith("_"):
            raise AttributeError(stem)
        return Array(self.world, stem, self.prefix, self.keep)


class Vec:
    """A pattern: one expression a unit. Combined with a signal, unit by unit (`recruited & feature`: a gate a
    unit, `recruited` the source of each); with a pattern of the same size, unit with unit."""

    def __init__(self, lanes: list):
        self.lanes = list(lanes)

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
    return x if isinstance(x, Vec) else Vec([Sig(n, x.world.net) for n in x.members()])


class Array:
    """Populations of one stem whose indices start with `prefix` (and whose next index `keep` keeps): one
    population once every index is given, or an array (a pattern) to index further or to take whole."""

    def __init__(self, world, stem, prefix, keep=None):
        self.world, self.stem, self.prefix, self.keep = world, stem, tuple(prefix), keep

    def members(self) -> list[str]:
        n = len(self.prefix)
        made = self.world.made.get(self.stem, {})
        return [name for index, name in sorted(made.items())
                if index[:n] == self.prefix and len(index) > n and (self.keep is None or self.keep(index[n]))]

    def is_array(self) -> bool:
        made = self.world.made.get(self.stem, {})
        return self.keep is not None or (self.prefix not in made and bool(self.members()))

    def __getitem__(self, index):
        index = index if isinstance(index, tuple) else (index,)
        return Array(self.world, self.stem, self.prefix + tuple(int(i) for i in index))

    def __iter__(self):
        return iter([Sig(n, self.world.net) for n in self.members()])

    def signal(self) -> str:
        made = self.world.made.get(self.stem, {})
        if self.prefix in made:
            return made[self.prefix]
        if not self.is_array():  # not made yet: named as it will be
            return self.world.name(self.stem, self.prefix)
        raise ValueError(f"{self.stem}{list(self.prefix) or ''} is an array: index it, or take any() of it")

    def _operand(self):
        return _vec(self) if self.is_array() else Sig(self.signal(), self.world.net)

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


class Decoding:
    """`decode(pattern, CODES)`: each code's item excited by its units and vetoed by the others."""

    def __init__(self, units: list[str], codes: list):
        self.units, self.codes = units, [tuple(c) for c in codes]


class State:
    """A state being written: its latches (one a lane), what writes each, made at the end."""

    def __init__(self, role: str, lanes: list[str], until, clears: list[str], values: dict):
        self.role, self.lanes, self.until, self.clears, self.values = role, lanes, until, clears, values
        self.writers: list[list[str]] = [[] for _ in lanes]  # signals that set each latch
        self.relayed = [False] * len(lanes)  # written by an encoding: through a relay whatever the rest


class World:
    """What the compiled file has made: populations by stem and indices, modules, states, registers, the copy
    being written. The file runs twice: a first time to learn its names (`dry`), then to build."""

    def __init__(self, net: Net, L: Logic, roles: dict):
        self.net, self.L, self.roles = net, L, roles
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

    def values(self, role: str, inline: dict | None, required: bool = True) -> dict:
        """A role's values (`circuit.params`), changed by those written on the line."""
        if role in self.roles or inline is not None:
            return _merge(self.roles.get(role, {}), inline or {})
        if required:
            raise KeyError(f"no values for {role!r}: give them in circuit.params (`{role} : ...`)")
        return {}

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
        made = x.world.made.get(x.stem, {})
        if x.prefix in made and x.keep is None:
            return [made[x.prefix]]
        members = x.members()
        return members if members or x.keep is not None else [x.world.name(x.stem, x.prefix)]  # not made yet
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
    e = as_expr(x)
    while not isinstance(e, Ref):
        e = e.terms[0] if isinstance(e, And) else e.items[0] if isinstance(e, Or) else e.of
    return re.sub(r"(_\d+)+$", "", str(e.pop))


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


def build(folder):
    """An experiment's `build(condition)` from a circuit's folder: (config, circuit)."""
    def build_(condition: str):
        c, net, _ = compile_net(folder, condition)
        return c, net.circuit(condition)
    return build_


def main(argv: list[str] | None = None) -> None:
    """`python -m proto.lif.netlang FOLDER [--condition C] [--check]`: the circuit's equations, its size and its
    fingerprint; with `--check`, each operator's values tested alone on Brian2 (`Logic.check`)."""
    import argparse

    from .circuit import fingerprint

    parser = argparse.ArgumentParser(prog="python -m proto.lif.netlang")
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    c, net, L = compile_net(args.folder, args.condition)
    circuit = net.circuit(args.condition)
    print(L.view())
    neurons = sum(p.size for p in circuit.populations)
    print(f"\n{len(circuit.populations)} populations, {neurons} neurons, {len(circuit.projections)} projections; "
          f"fingerprint {fingerprint(circuit, c)}")
    if args.check:
        print("\noperators alone, on Brian2:")
        print(L.check())


if __name__ == "__main__":
    main()
