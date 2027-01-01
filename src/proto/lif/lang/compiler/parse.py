"""A `.net` translated line for line into Python that calls the compiler's functions (`compile`), so that an error
points at the `.net` line."""

from __future__ import annotations

import ast
import dataclasses
import re
from pathlib import Path

from .values import _bare_keys, _strip, find_folder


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
    """An expression of the notation as Python: `tok[<k]`, `tok[>k]` and `tok[!=k]` as views of a module, `!` as
    `~`."""
    text = re.sub(r"\[\s*<\s*([^\]]+?)\s*\]", r".before(\1)", text)
    text = re.sub(r"\[\s*>\s*([^\]]+?)\s*\]", r".after(\1)", text)
    text = re.sub(r"\[\s*!=\s*([^\]]+?)\s*\]", r".but(\1)", text)
    text = re.sub(r"!(?!=)", "~", text)
    text = re.sub(r"\s+while\s+", " & ", text)  # `cue while seen`: cue relayed while seen fires, as `cue & seen`
    for word in ("any", "slow", "encode", "decode", "permute", "unpermute", "weights"):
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


USE = re.compile(r'(\s*)use\s+"([^"]+)"(?:\s*@\s*(\w+))?(?:\s+without\s+(\w+(?:\s*,\s*\w+)*))?\s*(#.*)?')


def _without(lines: list[str], names: list[str], where: str) -> tuple[list[str], dict[str, int]]:
    """The lines of a library with every statement that names one of `names` taken out (`use "lib" without a, b`):
    its definition, what is written into it, what reads it. Each becomes a `pass` that keeps the line as a comment,
    so that the lines keep their numbers and a block left empty still stands. Inputs or buses declared
    together (`input a, b`) lose the ones named and keep the others; a declaration of several states or registers
    (`state a, b`) is refused: it would take the others with it."""
    out, counts = [], dict.fromkeys(names, 0)
    for line in lines:
        code = _strip(line)
        words = set(re.findall(r"[A-Za-z_]\w*", re.sub(r'"[^"]*"', "", code)))
        hit = [n for n in names if n in words]
        if not hit or not code.strip() or code.strip().endswith(":"):
            out.append(line)
            continue
        several = re.match(r"(\s*)(input|bus)\s+(\w+(?:\s*,\s*\w+)+)\s*(:.*)?$", code)
        if several and not set(hit) - set(_commas(several.group(3))):
            # inputs or buses declared together: the ones named go, the others stay declared
            kept = [n for n in _commas(several.group(3)) if n not in hit]
            for n in hit:
                counts[n] += 1
            head, rest = several.group(1), f" {several.group(4)}" if several.group(4) else ""
            out.append(f"{head}{several.group(2)} {', '.join(kept)}{rest}  # without {', '.join(hit)}" if kept
                       else f"{head}pass  # without {', '.join(hit)}: {code.strip()}")
            continue
        if re.match(r"\s*(state|input|bus|register)\b[^:]*,", code):
            raise SyntaxError(f"{where}: `without {hit[0]}` would take out a declaration of several names: "
                              f"{code.strip()!r}")
        for n in hit:
            counts[n] += 1
        indent = line[:len(line) - len(line.lstrip())]
        out.append(f"{indent}pass  # without {', '.join(hit)}: {code.strip()}")
    for n, c in counts.items():
        if not c:
            raise NameError(f"{where}: `without {n}`: no line of the library names {n}")
    return out, counts


DECLARED = re.compile(r"\s*(gate|safe) conjunctions\s*(#.*)?")
GATES = re.compile(r"\s*gate conjunctions\s*(#.*)?")
SAFE_BY_DEFAULT = True
SHARED = re.compile(r"\s*shared names\s*(#.*)?")
HOMONYMS = re.compile(r"\s*homonyms\s+(\w+(?:\s*,\s*\w+)*)\s*(#.*)?")


def is_declaration(line: str) -> bool:
    """Whether a line only says how its file is read (`gate conjunctions`, `shared names`, `homonyms a, b`)."""
    return any(p.fullmatch(line) for p in (DECLARED, SHARED, HOMONYMS))


@dataclasses.dataclass
class File:
    """A `circuit.net` of an expanded circuit, for the check of its names (`names.check_homonyms`)."""

    shared: bool = False  # it declares `shared names`: written before two files could not define one name
    homonyms: set = dataclasses.field(default_factory=set)  # the names it declares `homonyms`
    uses: set = dataclasses.field(default_factory=set)  # the files it `use`s, by path


def _marked(line: str) -> str:
    """A line of a file whose `&` is the conjunction by a veto (every file that does not declare `gate
    conjunctions`), its operators marked for the compiler: `a & b` a conjunction by a veto (`_BOTH`), `a while b` the
    gate by disinhibition (`_GATE`). The lines that hold no expression are left."""
    code, sep, comment = line.partition("#")
    if re.match(r"\s*(part|title|lesion|use|only)\b", code) or '"' in code:
        return line
    if re.search(r"\swhile\s", code):
        code = re.sub(r"\s+while\s+", " & _GATE & ", code, count=1)
    elif "&" in code:
        code = code.replace("&", "& _BOTH &", 1)
    return code + sep + comment


def _own(lines: list[str]) -> list[str]:
    """A file's own lines as the compiler reads them. A file that declares `gate conjunctions` (the circuits written
    before the conjunction by a veto was the language's) keeps `a & b` and `a while b` as one operator, the gate by
    disinhibition; in any other `a & b` is a conjunction by a veto and `a while b` the gate. The declaration is the
    file's own, not that of what it uses; it becomes a comment (as `safe conjunctions`, the declaration of the
    conjunction by a veto before it was the default, still accepted). `shared names` and `homonyms a, b`, read by
    `expand_files`, become comments too."""
    gates = any(GATES.fullmatch(line) for line in lines)
    safe = not gates and (SAFE_BY_DEFAULT or any(DECLARED.fullmatch(line) for line in lines))
    out = []
    for line in lines:
        if DECLARED.fullmatch(line):
            out.append(re.sub(r"(gate|safe) conjunctions", r"# \1 conjunctions", line, count=1))
        elif is_declaration(line):
            out.append(re.sub(r"(shared|homonyms)", r"# \1", line, count=1))
        else:
            out.append(_marked(line) if safe else line)
    return out


def expand(path: Path, seen: tuple = ()) -> tuple[list[str], list[tuple[str, int]], list[tuple[Path, str]]]:
    """A `circuit.net` with every `use "folder"` replaced by that folder's `circuit.net`, expanded in turn, between
    two comment lines: (its lines, where each comes from as (file, line), the pins `use "folder" @ shape` asks)."""
    return expand_files(path, seen)[:3]


def expand_files(path: Path, seen: tuple = ()) -> tuple[list[str], list[tuple[str, int]], list[tuple[Path, str]], dict[str, File]]:
    """`expand`, and the files it read, by path, each with what it declares of its names and the files it uses."""
    path = Path(path)
    if path.resolve() in seen:
        raise RecursionError(f"{path} uses itself: {' -> '.join(str(p) for p in seen)}")
    lines, origins, pins = [], [], []
    own = path.read_text(encoding="utf-8").splitlines()
    me = File(any(SHARED.fullmatch(line) for line in own),
              {name for line in own if (m := HOMONYMS.fullmatch(line)) for name in _commas(m.group(1))})
    files = {str(path): me}
    own = _own(own)  # this file's own `&` and `while`, not those of what it uses
    for n, line in enumerate(own, 1):
        m = USE.fullmatch(line)
        if not m:
            lines.append(line)
            origins.append((str(path), n))
            continue
        indent, folder = m.group(1), find_folder(path.parent, m.group(2), m.group(3), "net")
        if m.group(3):  # pinned: the folder as it is if its shape still matches, else its copy kept at that shape
            from .compile import shape_of
            from ..experiments.pins import resolve_pin

            folder = resolve_pin(folder, m.group(3), "net", shape_of, m.group(2), f"{path}: ")
            pins.append((folder, m.group(3)))
        inner, inner_origins, inner_pins, inner_files = expand_files(folder / "circuit.net", seen + (path.resolve(),))
        me.uses.add(str(folder / "circuit.net"))
        files.update(inner_files)
        note = ""
        if m.group(4):  # `without a, b`: the library's statements naming them taken out, for this user to write its own
            inner, counts = _without(inner, _commas(m.group(4)), f'{path}:{n}: use "{m.group(2)}"')
            note = "; without " + ", ".join(f"{k} ({c} lines)" for k, c in counts.items())
        lines.append(f"{indent}# ---- from {m.group(2)}/circuit.net" + (f" (pinned at {m.group(3)})" if m.group(3)
                                                                         else "") + note + " ----")
        origins.append((str(path), n))
        lines += [indent + x if x.strip() else x for x in inner]
        origins += inner_origins
        lines.append(f"{indent}# ---- end of {m.group(2)}/circuit.net ----")
        origins.append((str(path), n))
        pins += inner_pins
    return lines, origins, pins, files


INDEX = re.compile(r"index\s+(.+)")
# statements a free index does not loop over: blocks and declarations
BLOCKS = re.compile(r"(part|module|in|state|register|names|def|for|if|elif|else|input|bus|lesion|index|use|title|only|agents|channel|"
                    r"switches)\b")
SWITCHES = re.compile(r"switches\s+([A-Z]\w*(?:\s*,\s*[A-Z]\w*)*)")  # the constants that turn a library's parts on


def switched(source: str) -> str | None:
    """The statements of a `.net` that declares `switches`, or a function it never calls itself (one it gives to who uses it),
    without comments, title and part names; None for any other. A part that is off as the library gives it, or a function
    not called, is not in the library's shape: this says whether it changed.
    What the file declares of its names (`shared names`, `homonyms`) makes nothing and is left out."""
    lines = [_strip(raw).rstrip() for raw in source.splitlines() if not (SHARED.fullmatch(raw) or HOMONYMS.fullmatch(raw))]
    text = "\n".join(lines)
    given = any(len(re.findall(rf"\b{name}\s*\(", text)) == 1 for name in re.findall(r"(?m)^\s*def\s+(\w+)\s*\(", text))
    if not given and not any(SWITCHES.fullmatch(line.strip()) for line in lines):
        return None
    return "\n".join(re.sub(r'part\s+"[^"]*"', "part", line) for line in lines
                     if line.strip() and not line.startswith("title"))


def translate(source: str) -> str:
    """`.net` source as Python, line for line (so that errors point at the `.net` line). A statement that uses a
    free index (`index r : RELATIONS`) that no loop around it binds is run for each of its values."""
    lines = [_strip(raw) for raw in source.splitlines()]
    free = {}  # a free index -> what it counts
    for line in lines:
        if m := INDEX.fullmatch(line.strip()):
            for item in _commas(m.group(1)):
                name, count = _split_top(item, ":")
                if count is None or not re.fullmatch(r"[a-z_]\w*", name):
                    raise SyntaxError(f"index {item!r}: write `index r : COUNT`")
                free[name] = _expr(count)
    out, bound = [], []  # bound: (indent, names) of the loops and functions around the line
    for line in lines:
        body = line.lstrip()
        indent = line[:len(line) - len(body)]
        if not body:
            out.append("")
            continue
        while bound and len(bound[-1][0]) >= len(indent):
            bound.pop()
        if INDEX.fullmatch(body):
            out.append(indent + "pass")
            continue
        text = _statement(body)
        if m := re.fullmatch(r"for\s+(.+?)\s+in\s+.+:", body):
            bound.append((indent, set(re.findall(r"\w+", m.group(1)))))
        elif m := re.fullmatch(r"def\s+\w+\((.*)\)\s*:", body):
            bound.append((indent, set(re.findall(r"\w+", m.group(1)))))
        elif re.fullmatch(r"in\s+\w+\s*:", body):
            bound.append((indent, {"k"}))
        elif free and not BLOCKS.match(body):
            taken = set().union(*(names for _, names in bound))
            words = set(re.findall(r"(?<![.\w])([a-z_]\w*)\b(?!\s*\()", re.sub(r'"[^"]*"', "", body)))
            loose = [name for name in free if name in words and name not in taken]
            if loose:
                text = f"for ({', '.join(loose)},) in _free({', '.join(free[n] for n in loose)}): {text}"
        out.append(indent + text)
    return "\n".join(out)


def _declared(items: str) -> str:
    """`a, b` or `x : N, y : M` or `x[i]`, as arguments of `_input` and `_relay` (`bus`): (stem, indices, count or None)."""
    out = []
    for item in _commas(items):
        name, count = _split_top(item, ":")
        out.append(f"({_define(name)[3:-1]}, {_expr(count) if count else 'None'})")
    return ", ".join(out)


def _atleast_call(text: str):
    """`(n, xs) | y | z`, after `atleast`: ((n, xs), [y, z]), or None."""
    depth = 0
    for i, ch in enumerate(text):
        depth += ch in "([{"
        depth -= ch in ")]}"
        if depth == 0:
            break
    args, tail = _commas(text[1:i]), text[i + 1:].strip()
    if len(args) != 2 or (tail and not tail.startswith("|")):
        return None
    return args, [t.strip() for t in _bars(tail[1:])] if tail else []


def _bars(text: str) -> list[str]:
    """`a | b` cut at its `|` outside brackets."""
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        depth += ch in "([{"
        depth -= ch in ")]}"
        if ch == "|" and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    return parts + [text[start:]]


def _axis(stem: str, count: str | None) -> str:
    """A call telling the compiler what an array declared counts (`OBJECTS`), so that the view names its index."""
    return f'_axis("{stem}", {count.strip()!r}); ' if count else ""


def _statement(s: str) -> str:
    if s == "pass":  # a library's line taken out by `use ... without name`
        return "pass"
    if re.fullmatch(r'title\s+"[^"]*"', s):  # the circuit's title (`proto.lif.lang.experiments.ids`): it makes nothing
        return "pass"
    if SWITCHES.fullmatch(s):  # what a pin covers beside the shape (`compile.shape_of`): it makes nothing
        return "pass"
    if m := re.fullmatch(r'part\s+("[^"]*")\s*:?', s):
        return f"with _L.part({m.group(1)}):"
    if m := re.fullmatch(r"module\s+(\w+)\s*:\s*(.+?)(?:\s*,\s*cleared by\s+(.+))?", s):
        module = f'{m.group(1)} = _module("{m.group(1)}", {_expr(m.group(2))}, {_clears(m.group(3))})'
        return _axis(m.group(1), m.group(2)) + module
    if m := re.fullmatch(r"in\s+(\w+)\s*:", s):
        return f"for k in _enter({m.group(1)}):"
    if m := re.fullmatch(r"state\s+(\w+(?:\s*,\s*\w+)*)(?:\s*:\s*(\S+))?(?:\s+until\s+(.+?))?(?:\s+cleared by\s+(.+))?",
                         s):  # `state a, b : N cleared by c`: each name a state, the same size, until and clears
        until = _expr(m.group(3)) if m.group(3) else "None"
        size = _expr(m.group(2)) if m.group(2) else "None"
        return "; ".join(_axis(name, m.group(2)) + f'_state("{name}", {size}, {until}, {_clears(m.group(4))})'
                         for name in _commas(m.group(1)))
    if m := re.fullmatch(r"register\s+(\w+)\s*:\s*(\S+)(?:\s+cleared by\s+(.+))?", s):
        register = f'_register("{m.group(1)}", {_expr(m.group(2))}, {_clears(m.group(3))}, None)'
        return _axis(m.group(1), m.group(2)) + register
    if m := re.fullmatch(r"ring\s+(\w+)\s*:\s*(\S+)\s+started by\s+(.+?)\s+stopped by\s+(.+)", s):
        # `ring beat : N started by go stopped by halt`: phases that follow one another by themselves (L33's clock)
        ring = f'_ring("{m.group(1)}", {_expr(m.group(2))}, {_expr(m.group(3))}, {_expr(m.group(4))})'
        return _axis(m.group(1), m.group(2)) + ring
    if m := re.fullmatch(r'names\s+(\w+)\s+("[^"]*")', s):
        return f'_names("{m.group(1)}", {m.group(2)})'
    if m := re.fullmatch(r"def\s+(\w+)\((.*)\)\s*:", s):
        return f"def {m.group(1)}({m.group(2)}):"
    if m := re.fullmatch(r"for\s+(.+?)\s+in\s+(.+?)\s*:", s):
        return f"for {m.group(1)} in {_expr(m.group(2))}:"
    if m := re.fullmatch(r"if\s+(.+?)\s*:", s):
        return f"if {_expr(m.group(1))}:"
    if m := re.fullmatch(r"(input|bus)\s+(.+)", s):
        axes = "".join(_axis(re.match(r"\s*(\w+)", name).group(1), count)
                       for name, count in (_split_top(item, ":") for item in _commas(m.group(2))))
        return axes + f"_{'input' if m.group(1) == 'input' else 'relay'}({_declared(m.group(2))})"
    if m := re.fullmatch(r'only\s+("[^"]*"(?:\s*,\s*"[^"]*")*)', s):  # a bench: the circuit cut to these parts
        return f"_only({m.group(1)})"
    if m := re.fullmatch(r'agents\s+("\w+"(?:\s*,\s*"\w+")+)', s):  # the circuit is one agent's: the run has one of each
        return f"_agents({m.group(1)})"
    if m := re.fullmatch(r"channel\s+(\w+)\s*<-\s*(\w+)\s*:\s*(.+)", s):  # what the others' `said` drives in an agent
        return f'_channel("{m.group(1)}", "{m.group(2)}", {_opts(m.group(3))})'
    if m := re.fullmatch(r'lesion\s+("[^"]*")\s*:\s*(.+)', s):  # paths to cut points, or lists of projections
        items = [f'"{i}"' if re.fullmatch(r"\w+(\[\d+\])?(\.\w+)+", i) else i for i in _commas(m.group(2))]
        return f"_lesion({m.group(1)}, {', '.join(items)})"
    if m := re.fullmatch(r"(encode|decode)\((.+)\)\s*->\s*(.+?)\s*:\s*(.+?)(?:\s+as\s+(\w+))?", s):  # older form
        call = f"_{m.group(1)}_into({_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(m.group(4))})"
        return f"{m.group(5)} = {call}" if m.group(5) else call
    s, alias = (s[:m.start()], m.group(1)) if (m := re.search(r"\s+as\s+(\w+)\s*$", s)) else (s, None)
    head, opts = _split_top(s, ":")
    out = None
    if m := re.fullmatch(r"(.+?)\s*<~\s*(.+?)\s+when\s+(.+?)(?:\s+cleared by\s+(.+))?", head):
        # `layer <~ port when writing cleared by wipe`: synapses from `port` onto each population of `layer`, written
        # in one go while `port`, the population and `writing` fire together, erased by `wipe` (`motifs.bind`)
        out = (f"_bind({_expr(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_clears(m.group(4))}, "
               f"{_opts(opts)})")
    elif m := re.fullmatch(r"(.+?)\s*<~\s*(.+?)\s+scaled\s+by\s+(.+)", head):  # a modulator on what they transmit
        out = f"_scaled({_expr(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s*<~\s*(.+?)\s+cleared by\s+(.+)", head):
        # `layer <~ port cleared by wipe` (no `when`): one more clear for synapses declared elsewhere (a library's)
        out = f"_unbind({_expr(m.group(1))}, {_expr(m.group(2))}, {_clears(m.group(3))})"
    elif m := re.fullmatch(r"(.+?)\s*<-\s*(.+?)\s+reset\s+(.+)", head):
        out = f"_hold({_define(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s*<-\s*(.+)", head):
        out = f"_write({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s+until\s+(.+?)\s+balanced", head):  # inhibition whose weight is learned
        out = f"_balance({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s+until\s+(.+)", head):  # `x until a, b`: an inhibition from each, as two lines
        out = "; ".join(f"_until({_expr(m.group(1))}, {_expr(c)}, {_opts(opts)})" for c in _commas(m.group(2)))
    elif m := re.fullmatch(r"(.+?)\s*\+=\s*(.+?)\s+punished\s+by\s+(.+)", head):  # and what takes from it at once
        out = f"_punished({_expr(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s*\+=\s*(.+?)\s+unmarked\s+by\s+(.+)", head):  # and what ends its marks
        out = f"_unmarked({_expr(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s*\+=\s*(.+?)\s+rewarded\s+by\s+(.+)", head):  # learned from a late reward
        out = f"_rewarded({_expr(m.group(1))}, {_expr(m.group(2))}, {_expr(m.group(3))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s*\+=\s*(.+)", head):
        out = f"_drive({_expr(m.group(1))}, {_expr(m.group(2))}, {_opts(opts)})"
    elif m := re.fullmatch(r"(.+?)\s+floor", head):
        out = f"_floor({_expr(m.group(1))}, {_opts(opts)})"
    elif (m := re.fullmatch(r"([^=]+?)\s*=\s*atleast(\(.+)", head)) and (call := _atleast_call(m.group(2))):
        (n, source), others = call
        extra = "".join(f", {_expr(o)}" for o in others)
        out = f"_atleast({_define(m.group(1))}, {_expr(n)}, {_expr(source)}, {_opts(opts)}{extra})"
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

    def visit_FunctionDef(self, node):
        """A function's arguments are its own: outside it a name they bear is a population's (a library's function is called from a file that does not know how it names them)."""
        outer, self.known = self.known, self.known | {a.arg for a in ast.walk(node.args) if isinstance(a, ast.arg)}
        node = self.generic_visit(node)
        self.known = outer
        return node

    visit_Lambda = visit_FunctionDef


def _defined(tree, arguments: bool = True) -> set[str]:
    """The names the code defines: assigned, loop variables, functions and (unless told not to) their arguments."""
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    if arguments:
        names |= {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg)}
    return names | {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
