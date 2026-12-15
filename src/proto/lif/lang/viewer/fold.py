"""What a `Logic` wrote, folded for reading: the copies a loop made (names and expressions alike but for their
numbers) as one line with their count, each number that varies named by the loop variable that took its values."""

import re


def view(logic) -> str:
    """What was written, as equations, block by block; the copies made in a loop (names and expressions alike
    but for their numbers) folded into one line with their count, each varying number named by the loop
    variable of the file that runs over it (`k` a module's copy, `r` a free index), or by a letter."""
    lines, last_part = [], object()
    folded: dict[tuple, list] = {}
    for part, name, written, *origin in logic.equations:
        key = (part, _fold(_collapse(name)[0]), _fold(_collapse(written)[0]))
        folded.setdefault(key, []).append((name, written, origin[0] if origin else None))
    for (part, _, _), members in folded.items():
        if part != last_part:
            lines.append(f"{part}:")
            last_part = part
        first_name, first = _indexed(members, logic.axes)
        count = f"   (x{len(members)})" if len(members) > 1 else ""
        sep = " " if first.startswith(("<-", "<~", "+=", "until", "floor", "atleast")) else " = "
        lines.append(f"  {first_name}{sep}{first}{count}")
    return "\n".join(lines)


def origin_view(logic) -> str:
    """Each line of the file, with the populations it made (copies folded as in `view`): where a population of
    the compiled circuit comes from."""
    by_line: dict[tuple, list] = {}
    for name, origin in logic.origins.items():
        if origin is not None:
            by_line.setdefault(origin[:3], []).append((name, origin))
    out = []
    files = list(dict.fromkeys(file for file, _, _ in by_line))  # in the order they are first used
    for (file, n, text), made in sorted(by_line.items(), key=lambda kv: (files.index(kv[0][0]), kv[0][1])):
        groups: dict[str, list] = {}
        for name, origin in made:
            groups.setdefault(_fold(name), []).append((name, "", origin))
        names = []
        for members in groups.values():
            shown = _indexed(members, logic.axes)[0]
            names.append(shown + (f" (x{len(members)})" if len(members) > 1 else ""))
        out.append(f"{_short(file)}:{n}  {text}\n    " + ", ".join(names))
    return "\n".join(out)


def _short(file: str) -> str:
    """A path as its folder and name (`l62/circuit.net`)."""
    import os
    from pathlib import Path

    return "/".join(Path(os.path.normpath(file)).parts[-2:])


ANY = re.compile(r"any\(([^()]*)\)")


def _collapse(text: str) -> tuple[str, list[frozenset]]:
    """`text` with each `any(x_0, x_2, x_5)` whose operands differ by one number written `any(x_\x01)`, and the
    numbers each stands for."""
    sets = []

    def one(m):
        operands = [o.strip() for o in m.group(1).split(",") if o.strip()]
        parts = [re.split(r"(\d+)", o) for o in operands]
        if not operands or len({tuple(p[0::2]) for p in parts}) != 1 or len(parts[0]) < 2:
            return m.group(0)
        numbers = [p[1::2] for p in parts]
        varying = [i for i in range(len(numbers[0])) if len({n[i] for n in numbers}) > 1]
        if len(varying) > 1:
            return m.group(0)
        at = varying[0] if varying else len(numbers[0]) - 1
        template = list(parts[0])
        template[2 * at + 1] = "\x01"
        sets.append(frozenset(int(n[at]) for n in numbers))
        return "any(" + "".join(template) + ")"

    return ANY.sub(one, text), sets


def _axes_at(text: str, axes: dict) -> dict[int, str]:
    """Where each index of a population stands in `text` (its position) -> the letter of that index of its array
    (`axes`: `object` -> [o]; `unit_3_5` -> k for 3, u for 5); the numbers of a suffix (`_w0`) have none."""
    out = {}
    for m in re.finditer(r"[A-Za-z_][A-Za-z0-9_]*", text):
        at, stem, axis, letters = m.start(), [], None, None
        for part in m.group(0).split("_"):
            if part.isdigit():
                if axis is None:
                    name = "_".join(stem)
                    letters = axes.get(name) or (axes.get(name[:-3]) if name.endswith("_in") else None) or []
                    axis = 0
                if axis < len(letters) and letters[axis]:
                    out[at] = letters[axis]
                axis += 1
            elif axis is not None:  # a suffix: w0, in, hold
                break
            else:
                stem.append(part)
            at += len(part) + 1
    return out


def _indexed(members: list[tuple], axes: dict | None = None) -> tuple[str, str]:
    """Copies of one line written once with indices: each number that varies across the copies becomes the loop
    variable of the file that took those values (`origin`'s variables), else a letter, numbers that vary together
    the same; an `any` of all the copies but one, or those before it, `x_{!=k}` or `x_{<k}`, of all of them `x_*`
    (`w0_3 = rec_0 & f_3`, ... -> `w{k}_{u} = rec_{k} & f_{u}`); a number no loop variable took, by the letter of
    the index of the array it stands in (`axes`: `object_{o}`), primed if that letter is taken (`identity_{u'}`).
    `members`: (name, written, origin)."""
    collapsed = [_collapse(f"{n}\x00{w}") for n, w, _ in members]
    numbers = [re.findall(r"\d+", t) for t, _ in collapsed]
    if len({len(ns) for ns in numbers}) != 1 or len({len(s) for _, s in collapsed}) != 1:  # unlike copies
        name, written, _ = members[0]
        return re.sub(r"\d+", "#", name), _fold(written)
    several = len(members) > 1
    variables = [dict(o[3]) if o and len(o) > 3 else {} for _, _, o in members]
    common = [v for v in variables[0] if all(v in vs for vs in variables)  # loop variables, but those left over
              and len({vs[v] for vs in variables}) > 1] if several else []  # from a loop ended (the same in all)
    columns = list(zip(*numbers))
    names: dict[tuple, str] = {}
    for col in columns:  # a varying number named by the loop variable that took its values
        if len(set(col)) > 1 and col not in names:
            match = next((v for v in common if tuple(str(vs[v]) for vs in variables) == col), None)
            if match is not None:
                names[col] = match
    # k names a module's copy where the file says which loop is which (the text form), so it is not a letter there
    letters = "uijmnpqst" if any(o for _, _, o in members) else "kujrimnpq"
    pool = (x for x in letters if x not in set(names.values()) | set(common))
    at, of = _axes_at(collapsed[0][0], axes or {}), {}
    for col, m in zip(columns, re.finditer(r"\d+", collapsed[0][0])):  # the letter of a column where it has one
        if m.start() in at:
            of.setdefault(col, at[m.start()])
    for col in columns:
        if len(set(col)) > 1 and col not in names:
            taken, letter = set(names.values()) | set(common), of.get(col)
            names[col] = letter if letter and letter not in taken else letter + "'" if letter and                 letter + "'" not in taken else next(pool, "?")
    values = [{names[col]: int(col[m]) for col in columns if col in names} for m in range(len(members))]
    for m, vs in enumerate(values):
        vs.update({v: variables[m][v] for v in common if v not in vs})

    def a_set(i: int) -> str:
        sets = [s[i] for _, s in collapsed]
        if several:
            for v in values[0]:
                top = max(max(s | {vs[v]}) for s, vs in zip(sets, values)) + 1
                if all(s == set(range(top)) - {vs[v]} for s, vs in zip(sets, values)):
                    return "{!=" + v + "}"
                if all(s == set(range(vs[v])) for s, vs in zip(sets, values)):
                    return "{<" + v + "}"
        if len(set(sets)) == 1:
            s = sets[0]
            return "*" if len(s) > 1 and s == set(range(max(s) + 1)) else ",".join(map(str, sorted(s)))
        return "#"

    out, number, which = [], iter(columns), iter(range(len(collapsed[0][1])))
    for piece in re.split(r"(\d+|\x01)", collapsed[0][0]):
        if piece == "\x01":
            out.append(a_set(next(which)))
        elif piece.isdigit():
            col = next(number)
            out.append("{" + names[col] + "}" if col in names else col[0])
        else:
            out.append(piece)
    name, written = "".join(out).split("\x00")
    return name, written


def _fold(text: str) -> str:
    """A name or an expression with its numbers replaced, and runs of alike operands merged."""
    text = re.sub(r"\d+", "#", text)
    return re.sub(r"(, [^,()]+?)(\1)+", r"\1", re.sub(r"( & ![^&]+?)(\1)+", r"\1", text))
