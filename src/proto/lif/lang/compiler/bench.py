"""A module on a bench: a circuit cut down to some of its parts, what reached them from the rest made inputs.

    title "Bench: the selection alone"
    use "lib/map/tour_walk" @ 7af16dbeae8e
    only "the selection: one channel at a time, held until done", "the commands"

`only` names parts (`part "..."`, by their whole name or a start only one part has) or populations (a pattern,
`"sel_*"`). The circuit keeps the populations made in them; each population outside that projects into what is
kept becomes an input of the same name (off until the protocol turns it on: `on ch_ask at 80 Hz`, `pulse ...`), with
its projections into what is kept (`tonic` is kept in any case); the rest is removed, with its projections. The protocol of the bench drives
those inputs as the rest of the circuit would have, synthetic, and reads, expects and measures as any protocol does:
a module's contract (what it does with which inputs, at which rates, in which order) tried without the experiment
around it, in a fraction of its time. `python -m proto.lif.lang FOLDER` lists the inputs a bench made.
"""

from __future__ import annotations

import fnmatch
from dataclasses import replace

from ...circuit import Circuit
from ... import motifs


def chosen(net, items: list[str]) -> set[str]:
    """The populations `only` keeps: those made in the parts named, or matching the patterns."""
    parts = [p for p in net.parts if p is not None]
    keep: set[str] = set()
    names = [p.name for p in net._motifs.populations]
    for item in items:
        part = item if item in parts else None
        if part is None:
            starts = [p for p in parts if p.startswith(item)]
            part = starts[0] if len(starts) == 1 else None
        if part is not None:
            keep |= {pop for node in net.nodes if node["part"] == part for pop in node["pops"]}
            continue
        matched = fnmatch.filter(names, item)
        if not matched:
            raise KeyError(f'only "{item}": no part and no population of that name; the parts: '
                           + "; ".join(f'"{p}"' for p in parts))
        keep |= set(matched)
    return keep


def carve(net, items: list[str], c, logic=None) -> list[str]:
    """`net` cut down, in place, to what `only` keeps (`chosen`); what projects into it from outside made inputs.
    The inputs made, in the circuit's order."""
    keep = chosen(net, items)
    circuit = net._motifs + Circuit((), tuple(net._wires))
    boundary = {p.source for p in circuit.projections if p.target in keep and p.source not in keep}
    # what gates or clears a bound projection kept is an input too
    boundary |= {end for p in circuit.projections if p.target in keep and (p.source in keep or p.source in boundary)
                 for end in (p.gate, p.clear, p.scaler, p.ender) if end and end not in keep}
    if "tonic" in {p.name for p in circuit.populations}:  # kept, reaching nothing or not: protocols turn it on
        boundary.add("tonic")
    populations = []
    for p in circuit.populations:
        if p.name in keep:
            populations.append(p)
        elif p.name in boundary:
            source = motifs.source(c, p.name, p.size).populations[0]
            populations.append(replace(source, monitor=p.monitor or source.monitor))
    kept = {p.name for p in populations}
    projections = [p for p in net._motifs.projections if p.source in kept and p.target in keep]
    net._motifs = Circuit(tuple(populations), tuple(projections))
    net._wires = [p for p in net._wires if p.source in kept and p.target in keep]
    names = {p.name for p in net._motifs.projections} | {p.name for p in net._wires}
    net._lesions = {condition: [link for link in links if link in names] for condition, links in net._lesions.items()}
    made = [p.name for p in populations if p.name in boundary]
    for name in made:
        if not net.kinds.get(name, "").startswith("input"):
            net.kinds[name] = "input (bench)"
    net.kinds = {name: kind for name, kind in net.kinds.items() if name in kept}
    nodes = []
    for node in net.nodes:
        pops = [p for p in node["pops"] if p in keep]
        if not pops:
            continue
        nodes.append({**node, "pops": pops,
                      "inputs": {port: [p for p in ps if p in kept] for port, ps in node["inputs"].items()},
                      "outputs": {port: [p for p in ps if p in keep] for port, ps in node["outputs"].items()}})
    part = "the bench's inputs: what reached the parts kept from the rest of the circuit"
    for name in made:
        nodes.append({"motif": "input", "name": name, "part": part, "pops": [name], "inputs": {},
                      "outputs": {"out": [name]}})
    net.nodes = nodes
    parts_kept = {node["part"] for node in nodes}
    net.parts = {p: entries for p, entries in net.parts.items() if p in parts_kept}
    net.parts[part] = [f"input {name}" for name in made]
    net.bench_inputs = made
    if logic is not None:
        logic.origins = {name: origin for name, origin in logic.origins.items() if name in kept}
        logic.equations = [e for e in logic.equations if e[0] in parts_kept]
    return made
