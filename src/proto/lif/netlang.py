"""The text form of circuits (`.net`, `.params`, `.consts`), compiled to the logic of `proto.lif.logic`.

A circuit is a folder: `circuit.net` (the logic, no values), `circuit.consts` (what changes the graph: counts, codes,
permutations) and `circuit.params` (what changes only quantities: weights, drives). `compile_net(folder, condition)`
reads the three and gives `(config, net, logic)`, as an experiment's `net_of` does; `build(folder)` gives the
`build(condition)` an `Experiment` takes. The design: `docs/design/network_dsl.md`.

`circuit.net`, one statement a line, blocks by indentation:

    part "writing: recruitment"             # a named block (`net.part`)
    for k in MODULES:                       # a loop at compile time (an int counts from 0); `if` too
        input obj_{i}, rel_{r}              # inputs; `relay x` a population driven only by the wiring
        rec_{k} = in_on & free_{k} & !in_off : GATE, veto=VETO    # an equation, its values after the colon
        free_{k} = !taken_{k}               # a NOT (the input named `tonic` drives it)
        leave_{k} = slow(any(rec_{j} for j in MODULES if j != k)) : w=LEAVE      # an OR
        mu_{k}_{u} <- w{k}_{u} reset clear_prog : UNIT                           # a latch, set and reset
        last_{k} until drop_{k} : w=RESET   # an inhibition apart from the reset
        taken_set_{k} += taken_by_{k} : w=WANT                                   # one more input
        mu_{k}_{u} floor : w=FLOOR          # the tonic input against it
    msel = wta(match_{k} for k in MODULES) : SEL                                 # msel_0, msel_1, ...
    register res[MODULES] : ITEM            # res_0... held, written through res_in_0...
    encode((obj_{i} for i in OBJECTS), CODES) -> (f_{u} for u in UNITS) : w=FEATURE
    decode((abus_{u} for u in ID_UNITS), IDS) -> (res_in_{k} for k in MODULES) : w=DECODE, veto=ID_VETO as id_vetoes
    lesion "no veto": id_vetoes             # projections a condition removes

A name with `{expression}` in it is a population named by its indices (`st_in_{j}_{KEY[r][u]}`: the permutation is
the index). `&` is a gate (the left operand the source), `!` a NOT or a veto, `any(...)` an OR. Every statement
expands as `proto.lif.logic` documents, at once and in the order written, so a circuit written in the order of the
`Net` calls it replaces is the same circuit (one fingerprint).

`circuit.consts` and `circuit.params`: `NAME = value` a line, Python expressions with `condition` (the condition
compiled) in scope, `{key: value}` for a set of values, `a | b` to change some of a set, `x ?NAME` an override from
the environment (a number: the variable's value; a set: `key=value,...`), `use "../other"` that folder's file first.
A set's values read as `WIRE.floor`.
"""

from __future__ import annotations

import ast
import builtins
import os
import re
from pathlib import Path

from .config import LIFConfig
from .logic import Logic, Or, Sig, any_of
from .net import Net

TEMPLATE = re.compile(r"(?<![\w\"'])([A-Za-z_]\w*(?:\{[^{}]*\}\w*)+)")
INTEGER_KEYS = {"size", "hold_size"}


class Count(int):
    """A count of `.consts`: an int that iterates as its range (`for i in OBJECTS`, in a loop or inside `any`)."""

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


class _AsValues(ast.NodeTransformer):
    """Every `{...}` of a values file as a `Values`, so that its values read as attributes."""

    def visit_Dict(self, node):
        self.generic_visit(node)
        return ast.Call(ast.Name("Values", ast.Load()), [node], [])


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


def _expr(text: str) -> str:
    """An expression of the notation as Python: named populations as signals, `!` as `~`."""
    text = TEMPLATE.sub(lambda m: f'S(f"{m.group(1)}")', text)
    text = re.sub(r"!(?!=)", "~", text)
    return re.sub(r"\bany\(", "ANY(", re.sub(r"\bslow\(", "SLOW(", text))


def _name(text: str) -> str:
    """A name, perhaps with indices, as a Python string."""
    text = text.strip()
    if not re.fullmatch(r"[A-Za-z_][\w{}\[\]+\-*/ ]*", text):
        raise SyntaxError(f"not a name: {text!r}")
    return f'f"{text}"' if "{" in text else f'"{text}"'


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


def _statement(s: str) -> str:
    if m := re.fullmatch(r'part\s+("[^"]*")\s*:?', s):
        return f"with L.part({m.group(1)}):"
    if m := re.fullmatch(r"for\s+(.+?)\s+in\s+(.+?)\s*:", s):
        return f"for {m.group(1)} in _iter({_expr(m.group(2))}):"
    if m := re.fullmatch(r"if\s+(.+?)\s*:", s):
        return f"if {_expr(m.group(1))}:"
    if m := re.fullmatch(r"(input|relay)\s+(.+)", s):
        return f"_{m.group(1)}({', '.join(_name(n) for n in _commas(m.group(2)))})"
    if m := re.fullmatch(r"register\s+(\w+)\[(.+?)\]\s*(?::\s*(.*))?", s):
        return f'_register("{m.group(1)}", {_expr(m.group(2))}, {_opts(m.group(3))})'
    if m := re.fullmatch(r'lesion\s+("[^"]*")\s*:\s*(.+)', s):
        return f"_lesion({m.group(1)}, {m.group(2)})"
    if m := re.fullmatch(r"(encode|decode)\((.+)\)\s*->\s*(.+?)\s*:\s*(.+?)(?:\s+as\s+(\w+))?", s):
        call = f"_{m.group(1)}({_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(m.group(4))})"
        return f"{m.group(5)} = {call}" if m.group(5) else call
    head, opts = _split_top(s, ":")
    if m := re.fullmatch(r"(\S+)\s*<-\s*(.+?)\s+reset\s+(.+)", head):
        return f"_hold({_name(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    if m := re.fullmatch(r"(\S+)\s+until\s+(.+)", head):
        return f"_until({_name(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    if m := re.fullmatch(r"(\S+)\s*\+=\s*(.+)", head):
        return f"_drive({_name(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    if m := re.fullmatch(r"(\S+)\s+floor", head):
        return f"_floor({_name(m.group(1))}, {_opts(opts)})"
    if m := re.fullmatch(r"(\S+)\s*=\s*wta\((.+)\)", head):
        return f"_wta({_name(m.group(1))}, ({_expr(m.group(2))}), {_opts(opts)})"
    if m := re.fullmatch(r"(\S+)\s*=\s*(.+)", head):
        return f"_let({_name(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    raise SyntaxError(f"not a statement: {s!r}")


def _commas(text: str) -> list[str]:
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        depth += ch in "([{"
        depth -= ch in ")]}"
        if ch == "," and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    return [p.strip() for p in parts + [text[start:]] if p.strip()]


def _signals(code: str, scope: dict, path: str = "<net>") -> set[str]:
    """The plain names the translated code reads that nothing defines: populations named without indices."""
    tree = ast.parse(code, path)
    stored = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    loaded = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    return {n for n in loaded - stored if n not in scope and not hasattr(builtins, n)}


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
    path = folder / "circuit.net"
    code = translate(path.read_text(encoding="utf-8"))

    def opts(*sets, **values):
        out = {}
        for s in sets:
            out.update(s)
        out.update(values)
        return {k: (float(v) if isinstance(v, int) and not isinstance(v, bool) and k not in INTEGER_KEYS else v)
                for k, v in out.items()}

    def sig(name):
        return L.sig(name)

    def inputs(*names):
        for name in names:
            L.source(name)
            if name == "tonic":
                L.tonic = name

    def let(name, expr, o):
        w, veto, slow = o.pop("w", None), o.pop("veto", None), o.pop("slow", False)
        return L.let(name, expr, w=w, slow=slow, veto=veto, **o)

    def until(target, cond, o):
        w = o.pop("w")
        return L.until(target, cond, w, **o)

    helpers = {
        "L": L, "S": sig, "ANY": lambda xs: any_of(list(xs)), "SLOW": lambda e: Or(e.items, True),
        "_iter": lambda x: range(x) if isinstance(x, int) else x, "_opts": opts,
        "_input": inputs, "_relay": lambda *names: [L.relay(n) for n in names],
        "_let": let, "_until": until,
        "_hold": lambda name, set_, reset, o: L.hold(name, set=set_, reset=reset, **o),
        "_drive": lambda target, source, o: L.drive(target, source, o["w"], o.get("slow", False)),
        "_floor": lambda target, o: L.floor(target, o["w"]),
        "_wta": lambda name, xs, o: L.wta(name, list(xs), **o),
        "_register": lambda name, count, o: L.register(name, count, **o),
        "_encode": lambda xs, codes, ys, o: L.encode(list(xs), list(codes), list(ys), o["w"]),
        "_decode": lambda xs, codes, ys, o: L.decode(list(xs), list(codes), list(ys), o["w"], o["veto"]),
        "_lesion": lambda name, links: net.lesion(name, *links),
    }
    scope.update(helpers)
    for name in _signals(code, scope, str(path)):
        scope[name] = Sig(name, net)
    exec(compile(code, str(path), "exec"), scope)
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
