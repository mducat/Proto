"""A circuit as one block, to be read: `circuit.net` and every library under it, the lines gathered by the population
they define or change.

    .venv\\Scripts\\python -m proto.lif.lang flat L101                # results/flat/L101.net
    .venv\\Scripts\\python -m proto.lif.lang flat L101 --bare --print  # without the comments, on the terminal

`--expanded` gives the lines in the order of the files, so what is done to one population stays spread over the
libraries. Here a population stands where it is defined, under its part, followed by every line that writes into it,
inhibits it or sets its floor, whichever file holds that line; each line ends with its file and number and its own
comment. The lines outside the modules come first, then one `in token:` a module with the same parts inside; a
population declared on one side and changed on the other has a group on each, which point to each other
(`--declarations`: each part's declarations first, then the rest). What the
circuit does not have is left out: the lines a `use ... without` takes out, and the parts a constant turns off (an
`if` on constants goes, its lines stay or go with it; an `if` on a loop's index stays).

The view is generated and made to be read, never edited or used by an experiment: the sources are the files it names.
It is checked all the same: with the writes into a population declared on the other side put last (the compiler wants
a state declared before it is written), it compiles to the circuit's own shape (`tests/test_lang_flat.py`).
`a & b` is the conjunction by a veto and `a while b` the gate in the whole view, also for the lines of the files that
declare `gate conjunctions` and write both `&`.
"""

from __future__ import annotations

import re
import sys
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

from ..compiler.parse import DECLARED, _commas, _split_top, expand
from ..compiler.values import _strip

DECLARATION = re.compile(r"(state|input|bus)\s+(.+)")
HEAD = re.compile(r"(module|register|ring|channel|names)\s+(\w+)")


@dataclass
class Line:
    """A statement of the circuit: its text, the blocks around it, its part, its comment, where it is written."""

    text: str
    blocks: tuple[str, ...]
    part: str
    above: list[list[str]]  # the paragraphs of comments above it in its file
    origin: str
    name: str = ""  # what it defines or changes
    defines: bool = False
    own: list[str] = field(default_factory=list)  # its comment, on its line in its file (and those that go on under it)

    @property
    def section(self) -> str:
        """The module it is written in (`in token:`), when that is its outermost block; "" for the others."""
        return self.blocks[0] if self.blocks and self.blocks[0].startswith("in ") else ""


@dataclass
class Flat:
    title: str = ""
    about: list[str] = field(default_factory=list)  # the comments under the circuit's own title
    files: dict[str, str] = field(default_factory=dict)  # each file's name -> its title, the circuit's own first
    lines: list[Line] = field(default_factory=list)
    indices: dict[str, str] = field(default_factory=dict)  # `index k : MODULES`: the last one read holds
    lesions: list[Line] = field(default_factory=list)
    top: list[str] = field(default_factory=list)  # `module`, `agents`, `only`: what the whole circuit reads
    parts: dict[str, list[str]] = field(default_factory=dict)  # a part -> the comment above it
    taken_out: int = 0
    off: int = 0


def executed(folder, condition: str | None):
    """`compile_net`, and the numbers of the lines of the expanded file that ran: what the constants left on
    (`sys.monitoring`, Python 3.12 on)."""
    from ..compiler.compile import _compile_net  # compiled here, not read from the cache: its lines must run
    from .page import resolve

    path, ran = str(resolve(str(folder)) / "circuit.net"), set()
    tool, watch = sys.monitoring.PROFILER_ID, sys.monitoring

    def line(code, number):
        if code.co_filename == path:
            ran.add(number)
        return watch.DISABLE  # once per line is enough

    watch.use_tool_id(tool, "flat")
    try:
        watch.register_callback(tool, watch.events.LINE, line)
        watch.set_events(tool, watch.events.LINE)
        compiled = _compile_net(resolve(str(folder)), condition)
    finally:
        watch.set_events(tool, 0)
        watch.free_tool_id(tool)
    return compiled, ran


def _stem(target: str) -> str:
    """The name a target is gathered under: `token[!=k].recruited` -> `recruited`, `word[0, R_AT]` -> `word`."""
    return re.sub(r"\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]", "", target).strip().split(".")[-1]


def _split_names(text: str) -> list[tuple[str, str, bool]]:
    """A statement as (text, the name it is gathered under, whether it defines it); `state a, b cleared by c` is one
    statement per name."""
    if m := re.match(r"state\s+(\w+(?:\s*,\s*\w+)+)(.*)", text):
        return [(f"state {name}{m.group(2)}", name, True) for name in _commas(m.group(1))]
    if m := DECLARATION.fullmatch(text):
        if m.group(1) == "state":
            return [(text, re.match(r"\w+", m.group(2)).group(), True)]
        return [(f"{m.group(1)} {item}", re.match(r"\w+", item).group(), True) for item in _commas(m.group(2))]
    if m := HEAD.match(text):
        return [(text, m.group(2), m.group(1) != "names")]
    head = _split_top(re.sub(r"\s+as\s+\w+\s*$", "", text), ":")[0]
    if m := re.fullmatch(r"(?:encode|decode)\(.+\)\s*->\s*(.+)", head):
        return [(text, _stem(m.group(1)), False)]
    if m := re.match(r"(.+?)\s*(<~|<-|\+=|\buntil\b|\bfloor\b)", head):
        return [(text, _stem(m.group(1)), bool(re.search(r"\sreset\s", head)))]
    if m := re.match(r"([^=]+?)\s*=", head):
        return [(text, _stem(m.group(1)), True)]
    return [(text, re.match(r"\w+", text).group(), False)]  # a function of the file, called


def _conjunctions(text: str, gates: bool) -> str:
    """The compiler's marks written back (`a & _GATE & b` -> `a while b`). `gates`: the file writes the gate as `&`;
    a conjunction of two signals (not one and vetoes) becomes `while`."""
    if "_GATE" in text or "_BOTH" in text:
        return text.replace(" & _GATE & ", " while ").replace("& _BOTH &", "&")
    if not gates or "&" not in text:
        return text
    i = text.index("&")
    start, depth = 0, 0
    for j in range(i - 1, -1, -1):  # back to what opens the conjunction: a bracket, a comma, the operator of the line
        depth += text[j] in ")]"
        depth -= text[j] in "(["
        if depth < 0 or depth == 0 and (text[j] in ",|:" or text[j] == "=" or text[j:j + 2] in ("<-", "<~")):
            start = j + (2 if text[j] == "<" else 1)
            break
    end, depth = len(text), 0
    for j in range(i, len(text)):
        depth += text[j] in "(["
        depth -= text[j] in ")]"
        if depth < 0 or depth == 0 and text[j] in ",|:":
            end = j
            break
    terms, depth, last = [], 0, start
    for j in range(start, end):
        depth += text[j] in "(["
        depth -= text[j] in ")]"
        if depth == 0 and text[j] == "&":
            terms.append(text[last:j].strip())
            last = j + 1
    terms.append(text[last:end].strip())
    if sum(not t.startswith("!") for t in terms) < 2:
        return text
    return text[:i].rstrip() + " while " + text[i + 1:].lstrip()


def _own_files(origins) -> dict[str, tuple[str, str, bool]]:
    """Each file of the circuit: its short name, its title, whether its `&` is the gate."""
    from ..compiler.logic import _short
    from ..compiler.parse import GATES

    out = {}
    for file, _ in origins:
        if file not in out:
            text = Path(file).read_text(encoding="utf-8")
            title = re.search(r'^title\s+"([^"]*)"', text, re.M)
            out[file] = (_short(file).rsplit("/circuit.net", 1)[0], title.group(1) if title else "",
                         any(GATES.fullmatch(line) for line in text.splitlines()))
    return out


def gather(folder, ran: set[int], constants: set[str]) -> Flat:
    """The circuit's statements, read from its expanded file: those in `ran`, each with its blocks, part and comment.
    `constants`: the names of its `.consts` and `.params`, which an `if` left out may read."""
    from .page import resolve

    path = resolve(str(folder)) / "circuit.net"
    lines, origins, _ = expand(path)
    files = _own_files(origins)
    flat = Flat(title=files[str(path)][1], files={name: title for name, title, _ in files.values()})
    stack: list[tuple[int, str | None, str]] = []  # the blocks open: indent, text (None: left out), part
    above: list[str] = []
    pending: list[list[str]] = []
    last: list[str] | None = None
    last_column, titled = 0, None
    for n, (raw, (file, number)) in enumerate(zip(lines, origins), 1):
        code = _strip(raw)
        body, indent = code.strip(), len(raw) - len(raw.lstrip())
        comment = raw[len(code):].strip().lstrip("#").strip()
        if not body:
            if not raw.strip():
                above, pending, last, titled = [], [], None, None
            elif raw.strip().startswith("# ----") or DECLARED.fullmatch(raw.strip().lstrip("# ")):
                above, last = [], None
            elif titled is not None:  # a file's description, under its title: the circuit's own is kept
                if titled == str(path):
                    flat.about.append(raw.strip().lstrip("#").strip())
            elif last is not None and indent > last_column:  # a line's comment, going on under it
                last.append(comment)  # `last`: the paragraph of the line just read
            else:
                above.append(comment)
            continue
        if body.startswith("title "):
            titled = file
            continue
        titled = None
        while stack and stack[-1][0] >= indent:
            stack.pop()
        part = next((p for _, _, p in reversed(stack) if p), "")
        if m := re.fullmatch(r'part\s+"([^"]*)"\s*:?', body):
            stack.append((indent, None, m.group(1)))
            if above:
                flat.parts.setdefault(m.group(1), []).extend(above)
            above, last = [], None
            continue
        own = [comment] if comment else []
        said, above = [*pending, above], []
        pending, last, last_column = [], own, indent + 3
        if body.endswith(":") and re.match(r"(in|for|if|def)\b", body):
            keep = body
            if m := re.fullmatch(r"if\s+(.+?)\s*:", body):
                read = set(re.findall(r"[A-Za-z_]\w*", re.sub(r'"[^"]*"', "", m.group(1)))) - {"and", "or", "not", "in", "None"}
                keep = None if read <= constants else body
            stack.append((indent, keep, ""))
            pending = [*said, own]  # a block's comments go above its first line
            continue
        if body.startswith("pass"):
            flat.taken_out += "# without" in raw
            continue
        if re.match(r"switches\b", body):
            continue
        if m := re.match(r"index\s+(.+)", body):
            for item in _commas(m.group(1)):
                name, count = _split_top(item, ":")
                flat.indices[name] = count
            continue
        if re.match(r"(agents|only|module)\b", body):
            flat.top.append(f"{body:<{COMMENT}}# [{files[file][0]}:{number}]")
            continue
        if n not in ran:
            flat.off += 1
            continue
        name, _, gates = files[file]
        blocks = tuple(text for _, text, _ in stack if text)
        for i, (text, stem, defines) in enumerate(_split_names(_conjunctions(body, gates))):
            line = Line(text, blocks, part, said if i == 0 else [], f"{name}:{number}", stem, defines, own)
            (flat.lesions if body.startswith("lesion ") else flat.lines).append(line)
    return flat


def ordered(flat: Flat, compiled: bool = False) -> list[list[Line]]:
    """The statements by population: its definition, then what is done to it, in the order of the files. The lines
    written in a module (`in token:`) come after the others, the module's, part by part; a population defined on one
    side and changed on the other has a group on each side. `compiled`: those other groups after all the rest, so that
    the view compiles (a write into a state comes after its declaration; `tests/test_lang_flat.py`)."""
    groups: dict[tuple[str, str], list[Line]] = {}
    defined = {line.name for line in flat.lines if line.defines}
    for line in flat.lines:
        name = line.name
        if name not in defined and name.endswith("_in") and name[:-3] in defined:
            name = name[:-3]  # `reached_in`: the relays of the register `reached`
        groups.setdefault((line.section, name), []).append(line)
    sections = list(dict.fromkeys(["", *(line.section for line in flat.lines)]))
    parts = list(dict.fromkeys(line.part for line in flat.lines))
    position = {id(line): i for i, line in enumerate(flat.lines)}
    out = []
    for lines in groups.values():
        lines.sort(key=lambda line: not line.defines)
        out.append(lines)
    elsewhere = {(line.section, line.name) for line in flat.lines if line.defines}
    return sorted(out, key=lambda lines: (compiled and (lines[0].section, groups_name(lines)) not in elsewhere
                                          and groups_name(lines) in defined, sections.index(lines[0].section), parts.index(lines[0].part),
                                          position[id(lines[0])]))


def groups_name(lines: list[Line]) -> str:
    name = lines[0].name
    return name[:-3] if name.endswith("_in") and not lines[0].defines and len(name) > 3 else name


COMMENT = 76  # the column of the comments on the lines
WIDTH = 150


def _with_comment(code: str, line: Line, bare: bool) -> list[str]:
    """A line of the view: the statement, then on its right where it is written and its own comment."""
    column = max(COMMENT, len(code) + 2)
    text = f"[{line.origin}]" + ("" if bare or not line.own else " " + " ".join(line.own))
    wrapped = textwrap.wrap(text, max(WIDTH - column - 2, 40), subsequent_indent="  ")
    return [f"{code:<{column}}# {wrapped[0]}", *(f"{'':<{column}}# {w}" for w in wrapped[1:])]


DECLARATION_LINE = re.compile(r"(state|register|bus|input|ring)\b")


def render(flat: Flat, head: list[str], bare: bool = False, compiled: bool = False, declarations: bool = False) -> str:
    """The view as text. `declarations`: in each part its declarations first, then a blank line and the rest, with
    no other blank line."""
    out = [f'title "{flat.title}"', *(f"# {x}".rstrip() for x in head)]
    if not bare and flat.about:
        out += ["#", *(f"# {x}".rstrip() for x in flat.about)]
    out += ["", *flat.top]
    out += [f"index {name} : {count}" for name, count in flat.indices.items()]
    groups = ordered(flat, compiled)
    where: dict[str, dict[str, Line]] = {}  # a population -> its first line in each section
    for lines in groups:
        where.setdefault(lines[0].name, {}).setdefault(lines[0].section, lines[0])
    section, part, open_blocks, spaced, seen = None, None, (), True, set()

    def write(line: Line, note: str = ""):
        nonlocal open_blocks
        blocks = line.blocks[1:] if line.section else line.blocks
        base = (1 if line.section else 0) + (1 if part else 0)
        same = 0
        while same < min(len(open_blocks), len(blocks)) and open_blocks[same] == blocks[same]:
            same += 1
        for i in range(same, len(blocks)):
            out.append("    " * (base + i) + blocks[i])
        open_blocks = blocks
        pad = "    " * (base + len(blocks))
        for paragraph in () if bare else [*line.above, *([[note]] if note else [])]:
            out.extend(textwrap.wrap(" ".join(paragraph), WIDTH - len(pad) - 2, initial_indent=pad + "# ",
                                     subsequent_indent=pad + "# "))
        out.extend(_with_comment(pad + line.text, line, bare))

    chunks: list[list[list[Line]]] = []  # the groups of a part, in a section
    for lines in groups:
        if not chunks or (chunks[-1][0][0].section, chunks[-1][0][0].part) != (lines[0].section, lines[0].part):
            chunks.append([])
        chunks[-1].append(lines)
    for chunk in chunks:
        first = chunk[0][0]
        if first.section != section:
            section, part = first.section, None
            if section:
                out += ["", "", section]
        part, open_blocks, spaced = first.part, (), True
        indent = "    " if section else ""
        out.append("")
        if part:
            if not bare and part not in seen:
                out += textwrap.wrap(" ".join(flat.parts.get(part, [])), WIDTH - len(indent) - 2,
                                     initial_indent=indent + "# ", subsequent_indent=indent + "# ")
            out.append(f'{indent}part "{part}"')
        seen.add(part)
        notes = {}
        for lines in chunk:
            others = [s for s in where[lines[0].name] if s != section]
            if others and lines[0].defines:
                notes[id(lines[0])] = "also changed under " + " and ".join(
                    f"`{s}` below" if s else "the lines outside the modules" for s in others)
            elif others:
                notes[id(lines[0])] = f"{lines[0].name}: declared at {where[lines[0].name][others[0]].origin}"
        if declarations:
            declared = [line for lines in chunk for line in lines if DECLARATION_LINE.match(line.text)]
            rest = [line for lines in chunk for line in lines if not DECLARATION_LINE.match(line.text)]
            for line in declared:
                write(line, notes.get(id(line), ""))
            if declared and rest:
                out.append("")
                open_blocks = ()
            for line in rest:
                write(line, notes.get(id(line), ""))
            continue
        for lines in chunk:
            if len(lines) > 1 and not spaced:
                out.append("")
            for i, line in enumerate(lines):
                write(line, notes.get(id(line), ""))
            spaced = len(lines) > 1
            if spaced:
                out.append("")
    if flat.lesions:
        section, part, open_blocks = "", "lesions", ()
        out += ["", 'part "lesions"']
        for line in flat.lesions:
            write(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).rstrip() + "\n"


def flat_view(folder, condition: str | None = None, bare: bool = False, compiled: bool = False,
              declarations: bool = False) -> str:
    """The circuit of `folder` as one block (this module's docstring)."""
    from ...circuit import fingerprint
    from ..compiler.compile import _values
    from ..experiments.ids import label
    from .page import resolve

    folder = resolve(str(folder))
    (c, net, _), ran = executed(folder, condition)
    flat = gather(folder, ran, set(_values(folder, condition)))
    circuit = net.circuit(condition)
    groups = ordered(flat)
    several = sum(len({line.origin.rsplit(":", 1)[0] for line in lines}) > 1 for lines in groups)
    libraries = [f"  {name}: {title}" for name, title in list(flat.files.items())[1:]]
    head = [f"Generated by `python -m proto.lif.lang flat {label(folder).split(' ')[0]}"
            + (f' --condition "{condition}"' if condition else "") + "`: to be read, not edited nor used.",
            f"{len(circuit.populations)} populations, {sum(p.size for p in circuit.populations)} neurons, "
            f"{len(circuit.projections)} projections; fingerprint {fingerprint(circuit, c)}.",
            f"{len(flat.lines)} statements on {len(groups)} names; {several} names are written in several files, gathered "
            f"here. Left out: {flat.off} lines turned off by a constant, {flat.taken_out} taken out by a `without`.",
            *(["Libraries, from the nearest to the base:", *libraries] if libraries else [])]
    return render(flat, head, bare, compiled, declarations)


def main(argv: list[str] | None = None) -> None:
    import argparse

    from ..experiments.ids import label
    from .page import resolve

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang flat", description="A circuit as one block, its "
                                     "lines gathered by population.")
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None)
    parser.add_argument("--bare", action="store_true", help="without the comments of the sources")
    parser.add_argument("--declarations", action="store_true",
                        help="in each part, its declarations first, then the rest after a blank line")
    parser.add_argument("--print", action="store_true", dest="shown", help="on the terminal, no file")
    parser.add_argument("--out", default=None, help="the file written (default results/flat/ID.net)")
    args = parser.parse_args(argv)
    text = flat_view(args.folder, args.condition, args.bare, declarations=args.declarations)
    if args.shown:
        print(text, end="")
        return
    name = re.sub(r"[^\w.]+", "_", label(resolve(args.folder)).split(" ")[0])
    out = Path(args.out or f"results/flat/{name}.net")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"{out}: {len(text.splitlines())} lines")
