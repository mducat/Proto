"""`python -m proto.lif.lang FOLDER [--condition C] [--check] [--expanded] [--sources]`."""

from __future__ import annotations

from ..circuit import fingerprint
from .compile import compile_net


def main(argv: list[str] | None = None) -> None:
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
    from .page import resolve

    args.folder = str(resolve(args.folder))
    if args.expanded:
        from pathlib import Path

        from .parse import expand

        print("\n".join(expand(Path(args.folder) / "circuit.net")[0]))
        return
    c, net, L = compile_net(args.folder, args.condition)
    circuit = net.circuit(args.condition)
    print(L.origin_view() if args.sources else L.view())
    neurons = sum(p.size for p in circuit.populations)
    from pathlib import Path

    from .ids import label

    print(f"\n{label(Path(args.folder))}: {len(circuit.populations)} populations, {neurons} neurons, {len(circuit.projections)} projections; "
          f"fingerprint {fingerprint(circuit, c)}")
    if args.check:
        print("\noperators alone, on Brian2:")
        print(L.check())


if __name__ == "__main__":
    main()
