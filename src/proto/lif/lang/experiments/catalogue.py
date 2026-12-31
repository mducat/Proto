"""The catalogue of the libraries (`experiments/lib/CATALOGUE.md`), generated from the code so that it stays current.

For an agent or a person about to write a circuit: what each library already builds, so that it is reused rather than
written again. Only a library's `title` and the comments under it (its description) are written by hand; the rest is
read from its files and from the experiments that `use` it:

- its size compiled alone, its inputs, parts and lesions (`circuit.net`);
- its knobs (`?NAME` in `circuit.params`), each with its line and the comment that says why;
- the experiments that use it, with the pin of each and whether the library still has that shape;
- the surface used: each of the library's names that a user's own lines read, or bend (`until`, `+=`, `<-`, `floor`
  onto it). A library is not a function with ports: experiments extend it by reaching into it, and this says where;
- the parts written twice: a part whose lines (comments aside) appear in two experiments, a library waiting to be made.

    .venv\\Scripts\\python -m proto.lif.lang catalogue           # writes experiments/lib/CATALOGUE.md
    .venv\\Scripts\\python -m proto.lif.lang catalogue --check   # exits with 1 if it is not current (a test runs it)

A test regenerates it: a change to a library or to a user that is not followed by `catalogue` fails it.
"""

from __future__ import annotations

import ast
import re
import textwrap
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
EXPERIMENTS = ROOT / "experiments"
LIB = EXPERIMENTS / "lib"
CATALOGUE = LIB / "CATALOGUE.md"

USE = re.compile(r'\s*use\s+"(lib/[^"]+)"(?:\s*@\s*(\w+))?(?:\s+without\s+[\w\s,]+?)?\s*(#.*)?')
PART = re.compile(r'(\s*)part\s+"([^"]*)"\s*:?\s*(#.*)?')
LESION = re.compile(r'\s*lesion\s+"([^"]*)"\s*:\s*([^#]+?)\s*(#.*)?')
INPUT = re.compile(r"\s*input\s+([^#]+?)\s*(#.*)?")
KNOB = re.compile(r"\?([A-Z]\w*)")
KINDS = {".net": "net", ".consts": "consts", ".params": "params", ".protocol": "protocol"}
# the compiler's calls that define a population (`parse.translate`), and those that act on one defined elsewhere
DEFINE = {"_D", "_state", "_register", "_wta", "_module", "_ring"}
DECLARE = {"_input", "_relay"}
BEND = {"_until": "until", "_drive": "+=", "_write": "<-", "_hold": "<-", "_floor": "floor"}
WIDTH = 116


def _tracked() -> set[Path] | None:
    """The files git tracks under `experiments/`, or None without git: the catalogue describes what is committed, so
    that a folder still being written (not yet added) neither appears in it nor makes the test fail; nor does a file
    whose local changes git is told to ignore (`skip-worktree`, the playground's)."""
    import subprocess

    try:
        out = subprocess.run(["git", "ls-files", "-v", "experiments"], cwd=ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return {(ROOT / line[2:]).resolve() for line in out.stdout.splitlines() if line[0] != "S"}


def _folders() -> list[Path]:
    """Every folder of circuit files under `experiments/` that git tracks, but the pinned copies."""
    tracked = _tracked()
    return sorted({f.parent for f in EXPERIMENTS.rglob("circuit.*")
                   if ".pins" not in f.parts and "__pycache__" not in f.parts
                   and (tracked is None or f.resolve() in tracked)})


def libraries() -> list[Path]:
    """The libraries: those at the root of `lib/`, then group by group (`lib/map/tour_walk`)."""
    return sorted((f for f in _folders() if LIB in f.parents), key=lambda f: (f.parent != LIB, f))


def _used_path(text: str) -> str:
    """The library a `use` names, by the path it has now (older experiments keep the path it had)."""
    from .ids import FOLDER_ALIASES

    return FOLDER_ALIASES.get(text, text)


def _name(folder: Path) -> str:
    return folder.relative_to(EXPERIMENTS).as_posix()


def _label(folder: Path) -> str:
    from .ids import id_of

    return id_of(folder) or _name(folder)


def users(lib: Path) -> dict[Path, dict[str, str | None]]:
    """The folders that `use` the library, experiments and libraries built on it, each with the pin of each of its
    files that does (None: not pinned)."""
    out: dict[Path, dict[str, str | None]] = {}
    tracked = _tracked()
    for folder in _folders():
        for f in sorted(folder.glob("circuit.*")):
            if f.suffix not in KINDS or (tracked is not None and f.resolve() not in tracked):
                continue  # a file not committed, or one whose local changes git ignores, beside files that are tracked
            for line in f.read_text(encoding="utf-8").splitlines():
                if (m := USE.fullmatch(line)) and _used_path(m.group(1)) == _name(lib):
                    out.setdefault(folder, {})[KINDS[f.suffix]] = m.group(2)
    return dict(sorted(out.items(), key=lambda item: _sort_key(item[0])))


def _sort_key(folder: Path):
    from .ids import id_of

    ident = id_of(folder)
    if ident is None:
        return (3, _name(folder))
    m = re.match(r"([LGS])(\d+)([a-z]?)(.*)", ident)
    return ("LGS".index(m.group(1)), int(m.group(2)), m.group(3), m.group(4))


# ---- reading a .net -------------------------------------------------------------------------------------------------

def _own(path: Path) -> str:
    """A `circuit.net` without its `use` lines nor its declaration of what `&` is (blank in their place), the file's
    own statements only."""
    from ..compiler.parse import is_declaration

    return "\n".join("" if USE.fullmatch(line) or re.fullmatch(r'\s*use\s+"[^"]*".*', line)
                     or is_declaration(line) else line
                     for line in path.read_text(encoding="utf-8").splitlines())


def _expanded(path: Path) -> str:
    """A `circuit.net` with the libraries it uses expanded: what a user of it sees."""
    from ..compiler.parse import expand

    return "\n".join(expand(path)[0])


def _bases(path: Path) -> list[tuple[str, str | None]]:
    """The libraries a file `use`s, with their pins."""
    return [(_used_path(m.group(1)), m.group(2)) for line in path.read_text(encoding="utf-8").splitlines()
            if (m := USE.fullmatch(line))] if path.is_file() else []


def _tree(source: str) -> ast.Module:
    from ..compiler.parse import translate

    return ast.parse(translate(source))


def _string(node) -> str | None:
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def defined(tree: ast.Module) -> dict[str, str]:
    """The names a `.net` defines, each with what it is: input, bus, state, register, module or population."""
    out: dict[str, str] = {}
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)):
            continue
        f = node.func.id
        if f in DEFINE and node.args and (name := _string(node.args[0])):
            kind = {"_D": "population", "_wta": "population"}.get(f, f[1:])
            out.setdefault(name, kind)
        elif f in DECLARE:
            for arg in node.args:
                if isinstance(arg, ast.Tuple) and arg.elts and (name := _string(arg.elts[0])):
                    out.setdefault(name, "input" if f == "_input" else "bus")
    return out


def _names(node, modules: set[str]):
    """The populations an expression names: bare names, and `token.x` / `token[k].x` as `x`."""
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load):
            yield sub.id
        elif isinstance(sub, ast.Attribute):
            base = sub.value
            while isinstance(base, (ast.Subscript, ast.Call, ast.Attribute)):
                base = base.value if not isinstance(base, ast.Call) else base.func
            if isinstance(base, ast.Name) and base.id in modules:
                yield sub.attr


def touched(source: str, names: dict[str, str]) -> dict[str, set[str]]:
    """Of `names` (a library's), those a `.net`'s own lines use, each with how: `read`, or bent by `until`, `+=`, `<-`
    or `floor` (an inhibition, a drive, a write, a bias added to a population the library defines)."""
    tree = _tree(source)
    modules = {n for n, kind in names.items() if kind == "module"}
    own = defined(tree)
    out: dict[str, set[str]] = defaultdict(set)
    targets: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BEND and node.args:
            target = node.args[0]
            for sub in ast.walk(target):
                targets.add(id(sub))
            for name in _names(target, modules):
                if name in names and name not in own:
                    out[name].add(BEND[node.func.id])
    for node in ast.walk(tree):
        if id(node) in targets or not isinstance(node, (ast.Name, ast.Attribute)):
            continue
        for name in _names(node, modules) if isinstance(node, ast.Attribute) else (
                [node.id] if isinstance(node.ctx, ast.Load) else []):
            if name in names and name not in own and name not in modules:
                out[name].add("read")
    return dict(out)


def _inputs(source: str) -> list[str]:
    from ..compiler.parse import _commas

    out = []
    for line in source.splitlines():
        if m := INPUT.fullmatch(line):
            out += [re.sub(r"\s*:\s*", " : ", item) for item in _commas(m.group(1))]
    return out


def parts(source: str) -> list[tuple[str, list[str]]]:
    """Each `part` of a `.net`: its title and its statements (comments and blank lines left out)."""
    lines = source.splitlines()
    out = []
    for i, line in enumerate(lines):
        if not (m := PART.fullmatch(line)):
            continue
        indent, body = len(m.group(1)), []
        for later in lines[i + 1:]:
            code = later.split("#", 1)[0].rstrip()
            if not code.strip():
                continue
            if len(code) - len(code.lstrip()) <= indent:
                break
            body.append(re.sub(r"\s+", " ", code.strip()))
        out.append((m.group(2), body))
    return out


def knobs(path: Path) -> list[tuple[str, str, str]]:
    """Each `?NAME` of a values file: (name, its line's code, its line's comment)."""
    if not path.is_file():
        return []
    out, statement, comments, depth = [], [], [], 0
    for line in path.read_text(encoding="utf-8").splitlines():  # a statement over several lines read as one
        code, _, comment = line.partition("#")
        if not code.strip() and depth == 0:
            continue
        statement.append(code.strip())
        comments.append(comment.strip())
        depth += sum(code.count(c) for c in "([{") - sum(code.count(c) for c in ")]}")
        if depth > 0:
            continue
        text = re.sub(r"\s+", " ", " ".join(statement)).strip()
        why = next((c for c in comments if c), "")
        shown = text if len(text) <= 100 else text[:99] + "…"
        out += [(name, shown, why) for name in KNOB.findall(text)]
        statement, comments, depth = [], [], 0
    return out


def _description(lib: Path) -> str:
    from .ids import description_of

    if text := description_of(lib):
        return text
    for name in ("circuit.params", "circuit.consts"):  # a library of values alone: the comments that open its file
        path = lib / name
        if path.is_file():
            words = []
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.startswith("#"):
                    break
                words.append(line[1:].strip())
            if words:
                return " ".join(w for w in words if w)
    return ""


def _size(lib: Path) -> tuple[str, str] | None:
    """(the size of the library's circuit compiled alone, its shape), or None for a library of values."""
    if not (lib / "circuit.net").is_file():
        return None
    import logging
    import warnings

    from ..compiler.compile import shape_of
    from ..compiler.compile import compile_net

    logging.getLogger("brian2").setLevel(logging.ERROR)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _, net, _ = compile_net(lib)
        circuit = net.circuit()
    neurons = sum(p.size for p in circuit.populations)
    return (f"{len(circuit.populations)} populations, {neurons} neurons, {len(circuit.projections)} projections",
            shape_of(lib))


# ---- writing it -----------------------------------------------------------------------------------------------------

def _wrap(text: str) -> str:
    return "\n".join(textwrap.wrap(re.sub(r"\s+", " ", text), WIDTH)) if text else ""


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def _entry(lib: Path) -> list[str]:
    from .ids import title_of

    name = _name(lib)
    title = title_of(lib)
    out = [f"## {name}" + (f": {title}" if title else ""), ""]
    if description := _description(lib):
        out += [_wrap(description), ""]
    files = ", ".join(f.name for f in sorted(lib.glob("circuit.*")))
    size = _size(lib)
    out.append(f"- **Files**: {files}")
    if bases := _bases(lib / "circuit.net"):
        out.append("- **Builds on**: " + ", ".join(f"`{b}`" + (f" @{pin}" if pin else "") for b, pin in bases)
                   + ": what follows is its own; its users also see all of the libraries it builds on")
    if size:
        out.append(f"- **Size**, compiled alone: {size[0]}; shape `{size[1]}`")
    net = lib / "circuit.net"
    source = _own(net) if net.is_file() else ""
    if inputs := _inputs(source):
        out.append(f"- **Inputs**: {', '.join(f'`{i}`' for i in inputs)}")
    if source:
        out.append(f"- **Parts**: {'; '.join(t for t, _ in parts(source))}")
    lesions = [m for line in source.splitlines() if (m := LESION.fullmatch(line))]
    if lesions:
        out.append("- **Lesions**: " + "; ".join(f'"{m.group(1)}" cuts `{m.group(2)}`' for m in lesions))

    used = users(lib)
    out += ["", f"**Used by** ({len(used)})", ""]
    if used:
        from .ids import title_of as title_of_user

        out += ["| Experiment | Title | Pins |", "|---|---|---|"]
        for folder, pins in used.items():
            shown = []
            for kind, pin in pins.items():
                text = f"{kind} @{pin}" if pin else f"{kind} (not pinned)"
                if kind == "net" and pin and size and not size[1].startswith(pin):
                    text += f" (stale: now {size[1]})"
                shown.append(text)
            out.append(f"| {_label(folder)} | {_cell(title_of_user(folder) or '')} | {', '.join(shown)} |")
    else:
        out.append("No experiment uses it.")

    found = knobs(lib / "circuit.params") + knobs(lib / "circuit.consts")
    if found:
        also = f"; those of {', '.join(f'`{b}`' for b, _ in _bases(lib / 'circuit.params'))} apply too"             if _bases(lib / "circuit.params") else ""
        out += ["", f"**Knobs** ({len(found)}), as written (`tune --knob NAME=...`){also}", "",
                "| Knob | Line | Why |", "|---|---|---|"]
        out += [f"| `?{k}` | `{_cell(code)}` | {_cell(comment)} |" for k, code, comment in found]

    if source:
        names = defined(_tree(_expanded(net)))
        surface: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
        for folder in used:
            user_net = folder / "circuit.net"
            if not user_net.is_file() or "net" not in used[folder]:
                continue
            for n, hows in touched(_own(user_net), names).items():
                for how in hows:
                    surface[n][how].add(_label(folder))
        out += ["", "**Surface used**: the library's names its users' own lines touch", ""]
        if surface:
            def bent(n):
                return any(h != "read" for h in surface[n])

            order = sorted(surface, key=lambda n: (not bent(n), -len(set().union(*surface[n].values())), n))
            out += ["| Name | Kind | Bent by | Read by |", "|---|---|---|---|"]
            for n in order:
                hows = surface[n]
                bends = "; ".join(f"`{h}` {', '.join(sorted(hows[h], key=_id_key))}"
                                  for h in ("until", "+=", "<-", "floor") if h in hows)
                reads = ", ".join(sorted(hows.get("read", ()), key=_id_key))
                out.append(f"| `{n}` | {names[n]} | {bends} | {reads} |")
            untouched = sorted(n for n, kind in defined(_tree(source)).items() if n not in surface and kind != "module")
            out += ["", _wrap(f"Not touched by any user ({len(untouched)}): " + ", ".join(untouched) + ".")]
        else:
            out.append("None: its users add no lines of their own.")
    return out


def _id_key(label: str):
    m = re.match(r"L(\d+)([a-z]?)(.*)", label)
    return (0, int(m.group(1)), m.group(2), m.group(3)) if m else (1, label)


def duplicates() -> list[tuple[list[str], str, list[str]]]:
    """Parts written twice: (their statements, a title, the folders that hold them), for parts of three statements
    or more that appear in two folders or more (the experiments' own lines and the libraries')."""
    seen: dict[tuple[str, ...], dict[str, str]] = defaultdict(dict)
    for folder in _folders():
        net = folder / "circuit.net"
        if not net.is_file():
            continue
        for title, body in parts(_own(net)):
            if len(body) >= 3:
                seen[tuple(body)].setdefault(_label(folder) if LIB not in folder.parents else _name(folder), title)
    out = []
    for body, where in seen.items():
        if len(where) >= 2 and any(not w.startswith("lib/") for w in where):  # an experiment among them
            labels = sorted(where, key=_id_key)
            out.append((list(body), where[labels[0]], labels))
    return sorted(out, key=lambda d: [_id_key(x) for x in d[2]])


def render() -> str:
    out = ["# Catalogue of the libraries", "",
           _wrap("Generated by `python -m proto.lif.lang catalogue` from the code (`proto.lif.lang.experiments."
                 "catalogue`): do not edit it, edit the libraries and run it again; a test fails when it is not "
                 "current. Only each library's `title` and the comments under it are written by hand. A library is "
                 "not a function with ports: its users `use` it whole and reach into it, which *Surface used* lists "
                 "(read: a user's lines read the name; bent: they add an `until`, `+=`, `<-` or `floor` onto it). "
                 "How to write and share a library: `experiments/lib/README.md`, `docs/netlang.md`."), ""]
    from .ids import title_of

    group = None
    for lib in libraries():
        if lib.parent != group:
            group = lib.parent
            out += [*([""] if out[-1] else []), "**At the root**" if group == LIB else f"**`{_name(group)}/`**", ""]
        out.append(f"- `{_name(lib)}`" + (f": {title_of(lib)}" if title_of(lib) else "") + f", used by {len(users(lib))}")
    for lib in libraries():
        out += [""] + _entry(lib)
    twice = duplicates()
    out += ["", "## Parts written twice", "",
            _wrap("Parts of three statements or more whose lines (comments aside) appear in two folders, one of them an "
                  "experiment: a library waiting to be made once both are reported, or, where a library already holds "
                  "it, one that a new experiment would `use` (older experiments keep their own lines; "
                  "`docs/netlang.md`, \"Libraries\")."), ""]
    if twice:
        for body, title, where in twice:
            out.append(f"- \"{title}\" ({len(body)} statements): {', '.join(where)}")
    else:
        out.append("None.")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> None:
    import argparse
    import sys

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang catalogue", description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="exit with 1 if experiments/lib/CATALOGUE.md is not current")
    args = parser.parse_args(argv)
    text = render()
    current = CATALOGUE.read_text(encoding="utf-8") if CATALOGUE.is_file() else ""
    if args.check:
        if text != current:
            print(f"{CATALOGUE.relative_to(ROOT)} is not current: run `python -m proto.lif.lang catalogue`")
            sys.exit(1)
        print(f"{CATALOGUE.relative_to(ROOT)} is current")
        return
    CATALOGUE.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {CATALOGUE.relative_to(ROOT)} ({len(libraries())} libraries)")


if __name__ == "__main__":
    main()
