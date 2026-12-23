"""A circuit checked before it is simulated: what cannot fire, whatever the values, and values out of range.

    .venv\\Scripts\\python -m proto.lif.lang lint L65
    .venv\\Scripts\\python -m proto.lif.lang lint L65 --condition "no search" --all

No simulation: the circuit's graph, its values and the inputs its protocol switches on. What it flags:

- **no input**: a population (not an input) that nothing excites: nothing projects to it, or only inhibition does;
- **the protocol stops**: an error on one of the branches its waits lead to. With no network, each `wait until` runs
  to its end (the first 20 seeds), then is answered by chance (a thousand draws): a variable that hides an input's
  name, or a name never set, shows here rather than on the first run;
- **inputs never switched on**: an input of the circuit its protocol never turns on (in those same schedules);
- **gates never opened**: a gate whose source can fire but whose opener cannot (nothing that the protocol turns on
  reaches it by excitation): the gate's output never fires, and the line is dead in the circuit as wired;
- **never fire**: every other population no excitation reaches from what the protocol turns on and the tonic
  populations (a gate's hold), a gate counted only if its opener is reached too (`--all`: listed, else counted);
- **weights out of range**: a projection's weight not a number, zero or below, or over `MAX_W` mV, and a
  connection probability outside (0, 1];
- the compiler's own warnings (a gate whose source is a state under a weak hold).

The reachability is an upper bound on what fires: a population reached may still stay silent (its input too weak,
a gate's source faster than its hold holds back: that needs a run, `rates`). One not reached never fires, but for
noise. Lesioned conditions (`--condition`) are checked with their cuts, so a lesion's dead lines show there.
"""

from __future__ import annotations

import argparse
import math
import re
import traceback
import warnings
from pathlib import Path

DRAWS = 1000  # runs of a protocol that waits, its waits answered by chance: a few seconds
MAX_W = 300.0  # mV: above every weight the libraries use (a reset, a hold: 150 to 220)


def inhibitory(projection) -> bool:
    return projection.inhibitory


def gates(circuit) -> dict[str, dict]:
    """Each gate by disinhibition (`motifs.gated`): its output, its hold and the populations that open it (those
    that inhibit the hold), and its sources (what excites the output)."""
    out = {}
    of = {q.name: q.of for q in circuit.populations}  # a gate's hold says whose it is, its projection that it holds
    for p in circuit.projections:
        if inhibitory(p) and p.role == "hold" and of.get(p.source) == p.target:
            out[p.target] = {"hold": p.source, "openers": [], "sources": []}
    for p in circuit.projections:
        if p.target in out and not inhibitory(p):
            out[p.target]["sources"].append(p.source)
        for g, gate in out.items():
            if p.target == gate["hold"] and inhibitory(p):
                gate["openers"].append(p.source)
    return out


def spontaneous(circuit) -> set[str]:
    """The populations driven from the start (`initial` drive above zero): the holds of the gates."""
    out = set()
    for p in circuit.populations:
        drive = p.initial.get("drive")
        if drive is None:
            continue
        value = re.match(r"\s*([-\d.eE+]+)", str(drive))
        if value and float(value.group(1)) > 0:
            out.add(p.name)
    return out


def reached(circuit, start: set[str]) -> set[str]:
    """The populations excitation can reach from `start`; a gate's output only once one of its openers is reached."""
    the_gates = gates(circuit)
    into: dict[str, list[str]] = {}
    for p in circuit.projections:
        if not inhibitory(p):
            into.setdefault(p.target, []).append(p.source)
    on = set(start)
    changed = True
    while changed:
        changed = False
        for pop in circuit.populations:
            name = pop.name
            if name in on:
                continue
            sources = into.get(name, [])
            if not any(s in on for s in sources):
                continue
            gate = the_gates.get(name)
            if gate is not None and not any(o in on for o in gate["openers"]):
                continue
            on.add(name)
            changed = True
    return on


def switched_on(folder: Path, condition: str | None, seeds: int = 20) -> tuple[set[str] | None, str, list[str]]:
    """The inputs the protocol turns on in the schedules of its first `seeds` seeds (a seed may show only some
    objects), a note, and the errors that stopped it (each once, with the line and its first seed); None with no
    protocol."""
    if not (folder / "circuit.protocol").is_file():
        return None, "no protocol: every input counted as on", []
    from ..runner.protocol import expand, protocol

    spec = protocol(folder)
    condition = condition or (spec.conditions[0] if spec.conditions else None)
    chosen = list(spec.seeds[:seeds]) if spec.seeds else [0]
    note = f"inputs as the protocol switches them over {len(chosen)} seeds"
    on: set[str] = set()
    stops: dict[str, int] = {}
    path = folder / "circuit.protocol"
    draws = [(seed, None) for seed in chosen]
    if spec.waits:
        draws += [(chosen[i % len(chosen)], i) for i in range(DRAWS)]
        note += f", its waits run to their end, then answered by chance, {DRAWS} draws (a branch none took is not seen)"
    for seed, draw in draws:
        try:
            events = spec.played((condition, seed), draw).events
        except Exception as error:
            frames = [f.lineno for f in traceback.extract_tb(error.__traceback__) if f.filename == str(path)]
            text = expand(path).splitlines()[frames[-1] - 1].strip() if frames else ""
            stops.setdefault(f"{type(error).__name__}: {error}, at `{text}`", seed)
            continue
        on |= {name for _, name, value in events if value is not False and value != 0}
    return on, note, [f"{what} (seed {seed})" for what, seed in stops.items()]


def lint(folder, condition: str | None = None) -> dict:
    """What `main` prints, as data: {"no input", "never on", "gates", "dead", "weights", "warnings", "note", ...}."""
    from ..viewer.page import resolve
    from .compile import compile_net

    folder = resolve(str(folder))
    if condition is None and (folder / "circuit.protocol").is_file():
        from ..runner.protocol import protocol

        condition = (protocol(folder).conditions or [None])[0]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        c, net, L = compile_net(folder, condition)
        on, note, stops = switched_on(folder, condition)
    circuit = net.circuit(condition)  # of one agent, where there are several
    ears = {p.name for p in circuit.populations for heard, _, w in net.channels
            if w and re.fullmatch(re.escape(heard) + r"(_\d+)?", p.name)}  # what the other agents' words excite
    if on is not None and net.agents:
        on = {re.sub(rf"^({'|'.join(net.agents)})_", "", name) for name in on}
    kinds = net.kinds
    inputs = {p.name for p in circuit.populations if kinds.get(p.name, "").startswith("input")}
    if on is None:
        on = set(inputs)
    excited = {p.target for p in circuit.projections if not inhibitory(p)}
    targeted = {p.target for p in circuit.projections}
    no_input = [p.name for p in circuit.populations
                if p.spiking and p.name not in inputs and p.name not in excited | ears and p.name not in spontaneous(circuit)]
    never_on = [n for n in inputs if n not in on and kinds.get(n) in ("input", "input (bench)") and n not in targeted]
    start = (on & inputs) | ears | spontaneous(circuit) | {n for n in inputs if kinds.get(n) == "input, driven from inside"}
    fires = reached(circuit, start)
    the_gates = gates(circuit)
    shut = [g for g, gate in the_gates.items()
            if g not in fires and any(s in fires for s in gate["sources"]) and not any(o in fires for o in gate["openers"])]
    dead = [p.name for p in circuit.populations if p.spiking and p.name not in fires and p.name not in inputs
            and p.name not in shut and p.name not in no_input]
    weights = []
    for p in circuit.projections:
        learned = p.synapse.rule == "balance" and p.weight == 0  # inhibition learned from nothing
        if p.weight is not None and not p.gate and not learned and (  # a bound synapse starts at 0
                not math.isfinite(p.weight) or p.weight <= 0 or p.weight > MAX_W):
            weights.append((p.name, f"w = {p.weight:g} mV"))
        if not (0 < p.p <= 1):
            weights.append((p.name, f"p = {p.p:g}"))
    return {"folder": folder, "condition": condition, "logic": L, "circuit": circuit, "no input": no_input,
            "never on": never_on, "gates": {g: the_gates[g] for g in shut}, "dead": dead, "weights": weights,
            "warnings": list(dict.fromkeys(str(w.message) for w in caught)), "note": note, "fires": fires,
            "stops": stops}


def _by_line(logic, names: list[str]) -> list[str]:
    """Populations grouped by the `.net` line that made them, copies folded: `file:n  text  (names)`."""
    from ..viewer.rates import lines

    out = []
    for line in lines(logic, dict.fromkeys(names, 1)):
        labels = ", ".join(g["label"] + (f" (x{len(g['members'])})" if len(g["members"]) > 1 else "")
                           for g in line["groups"])
        out.append(f"    {line['file']}:{line['n']}  {line['text']}\n        {labels}")
    told = {m for line in lines(logic, dict.fromkeys(names, 1)) for g in line["groups"] for m in g["members"]}
    rest = [n for n in names if n not in told]
    if rest:
        out.append("    (no line): " + ", ".join(rest[:12]) + (f", ... ({len(rest)})" if len(rest) > 12 else ""))
    return out


def report(found: dict, every: bool = False) -> str:
    from ..experiments.ids import label

    out = [f"{label(found['folder'])}" + (f", {found['condition']}" if found["condition"] else "")
           + f": {len(found['circuit'].populations)} populations; {found['note']}"]
    problems = 0

    def section(title: str, body: list[str]):
        nonlocal problems
        if body:
            problems += 1
            out.append(f"\n  {title}:")
            out.extend(body)

    section(f"the protocol stops ({len(found['stops'])})", [f"    {what}" for what in found["stops"]])
    section(f"no input ({len(found['no input'])}): nothing excites them",
            _by_line(found["logic"], found["no input"]))
    section(f"inputs never switched on ({len(found['never on'])})",
            [f"    {', '.join(found['never on'])}"] if found["never on"] else [])
    openers = sorted({o for gate in found["gates"].values() for o in gate["openers"]})
    section(f"gates never opened ({len(found['gates'])}): their openers, which nothing the protocol turns on reaches, "
            f"are {', '.join(openers[:8])}" + (f", ... ({len(openers)})" if len(openers) > 8 else ""),
            _by_line(found["logic"], list(found["gates"])))
    if found["dead"]:
        if every:
            section(f"never fire ({len(found['dead'])}): no excitation reaches them",
                    _by_line(found["logic"], found["dead"]))
        else:
            problems += 1
            out.append(f"\n  never fire: {len(found['dead'])} populations no excitation reaches (--all lists them)")
    section(f"weights out of range ({len(found['weights'])}; over {MAX_W:g} mV, zero or below)",
            [f"    {name}: {what}" for name, what in found["weights"]])
    section("the compiler's warnings", [f"    {w}" for w in found["warnings"]])
    if not problems:
        out.append("  nothing flagged")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang lint", description=__doc__.split("\n\n")[0])
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None, help="a condition (the protocol's first, else none)")
    parser.add_argument("--all", action="store_true", help="list every population that never fires")
    args = parser.parse_args(argv)
    print(report(lint(args.folder, args.condition), args.all))


if __name__ == "__main__":
    main()
