"""Experiment L47: the margins of the settings set by hand in L45's circuit (§3, §9.7, step 3; method).

From L39 on, each fix set one or two weights by hand, on the GPU, on the seeds it reported, and kept the first value
that worked. A result that falls apart a little off that value weighs less than one that holds over a range. Here
each of those weights is scaled, one at a time, by 0.8 and 1.2 (`L47_LEVELS`), in L45's circuit ("amplified") on
L42's task, on report seeds never used for tuning:

  registers     the origin and goal registers' self-excitation (L44: 0.7, of L38's 0.65)
  loop          each step's unit relayed back onto itself while its question is on (L45: 30 mV)
  guide         the guided try's unit relayed back onto itself through its pointer (L42: 30 mV)
  read          a read gate onto the answer's item (L28: 6 mV)
  clock gates   the gates through `run` of the clock's pulses (L32: 10 mV)
  ticks         the clock's pulses onto the commands they give (L42: 20 mV)
  restore       a restore gate onto the agent's item (L39: 32 mV)
  cut relation  the first step's relation emptied before B is copied (L43: 80 mV)

Each setting is a module's own dict entry (or constant), changed while the circuit is built and put back after; the
rest is L45's. Measures: L45's and L46's (linked questions ending on nothing); and the paths found paired seed by
seed against the settings as set. Means over the seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/05_search/l47_lif_margins.py
L47_GPU=1 runs every job on the GPU as one network; L47_GPU=n, n copies at a time. L47_SEEDS sets the number of
report seeds (20), L47_ONLY the conditions, L47_LEVELS the levels (the finer run: 0.9,0.95,1.1 on the registers and
the clock gates), L47_TRACE prints each seed's trace.
"""

import os
from contextlib import contextmanager

import numpy as np

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l30_lif_relations as l30  # noqa: E402  (the read onto the answer)
import l32_lif_program as l32  # noqa: E402  (the clock's gates)
import l45_lif_amplified_steps as l45  # noqa: E402  (its circuit, trials and measures)
from l45_lif_amplified_steps import l42, l43, l44  # noqa: E402  (their settings)

from proto.lif.config import REPORT_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402

SEEDS = REPORT_SEEDS[:int(os.environ.get("L47_SEEDS", 20))]
SETTINGS = {  # name: (where it lives, its key)
    "registers": (l44.REGISTERS, "w_self"),
    "loop": (l45, "W_AMP"),
    "guide": (l42.WIRE, "guide"),
    "read": (l30.WIRE, "read"),
    "clock gates": (l32.TICK, "w_relay"),
    "ticks": (l42.WIRE, "tick"),
    "restore": (l42.WIRE, "restore"),
    "cut relation": (l43.HELD, "cut_rel"),
}
LEVELS = tuple(float(x) for x in os.environ.get("L47_LEVELS", "0.8,1.2").split(","))
BASE = "as set"
CONDITIONS = (BASE, *[f"{name} x{level:g}" for name in SETTINGS for level in LEVELS])
KEYS = (*l45.KEYS, "none")
VIEW = ("L45's circuit, one setting scaled", "L47 margins")


def get(name: str) -> float:
    where, key = SETTINGS[name]
    return where[key] if isinstance(where, dict) else getattr(where, key)


def put(name: str, value: float) -> None:
    where, key = SETTINGS[name]
    if isinstance(where, dict):
        where[key] = value
    else:
        setattr(where, key, value)


def parse(condition: str) -> tuple[str | None, float]:
    if condition == BASE:
        return None, 1.0
    name, level = condition.rsplit(" x", 1)
    return name, float(level)


@contextmanager
def scaled(condition: str):
    """The setting of a condition scaled while inside, put back after."""
    name, level = parse(condition)
    if name is None:
        yield
        return
    old = get(name)
    put(name, old * level)
    try:
        yield
    finally:
        put(name, old)


def net_of(condition: str):
    with scaled(condition):
        return l45.net_of("amplified")


def build(condition: str):
    with scaled(condition):
        return l45.build("amplified")


phases_of, schedule = l45.phases_of, l45.schedule


def measure(bench, info) -> dict:
    out = l45.measure(bench, info)
    _, trace = out["trace"]
    return out | {"none": sum(t[3] is None for t in trace if t[2])}


EXPERIMENT = Experiment("L47", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    rows = EXPERIMENT.main(
        f"{len(SEEDS)} report seeds ({SEEDS.start} to {SEEDS.stop - 1}), L45's circuit, one setting scaled by "
        + " or ".join(f"{level:g}" for level in LEVELS), width=22)
    if BASE not in rows:
        return
    base = np.array([r["linked"] for r in rows[BASE]])
    print("\n  paths found against the settings as set, paired by seed:")
    for name, rs in rows.items():
        if name == BASE:
            continue
        d = np.array([r["linked"] for r in rs]) - base
        print(f"  {name:<22}{d.mean():+.3f} ± {d.std(ddof=1) / np.sqrt(len(d)):.3f}", flush=True)


if __name__ == "__main__":
    main()
