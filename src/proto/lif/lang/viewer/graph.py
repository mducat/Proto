"""A circuit written as text, drawn as a blueprint by its statements: a node per line of `circuit.net` (per copy, for
a line run in a module or a loop), titled by the name the line defines (or its target), the line's text under it and
the values its roles gave it under that; its populations inside, which the blueprint opens (⤢). The same schema as
`Net.graph()` (`proto.lif.view.blueprint` draws both), with the input ports named by what reaches them:

| Port | What reaches it |
|---|---|
| `in` | excitation: an OR's inputs, a gate's source, a write, a `+=` |
| `opener` | what opens a gate (it inhibits the gate's hold; drawn dotted, with a lock) |
| `inhibits` | a veto, an `until`, a clear past the first |
| `reset` | a state's first clear (its own `cleared by`; the module's comes in on the module's block) |
| `tonic` | the tonic drive of a NOT |
| `floor` | the tonic input against a latch or a bus (a floor, atleast's bias) |
| `learned` | a plastic link |

A module's lines (its `in token:` blocks) are drawn in one block (`in token ×8`, `modules`), each in a frame of its part
there (`frame`), its clears an input of the block (links with `clears`); the block unfolds into one per copy (`copy`).
The copies of a line share a group (`free = !taken` in token: one node ×8 that unfolds); they are named by the loop
variables that vary between them (`free · k=3`).

    .venv\\Scripts\\python -m proto.lif.lang graph L62 --open     # results/blueprints/l62.html
"""

from __future__ import annotations

import re
from pathlib import Path

DECLARED = re.compile(r"(state|register|ring|bus|input|module|index)\s+(\w+)")
PORTS = ["in", "opener", "inhibits", "reset", "tonic", "floor", "learned"]  # a node's inputs, in this order


def _kind(text: str, motifs: set[str]) -> str:
    """The kind of statement a line is, for its colour."""
    if m := DECLARED.match(text):
        return m.group(1)
    if "<-" in text:
        return "write"
    if "+=" in text:
        return "drive"
    if re.search(r"\buntil\b", text) and "=" not in text:
        return "until"
    if "wta(" in text:
        return "wta"
    if "atleast(" in text:
        return "atleast"
    if "gate" in motifs:
        return "gate"
    if re.search(r"=\s*!", text) or re.search(r"=\s*tonic\s*&\s*!", text):  # `!x`, or the tonic drive vetoed
        return "not"
    if "&" in re.sub(r"\w+\(.*?\)", "", text.split("=", 1)[-1]):  # a conjunction by a veto (`a & !b`, `a & b`)
        return "and"
    return "any"  # an OR: `any(...)`, `a | b`, a copy


def _short(text: str, n: int) -> str:
    return text if len(text) <= n else text[:n - 1] + "…"


def _defined(text: str) -> str:
    """The name of a line: the names it declares (`state fresh, moved`: `fresh, moved`), the name it defines
    (`writing[r]`), or its target (`unit` for `unit <- recruited & feature`, a `+=` or an until)."""
    if m := DECLARED.match(text):
        more = re.match(r"((?:\s*,\s*\w+)*)", text[m.end():]).group(1)
        return ", ".join([m.group(2)] + [n.strip() for n in more.split(",") if n.strip()])
    if m := re.match(r"(.+?)\s*(?:<-|\+=|=|\s+until\s)", text):
        return m.group(1).strip()
    return _short(text, 30)


def _plain(v):
    """A value for the page: a number rounded, a set of values as a dict."""
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, float):
        return round(v, 4) if v != int(v) else int(v)
    return v if isinstance(v, (int, str, bool, type(None))) else str(v)


def _port(p, sign: str, plastic: bool, kinds: dict, holds: dict, tonic: str) -> tuple[str, str | None]:
    """The input port a projection reaches (`PORTS`), and its link's kind (`opens` for a gate's opener)."""
    if plastic:
        return "learned", None
    if kinds.get(p.target) == "gate's hold" or p.target in holds:
        return "opener", "opens"
    if p.source == tonic:
        return ("floor" if sign == "-" else "tonic"), None
    if sign == "-":
        return ("reset" if p.name.endswith("_reset") else "inhibits"), None
    return "in", None


def statement_graph(net, logic) -> dict:
    """`net.graph()` regrouped by the statements of `circuit.net` (`logic.origins`): see the module's docstring."""
    g = net.graph()
    circuit = net.circuit()
    part_of = {pop: n["part"] for n in g["nodes"] for pop in n["pops"]}
    motif_of = {pop: n["motif"] for n in g["nodes"] for pop in n["pops"]}
    holds = {h: t for n in g["nodes"] for h, t in n["holds"].items()}

    # the copies of each line (by the values of its loop variables), in the order their populations were made
    copies: dict[tuple, dict[tuple, list[str]]] = {}
    for p in circuit.populations:
        o = logic.origins.get(p.name)
        line = (o[0], o[1], o[2]) if o else ("", 0, p.name)
        copies.setdefault(line, {}).setdefault(tuple(sorted(o[3].items())) if o else (), []).append(p.name)

    nodes, owner, groups = [], {}, set()
    blocks, framed = {}, []  # a module's block -> its module; (block, part framed in it), in the order met
    for (file, number, text), by_vars in copies.items():
        varying = sorted({k for vs in by_vars for k, _ in vs if len({dict(o).get(k) for o in by_vars}) > 1})
        name = group = _defined(text)
        first = next(iter(by_vars.values()))[0]
        where, frame = part_of[first], None
        if first in logic.modules:  # a line of `in token:`: in the module's block, framed there by its part
            module, count, _ = logic.modules[first]
            where, frame = f"in {module} ×{count}", where
            blocks[where] = {"name": module, "count": count, "cleared_by": list(logic.module_clears.get(module, []))}
            if (where, frame) not in framed:
                framed.append((where, frame))
        while (where, group) in groups:
            group += "\u200b"  # two lines of one name in one block (a state, a write into it): their groups apart
        groups.add((where, group))
        values = {role: _plain(v) for role, v in logic.used.get((file, number), {}).items()}
        for variables, pops in by_vars.items():
            d = dict(variables)
            suffix = " · " + " ".join(f"{k}={d[k]}" for k in varying if k in d) if varying else ""
            node = {"id": len(nodes), "name": name + suffix, "motif": _short(text, 56), "text": text,
                    "kind": _kind(text, {motif_of[p] for p in pops}), "part": where, "frame": frame,
                    "copy": logic.modules[pops[0]][2] if frame else None,
                    "group": group if len(by_vars) > 1 else None,
                    "where": f"{Path(file).parent.name}/{Path(file).name}:{number}" if file else "",
                    "pops": pops, "inputs": {}, "outputs": {}, "internal": [], "inner": [],
                    "holds": {h: t for h, t in holds.items() if h in pops}, "values": values}
            nodes.append(node)
            owner.update(dict.fromkeys(pops, node["id"]))

    links: dict[tuple, dict] = {}
    tonic = logic.tonic or "tonic"
    for p in circuit.projections:
        s, t = nodes[owner[p.source]], nodes[owner[p.target]]
        sign = "-" if "gi_post" in p.on_pre else "+"
        plastic = "learning" in p.switches or bool(p.gate)
        if s is t:
            s["internal"].append(p.name)
            s["inner"].append({"name": p.name, "source": p.source, "target": p.target, "sign": sign,
                               "plastic": plastic, "w": p.weight or 0.0})
            continue
        into, kind = _port(p, sign, plastic, net.kinds, holds, tonic)
        # the module's clear, from outside it: drawn onto the module's block, not onto each state's reset
        clears = bool(t["frame"] and not s["frame"] and into == "reset" and p.source in blocks[t["part"]]["cleared_by"])
        outs = s["outputs"].setdefault("out", [])
        if p.source not in outs:
            outs.append(p.source)
        if not clears:
            ins = t["inputs"].setdefault(into, [])
            if p.source not in ins:
                ins.append(p.source)
        link = links.setdefault((s["id"], t["id"], into, sign, plastic, clears),
                                {"source": s["id"], "out": "out", "target": t["id"], "into": into, "sign": sign,
                                 "plastic": plastic, "kind": kind, "clears": clears, "projections": [], "ends": [],
                                 "w": [float("inf"), float("-inf")]})
        link["projections"].append(p.name)
        link["ends"].append([p.source, p.target])
        link["w"] = [min(link["w"][0], p.weight or 0.0), max(link["w"][1], p.weight or 0.0)]
    for node in nodes:
        node["inputs"] = dict(sorted(node["inputs"].items(), key=lambda kv: PORTS.index(kv[0])))
    return {"nodes": nodes, "links": list(links.values()), "lesions": g["lesions"], "kinds": net.kinds,
            "parts": _parts(g["parts"], framed), "modules": blocks, "statements": True}


def _parts(parts: list, framed: list) -> list:
    """The parts in the order written, each module's block where its first part was."""
    out = []
    for p in parts:
        out += [m for m, q in framed if q == p and m not in out] + [p]
    return out + [m for m, _ in framed if m not in out]


def main(argv: list[str] | None = None) -> None:
    import argparse
    import warnings

    from ...view.blueprint import write
    from ..compiler.compile import compile_net
    from .page import resolve

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang graph",
                                     description="Draw a circuit written as text as a blueprint, a node per statement.")
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None)
    parser.add_argument("--motifs", action="store_true", help="a node per motif instead (Net.graph())")
    parser.add_argument("--out", default=None)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args(argv)
    warnings.filterwarnings("ignore")
    from ..experiments.ids import label, stem

    folder = resolve(args.folder)
    _, net, logic = compile_net(folder, args.condition)
    graph = net.graph() if args.motifs else statement_graph(net, logic)
    out = Path(args.out or Path("results") / "blueprints" / f"{stem(folder)}{'_motifs' if args.motifs else ''}.html")
    write(graph, out, f"{label(folder)}{f': {args.condition}' if args.condition else ''}")
    print(f"Wrote {out}: {len(graph['nodes'])} nodes, {len(graph['links'])} links")
    if args.open:
        import webbrowser

        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
