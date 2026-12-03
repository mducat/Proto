"""A circuit written as text, drawn as a blueprint by its statements: a node per line of `circuit.net` (per copy, for
a line run in a module or a loop), titled by the name the line defines, the line's text under it; its populations
inside, which the blueprint opens (⤢). The same schema as `Net.graph()` (`proto.lif.view.blueprint` draws both), with
the input ports named by what reaches them:

| Port | What reaches it |
|---|---|
| `in` | excitation: an OR's inputs, a gate's source, a write, a `+=` |
| `opener` | what opens a gate (it inhibits the gate's hold; drawn dotted, with a lock) |
| `inhibits` | a veto, an `until`, a clear past the first |
| `reset` | a state's first clear |
| `tonic` | the tonic drive of a NOT |
| `floor` | the tonic input against a latch or a bus (a floor, atleast's bias) |
| `learned` | a plastic link |

The lines of a module's `in token:` blocks are drawn together, in one block of the module's (`in token ×8`), each in
a frame of its part there; the block unfolds into one per copy (`token[3]`), each node with its copy's `copy`. Copies of a line share a group (`token[k]`'s eight copies of `free = !taken`: one node ×8 that unfolds); a line's
copies are named by the loop variables that vary between them (`free = !taken · k=3`).

    .venv\\Scripts\\python -m proto.lif.lang.graph lif/08_tokens/l62 --open     # results/blueprints/l62.html
"""

from __future__ import annotations

import re
from pathlib import Path

LATE = "the states, made once everything is written into them"  # compile.py's part for the states, made last
DECLARED = re.compile(r"(state|register|bus|input|module|index)\s+(\w+)")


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
    if re.search(r"=\s*!", text):
        return "not"
    return "any"


def _short(text: str, n: int = 30) -> str:
    return text if len(text) <= n else text[:n - 1] + "…"


def _defined(text: str) -> str:
    """The name of a line: the name it defines (`writing[r]`, `state fresh, moved`: `fresh, moved`), or its target
    (`unit` for `unit <- recruited & feature`, a `+=` or an until); the line itself is the node's subtitle."""
    if m := DECLARED.match(text):
        rest = text[m.end():]
        names = re.match(r"((?:\s*,\s*\w+)*)", rest).group(1)
        return m.group(2) + ", ".join([""] + [n.strip() for n in names.split(",") if n.strip()])
    if m := re.match(r"(.+?)\s*(<-|\+=|=)\s*(.*)", text):
        target, op, source = m.group(1).strip(), m.group(2), m.group(3).strip()
        return target
    if m := re.match(r"(.+?)\s+until\s+(.*)", text):
        return m.group(1).strip()
    return _short(text)


def _plain(v):
    """A value for the page: a number rounded, a set of values as a dict."""
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, float):
        return round(v, 4) if v != int(v) else int(v)
    return v if isinstance(v, (int, str, bool, type(None))) else str(v)


def statement_graph(net, logic) -> dict:
    """`net.graph()` regrouped by the statements of `circuit.net` (`logic.origins`): see the module's docstring."""
    g = net.graph()
    circuit = net.circuit()
    kinds = net.kinds
    origins = logic.origins
    part_of = {pop: n["part"] for n in g["nodes"] for pop in n["pops"]}
    motif_of = {pop: n["motif"] for n in g["nodes"] for pop in n["pops"]}
    holds = {h: t for n in g["nodes"] for h, t in n["holds"].items()}

    # the copies of each line, and the loop variables that vary between them
    copies: dict[tuple, dict[tuple, list[str]]] = {}
    for p in circuit.populations:
        o = origins.get(p.name)
        line = (o[0], o[1], o[2]) if o else ("", 0, p.name)
        variables = tuple(sorted(o[3].items())) if o else ()
        copies.setdefault(line, {}).setdefault(variables, []).append(p.name)

    # a state is made last, in a part of its own: drawn in the part of the lines around its declaration
    placed = sorted((line[0], line[1], part_of[pops[0]]) for line, by_vars in copies.items()
                    for pops in by_vars.values() if part_of[pops[0]] != LATE)

    def part(line, pops):
        if part_of[pops[0]] != LATE:
            return part_of[pops[0]]
        after = [q for f, n, q in placed if f == line[0] and n > line[1]]
        before = [q for f, n, q in placed if f == line[0] and n < line[1]]
        return (after[:1] or before[-1:] or [LATE])[0]

    used = getattr(logic, "used", {})
    modules = getattr(logic, "modules", {})
    nodes, owner = [], {}
    labels: dict[tuple, str] = {}
    blocks = []  # (a module's block, a part framed in it), in the order met
    blocks_of = {}  # a module's block -> its module's name and count
    for line, by_vars in copies.items():
        file, number, text = line
        varying = sorted({k for vs in by_vars for k, v in vs
                          if len({dict(other).get(k) for other in by_vars}) > 1})
        name = _defined(text)
        label = name
        first = next(iter(by_vars.values()))[0]
        where, frame = part(line, next(iter(by_vars.values()))), None
        if first in modules:  # a line of `in token:`: in the module's block, framed there by its part
            module, count, _ = modules[first]
            where, frame = f"in {module} ×{count}", where
            blocks_of[where] = {"name": module, "count": count,
                                "cleared_by": list(getattr(logic, "module_clears", {}).get(module, []))}
            if (where, frame) not in blocks:
                blocks.append((where, frame))
        while (where, label) in labels.values():
            label += "​"  # two lines of the same name in one part (a state, a write into it): groups apart
        for variables, pops in by_vars.items():
            d = dict(variables)
            suffix = " · " + " ".join(f"{k}={d[k]}" for k in varying if k in d) if varying else ""
            node = {"id": len(nodes), "name": name + suffix, "motif": text if len(text) <= 56 else text[:55] + "…",
                    "kind": _kind(text, {motif_of[p] for p in pops}), "part": where, "frame": frame, "copy": modules[pops[0]][2] if frame else None,
                    "group": label if len(by_vars) > 1 else None, "text": text,
                    "where": f"{Path(file).parent.name}/{Path(file).name}:{number}" if file else "",
                    "pops": pops, "inputs": {}, "outputs": {}, "internal": [], "inner": [],
                    "holds": {h: t for h, t in holds.items() if h in pops},
                    "values": {role: {k: _plain(v) for k, v in values.items()}
                               for role, values in used.get((file, number), {}).items()}}
            labels[(line, variables)] = (node["part"], label)
            nodes.append(node)
            for p in pops:
                owner[p] = node["id"]

    links: dict[tuple, dict] = {}
    tonic = getattr(logic, "tonic", None) or "tonic"
    for p in circuit.projections:
        s, t = nodes[owner[p.source]], nodes[owner[p.target]]
        sign = "-" if "gi_post" in p.on_pre else "+"
        plastic = "learning" in p.switches
        if s is t:
            s["internal"].append(p.name)
            s["inner"].append({"name": p.name, "source": p.source, "target": p.target, "sign": sign,
                               "plastic": plastic, "w": p.weight or 0.0})
            continue
        kind = None
        block = blocks_of.get(t["part"]) if t["frame"] else None
        clears = bool(block and sign == "-" and p.name.endswith("_reset") and p.source in block["cleared_by"]
                      and not s["frame"])  # the module's clear: drawn onto the module's block, not each state
        if plastic:
            into = "learned"
        elif kinds.get(p.target) == "gate's hold" or p.target in holds:
            into, kind = "opener", "opens"
        elif p.source == tonic:
            into = "floor" if sign == "-" else "tonic"
        elif sign == "-":
            into = "reset" if p.name.endswith("_reset") else "inhibits"
        else:
            into = "in"
        s["outputs"].setdefault("out", [])
        if p.source not in s["outputs"]["out"]:
            s["outputs"]["out"].append(p.source)
        if not clears:
            sources = t["inputs"].setdefault(into, [])
            if p.source not in sources:
                sources.append(p.source)
        link = links.setdefault((s["id"], t["id"], into, sign, plastic, clears),
                                {"source": s["id"], "out": "out", "target": t["id"], "into": into, "sign": sign,
                                 "plastic": plastic, "kind": kind, "clears": clears, "projections": [], "ends": [],
                                 "weights": []})
        link["projections"].append(p.name)
        link["ends"].append([p.source, p.target])
        link["weights"].append(p.weight or 0.0)
    for link in links.values():
        weights = link.pop("weights")
        link["w"] = [min(weights), max(weights)]
    order = ["in", "opener", "inhibits", "reset", "tonic", "floor", "learned"]
    for node in nodes:
        node["inputs"] = dict(sorted(node["inputs"].items(), key=lambda kv: order.index(kv[0])))
    return {"nodes": nodes, "links": list(links.values()), "lesions": g["lesions"], "kinds": kinds,
            "parts": _parts(g["parts"], blocks), "modules": blocks_of, "statements": True}


def _parts(parts: list, order: list) -> list:
    """The parts in the order written, each module's block where its first part was."""
    out = []
    for p in parts:
        out += [m for m, q in order if q == p and m not in out] + [p]
    return out + [m for m, _ in order if m not in out]


def main(argv: list[str] | None = None) -> None:
    import argparse
    import warnings

    from ..view.blueprint import write
    from .compile import compile_net
    from .page import resolve

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang.graph",
                                     description="Draw a circuit written as text as a blueprint, a node per statement.")
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None)
    parser.add_argument("--motifs", action="store_true", help="a node per motif instead (Net.graph())")
    parser.add_argument("--out", default=None)
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args(argv)
    warnings.filterwarnings("ignore")
    folder = resolve(args.folder)
    _, net, logic = compile_net(folder, args.condition)
    graph = net.graph() if args.motifs else statement_graph(net, logic)
    out = Path(args.out or Path("results") / "blueprints" / f"{folder.name}{'_motifs' if args.motifs else ''}.html")
    write(graph, out, f"{folder.name}{f': {args.condition}' if args.condition else ''}")
    print(f"Wrote {out}: {len(graph['nodes'])} nodes, {len(graph['links'])} links")
    if args.open:
        import webbrowser

        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
