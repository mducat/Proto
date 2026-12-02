"""The text form of circuits (`.net`, `.params`, `.consts`), compiled to the logic of `proto.lif.logic`.

A circuit is a folder: `circuit.net` (the logic, no values), `circuit.consts` (what changes the graph: counts, codes,
permutations) and `circuit.params` (what changes only quantities: weights, drives). `compile_net(folder, condition)`
reads the three and gives `(config, net, logic)`, as an experiment's `net_of` does; `build(folder)` gives the
`build(condition)` an `Experiment` takes. The design: `docs/design/network_dsl.md`.

`circuit.net`, one statement a line, blocks by indentation:

    part "writing"                          # a named block (`net.part`)
    input tonic, clear_prog                 # inputs; `relay x` a population driven only by the wiring
    input obj : OBJECTS                     # an array of inputs, obj[0] to obj[OBJECTS - 1]
    in_on = any(obj) : w=DETECT.input       # an OR of a whole array
    in_off = !any(obj)                      # a NOR (the input named `tonic` drives it)
    module tok : MODULES                    # a module copied MODULES times
    in tok:                                 # a block run for each copy, k its number
        free = !taken                       # free and taken: this copy's (free[k], taken[k] outside)
        rec = in_on & free & !any(tok[<k].free) & !in_off : GATE, veto=VETO    # the copies before this one
        for u in UNITS:                     # a loop at compile time (a count of .consts iterates from 0)
            w[u] = rec & f[u] : WRITE       # a gate: the left operand the source, the right one opens it
            mu[u] <- w[u] reset clear_prog : UNIT        # a latch, set and reset
            mu[u] floor : w=WIRE.floor      # the tonic input against it
        leave = slow(any(tok[!=k].rec)) : w=LEAVE.leave  # the other copies
        last until drop : w=RESET           # an inhibition apart from the reset
        taken_set += taken_by : w=WANT      # one more input
    encode(tok.rec, IDS) -> wbus : w=WIRE.bus            # every copy's rec, in order
    st[j, KEY[r][u]]                        # copy j's st[KEY[r][u]] (also tok[j].st[KEY[r][u]])
    res = register(MODULES) : ITEM          # res[k] held, written through res_in[k]
    msel = wta(tok.match) : SEL             # msel[k]
    decode(abus, IDS) -> res_in : w=WIRE.decode, veto=WIRE.id_veto as id_vetoes
    lesion "no veto": id_vetoes             # projections a condition removes
    def pool(n):                            # a function of statements, called as `pool(8)`
    names w "w{}_{}"                        # how w[k, u] is named (default `w_k_u`)

`x[i, j]` is the population `x_i_j`; inside `in tok:`, a name the module defines is this copy's, so `mu[u]` is
`mu_k_u`. `&` is a gate, `!` a NOT or a veto, `any(...)` an OR of signals or arrays. Every statement expands as
`proto.lif.logic` documents, at once and in the order written: an `in` block runs whole for copy 0, then copy 1...,
so the order of the blocks is the order of the populations, and a circuit written in the order of the `Net` calls it
replaces is the same circuit (one fingerprint).

`circuit.consts` and `circuit.params`: `NAME = value` a line, Python expressions with `condition` (the condition
compiled) in scope, `{key: value}` for a set of values, `a | b` to change some of a set, `x ?NAME` an override from
the environment (a number: the variable's value; a set: `key=value,...`), `use "../other"` that folder's file first.
A set's values read as `WIRE.floor`.
"""

from __future__ import annotations

import ast
import os
import re
from pathlib import Path

from .config import LIFConfig
from .logic import Logic, Or, Sig, any_of
from .net import Net

INTEGER_KEYS = {"size", "hold_size"}
# Python's functions a `.net` may call; any other name is a population (`set`, `copy`, `input` included)
FUNCTIONS = {"range", "len", "min", "max", "abs", "int", "float", "list", "sorted", "enumerate", "zip", "print"}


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


def read_values(path: Path, scope: dict, seen: set | None = None) -> dict:
    """A `.consts` or `.params` file read into `scope` (and returned), its `use`s first."""
    seen = seen if seen is not None else set()
    if not path.exists() or path.resolve() in seen:
        return scope
    seen.add(path.resolve())
    lines = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = _strip(raw)
        if m := re.fullmatch(r'use\s+"([^"]+)"', line.strip()):
            read_values(path.parent / m.group(1) / path.name, scope, seen)
            lines.append("")
            continue
        lines.append(line)
    tree = _AsValues().visit(ast.parse(_overrides(_bare_keys("\n".join(lines))), str(path)))
    scope.setdefault("_override", _override)
    scope.setdefault("Values", Values)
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
    return re.sub(r"\bany\(", "_any(", re.sub(r"\bslow\(", "_slow(", text))


def _define(text: str) -> str:
    """A population defined, `x` or `x[i, j]`, as `_D("x", (i, j))`."""
    m = re.fullmatch(r"([A-Za-z_]\w*)\s*(?:\[(.+)\])?", text.strip())
    if not m:
        raise SyntaxError(f"not a name: {text!r}")
    index = f"({_expr(m.group(2))},)" if m.group(2) else "()"
    return f'_D("{m.group(1)}", {index})'


def _opts(text: str | None) -> str:
    return f"_opts({_bare_keys(text) if text else ''})"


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
    """`a, b` or `x : N` or `x[i]`, as arguments of `_input` and `_relay`: (stem, indices, count or None)."""
    head, count = _split_top(items, ":")
    return ", ".join(f"({_define(n)[3:-1]}, {_expr(count) if count else 'None'})" for n in _commas(head))


def _statement(s: str) -> str:
    if m := re.fullmatch(r'part\s+("[^"]*")\s*:?', s):
        return f"with _L.part({m.group(1)}):"
    if m := re.fullmatch(r"module\s+(\w+)\s*:\s*(.+)", s):
        return f'{m.group(1)} = _module("{m.group(1)}", {_expr(m.group(2))})'
    if m := re.fullmatch(r"in\s+(\w+)\s*:", s):
        return f"for k in _enter({m.group(1)}):"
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
    if m := re.fullmatch(r"(encode|decode)\((.+)\)\s*->\s*(.+?)\s*:\s*(.+?)(?:\s+as\s+(\w+))?", s):
        call = f"_{m.group(1)}({_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(m.group(4))})"
        return f"{m.group(5)} = {call}" if m.group(5) else call
    head, opts = _split_top(s, ":")
    if m := re.fullmatch(r"(.+?)\s*<-\s*(.+?)\s+reset\s+(.+)", head):
        return f"_hold({_define(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    if m := re.fullmatch(r"(.+?)\s+until\s+(.+)", head):
        return f"_until({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    if m := re.fullmatch(r"(.+?)\s*\+=\s*(.+)", head):
        return f"_drive({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    if m := re.fullmatch(r"(.+?)\s+floor", head):
        return f"_floor({_expr(m.group(1))}, {_opts(opts)})"
    if m := re.fullmatch(r"(\w+)\s*=\s*(wta|register)\((.+)\)", head):
        return f'_{m.group(2)}("{m.group(1)}", {_expr(m.group(3))}, {_opts(opts)})'
    if m := re.fullmatch(r"([^=]+?)\s*=\s*(.+)", head):
        return f"_let({_define(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    if re.fullmatch(r"\w+\(.*\)", head) and opts is None:  # a function of the file, called
        return _expr(head)
    raise SyntaxError(f"not a statement: {s!r}")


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
    """A module copied `count` times; `names` are what it defines (this copy's inside its `in` blocks)."""

    def __init__(self, world: "World", name: str, count: int):
        self.world, self.name, self.count, self.names = world, name, int(count), set()

    def __getattr__(self, stem):  # tok.rec: every copy's rec
        if stem.startswith("_"):
            raise AttributeError(stem)
        return Array(self.world, stem, ())

    def __getitem__(self, k):  # tok[j].st: copy j's
        return View(self.world, (k,), None)

    def before(self, k):  # tok[<k]
        return View(self.world, (), lambda j: j < k)

    def but(self, k):  # tok[!=k]
        return View(self.world, (), lambda j: j != k)


class View:
    def __init__(self, world, prefix, keep):
        self.world, self.prefix, self.keep = world, prefix, keep

    def __getattr__(self, stem):
        if stem.startswith("_"):
            raise AttributeError(stem)
        return Array(self.world, stem, self.prefix, self.keep)


class Array:
    """Populations of one stem whose indices start with `prefix` (and whose next index `keep` keeps): one
    population once every index is given, or an array to index further or to take whole (`any(mu)`)."""

    def __init__(self, world, stem, prefix, keep=None):
        self.world, self.stem, self.prefix, self.keep = world, stem, tuple(prefix), keep

    def members(self) -> list[str]:
        n = len(self.prefix)
        made = self.world.made.get(self.stem, {})
        return [name for index, name in sorted(made.items())
                if index[:n] == self.prefix and len(index) > n and (self.keep is None or self.keep(index[n]))]

    def __getitem__(self, index):
        index = index if isinstance(index, tuple) else (index,)
        return Array(self.world, self.stem, self.prefix + tuple(int(i) for i in index))

    def __iter__(self):
        return iter([Sig(n, self.world.net) for n in self.members()])

    def signal(self) -> str:
        made = self.world.made.get(self.stem, {})
        if self.prefix in made:
            return made[self.prefix]
        if self.keep is None and not self.members():  # not made yet: named as it will be
            return self.world.name(self.stem, self.prefix)
        raise ValueError(f"{self.stem}{list(self.prefix) or ''} is an array: index it, or take any() of it")

    def __and__(self, other):
        return Sig(self.signal(), self.world.net) & other

    def __rand__(self, other):
        return other & Sig(self.signal(), self.world.net)

    def __or__(self, other):
        return Sig(self.signal(), self.world.net) | other

    def __invert__(self):
        return ~Sig(self.signal(), self.world.net)


class World:
    """What the compiled file has made: populations by stem and indices, modules, the copy being written."""

    def __init__(self, net: Net, L: Logic):
        self.net, self.L = net, L
        self.made: dict[str, dict[tuple, str]] = {}
        self.templates: dict[str, str] = {}
        self.copy: list[tuple[Module, int]] = []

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
    out = []
    for item in x:
        out += _signals(item)
    return out


def compile_net(folder, condition: str | None = None, config: LIFConfig | None = None):
    """The circuit of `folder` (its `circuit.net`, `.consts`, `.params`) for `condition`: (config, net, logic)."""
    folder = Path(folder)
    c = config or LIFConfig()
    net = Net(c)
    scope: dict = {"condition": condition}
    read_values(folder / "circuit.consts", scope)
    for name, value in list(scope.items()):  # a count of the consts is iterated as its range
        if type(value) is int:
            scope[name] = Count(value)
    read_values(folder / "circuit.params", scope)
    detect = scope.get("DETECT", {"on": 8.0, "tonic": 12.0, "silence": 8.0})
    L = Logic(net, detect={k: float(v) for k, v in detect.items()})
    world = World(net, L)
    path = folder / "circuit.net"
    code = translate(path.read_text(encoding="utf-8"))

    def opts(*sets, **values):
        out = {}
        for s in sets:
            out.update(s)
        out.update(values)
        return {k: (float(v) if isinstance(v, int) and not isinstance(v, bool) and k not in INTEGER_KEYS else v)
                for k, v in out.items()}

    def one(x) -> str:
        names = _signals(x)
        if len(names) != 1:
            raise ValueError(f"expected one population, got {len(names)}")
        return names[0]

    def declare(make, items):
        for stem, index, count in items:
            if count is None:
                make(world.define(stem, index))
            else:  # an array: x[0] to x[count - 1]
                for i in range(int(count)):
                    make(world.define(stem, index + (i,)))

    def inputs(*items):
        def make(name):
            L.source(name)
            if name == "tonic":
                L.tonic = name
        declare(make, items)

    def let(name, expr, o):
        w, veto, slow = o.pop("w", None), o.pop("veto", None), o.pop("slow", False)
        return L.let(name, expr, w=w, slow=slow, veto=veto, **o)

    def until(target, cond, o):
        w = o.pop("w")
        return L.until(one(target), cond if not isinstance(cond, Array) else one(cond), w, **o)

    def register(name, count, o):
        items, relays = L.register(name, int(count), **o)
        for k in range(int(count)):
            world.made.setdefault(name, {})[(k,)] = str(items[k])
            world.made.setdefault(f"{name}_in", {})[(k,)] = str(relays[k])

    def wta(name, inputs_, o):
        out = L.wta(name, _signals(inputs_), **o)
        for k, s in enumerate(out):
            world.made.setdefault(name, {})[(k,)] = str(s)

    scope.update({
        "_L": L, "_N": world.ref, "_D": world.define,
        "_any": lambda *xs: any_of(_signals(list(xs))), "_slow": lambda e: Or(e.items, True),
        "_opts": opts, "_module": lambda name, count: Module(world, name, count), "_enter": world.enter,
        "_names": lambda stem, template: world.templates.__setitem__(stem, template),
        "_input": inputs, "_relay": lambda *items: declare(L.relay, items),
        "_let": let, "_until": until,
        "_hold": lambda name, set_, reset, o: L.hold(name, set=one(set_), reset=one(reset), **o),
        "_drive": lambda target, source, o: L.drive(one(target), one(source), o["w"], o.get("slow", False)),
        "_floor": lambda target, o: L.floor(one(target), o["w"]),
        "_wta": wta, "_register": register,
        "_encode": lambda xs, codes, ys, o: L.encode(_signals(xs), list(codes), _signals(ys), o["w"]),
        "_decode": lambda xs, codes, ys, o: L.decode(_signals(xs), list(codes), _signals(ys), o["w"], o["veto"]),
        "_lesion": lambda name, links: net.lesion(name, *links),
    })
    tree = ast.parse(code, str(path))
    known = set(scope) | _defined(tree) | FUNCTIONS
    tree = ast.fix_missing_locations(_Names(known).visit(tree))
    exec(compile(tree, str(path), "exec"), scope)
    return c, net, L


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
