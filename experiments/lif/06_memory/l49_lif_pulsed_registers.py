"""Experiment L49: L45's circuit, its origin and goal held in facilitating synapses and read by pulses (§3, §9.7;
roadmap, the pulsed register in L45's circuit).

L47 found the origin and goal registers' self-excitation the fragile setting of L45's circuit (−5 % to +10 %); L48
built a register held silent in facilitating synapses, refreshed by a pulse every 400 ms, that holds over ×0.75 to
×1.25 of its setting alone. Here L45's two registers are such registers (`l42.net_of(pulsed=...)`):
  written    through a gate by disinhibition while their cue is on, as L45's; the cue held for 1.4 s, not 200 ms,
             the time a pulsed register takes to give up its old item
  refreshed  by a pulse of 50 ms every 400 ms from the first question on (`refresh_orig`, `refresh_goal`), but
             not while the register is written: its old item, without pulses, gives up its facilitation (as in L48);
             the goal not while the origin is written either (2.8 s in all), nor either register in the 250 ms
             before its tick reads it (`pulses_of`)
  read       by the ticks that use them: `t_restore` excites the origin's items (the agent put back), `t_ask2` the
             goal's (the hit gates); the goal is still being written when the wave starts from it. Their resources
             recover in 60 ms (L48's 200 gave a single burst per read, too short to put the agent back)
  cleared    by `clear_prog`, which inhibits their items: they miss the pulses, and their facilitation decays
The rest is L45's ("amplified").

  pulsed            as above
  no facilitation   the lesion: the same synapses at the use at rest, depressing only
  held by firing    L45's registers, given the same trials (the writes of 1.4 s), no pulses
  L45               L45's registers on its own trials (writes of 200 ms): L45 itself
  pulsed <what> ×x  the margins: the self-excitation ×0.75 and ×1.25, the pulses and the reads ×0.9 and ×1.1

Measures: L45's (linked, wrong, unlinked, tries, first, map, crossed, extra), and *none*: the linked questions per
seed that end on nothing. Means over the seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/06_memory/l49_lif_pulsed_registers.py
L49_GPU=1 runs every job on the GPU as one network; L49_GPU=n, n copies at a time. L49_SEEDS=tuning runs the
tuning seeds (0 to 19) instead of the report seeds (100 to 139), L49_SEEDS=20 the first 20 report seeds (the
margins, as L47); L49_PULSED overrides the registers' settings
(`key=value,...`), L49_ONLY the conditions, L49_TRACE prints each seed's trace.
"""

import os

from proto.experiments import on_path

on_path()  # every family's folder on sys.path: the experiments import each other by name
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l45_lif_amplified_steps as l45  # noqa: E402  (its circuit, trials and measures)
from l45_lif_amplified_steps import l42  # noqa: E402  (its windows)

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS  # noqa: E402
from proto.lif.experiment import Experiment, events_of  # noqa: E402

_SEEDS = os.environ.get("L49_SEEDS", "")  # "tuning", or n: the first n report seeds (the margins: 20, as L47)
SEEDS = (TUNING_SEEDS if _SEEDS == "tuning" else REPORT_SEEDS[:int(_SEEDS)] if _SEEDS.isdigit() else REPORT_SEEDS)
MARGINS = tuple(f"pulsed {what} ×{x}" for what, xs in (("self-excitation", (0.75, 1.25)),
                                                         ("pulses", (0.9, 1.1)), ("reads", (0.9, 1.1))) for x in xs)
CONDITIONS = ("pulsed", "no facilitation", "held by firing", "L45", *MARGINS)
KEYS = (*l45.KEYS, "none")
SUITE_CONDITIONS = ("pulsed", "no facilitation", "L45")  # the suite's (`proto.lif.suite`): the margins left out
WRITE, PERIOD, PULSE = 1400.0, 400.0, 50.0  # ms: a register's cue, the refresh's period and pulse
QUIET = 250.0  # ms without pulses before a tick reads a register
# L48's register, written through its gate's relay (about 42 Hz, as a tick: 24 mV for L48's 20 from a source at 49);
# its resources recover in 60 ms, not 200: a register read for 200 to 300 ms by a tick fires through the read, not in
# one burst (with 200 ms the agent put back by the origin faded, and the search failed more often)
PULSED = {"w_self": 80.0, "w_pulse": 6.5, "w_ei": 3.0, "w_ie": 20.0, "w_write": 24.0, "w_read": 7.5,
          "facilitate": (0.03, 1500.0, 60.0)} | l28.settings("L49_PULSED")
SCALED = {"self-excitation": "w_self", "pulses": "w_pulse", "reads": "w_read"}
UNITS, STORED, OBJECTS, TRIES = l45.UNITS, l45.STORED, l45.OBJECTS, l45.TRIES  # for the viewer
TICKS, ROLES, PROGRAMS, l41 = l45.TICKS, l45.ROLES, l45.PROGRAMS, l45.l41
VIEW = ("a path of two steps, the origin and goal held in facilitating synapses", "L49 pulsed registers")


def net_of(condition: str):
    if condition in ("held by firing", "L45"):
        return l45.net_of("amplified")
    settings = dict(PULSED)
    if condition == "no facilitation":  # the same synapses at the use at rest, depressing only
        settings["facilitate"] = (PULSED["facilitate"][0], 0.0, PULSED["facilitate"][2])
    elif condition != "pulsed":  # a margin: "pulsed <what> ×<x>" (no comma: `L49_ONLY` splits on them)
        what, x = condition.removeprefix("pulsed ").rsplit(" ×", 1)
        settings[SCALED[what]] = PULSED[SCALED[what]] * float(x)
    return l45.net_of("amplified", pulsed=settings)


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit("amplified")


def phases_of(seed: int, pick=None) -> tuple:
    """L45's run, the origin and goal each written for `WRITE` ms (`pick`: the questions asked, for the viewer)."""
    facts, phases, questions = l45.phases_of(seed, pick)
    longer = [(on, WRITE if on & {"origin", "goal"} else ms, learn, read) for on, ms, learn, read in phases]
    return facts, longer, questions


def pulses_of(phases: list, end: float) -> list[tuple]:
    """The refresh's events: each register pulsed every PERIOD ms from the first question on, but not while it is
    written (its old item, without pulses, gives up its facilitation to the new one, as in L48; the goal's not while
    the origin is written either, 2.8 s in all: 1.4 s left the old goal facilitated enough to ignite with the new
    one), nor in the QUIET ms before its tick reads it (a pulse there spends the resource the read needs)."""
    events, quiet, t, first = [], {"orig": [], "goal": []}, 0.0, None
    for on, ms, _, _ in phases:
        if "clear_prog" in on and first is None:
            first = t
        for cue, name, before in (("origin", "orig", 0.0), ("goal", "goal", 0.0),
                                  ("origin", "goal", 0.0),
                                  ("t_restore", "orig", QUIET), ("t_ask2", "goal", QUIET)):
            if cue in on:
                quiet[name].append((t - before, t + ms))
        t += ms
    for name, spans in quiet.items():
        t = first + PERIOD
        while t + PULSE <= end:
            if not any(t0 < t + PULSE and t < t1 for t0, t1 in spans):
                events += [(t, f"refresh_{name}", True), (t + PULSE, f"refresh_{name}", False)]
            t += PERIOD
    return events


def schedule(job) -> tuple:
    condition, seed = job
    facts, phases, questions = (l45.phases_of if condition == "L45" else phases_of)(seed)
    events, end, reads = events_of(phases, lambda read, ms: ms if read[0] in ("try", "rel1", "after") else 100)
    if condition not in ("held by firing", "L45"):
        events += pulses_of(phases, end)
    return sorted(events, key=lambda e: e[0]), end, (facts, questions, reads)


def measure(bench, info) -> dict:
    out = l45.measure(bench, info)
    _, trace = out["trace"]
    return out | {"none": sum(t[3] is None for t in trace if t[2])}


EXPERIMENT = Experiment("L49", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS == TUNING_SEEDS else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), L45's circuit, the origin and goal held in facilitating synapses", width=30)


if __name__ == "__main__":
    main()
