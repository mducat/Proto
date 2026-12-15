r"""Record the motifs of the spiking core on one seed and write a page to inspect them.

Each scene is one experiment's circuit run as the experiment runs it, with its main condition and a lesion (each
scene's docstring says what it shows). The page shows the rate of every population over time (in bins of `--bin`
ms), the phases (which inputs were on), and what the motif was supposed to do; some scenes add a grid, a map or
the circuit drawn with its weights.

The scenes live by family of experiments (`basic`: L19 to L24, `learned`: L25 and L26, `facts`: L27 to L31,
`programs`: L32 to L37, `search`: L38 to L45, `memory`: L48 and L49, `tokens`: L53 on), each registered with `common.scene`, which says
its experiment and whether it can run on the GPU. A new scene is a function `scenario_<name>(seed, bin_ms)`
decorated with `@scene(<experiment>)`.

Run from the project root (in PowerShell, for Cython), with --gpu to run on the GPU (proto.lif.sim.gpu) the scenes
that can:

    .venv\Scripts\python -m proto.lif.view.motifs --seed 0 --gpu

and open the page it writes (in results/traces/).
"""

import argparse
import time
from pathlib import Path

from .... import parallel_map
from . import basic, facts, learned, memory, programs, search, tokens  # noqa: F401  (they register their scenes)
from .common import Scene, scenes, write_page
from .facts import FACT_LINKS, fact_graph  # noqa: F401  (for the tests)


def _record(args) -> list[dict]:
    scene_, seed, bin_ms, gpu = args
    return scene_(seed, bin_ms, gpu)


def main(argv: list[str] | None = None) -> None:
    every = scenes()
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--bin", type=float, default=10.0, help="ms per bin of the rates")
    parser.add_argument("--out", help="page to write (default under results/traces/)")
    parser.add_argument("--no-l25-lesion", action="store_true",
                        help="leave out L25's lesion, which explores 400 moves of its own")
    parser.add_argument("--no-l26-lesion", action="store_true",
                        help="leave out L26's lesion, which explores 400 moves of its own")
    parser.add_argument("--gpu", action="store_true", help="run on the GPU (proto.lif.sim.gpu; needs CuPy and CUDA) "
                        f"the scenes that can: {', '.join(s.name for s in every if s.gpu)}")
    parser.add_argument("--only", help="the scenes to record, by name, comma-separated (e.g. planner,walls): "
                        f"{', '.join(s.name for s in every)}")
    args = parser.parse_args(argv)
    left_out = {name for name, out in (("learned_lesion", args.no_l25_lesion), ("planner_lesion", args.no_l26_lesion))
                if out}
    chosen: list[Scene] = [s for s in every if s.name not in left_out
                           and (not args.only or s.name in args.only.split(","))]
    out = Path(args.out or Path("results") / "traces" / f"motifs_s{args.seed}.html")
    began = time.perf_counter()
    print(f"Recording {', '.join(s.name for s in chosen)}, in parallel...", flush=True)
    runs = [run for runs in parallel_map(_record, [(s, args.seed, args.bin, args.gpu) for s in chosen]) for run in runs]
    write_page({"seed": args.seed, "runs": runs}, out)
    print(f"Wrote {out} in {time.perf_counter() - began:.0f} s")
