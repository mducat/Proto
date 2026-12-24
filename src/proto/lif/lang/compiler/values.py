"""The values files of a circuit, `circuit.consts` and `circuit.params`: Python expressions, `{key: value}` sets,
`x ?NAME` overrides from the environment, `use "../other"` (`@ print`: pinned at the print of its values), roles (`token.unit : UNIT, floor=2`) and the default
values of a kind of statement (`default gate : GATE`), under those of each role."""

from __future__ import annotations

import ast
import os
import re
from pathlib import Path

INTEGER_KEYS = {"size", "hold_size"}


class Count(int):
    """A count of `.consts`: an int that iterates as its range (`for i in OBJECTS`)."""

    def __iter__(self):
        return iter(range(self))


class Values(dict):
    """A set of values; `WIRE.floor` reads `WIRE["floor"]`, even for a key named as a method of dict (`T.clear`,
    `T.copy`)."""

    def __getattribute__(self, key):
        if not key.startswith("__") and dict.__contains__(self, key):
            return dict.__getitem__(self, key)
        return super().__getattribute__(key)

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


DEFAULT = re.compile(r"default\s+(\w+)\s*:\s*(.+)")
# the kinds of statement a `default KIND : values` line gives values to, under those of each role
KINDS = {"gate", "and", "any", "not", "state", "register", "wta", "drive", "floor", "until", "atleast", "input", "bind", "ring"}
NAME = r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*"
ROLE = re.compile(rf"({NAME}(?:\s*,\s*{NAME})*)\s*:\s*(.+)")  # a role, or several with the same values
BLOCK = re.compile(r"in\s+(\w+)\s*:")  # `in token:`: the roles indented under it are the module's


def find_folder(base: Path, folder: str, pin: str | None = None, kind: str = "") -> Path:
    """The folder a `use "folder"` names: relative to `base` if it starts with `.`; else the first folder of that
    name in `base` or the folders above it (`use "lib/inputs"`: `experiments/lib/inputs` from anywhere under
    `experiments/`); or an experiment's id (`use "L65"`, `proto.lif.lang.experiments.ids`), wherever its folder is. A
    folder with no circuit file is not one: `lib/map`, where a group of libraries now stands, is the library it was."""
    from ..experiments.ids import ALIASES, FOLDER_ALIASES, find, is_circuit, is_id
    from ..experiments.pins import origin

    if is_id(folder):
        return find(folder)
    base = origin(base)  # a copy of a pinned folder (`proto.lif.lang.experiments.pins`) resolves from the folder it came from
    if folder.startswith(".") or Path(folder).is_absolute():
        if (base / folder).is_dir() or Path(folder).name.lower() not in ALIASES:
            return base / folder
    else:
        for above in [base, *base.resolve().parents]:
            if is_circuit(above / folder):
                return above / folder
    if folder in FOLDER_ALIASES:  # a folder renamed since (`ids.FOLDER_ALIASES`)
        return find_folder(base, FOLDER_ALIASES[folder], pin, kind)
    if Path(folder).name.lower() in ALIASES:  # a folder's name from before the ids (`use "../l62"`), moved since
        return find(Path(folder).name)
    if pin:  # a folder gone since it was pinned: its copy, if one is kept
        import warnings

        from ..experiments.pins import kept

        if (copy := kept(kind, pin)) is not None:
            warnings.warn(f'use "{folder}" @ {pin}: no such folder any more; the copy kept at {pin} is used', stacklevel=2)
            return copy
    raise FileNotFoundError(f'use "{folder}": no folder {folder} in {base} or above it')


def read_values(path: Path, scope: dict, seen: set | None = None) -> dict:
    """A `.consts` or `.params` file read into `scope` (and returned), its `use`s first; its roles
    (`token.unit : UNIT, floor=2`; `unit, link : STORE` several roles, the same values; under `in token:`, the
    roles indented are the module's, `unit` for `token.unit`) into `scope["_roles"]`."""
    seen = seen if seen is not None else set()
    if not path.exists() or path.resolve() in seen:
        return scope
    seen.add(path.resolve())
    lines, depth, module = [], 0, None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = _strip(raw)
        if depth == 0 and line and not line[0].isspace():
            module = None  # a line not indented ends an `in` block
        if depth == 0 and (m := BLOCK.fullmatch(line.strip())):
            if line[0].isspace():
                raise SyntaxError(f"{path}: `{line.strip()}` inside another block")
            module, line = m.group(1), ""
        elif depth == 0 and module and line.strip() and not ROLE.fullmatch(line.strip()):
            raise SyntaxError(f"{path}: under `in {module}:`, only roles (`unit : STORE`): {line.strip()!r}")
        elif depth == 0 and (m := re.fullmatch(r'use\s+"([^"]+)"(?:\s*@\s*(\w+))?', line.strip())):
            used = find_folder(path.parent, m.group(1), m.group(2), path.suffix[1:]) / path.name
            if m.group(2):  # pinned: the folder as it is if it still prints so, else its copy kept at that print
                from ..experiments.pins import resolve_pin

                used = resolve_pin(used.parent, m.group(2), path.suffix[1:],
                                   lambda f: values_print(f / path.name, scope, seen), m.group(1), f"{path}: ") / path.name
            read_values(used, scope, seen)
            line = ""
        elif depth == 0 and (m := DEFAULT.fullmatch(line.strip())):
            if m.group(1) not in KINDS:
                raise SyntaxError(f"{path}: default {m.group(1)}: the kinds are {', '.join(sorted(KINDS))}")
            line = f'_default("{m.group(1)}", {m.group(2)})'
        elif depth == 0 and (m := ROLE.fullmatch(line.strip())) and "=" not in line.split(":")[0]:
            names = [n.strip() if module is None else f"{module}.{n.strip()}" for n in m.group(1).split(",")]
            line = f'_role({names!r}, {m.group(2)})'
        depth += sum(line.count(c) for c in "([{") - sum(line.count(c) for c in ")]}")
        lines.append(line)
    tree = _AsValues().visit(ast.parse(_overrides(_bare_keys("\n".join(lines))), str(path)))
    scope.setdefault("_override", _override)
    scope.setdefault("Values", Values)
    roles = scope.setdefault("_roles", {})
    scope.setdefault("_role", lambda names, *sets, **values: roles.update(dict.fromkeys(names, _merge(*sets, **values))))
    defaults = scope.setdefault("_defaults", {})
    scope.setdefault("_default", lambda kind, *sets, **values: defaults.__setitem__(kind, _merge(*sets, **values)))
    exec(compile(ast.fix_missing_locations(tree), str(path), "exec"), scope)
    return scope


def values_print(path: Path, scope: dict, seen: set | None = None, digits: int = 12) -> str:
    """The print a `use "folder" @ ...` of a values file pins: a hash of what reading `path` (its own `use`s
    included) adds to `scope` or changes in it (the names it binds, its roles, its defaults), as written: no
    variable of the environment, no condition."""
    import hashlib
    import json

    s = {k: v for k, v in scope.items() if k not in ("_role", "_default", "__builtins__")}
    s.update(condition=None, _roles={}, _defaults={}, _override=lambda value, name: value)
    plain = (int, float, str, bool, dict, list, tuple, type(None))
    before = {k: v for k, v in s.items() if isinstance(v, plain)}
    key = None
    if _PRINTS is not None:  # within one compilation, a library pinned at several depths is printed once
        key = (str(path), tuple(sorted(map(str, seen or ()))), digits,
               json.dumps({k: v for k, v in before.items() if not k.startswith("_")}, sort_keys=True, default=str))
        if key in _PRINTS:
            return _PRINTS[key]
    read_values(path, s, set(seen or ()))
    names = {k: v for k, v in s.items() if not k.startswith("_") and isinstance(v, plain)
             and (k not in before or before[k] != v)}
    data = {"names": names, "roles": s["_roles"], "defaults": s["_defaults"]}
    text = json.dumps(data, sort_keys=True, default=str)
    out = hashlib.sha256(text.encode()).hexdigest()[:digits]
    if key is not None:
        _PRINTS[key] = out
    return out


_PRINTS: dict | None = None  # the prints made in the compilation under way (`printing_once`), None outside one


class printing_once:
    """Within it, `values_print` keeps what it printed: the files are not read again for the same path, scope and
    seen (a chain of pinned libraries printed each level's whole chain again, 638 times for L83)."""

    def __enter__(self):
        global _PRINTS
        self.outer = _PRINTS
        if _PRINTS is None:
            _PRINTS = {}

    def __exit__(self, *exc):
        global _PRINTS
        _PRINTS = self.outer


def _strip(line: str) -> str:
    """A line without its comment (a `#` outside quotes)."""
    quote = None
    for i, ch in enumerate(line):
        if ch in "\"'":
            quote = None if quote == ch else quote or ch
        elif ch == "#" and quote is None:
            return line[:i].rstrip()
    return line.rstrip()
