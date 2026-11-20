"""Experiment L40: the path search on recruited units (§3, §9.7, step 3).

L39 found paths of two steps by trying the four programs of two relations, on L30's conjunctions: a unit per
pair (relation, object), wired in advance. L36 bound facts with units recruited by use, committed only while
bound, and L32's chains ran on them nearly as surely as on the conjunctions. Here the search runs on them: each
try reads two recruited units in turn, one per step, and the comparison with the goal is made on what the second
returns.

The circuit is L39's (the origin and the goal, the pointer over the programs, run, the commands, the hit), with
L36's pools in place of L30's conjunctions (`l39.net_of(..., binding=...)`, L35's binding): 12 units by pool, the
commitment gated by `bind`; and the inputs `store`, `wipe`, `bind`. A fact is stored in L36's two phases: after
the second object, rest (100 ms), recruit (`store`, 300), bind (`bind` and learning on, 300), rest (200);
`wipe` empties the committed latches at the start. The questions and measures are L39's.

  recruited       as above
  conjunctions    L39's circuit, its conjunctions, on the same trials (`store`, `wipe` and `bind` cue nothing)
  no commitment   the recruited pools, the committed latches' holds removed

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l40_lif_recruited_search.py
L40_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L40_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import l35_lif_recruited_chains as l35  # noqa: E402  (its binding)
import l36_lif_bound_commitment as l36  # noqa: E402  (its pools)
import l39_lif_path_search as l39  # noqa: E402  (its circuit, trials and measures)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L40_SEEDS", 20)))
CONDITIONS = ("recruited", "conjunctions", "no commitment")
KEYS = l39.KEYS
POOL = l36.POOL | l35.l34.l28.settings("L40_POOL")
VIEW = ("a path of two steps found on recruited units", "L40 recruited search")  # the motif viewer's
POOLS = ("pu", "au")  # the agents' and the patients' pools (L39's pointer over the programs is `pp`)


def net_of(condition: str):
    base = "conjunctions" if condition == "conjunctions" else "recruited"
    c, net = l39.net_of("search", binding=l35.binding_of(base, POOL, bind=True, names=POOLS))
    # declared here: L30's net, which made the pools, is extended under its own condition; the conjunctions get
    # the inputs `store`, `wipe` and `bind` too (L35's binding), so that every condition plays the same trials
    if base != "conjunctions":
        net.lesion("no commitment", *[f"{pool}_com{j}_holds_{pool}_c{j}" for pool in POOLS for j in range(l35.UNITS)])
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def phases_of(seed: int, pick=None) -> tuple:
    """L39's run, the facts stored in L36's two phases (recruit, then bind), after `wipe`."""
    facts, phases, questions = l39.phases_of(seed, pick)
    out = [({"clear", "wipe"}, 200, False, None), (set(), 100, None, None)]
    k = 0
    while k < len(phases):
        on, ms, learn, read = phases[k]
        if learn is True and on & set(l39.ROLES):  # L30's second object, learning on, then its hold (300)
            out += [(on, ms, None, read), (set(), 100, None, None), ({"store"}, 300, None, None),
                    ({"bind"}, 300, True, None), (set(), 200, False, None)]
            k += 2
            continue
        out.append(phases[k])
        k += 1
    return facts, out, questions


def schedule(args) -> tuple:
    facts, phases, questions = phases_of(args[1])
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, x, True) for x in sorted(on - held)] + [(t, x, False) for x in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            window = ms if read[0] == "try" else 100
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, questions, reads)


def run(args) -> dict:
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return l39.measure(bench, info)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L40_GPU")) if os.environ.get("L40_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("recruited")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [l39.measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {l39.STORED * l39.IN_FACTS} facts on recruited units, programs of two steps tried "
          f"in turn" + (", on the GPU" if os.environ.get("L40_GPU") else "") + ".\n")
    print(f"  {'condition':<14}" + "".join(f"{k:>14}" for k in KEYS))
    names = os.environ.get("L40_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L40_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<14}" + "".join(f"{mean_se([r[key] for r in rows], 2):>14}" for key in KEYS), flush=True)
        if os.environ.get("L40_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
