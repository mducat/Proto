"""Experiment L15: does keeping the membrane potential bounded change the spiking agent?

In L11 to L14 synapses act as currents and adaptation is subtracted whatever the voltage, so the potential
falls to -237 mV or lower (`docs/limits.md`). Two changes, crossed:

  synapses    "current" (as before), or "conductance" (reversal potentials at 0 and -80 mV)
  adaptation  subtracted (as before), or bounded (reversal potential at -85 mV)

Current synapses with subtracted adaptation are the control. No weight is tuned again: every condition uses
`binding_config`, whose weights were picked with current-based synapses, so a loss shows what the agent
costs as it stands, not what bounded potentials could do after tuning.

Each agent explores the hub world for 600 moves, then makes one decision from starts 0, 2 and 9 for each
need, with the rules of L13 (peak evaluation, branch blame, 6 plans), and routes read against true paths as
in L11 to L13. The same seeds serve every condition. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/01_core/l15_lif_bounded_potential.py
"""

from dataclasses import replace

import brian2 as b2
import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import hub_world

SEEDS = range(1500, 1510)
MOVES = 600
STARTS = (0, 2, 9)
NEEDS = ("food", "water")
CONDITIONS = [("current", False), ("current", True), ("conductance", False), ("conductance", True)]
SAMPLE = 5.0  # ms between samples of the potential
FAR_BELOW = -100.0  # mV


def learned_map(agent: LIFAgent) -> tuple[float, float]:
    """The share of true paths with a learned link both ways, and the learned links per place that follow no path."""
    true, spurious = [], 0
    for place in agent.world.places:
        steps = agent.successors(place)
        neighbours = set(agent.world.neighbours(place))
        true += [k in steps for k in neighbours]
        spurious += len(steps - neighbours)
    return float(np.mean(true)), spurious / len(agent.world.places)


def run(item: tuple[int, tuple[str, bool]]) -> dict:
    seed, (synapses, bounded) = item
    config = replace(binding_config(), synapses=synapses, bounded_adaptation=bounded)
    agent = LIFAgent(config, hub_world(), seed, stops_at_verdict=True)
    agent.explore(MOVES)
    paths, spurious = learned_map(agent)
    bound = np.mean([agent.world.resources.get(next(iter(agent.bound_places(r)), None)) == r for r in agent.resources])

    core = agent.core
    watched = [int(np.flatnonzero(core._concept == k)[0]) for k in range(config.concepts)]
    potential = b2.StateMonitor(core.exc, "v", record=watched, dt=SAMPLE * b2.ms, name="probe_v")
    core.network.add(potential)
    begin = core.t
    reached, plans = [], []
    for start in STARTS:
        for need in NEEDS:
            agent.place = start
            decision = agent.decide({need: 1.0})
            reached.append(agent.reaches(decision, need))
            plans.append(len(decision.plans))
    _, rates = core.rates(begin, core.t)
    active = rates[:agent.n_places].max(axis=0)
    active = active[active >= config.active_rate]
    v = np.asarray(potential.v / b2.mV)
    return {"reached": float(np.mean(reached)), "plans": float(np.mean(plans)), "paths": paths, "spurious": spurious,
            "bound": float(bound), "rate": float(active.mean()) if active.size else 0.0,
            "active": active.size * config.rate_bin / (core.t - begin), "lowest": float(v.min()),
            "far": float((v < FAR_BELOW).mean())}


def main() -> None:
    print(f"{len(SEEDS)} agents, {MOVES} moves of exploration, {len(STARTS) * len(NEEDS)} decisions each.\n")
    items = [(seed, condition) for condition in CONDITIONS for seed in SEEDS]
    results = parallel_map(run, items)
    print(f"  {'synapses':<13}{'adaptation':<12}{'reached':>8}{'plans':>7}{'paths':>7}{'false/place':>12}{'bound':>7}"
          f"{'Hz held':>9}{'active':>8}{'lowest mV':>11}{'< -100':>8}")
    for i, (synapses, bounded) in enumerate(CONDITIONS):
        rows = results[i * len(SEEDS):(i + 1) * len(SEEDS)]
        mean = {key: np.mean([r[key] for r in rows]) for key in rows[0]}
        lowest = min(r["lowest"] for r in rows)
        print(f"  {synapses:<13}{'bounded' if bounded else 'subtracted':<12}{mean['reached']:8.2f}{mean['plans']:7.1f}"
              f"{mean['paths']:7.2f}{mean['spurious']:12.1f}{mean['bound']:7.2f}{mean['rate']:9.0f}{mean['active']:8.2f}"
              f"{lowest:11.0f}{mean['far']:8.2f}", flush=True)


if __name__ == "__main__":
    main()
