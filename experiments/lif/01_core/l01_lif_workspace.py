"""Experiment L01: does a spiking core ignite, select and alternate as the rate model does (experiment 01)?

Two concepts, each an assembly of 40 LIF neurons, under one shared inhibitory population. Nothing
computes coherence or picks a winner: states are read from the spikes afterwards.

A. Ignition: a 30 ms pulse to one assembly. Is activity after the pulse all or none?
   Control: no recurrent synapses within an assembly.
B. Selection: two equal stimuli for 500 ms. Does one win? Control: no inhibition.
C. Succession: two equal stimuli for 3000 ms. Do states alternate, and how regularly?
   Controls: no adaptation, no inhibition.

The weights were picked on seeds 0 to 2 and 100 to 102. These results use seeds 1000 to 1019.
Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l01_lif_workspace.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import parallel_map
from proto.lif import LIFConfig, LIFCore, Stimulus

SEEDS = range(1000, 1020)
STRENGTHS = (10, 15, 20, 21, 22, 23, 24, 25, 30)
PULSE = 30.0
SETTLE = 100.0


def window_rate(core: LIFCore, concept: int, start: float, end: float) -> float:
    _, rates = core.rates(start, end)
    return float(rates[concept].mean())


def ignition_run(config: LIFConfig, strength: float, seed: int) -> tuple[float, float, float]:
    """Rate in the pulse's last 10 ms and 20 to 50 ms after it, and how long the assembly stayed active."""
    core = LIFCore(config, seed)
    core.run(SETTLE)
    core.run(PULSE, (Stimulus(0, strength),))
    core.run(400)
    end = SETTLE + PULSE
    during = window_rate(core, 0, end - 10, end)
    after = window_rate(core, 0, end + 20, end + 50)
    held = sum(s.offset - max(s.onset, end) for s in core.states(SETTLE, core.t) if 0 in s.concepts and s.offset > end)
    return during, after, held


def selection_run(config: LIFConfig, seed: int) -> tuple[float, float, float]:
    """Over 200 to 500 ms, bin by bin: the momentary winner's and loser's rates, and the share with both active."""
    core = LIFCore(config, seed)
    core.run(500, (Stimulus(0, 22), Stimulus(1, 22)))
    _, rates = core.rates(200, 500)
    both = sum(s.offset - s.onset for s in core.states(200, 500) if len(s.concepts) == 2) / 300
    return float(rates.max(axis=0).mean()), float(rates.min(axis=0).mean()), both


def succession_run(config: LIFConfig, seed: int) -> tuple[int, float, float, float, float]:
    """States with one assembly, their mean and CV of duration, share of time any is active, share with both."""
    core = LIFCore(config, seed)
    duration = 3000
    core.run(duration, (Stimulus(0, 22), Stimulus(1, 22)))
    states = core.states(0, duration)
    singles = [s for s in states if len(s.concepts) == 1]
    lengths = np.array([s.offset - s.onset for s in singles])
    active = sum(s.offset - s.onset for s in states) / duration
    both = sum(s.offset - s.onset for s in states if len(s.concepts) == 2) / duration
    mean = float(lengths.mean()) if lengths.size else 0.0
    cv = float(lengths.std() / lengths.mean()) if lengths.size > 1 else 0.0
    return len(singles), mean, cv, active, both


def main() -> None:
    config = LIFConfig()
    print(f"{len(SEEDS)} seeds per condition. Assemblies of {config.per_concept} neurons, "
          f"{config.inhibitory} inhibitory.\n")

    print("A. Ignition: a 30 ms pulse. Rates in Hz in its last 10 ms and 20-50 ms after it")
    print("  strength (mV)   during   after   share above 20 Hz after   held after (ms)   | no recurrence: during   after")
    for strength in STRENGTHS:
        rows = parallel_map(partial(ignition_run, config, strength), SEEDS)
        flat = parallel_map(partial(ignition_run, replace(config, w_within=0.0), strength), SEEDS)
        after = np.array([r[1] for r in rows])
        print(f"  {strength:13d}   {np.mean([r[0] for r in rows]):6.1f}   {after.mean():5.1f}   "
              f"{np.mean(after >= config.active_rate):23.2f}   {np.mean([r[2] for r in rows]):15.0f}   | "
              f"{np.mean([r[0] for r in flat]):21.1f}   {np.mean([r[1] for r in flat]):5.1f}", flush=True)

    print("\nB. Selection: two equal stimuli (22 mV), bin by bin over 200-500 ms")
    print("  condition          winner (Hz)   loser (Hz)   share with both active")
    for name, c in [("intact", config), ("no inhibition", replace(config, w_inh_exc=0.0))]:
        rows = parallel_map(partial(selection_run, c), SEEDS)
        print(f"  {name:<17}  {np.mean([r[0] for r in rows]):13.1f}   {np.mean([r[1] for r in rows]):11.1f}   "
              f"{np.mean([r[2] for r in rows]):22.2f}", flush=True)

    print("\nC. Succession: two equal stimuli for 3000 ms")
    print("  condition          states   mean duration (ms)   CV of duration   share active   share with both")
    for name, c in [("intact", config), ("no adaptation", replace(config, adaptation=0.0)),
                    ("no inhibition", replace(config, w_inh_exc=0.0))]:
        rows = parallel_map(partial(succession_run, c), SEEDS)
        print(f"  {name:<17}  {np.mean([r[0] for r in rows]):6.1f}   {np.mean([r[1] for r in rows]):18.0f}   "
              f"{np.mean([r[2] for r in rows]):14.2f}   {np.mean([r[3] for r in rows]):12.2f}   "
              f"{np.mean([r[4] for r in rows]):15.2f}", flush=True)


if __name__ == "__main__":
    main()
