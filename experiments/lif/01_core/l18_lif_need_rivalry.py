"""Experiment L18: rivalry between needs, so that the network's goals follow the relative hand rule.

L17 moved the weighting of goals by needs into the network: each need excites the goal units of its
resource. No calibration matched the hand rule, which is relative (a plan passes if its need is at least
0.8 times the strongest need), because a goal's voice depended on its own need only. Here the needs
compete before they reach the goals (`need_relay`): a relay group per need is excited by its need and
inhibited by the other relays (`relay_rivalry`), and excites the goal units of its resource in place of
the need through depressing synapses. Only the strongest need gets through; equal needs share.

The reading of the assembly is L17's first (0.25 mV), which leaves goals silent without their need. The
weights were set offline: the relays on the needs alone (they are deterministic), the relay's weight onto
the goals on plans recorded from L17's tuning agents (seeds 1790 to 1797), against the hand rule over
pairs of needs.

Conditions, on agents explored for 600 moves in the hub world, with the gate of L16:
  hand          the vote weighted by priorities (the reference)
  rivalry       the needs weight the goals in the network, through competing relays
  no rivalry    the same network without `relay_rivalry` (the control)
  wanders       never decides

Life: 120 s with needs fatal after 30 s or 20 s, with the rules of L13. As the roadmap asks, the rule is
judged on decisions; survival is reported too. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/01_core/l18_lif_need_rivalry.py
"""

from dataclasses import replace

import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import hub_world

SEEDS = range(1800, 1820)
MOVES = 600
DURATION = 120_000.0
FATAL = (30_000.0, 20_000.0)
CONDITIONS = ("hand", "rivalry", "no rivalry", "wanders")
WEIGHTS = {"w_goal_weighted": 0.25, "need_relay": True}  # the relay's weights are in LIFConfig, set offline


def life(agent: LIFAgent, fatal: float, mode: str) -> dict:
    agent.rollback()
    lived, alive = agent.live(DURATION, fatal, mode)
    accepted = [(needs, d) for needs, d in zip(agent.thought_at, agent.decided) if d.accepted and d.target]
    strongest = [d.target == max(needs, key=needs.get) for needs, d in accepted]
    reached = [agent.world.resources.get(d.route[-1]) == d.target for _, d in accepted]
    n = len(agent.decided)
    return {"life": lived / DURATION, "alive": float(alive), "decisions": n,
            "accepted": len(accepted) / n if n else np.nan,
            "strongest": float(np.mean(strongest)) if accepted else np.nan,
            "reached": float(np.mean(reached)) if accepted else np.nan}


def explored(seed: int, config=None, **options) -> LIFAgent:
    agent = LIFAgent(config or binding_config(), hub_world(), seed, stops_at_verdict=True, feels_needs=True,
                     initiation="gate", **options)
    agent.explore(MOVES)
    agent.snapshot()
    return agent


def run(seed: int) -> dict:
    out = {}
    hand = explored(seed)
    for fatal in FATAL:
        out["hand", fatal] = life(hand, fatal, "deliberates")
        out["wanders", fatal] = life(hand, fatal, "wanders")
    config = replace(binding_config(), **WEIGHTS)
    rivalry = explored(seed, config, weighting="network")
    control = explored(seed, config, weighting="network", lesions=("relay_rivalry",))
    for fatal in FATAL:
        out["rivalry", fatal] = life(rivalry, fatal, "deliberates")
        out["no rivalry", fatal] = life(control, fatal, "deliberates")
    return out


def main() -> None:
    print(f"{len(SEEDS)} agents, {MOVES} moves of exploration, lives of {DURATION / 1000:.0f} s; weights {WEIGHTS}.\n")
    results = parallel_map(run, SEEDS)
    print(f"  {'condition':<11}{'fatal':>6}{'life':>7}{'vs hand':>15}{'alive':>7}{'decisions':>13}"
          f"{'accepted':>14}{'strongest':>14}{'reached':>14}")
    for fatal in FATAL:
        for condition in CONDITIONS:
            rows = [r[condition, fatal] for r in results]
            mean = {k: np.nanmean([r[k] for r in rows]) if any(not np.isnan(r[k]) for r in rows) else np.nan
                    for k in rows[0]}
            # Life less the same agent's life with the hand rule, and its standard error over agents.
            gap = np.array([r[condition, fatal]["life"] - r["hand", fatal]["life"] for r in results])
            versus = f"{gap.mean():+.2f} ± {gap.std(ddof=1) / np.sqrt(len(gap)):.2f}"

            def se(key):  # standard error over the agents that have a value
                values = np.array([r[key] for r in rows if not np.isnan(r[key])])
                return values.std(ddof=1) / np.sqrt(len(values)) if len(values) > 1 else np.nan

            shares = "".join(f"{mean[k]:7.2f} ± {se(k):.2f}" for k in ("accepted", "strongest", "reached"))
            print(f"  {condition:<11}{fatal / 1000:>5.0f}s{mean['life']:7.2f}{versus:>15}{mean['alive']:7.2f}"
                  f"{mean['decisions']:7.1f} ± {se('decisions'):.1f}{shares}", flush=True)


if __name__ == "__main__":
    main()
