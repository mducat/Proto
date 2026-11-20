"""Experiment L35: L32's programs on facts bound by units recruited by use (§3, §9.7, step 3).

L31 to L33 chain recalls on L30's conjunctions, a unit per pair (relation, object) wired in advance. L34 bound
the same facts with units recruited by use (`recruited_pool`), less surely (0.81 to 0.86 against 1.00). Here
L32's programs run on them: a step reads a unit recruited when the fact was stored, and a chain reads several
in turn, so an error at one step is carried to the next.

The circuit is L32's (its program, pointer, clock from outside, commands and halt), with, in L30's binding,
L34's two pools in place of the conjunctions (`l32.net_of(..., binding=...)`): `pp` for the agents, `ap` for the
patients, 12 units each, as many as the pairs stored; and the inputs `store` and `wipe`. The trials and measures
are L32's, but a fact is stored in L34's two phases: clear (100 ms), rest (50), the relation (200), rest (100),
the first object with its role's cue (200), rest (100), the second (200), rest (100); recruit (`store`, 300);
bind (learning on, 300); rest (200). `wipe` empties the committed latches at the start.

  recruited       as above
  conjunctions    L30's conjunctions, on the same trials (L32's circuit, the facts stored in two phases)
  no commitment   a unit taken can be taken again

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l35_lif_recruited_chains.py
L35_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L35_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l30_lif_relations as l30  # noqa: E402  (its facts and conjunctions)
import l32_lif_program as l32  # noqa: E402  (its circuit, programs and measures)
import l34_lif_recruited as l34  # noqa: E402  (its pools' settings)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L35_SEEDS", 20)))
OBJECTS, ROLES, SLOTS, CYCLES, PROGRAMS = l30.OBJECTS, l30.ROLES, l32.SLOTS, l32.CYCLES, l32.PROGRAMS
UNITS = int(os.environ.get("L35_UNITS", l30.STORED * l30.IN_FACTS))  # units per role: the 12 pairs stored
CONDITIONS = ("recruited", "conjunctions", "no commitment")
KEYS = l32.KEYS
POOLS = ("pp", "ap")
# L34's pools, with the commitment set harder (4 mV against 2) and one unit per fact held harder (80 against 60):
# on probes of 3 to 4 seeds (12 chains), a unit was recruited for four facts in a row, its committed latch
# unset, and two were recruited for one fact; first steps rose from 0.78 to 0.89, later ones stayed near 0.5
POOL = l34.POOL | {"w_commit": 4.0, "w_once": 80.0, "w_first": 80.0} | l34.l28.settings("L35_POOL")


def binding_of(condition: str, pool: dict | None = None, bind: bool = False, assoc: dict | None = None,
               units: int | None = None, names: tuple[str, str] = POOLS):
    """For `l30.net_of`: the inputs that cue the recruitment, and the units the associations learn from. `pool`
    replaces the pools' settings, `assoc` the associations', `units` the pools' size, `names` their names (the
    agents', the patients'); with `bind`, a cue `bind` and the commitment only while it is on (L36)."""
    pool = POOL if pool is None else pool
    assoc = l34.ASSOCIATION if assoc is None else assoc
    units = UNITS if units is None else units

    def binding(net, agents, patients, relation, cue):
        store, wipe = net.source("store"), net.source("wipe")
        extra = {"bind": net.source("bind")} if bind else {}
        if condition == "conjunctions":
            per_agent = net.conjunction("pcj", agents, relation, **l30.CONJ)
            per_patient = net.conjunction("acj", patients, relation, **l30.CONJ)
            return ({"pa": [u for row in per_agent.units for u in row],
                     "ag": [u for row in per_patient.units for u in row]}, l30.l28.ASSOCIATION)
        pools = [net.recruited_pool(name, items, relation, units, store, cue.clear, wipe, **pool, **extra)
                 for name, items in zip(names, (agents, patients))]
        return {"pa": pools[0].units, "ag": pools[1].units}, assoc
    return binding


def net_of(condition: str, pool: dict | None = None, bind: bool = False, assoc: dict | None = None,
           units: int | None = None):
    units = UNITS if units is None else units
    c, net = l32.net_of("program", binding=binding_of(condition, pool, bind, assoc, units))
    # declared here: L30's net, which made the pools, is extended by L31's and L32's under their own conditions
    net.lesion("no commitment", *[f"{pool}_com{j}_holds_{pool}_c{j}" for pool in POOLS for j in range(units)])
    net.lesion("no residual", *[f"{pool}_{j}_matches" for pool in POOLS for j in range(units)])
    return c, net


def build(condition: str, pool: dict | None = None, bind: bool = False, assoc: dict | None = None,
          units: int | None = None):
    c, net = net_of(condition, pool, bind, assoc, units)
    return c, net.circuit(condition)


def phases_of(seed: int, pick: list[tuple[str, int]] | None = None, bind: bool = False) -> tuple:
    """L32's run, the facts stored in two phases (recruit, then bind) after `wipe`; with `bind`, the cue `bind`
    on while they are bound."""
    facts, phases, asked = l32.phases_of(seed, pick)
    out = [({"clear", "wipe"}, 200, False, None), (set(), 100, None, None)]
    k = 0
    while k < len(phases):
        on, ms, learn, read = phases[k]
        if learn is True and on & set(ROLES):  # L32's second object, learning on, then its hold (300)
            out += [(on, ms, None, read), (set(), 100, None, None), ({"store"}, 300, None, None),
                    ({"bind"} if bind else set(), 300, True, None), (set(), 200, False, None)]
            k += 2  # the hold after it is replaced
            continue
        out.append(phases[k])
        k += 1
    return facts, out, asked


def schedule(args, bind: bool = False) -> tuple:
    """L32's schedule (`l32.schedule`) on these phases."""
    facts, phases, asked = phases_of(args[1], bind=bind)
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, name, True) for name in sorted(on - held)] + [(t, name, False) for name in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            window = 150 if read[0] == "answer" else 50
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, asked, reads)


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

    per = int(os.environ.get("L35_GPU")) if os.environ.get("L35_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("recruited")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [l32.measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {UNITS} facts of {l30.STORED} relations, {len(PROGRAMS) * l30.IN_FACTS} chains per "
          f"seed of {CYCLES} cycles" + (", on the GPU" if os.environ.get("L35_GPU") else "") + ".\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>16}" for k in KEYS))
    names = os.environ.get("L35_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L35_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>16}" for key in KEYS), flush=True)
        if os.environ.get("L35_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
