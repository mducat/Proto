"""The innate share of a circuit: of its synapses, the share whose weight the designer set and no rule ever changes.

A synapse is **innate** when its weight stays as written (`fixed`; `depress`, whose fatigue passes and leaves the
weight as it was), and **plastic** when a rule can write it while the network lives. The plastic ones are counted by
what writes them, since they do not say the same thing: `bind` (written whole on a write signal: contents, such as
facts and places), `balance` (inhibition that settles at a target rate), `reward` (choices and worths, from a reward).
Nothing is run: a plastic synapse counts whether or not a life changes it. `docs/design/innate_share.md` gives the
definition, its limits and the table.

    .venv\\Scripts\\python -m proto.lif.lang innate                 # the table of the emergent experiments
    .venv\\Scripts\\python -m proto.lif.lang innate L128 S07.2:value  # any circuit, by id, with a condition after `:`
"""

from __future__ import annotations

import re
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

INNATE = ("fixed", "depress")
PLASTIC = ("bind", "balance", "reward", "plastic")
WORKERS = 3  # a circuit of 260,000 neurons is some hundreds of MB of Python objects

# (circuit, its wired counterpart or None, populations left out: a control or a probe that nothing of the network hears).
# The part under test is what the circuit has and its counterpart does not, by the projections' names.
EMERGENT = [
    ("S01:column", None, r"hand_"),
    ("S02:column", None, ""),
    ("S03.2:recruited", "L68", r"name_"),
    ("S04.1:learned", None, ""),
    ("S04.2:learned", "L69", ""),
    ("S05.2:wave", "L67.1", r"name_"),
    ("S06.1:value 12", None, ""),
    ("S06.2:value", None, ""),
    ("S06.3:value", "L69", ""),
    ("S07.1:value", None, ""),
    ("S07.2:value", "L128", ""),  # not S07's own `wired`, which keeps the learned worth beside the order written
    ("S08.1:recruited", None, ""),
    ("S09.1:recruited", "S08.1:recruited", r"name_"),  # the part under test: the store and what asks it
    ("S09.2:recruited", "S08.3:recruited", r"name_"),  # the question asked by the circuit: against the agent with its wired store
]


def synapses(p, n_pre: int, n_post: int) -> float:
    """How many synapses a projection has: exact, but for `random`, whose number is the mean over seeds."""
    from ...synapses import matrix_of

    if p.connect == "matrix":
        return float((matrix_of(p.matrix) != 0).sum())
    if p.connect == "all":
        return float(n_pre * n_post)
    if p.connect == "even":
        return float(min(n_pre, max(1, round(p.p * n_pre))) * n_post)
    if p.connect == "random":
        return p.p * n_pre * n_post
    raise ValueError(f"{p.name}: no count for a connection {p.connect!r}")


@dataclass(frozen=True)
class Count:
    """Synapses and projections by rule."""

    synapses: dict[str, float]
    projections: dict[str, int]

    def innate(self, what: str = "synapses") -> float:
        counts = getattr(self, what)
        total = sum(counts.values())
        return sum(counts.get(r, 0) for r in INNATE) / total if total else float("nan")

    @property
    def total(self) -> float:
        return sum(self.synapses.values())


def count(circuit, without: str = "", but: frozenset[str] = frozenset()) -> Count:
    """The count of a circuit, less the projections that touch a population matching `without` and those named in `but`."""
    size = {p.name: p.size for p in circuit.populations}
    out, links = {}, {}
    for p in circuit.projections:
        if p.name in but or without and (re.match(without, p.source) or re.match(without, p.target)):
            continue
        rule = p.synapse.rule
        if rule not in INNATE + PLASTIC:
            raise ValueError(f"{p.name}: is the rule {rule!r} innate or plastic? say it in {__name__}")
        out[rule] = out.get(rule, 0.0) + synapses(p, size[p.source], size[p.target])
        links[rule] = links.get(rule, 0) + 1
    return Count(out, links)


def circuit_of(name: str):
    """The circuit of `ID` or `ID:condition`."""
    import logging
    import warnings

    from ..compiler.compile import compile_net
    from ..viewer.page import resolve

    logging.getLogger("brian2").setLevel(logging.ERROR)
    folder, _, condition = name.partition(":")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _, net, _ = compile_net(str(resolve(folder)), condition or None)
        return net.circuit(condition or None)


def measure(row: tuple[str, str | None, str]) -> tuple[Count, Count | None, Count | None]:
    """(the whole circuit, the part its wired counterpart does not have, the counterpart)."""
    name, wired, without = row
    circuit = circuit_of(name)
    whole = count(circuit, without)
    if wired is None:
        return whole, None, None
    base = circuit_of(wired)
    return whole, count(circuit, without, frozenset(p.name for p in base.projections)), count(base)


def _share(c: Count | None, what: str = "synapses") -> str:
    return "" if c is None else f"{100 * c.innate(what):.2f} %"


def table(rows) -> str:
    out = ["| Circuit | Synapses | Innate | bind | balance | reward | Innate, by projections | Wired counterpart | Its innate share "
           "| Part under test: synapses | Its innate share |", "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    with ProcessPoolExecutor(min(WORKERS, len(rows))) as pool:
        for (name, wired, _), (whole, part, base) in zip(rows, pool.map(measure, rows)):
            plastic = [f"{whole.synapses.get(r, 0):,.0f}" for r in ("bind", "balance", "reward")]
            out.append("| " + " | ".join([name.replace(":", ", "), f"{whole.total:,.0f}", _share(whole), *plastic,
                                          _share(whole, "projections"), (wired or "").replace(":", ", "), _share(base),
                                          f"{part.total:,.0f}" if part else "", _share(part)]) + " |")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    import sys

    argv = sys.argv[1:] if argv is None else argv
    if any(a.startswith("-") for a in argv):
        print(__doc__)
        return
    print(table([(a, None, "") for a in argv] or EMERGENT))


if __name__ == "__main__":
    main()
