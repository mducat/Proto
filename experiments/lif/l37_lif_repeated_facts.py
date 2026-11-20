"""Experiment L37: facts met more than once, on recruited units (§3, §9.7, step 3).

L36 stored each fact once. A fact met again should find its unit, not take a second one, and being learned again
should not blur what is known. On an audit of the storing (4 seeds, each fact stored twice, with L36's pools):
the residual already recruits nothing the second time (96 of 96); but the binding learned again, with no unit
driven by a fresh latch, spread through the associations (61 of 192 pairs answered right). The unit matching the
pair fires at about 30 Hz, too weakly to silence the others as a unit driven by its latch does (150 to 250 Hz),
and the associations, learning in one go (`a_plus` 0.5), bound units firing at 2 to 7 Hz to the fact's object.

The triplet rule potentiates in proportion to the square of the postsynaptic rate (Pfister and Gerstner 2006).
With `a_plus` at 0.1 for the pools' synapses and for the associations, a unit driven by its latch still learns
its pair in one storing, and a unit firing at a few Hz barely does: on the audit, 176 of 192 pairs right after
storing twice, and 96 of 96 after storing once.

The circuit is L36's (L32's program on L34's pools, the commitment only while bound), with 18 units by pool (12
pairs stored by role): room for a second unit per pair, to show what the residual saves. The trials are L32's,
every fact stored twice: all twelve, then all twelve again in the same order.

  twice           facts stored twice, learning of the pools and the associations at a_plus 0.1, and the units
                  reaching the residual through a detector of a pair known (`w_known`): a threshold tells a unit
                  answering its whole pair from one answering half
  one-shot        facts stored twice, L36's learning (a_plus 0.5)
  no residual     as "twice", the units' path to the residual removed: a pair met again is recruited again
  once            facts stored once, learning at a_plus 0.1
  conjunctions    L30's conjunctions, facts stored twice

Measures: L32's, and units per pair (the units committed at the end, per pair stored; 1 is a unit each).
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l37_lif_repeated_facts.py
L37_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L37_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import l32_lif_program as l32  # noqa: E402  (its measures)
import l35_lif_recruited_chains as l35  # noqa: E402  (its circuit and trials)
import l36_lif_bound_commitment as l36  # noqa: E402  (its pools)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L37_SEEDS", 20)))
CONDITIONS = ("twice", "one-shot", "no residual", "once", "conjunctions")
KEYS = (*l32.KEYS, "units per pair")
PAIRS = l35.UNITS  # pairs stored by role: 12
UNITS = int(os.environ.get("L37_UNITS", 18))  # units by pool
SELECTIVE = l35.l34.l28.settings("L37_RATE") or {"a_plus": 0.1}  # learning that needs a high postsynaptic rate
# a pair known shuts the residual through a detector with a threshold (`w_known`), not by the units directly: on
# the audit (4 seeds, 18 units, facts stored twice), the units' direct inhibition let a pair met again recruit a
# second unit 58 % of the time at 20 mV; at 100 mV it fell to 12 %, but 20 % of new pairs found the residual shut
# by units answering half of them. Through the detector at 16 mV: 16 % and 6 %, 188 of 192 pairs right after
KNOWN = {"w_known": 16.0} | l35.l34.l28.settings("L37_KNOWN")
POOL = {"selective": l36.POOL | SELECTIVE | KNOWN, "one-shot": l36.POOL | KNOWN}
ASSOC = {"selective": l35.l34.ASSOCIATION | SELECTIVE, "one-shot": l35.l34.ASSOCIATION}


VIEW = ("program on facts stored twice", "L37 repeated facts")  # the motif viewer's name and group


def setup(condition: str) -> tuple[str, str, bool]:
    """L35's condition the circuit is built as, the learning ("selective" or "one-shot"), and whether the facts
    are stored twice."""
    base = {"no residual": "no residual", "conjunctions": "conjunctions"}.get(condition, "recruited")
    return base, "one-shot" if condition == "one-shot" else "selective", condition != "once"


def net_of(condition: str):
    base, learning, _ = setup(condition)
    return l35.net_of(base, POOL[learning], True, ASSOC[learning], UNITS)


def build(condition: str):
    base = setup(condition)[0]
    c, net = net_of(condition)
    return c, net.circuit(base)


def phases_of(seed: int, pick: list[tuple[str, int]] | None = None, twice: bool = True) -> tuple:
    """L36's trials (`bind` on while a fact is bound), every fact stored twice; then, at the end, a window where
    the committed latches are read."""
    facts, phases, asked = l35.phases_of(seed, pick, bind=True)
    if twice:
        k = next(i for i, ph in enumerate(phases) if "clear_prog" in ph[0])  # the first chain
        phases = phases[:k] + phases[2:k] + phases[k:]  # the storing again, after the wipe
    return facts, phases + [(set(), 200, None, ("units", 0, 0))], asked


def schedule(args) -> tuple:
    condition, seed = args
    facts, phases, asked = phases_of(seed, twice=setup(condition)[2])
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, n, True) for n in sorted(on - held)] + [(t, n, False) for n in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            window = 150 if read[0] == "answer" else 50 if read[0] == "result" else 200
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, asked, reads)


def measure(bench, info, condition: str) -> dict:
    out = l32.measure(bench, info)
    if setup(condition)[0] == "conjunctions":
        out["units per pair"] = l35.l30.RELATIONS * l35.l30.OBJECTS / PAIRS  # wired in advance
    else:
        t0, t1 = next((a, b) for kind, *_, a, b in info[2] if kind == "units")
        committed = sum(bench.rate(f"{pool}_com{j}", t0, t1) > 20 for pool in l35.POOLS for j in range(UNITS))
        out["units per pair"] = committed / (2 * PAIRS)
    return out


def run(args) -> dict:
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return measure(bench, info, condition)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L37_GPU")) if os.environ.get("L37_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("twice")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info, condition) for copy, (_, _, info), (condition, _) in zip(batch.copies, plans, mine)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {PAIRS} facts stored twice (once in \"once\"), {UNITS} units by pool, "
          f"{len(l32.PROGRAMS) * l35.l30.IN_FACTS} chains per seed" + (", on the GPU" if os.environ.get("L37_GPU") else "") + ".\n")
    print(f"  {'condition':<14}" + "".join(f"{k:>15}" for k in KEYS))
    names = os.environ.get("L37_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L37_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<14}" + "".join(f"{mean_se([r[key] for r in rows], 2):>15}" for key in KEYS), flush=True)
        if os.environ.get("L37_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
