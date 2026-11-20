"""Experiment L36: recruited units committed only while bound, in L32's chains (§3, §9.7, step 3).

In L35, L32's programs ran on L34's recruited units, and chains fell to 0.28 to 0.70: about half the facts
recruited no unit or two. An audit of the storing (8 seeds, 192 facts by pool) found why. The committed latch
was set while `store` was still on: the fresh latch's first burst set it at once, it held the candidate off
before the fresh latch had settled, the fresh latch collapsed, the residual came back and recruited a second
unit; the extra units then left the last facts with none. A weaker commitment never set, and the first unit
was taken for every fact.

Here the commitment comes only while the pair is bound: a cue `bind`, on with learning in the second phase,
opens a gate by disinhibition from each fresh latch to its committed latch (`recruited_pool(..., bind=...)`).
While `store` is on nothing commits, so the candidate isn't cut off; while `bind` is on the residual is off, so
nothing competes. Everything else is L35's: L32's circuit, programs, trials and measures, with L34's pools.

  bound           the commitment only while `bind` is on
  storing         L35's: the commitment while recruiting (`bind` absent)
  no commitment   the bound pools, the committed latches' holds removed
  conjunctions    L30's conjunctions, on the same trials

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l36_lif_bound_commitment.py
L36_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L36_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import l32_lif_program as l32  # noqa: E402  (its measures)
import l35_lif_recruited_chains as l35  # noqa: E402  (its circuit and trials)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L36_SEEDS", 20)))
CONDITIONS = ("bound", "storing", "no commitment", "conjunctions")
KEYS = l32.KEYS
BOUND = ("bound", "no commitment")  # the conditions with the cue `bind`
# The pools: L35's (L34's, with one unit per fact held at 80 mV and the commitment at 4 mV); on the audit, the
# commitment while bound recruited one new unit for each of 96 facts by pool (4 seeds) at 4 mV, and fewer at 8
POOL = l35.POOL | l35.l34.l28.settings("L36_POOL")


def of(condition: str) -> tuple[str, bool]:
    """L35's condition the circuit is built as, and whether it has the cue `bind`."""
    return ("no commitment" if condition == "no commitment" else
            "conjunctions" if condition == "conjunctions" else "recruited"), condition in BOUND


def net_of(condition: str):
    base, bind = of(condition)
    return l35.net_of(base, POOL, bind)


def build(condition: str):
    base, bind = of(condition)
    c, net = l35.net_of(base, POOL, bind)
    return c, net.circuit(base)


UNITS = l35.UNITS
VIEW = ("program on units committed while bound", "L36 bound commitment")  # the motif viewer's name and group


def phases_of(seed: int, pick: list[tuple[str, int]] | None = None) -> tuple:
    """The trials of the bound conditions (with the cue `bind`), for the motif viewer."""
    return l35.phases_of(seed, pick, bind=True)


def schedule(args) -> tuple:
    return l35.schedule(args, bind=of(args[0])[1])


def run(args) -> dict:
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return l32.measure(bench, info)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L36_GPU")) if os.environ.get("L36_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("bound")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [l32.measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {l35.UNITS} facts, {len(l32.PROGRAMS) * l35.l30.IN_FACTS} chains per seed"
          + (", on the GPU" if os.environ.get("L36_GPU") else "") + ".\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>16}" for k in KEYS))
    names = os.environ.get("L36_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L36_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>16}" for key in KEYS), flush=True)
        if os.environ.get("L36_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
