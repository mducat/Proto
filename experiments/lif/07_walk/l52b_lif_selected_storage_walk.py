"""Experiment L52b: L52a's storage by selection before L51b's walk by selection (§3; roadmap item 5,
`docs/design/binding_by_selection.md`).

L52a showed that L42's three times of binding can be cued by a loop of selection, on the storage alone. Here that
loop stores the facts on L51b's circuit itself (L50's step under L51b's loop, on L45's registers), and L51b's
questions are then asked and walked as in L51b. Nothing of a fact's storage is given but its cues, a window with
learning on, and nothing of a question's walk but its cues and `start`: what stays outside is the facts, the
learning context and `explore`.

The storage loop is L52a's (`l52.storage`), its selector `ssel`, its detectors of the agent and the relation L51b's
own (the same items at the same weights); it is disarmed while questions are asked: `asking`, a latch set by each
question's `clear_prog`, resets `storing` and vetoes its candidates and channels, as its hush of the other units would
hold the wave down. L51b's loop is armed by L42's `run` (set by `start`), off through the storage.

  selection    both loops
  given times  L42's schedule for the storage (L52a's `storing` lesioned), L51b's walk: the control, the storage
               loop removed (L51b, with the storage loop's circuit present and unarmed)

Tasks: the suite's "as tuned", "mirror" and "three steps", L51b's draws and questions. Measures: L51b's (linked,
wrong, farther, loops, time, backs, map, crossed, extra) and L52a's per fact (*store ms*, *given up*). Paired by
seed against L51b's suite run. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/07_walk/l52b_lif_selected_storage_walk.py
L52B_GPU=n on the GPU, n copies at a time; L52B_SEEDS=tuning the tuning seeds; L52B_N the first n seeds.
Through the suite:  .venv\\Scripts\\python -m proto.lif.suite l52b_lif_selected_storage_walk --tasks "as tuned,mirror,three steps"
    --against l51b_lif_selected_step:selection
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l30_lif_relations as l30  # noqa: E402
import l42_lif_recruited_wave as l42  # noqa: E402
import l51_lif_selection as l51  # noqa: E402
import l51b_lif_selected_step as l51b  # noqa: E402  (the circuit, the walk and its measures)
import l52_lif_selected_binding as l52  # noqa: E402  (the storage loop, its schedule and measures)

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment, events_of  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L52B_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L52B_N"])] if os.environ.get("L52B_N") else SEEDS
CONDITIONS = ("selection", "given times")
CONDITIONS = tuple(os.environ["L52B_ONLY"].split(",")) if os.environ.get("L52B_ONLY") else CONDITIONS
SUITE_CONDITIONS = CONDITIONS
PATH_STEPS = l51b.PATH_STEPS
KEYS = (*l51b.KEYS, "store ms", "given up", "leaks")
# `bind` driven weaker than the other cues: at L52a's 5.5 mV it ran at 60 to 100 Hz against L42's 33 to 56, its hush
# held the fresh comparator under its teacher through much of bind_patient (3 to 34 Hz against 77 to 256), and the
# link from the patient's place reached 3 to 5 mV on some units (L42's 15): the wave stopped there in the walk
DRIVE_BIND = float(os.environ.get("L52B_DRIVE_BIND", 4.5))  # at 4.0, 29 Hz: in links stronger, paths no better (8 seeds)
# the units of earlier facts kept silent through the recruit ("free": the recruit lifts the silence from the
# uncommitted units only; "1": from every unit, as first reported; "0": no silence at all)
QUIET_OLD = {"free": "free", "1": True, "0": False}[os.environ.get("L52B_QUIET_OLD", "free")]
# the populations the measures read (L51b's walk, L42's extra pointers, L52a's storage): the GPU records only
# these, in the windows read (every population, 0.4 GB of host memory each 10 s of a batch of 8)
WATCH = ("found", "ch_ask", "ch_restore", "ch_back", *(f"rel_{r}" for r in range(l51b.STORED)),
         *(f"wk{j}_0" for j in range(l42.UNITS)), "self_bound", "storing", *(f"tried_{t}" for t in l52.TIMES),
         "given_up")
VIEW = ("facts stored by L52a's loop of selection, then walked by L51b's", "L52b selected storage and walk")


def net_of(condition: str):
    """L51b's circuit (its walk loop, selection), with L52a's storage loop on it; `condition` lesions the storage."""
    c, net = l51b.net_of("selection")
    # L51b's own lesions for its selection (its timers' links), under every condition here: declared under
    # "selection", they were dropped by net.circuit("given times"), and clear_res's timer set `dead` on every walk
    net.lesion(condition, *[x for x in net.lesions("selection") if condition != "selection"])
    with net.part("L52b: the storage disarmed while questions are asked"):
        net.latch("asking", set=net["clear_prog"], reset=net["nowhere"], **(l51.LATCH | {"w_ie": 4.0, "w_set": 90.0}))
    return l52.storage(c, net, condition, sel="ssel", shared=("ag", "rel"), stops=("asking",),
                       quiet_old=QUIET_OLD, drive_bind=DRIVE_BIND)


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def phases_of(seed: int, condition: str, pick=None) -> tuple:
    """L52a's storage (its windows, or L42's times for given times), then L51b's questions, as L51b asks them."""
    facts, phases = l52.phases_of(seed, condition)
    _, walked, questions = l51b.phases_of(seed, pick)
    stored = len(l42.phases_of(seed, pick=lambda qs: [])[1])  # L51b's storage phases, replaced by L52a's
    return facts, phases + walked[stored:], questions


def schedule(args) -> tuple:
    facts, phases, questions = phases_of(args[1], args[0])
    events, end, reads = events_of(phases, lambda read, ms: ms if read[0] in ("walk", "fact") else 100)
    return events, end, (facts, questions, reads)


def measure(bench, info) -> dict:
    facts, questions, reads = info
    walked = l51b.measure(bench, info)
    stored = l52.measure_storage(bench, reads)
    return walked | {"store ms": stored["ms"], "given up": stored["given up"], "leaks": readout_leaks(bench, facts)}


def readout_leaks(bench, facts) -> float:
    """Share of the facts whose unit answers a second object on its readout (above 5 mV): the patient's (`pa`,
    from the unit of the agent and relation) or the agent's (`ag`, from the unit of the patient and relation)."""
    objects, relations = l42.OBJECTS, [f"rel_{r}" for r in range(l51b.STORED)]
    out = []
    for pool, read, role, key in (("pu", "pa", 0, 2), ("au", "ag", 1, 1)):
        units = [f"{pool}_{j}" for j in range(l42.UNITS)]
        unit_of = bench.weights([f"f_{role}_{q}" for q in range(objects)] + relations, units, plastic=True)
        w = bench.weights(units, [f"{read}_{q}" for q in range(objects)], plastic=True)
        for r, a, b in facts:
            j = int(np.argmax(unit_of[(a, b)[role]] + unit_of[objects + r]))
            want = (a, b)[key - 1]
            out.append(any(w[j, q] > 5 for q in range(objects) if q != want))
    return float(np.mean(out))


EXPERIMENT = Experiment("L52B", build, schedule, measure, CONDITIONS, KEYS, SEEDS,
                        watch=WATCH if os.environ.get("L52B_WATCH", "1") == "1" else ())


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds, L42's facts "
                    f"stored by L52a's loop, paths walked by L51b's (up to {PATH_STEPS} steps)")


if __name__ == "__main__":
    main()
