"""`python -m proto.lif.lang FOLDER [--condition C] [--check] [--expanded] [--sources]` prints a circuit;
`python -m proto.lif.lang COMMAND ...` runs one of the package's tools, the rest of the line its own:

    run L65 --gpu 2        an experiment's table (`runner.run`)
    tune L66.3 ...         its knobs searched (`runner.tune`)
    sensitivity L65        each knob moved by ±20 %, ranked by what the objective feels (`runner.sensitivity`)
    pairs L65              the knobs that matter, two at a time, and their interaction (`runner.sensitivity`)
    view L62 --until 12000 a page of one seed's run (`viewer.view`); `page` the same on the GPU, opened
    rates L65              rates beside the lines that made them, and the leaks (`viewer.rates`)
    timeline L65 --gpu     one seed as text: inputs, populations starting and stopping, reads (`viewer.timeline`)
    diff L65@0 L65@1       two runs: the populations that diverge first, and when (`viewer.diff`)
    graph L65              the blueprint (`viewer.graph`)
    flat L101              the circuit and its libraries as one block, lines gathered by population (`viewer.flat`)
    replay L76 --gpu       one seed replayed in its world, with what the protocol shows of the network (`viewer.replay`)
    pages                  every experiment's page, rendered one by one when the GPU is free, and an index (`viewer.pages`)
    triage L65 --gpu 2     each failed question put down to where it broke, and a histogram per condition (`runner.triage`)
    gates L62              the circuit as its gates: one node per operator, as boolean equations (`proto.lif.sim.gates`)
    lint L65               the circuit checked before it runs: what cannot fire, values out of range (`compiler.lint`)
    pins                   the pinned copies, with what pins each (`experiments.pins`)
    catalogue              experiments/lib/CATALOGUE.md written from the libraries (`experiments.catalogue`)
    innate                 the innate share: synapses set by the designer against those a rule writes (`experiments.innate`)
"""

from __future__ import annotations

from ..circuit import fingerprint
from .compiler.compile import compile_net


COMMANDS = {"run": "runner.run", "tune": "runner.tune", "view": "viewer.view", "page": "viewer.page",
            "rates": "viewer.rates", "timeline": "viewer.timeline", "diff": "viewer.diff", "graph": "viewer.graph", "flat": "viewer.flat", "lint": "compiler.lint", "triage": "runner.triage", "replay": "viewer.replay", "pages": "viewer.pages",
            "sensitivity": "runner.sensitivity", "pairs": "runner.sensitivity:pairs_main", "pins": "experiments.pins",
            "catalogue": "experiments.catalogue", "innate": "experiments.innate", "gates": "..proto.lif.sim.gates"}


def main(argv: list[str] | None = None) -> None:
    import sys

    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in COMMANDS:
        import importlib

        module, _, function = COMMANDS[argv[0]].partition(":")
        tool = importlib.import_module(module[2:] if module.startswith("..") else f"{__package__}.{module}")
        if argv[0] == "pins":
            return tool.main()
        return getattr(tool, function or "main")(argv[1:])
    show(argv)


def show(argv: list[str]) -> None:
    """`python -m proto.lif.lang FOLDER [--condition C] [--check]`: the circuit's equations, its size and its
    fingerprint (`--sources`: each line of the file with the populations it made, in place of the equations); with
    `--check`, each operator's values tested alone on Brian2 (`Logic.check`)."""
    import argparse

    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang")
    parser.add_argument("folder")
    parser.add_argument("--condition", default=None)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--expanded", action="store_true", help="print circuit.net with every `use` expanded, and stop")
    parser.add_argument("--sources", action="store_true",
                        help="print each line of circuit.net (and of the files it uses) with the populations it made")
    args = parser.parse_args(argv)
    from .viewer.page import resolve

    args.folder = str(resolve(args.folder))
    if args.expanded:
        from pathlib import Path

        from .compiler.parse import expand

        print("\n".join(expand(Path(args.folder) / "circuit.net")[0]))
        return
    c, net, L = compile_net(args.folder, args.condition)
    circuit = net.circuit(args.condition)
    print(L.origin_view() if args.sources else L.view())
    neurons = sum(p.size for p in circuit.populations)
    from pathlib import Path

    from .experiments.ids import label

    print(f"\n{label(Path(args.folder))}: {len(circuit.populations)} populations, {neurons} neurons, {len(circuit.projections)} projections; "
          f"fingerprint {fingerprint(circuit, c)}")
    if getattr(net, "bench_inputs", None):  # `only`: a bench (`compiler.bench`)
        print(f"a bench: the inputs made of what reached the parts kept: {', '.join(net.bench_inputs)}")
    if args.check:
        print("\noperators alone, on Brian2:")
        print(L.check())


if __name__ == "__main__":
    main()
