"""Short names and groups for the parts of a circuit, for the pages only: a part is named in `circuit.net` by the
sentence that says what it does (`part "the next supposition: the least doubted token listed and not ruled out"`),
too long for a list, a row of the score or a node drawn small.

By default a part's short name is cut from its sentence and its group is the folder of the file that writes it
(`bound_links`). A folder can say better in a file `parts.names` beside its `circuit.net`:

    # the pages' names for this library's parts
    group Supposing and doubt
        next supposition = the next supposition
        ways = module way

After `=`, the part's name or its start, or `module` and a module's name (its count is added: `ways ×4`). The names
of the libraries a circuit `use`s come with them; an experiment's own file has the last word. The file is no
`circuit.*`: neither the compiler, nor a pin, nor a run's key in the cache reads it, so naming a part changes no
fingerprint and runs nothing again.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

FILE = "parts.names"
LONGEST = 34  # characters of a name cut from a sentence
USE = re.compile(r'^\s*use\s+"([^"]+)"(?:\s*@\s*(\w+))?', re.M)


def read(path: Path) -> list[tuple[str, str, str]]:
    """The entries of a `parts.names`: (the part's name or its start, or `module x`; its short name; its group)."""
    out, group = [], None
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        if text.startswith("group ") and "=" not in text:
            group = text[len("group "):].strip()
            continue
        short, equals, part = (x.strip() for x in text.partition("="))
        if not (short and equals and part):
            raise ValueError(f"{path}:{number}: `group NAME`, or `short name = the part's name`, not {text!r}")
        if group is None:
            raise ValueError(f"{path}:{number}: a name before the first `group`")
        out.append((part, short, group))
    return out


def of_folder(folder: Path) -> list[tuple[str, str, str]]:
    """The entries that hold for a folder's circuit: those of the libraries it `use`s, the deepest first, then its own."""
    from ..lang.compiler.values import find_folder

    out, seen = [], set()

    def visit(here: Path) -> None:
        if here.resolve() in seen:
            return
        seen.add(here.resolve())
        net = here / "circuit.net"
        for m in USE.finditer(net.read_text(encoding="utf-8")) if net.is_file() else []:
            try:
                visit(Path(find_folder(here, m.group(1), m.group(2), "net")))
            except (FileNotFoundError, ValueError):  # a library gone: its parts keep the names cut from their sentences
                pass
        if (here / FILE).is_file():
            out.extend(read(here / FILE))

    visit(Path(folder))
    return out


def cut(part: str) -> str:
    """A part's short name from its sentence: what comes before its first `:`, `,`, `;` or parenthesis, at most
    `LONGEST` characters, cut between two words."""
    text = part.removeprefix("in ") if re.fullmatch(r"in \w+ ×\d+", part) else part
    text = re.split(r"[:;,]\s|\s\(", text, maxsplit=1)[0].strip() or part
    if len(text) <= LONGEST:
        return text
    return (text[:LONGEST].rsplit(" ", 1)[0] or text[:LONGEST - 1]).rstrip() + "…"


def named(graph: dict, entries: list[tuple[str, str, str]] = ()) -> dict:
    """What the pages call the parts of a blueprint (`Net.graph()`, `statement_graph`): {"names": {part: [short name,
    group]}, "groups": [in the order shown]}, the parts with no entry named by default."""
    files: dict[str, Counter] = {}
    for node in graph["nodes"]:
        files.setdefault(node["part"], Counter())[(node.get("where") or "").rsplit("/", 1)[0]] += 1
    modules = graph.get("modules") or {}
    order = list(dict.fromkeys([*(p for p in graph.get("parts") or [] if p in files), *files]))
    names, taken = {}, set()
    for part in order:
        module = modules.get(part)
        own = f"module {module['name']}" if module else part
        found = [e for e in entries if (own == e[0] if module else own.startswith(e[0]))]
        if found:  # the longest start; of two as long, the last read (the experiment's own)
            _, short, group = max(enumerate(found), key=lambda x: (len(x[1][0]), x[0]))[1]
            short = f"{short} ×{module['count']}" if module else short
        else:
            short, group = cut(part), files[part].most_common(1)[0][0] or "circuit"
            if short in taken:  # two sentences that start alike: more of the second
                short = part if len(part) <= 2 * LONGEST else part[:2 * LONGEST].rsplit(" ", 1)[0] + "…"
        taken.add(short)
        names[part] = [short, group]
    used = {group for _, group in names.values()}
    asked = [g for g in dict.fromkeys(e[2] for e in entries) if g in used]
    return {"names": names, "groups": asked + [g for g in dict.fromkeys(g for _, g in names.values()) if g not in asked]}
