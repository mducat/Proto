"""Experiment L16: a gate in the network starts deliberation, in place of a threshold in the agent.

The first of the hand-written rules of `LIFAgent.live` and `decide` to move into the network. Each need
drives a population of its own (`feels_needs`), and a gate population sums their spikes. With initiation
"gate" the agent deliberates when the gate fired during its last move; with "hand" when a need reaches
DECIDE_AT = 0.6, as in L12 and L13. The gate's weight was set so that one need fires it from about 0.6.
A "summed" gate is excited by every need, so two needs fire it from about 0.35 each; a gate "per_need" has
a group for each need, excited by that need alone, so it opens as DECIDE_AT does. Needs and gate have no
noise, so they change nothing else in the network.

Conditions, from the same explored agent (600 moves in the hub world):
  hand       the threshold in the agent (the reference)
  summed     the summed gate
  per need   the gate per need, explored again (identically: needs and gate draw nothing)
  lesioned   the gate per need without its input from the needs (`need_gate` removed), explored again
  wanders    never decides

Life: 120 s with needs fatal after 30 s or 20 s, with the rules of L13 (peak evaluation, branch blame,
6 plans) and routes read against true paths. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/01_core/l16_lif_gate.py
"""

from dataclasses import replace

import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import hub_world

SEEDS = range(1600, 1620)
MOVES = 600
DURATION = 120_000.0
FATAL = (30_000.0, 20_000.0)
CONDITIONS = ("hand", "summed", "per need", "lesioned", "wanders")


def life(agent: LIFAgent, fatal: float, mode: str) -> dict:
    agent.rollback()
    lived, alive = agent.live(DURATION, fatal, mode)
    starts = agent.thought_at
    strongest = [max(n.values()) for n in starts]
    return {"life": lived / DURATION, "alive": float(alive), "decisions": len(starts),
            "strongest": float(np.mean(strongest)) if starts else np.nan,
            "early": float(np.mean([s < LIFAgent.DECIDE_AT for s in strongest])) if starts else np.nan}


def explored(seed: int, gate: str, **options) -> LIFAgent:
    agent = LIFAgent(replace(binding_config(), gate=gate), hub_world(), seed, stops_at_verdict=True,
                     feels_needs=True, **options)
    agent.explore(MOVES)
    agent.snapshot()
    return agent


def run(seed: int) -> dict:
    out = {}
    summed = explored(seed, "summed")
    for fatal in FATAL:
        out["hand", fatal] = life(summed, fatal, "deliberates")
        summed.initiation = "gate"
        out["summed", fatal] = life(summed, fatal, "deliberates")
        summed.initiation = "hand"
        out["wanders", fatal] = life(summed, fatal, "wanders")
    per_need = explored(seed, "per_need", initiation="gate")
    lesioned = explored(seed, "per_need", initiation="gate", lesions=("need_gate",))
    for fatal in FATAL:
        out["per need", fatal] = life(per_need, fatal, "deliberates")
        out["lesioned", fatal] = life(lesioned, fatal, "deliberates")
    return out


def main() -> None:
    print(f"{len(SEEDS)} agents, {MOVES} moves of exploration, lives of {DURATION / 1000:.0f} s.\n")
    results = parallel_map(run, SEEDS)
    print(f"  {'condition':<10}{'fatal':>6}{'life':>7}{'vs hand':>15}{'alive':>7}{'decisions':>11}"
          f"{'need at start':>15}{'before 0.6':>12}")
    for fatal in FATAL:
        for condition in CONDITIONS:
            rows = [r[condition, fatal] for r in results]
            mean = {k: np.nanmean([r[k] for r in rows]) if any(not np.isnan(r[k]) for r in rows) else np.nan for k in rows[0]}
            # Life less the same agent's life with the hand rule, and its standard error over agents.
            gap = np.array([r[condition, fatal]["life"] - r["hand", fatal]["life"] for r in results])
            versus = f"{gap.mean():+.2f} ± {gap.std(ddof=1) / np.sqrt(len(gap)):.2f}"
            print(f"  {condition:<10}{fatal / 1000:>5.0f}s{mean['life']:7.2f}{versus:>15}{mean['alive']:7.2f}"
                  f"{mean['decisions']:11.1f}{mean['strongest']:15.2f}{mean['early']:12.2f}", flush=True)


if __name__ == "__main__":
    main()
