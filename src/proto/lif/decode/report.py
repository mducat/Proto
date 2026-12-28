"""Record networks, read them without their names, score what was read.

    python -m proto.lif.decode recruited --seeds 0:3 --only "load 18"      # S03's tokens, read from the synapses
    python -m proto.lif.decode wired --seeds 0:3                           # L62's, from the wiring and its state
    python -m proto.lif.decode recruited --seeds 140:152 --report --save results/decoder_recruited_gpu.json
"""

from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

AREAS = {"shown": "write_shown", "current": "write_current", "link_on": "write_link", "link_back": "write_link"}
RECRUITED = [("S03.1", f"load {n}") for n in (6, 18, 24, 36, 48)] + [("S03.1", "overlap 3"), ("S03.3", "dealt load 48")]


def shuffled(net, key, seed: int):
    """The control: as many synapses written between each two populations, which ones drawn by lot."""
    where = np.empty(net.n, np.int64)
    for k, s in enumerate(key.slices.values()):
        where[key.cell[s]] = k
    pair = where[net.bound_pre] * len(key.slices) + where[net.bound_post]
    drawn = np.lexsort((np.random.default_rng((seed, 78)).random(len(pair)), pair))
    w = net.bound_w.copy()
    w[np.argsort(pair, kind="stable")] = net.bound_w[drawn]
    net.bound_w = w
    return net


def _recruited(job) -> dict:
    from .score import against
    from .written import read_synapses

    (net, key), seed = job
    row = against(key, read_synapses(net)) | {"seed": seed}
    lot = read_synapses(shuffled(net, key, seed))
    return row | {"tokens by lot": len(lot.tokens), "links by lot": len(lot.links)}


def table(rows: dict[str, list[dict]], keys) -> str:
    from ...report import mean_se

    lines = [f"  {'':<16}" + "".join(f" {k:>15}" for k in keys)]
    for name, mine in rows.items():
        lines.append(f"  {name:<16}" + "".join(f" {mean_se([r[k] for r in mine], 2):>15}" for k in keys))
    return "\n".join(lines)


KEYS = {"recruited": ("tokens", "false tokens", "looks", "links", "false links", "as meant", "tokens by lot", "links by lot"),
        "wired": ("populations", "tokens", "false tokens", "links", "false links", "tokens wiped", "links wiped")}


def main() -> None:
    from ..lang.runner.run import asked_for

    parser = argparse.ArgumentParser(prog="python -m proto.lif.decode")
    parser.add_argument("what", choices=("recruited", "wired"))
    parser.add_argument("--seeds", default="0:3", help="a:b")
    parser.add_argument("--only", help="conditions, comma-separated")
    parser.add_argument("--report", action="store_true", help="allows the report seeds")
    parser.add_argument("--save", help="the rows, as json")
    args = parser.parse_args()
    seeds = range(*(int(x) for x in args.seeds.split(":")))
    asked_for(seeds, args.report)
    print(f"python -m proto.lif.decode {args.what}: seeds {seeds[0]} to {seeds[-1]}, on the GPU; mean ± standard error over seeds\n",
          flush=True)
    rows: dict[str, list[dict]] = {}
    if args.what == "wired":
        from .probed import read_state
        from .record import record_state
        from .score import against_modules

        rows["L62 bound"] = []
        for seed in seeds:
            (net, key), = record_state("L62", "bound", [seed], before="clear_x")
            row = against_modules(key, read_state(net)) | {"seed": seed}
            net.rate = np.zeros(net.n)
            empty = read_state(net)
            rows["L62 bound"].append(row | {"tokens wiped": len(empty["tokens"]), "links wiped": len(empty["links"])})
            print("  ", rows["L62 bound"][-1], flush=True)
    else:
        from .record import record

        os.environ.setdefault("OPENBLAS_NUM_THREADS", "3")
        for folder, condition in RECRUITED:
            if args.only and condition not in args.only.split(","):
                continue
            rows[condition] = []
            for first in range(0, len(seeds), 4):  # four networks at a time: the memory of their synapses
                mine = list(seeds)[first:first + 4]
                nets = record(folder, condition, mine, writes=AREAS, without="(name|called)_", per=4)
                with ProcessPoolExecutor(4) as pool:
                    rows[condition] += pool.map(_recruited, zip(nets, mine))
                del nets
            print(table({condition: rows[condition]}, KEYS[args.what]), flush=True)
    print("\n" + table(rows, KEYS[args.what]))
    if args.what == "recruited":
        print("\n  the network's answers to a question of one step or more, foretold by following the links read:")
        for condition, mine in rows.items():
            total = {k: sum(r[k] for r in mine) for k in mine[0] if k.endswith(("answers", "foretold"))}
            print(f"  {condition:<16} right {total['right foretold']} of {total['right answers']}, "
                  f"wrong {total['wrong foretold']} of {total['wrong answers']}")
    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1, default=float)
