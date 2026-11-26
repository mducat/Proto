"""Experiment L17: needs weight the goals in the network, in place of priorities applied by the agent.

The second hand-written rule to move into the network (after the gate of L16, which every condition here
uses). Until now the vote multiplied each goal's voice by its need's priority, the need over the strongest
need (`LIFAgent.priorities`). With `weighting="network"` each need's units excite the goal units of its
resource (`need_goal`), whose reading of their assembly is weaker and whose biases are spread, so that a
goal speaks for a plan in proportion to how much its need is felt, and the vote counts every goal for a
need equally. The three weights were set offline on plans recorded from 8 tuning agents (seeds 1790 to
1797). Danger is still voted against by the agent.

Conditions, on agents explored for 600 moves in the hub world:
  hand       the vote weighted by priorities (the reference)
  equal      every goal for a need counted equally, with no input from the needs (does weighting matter?)
  network    the needs weight the goals in the network, explored again (identically: goal and need units
             draw nothing and send nothing back)
  lesioned   the network without `need_goal`, explored again (the control)
  wanders    never decides

Life: 120 s with needs fatal after 30 s or 20 s, with the rules of L13 (peak evaluation, branch blame, 6
plans) and routes read against true paths. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/01_core/l17_lif_need_weighted_goals.py
"""

import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import hub_world

SEEDS = range(1700, 1720)
MOVES = 600
DURATION = 120_000.0
FATAL = (30_000.0, 20_000.0)
CONDITIONS = ("hand", "equal", "network", "lesioned", "wanders")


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


def explored(seed: int, **options) -> LIFAgent:
    agent = LIFAgent(binding_config(), hub_world(), seed, stops_at_verdict=True, feels_needs=True,
                     initiation="gate", **options)
    agent.explore(MOVES)
    agent.snapshot()
    return agent


def run(seed: int) -> dict:
    out = {}
    hand = explored(seed)
    for fatal in FATAL:
        out["hand", fatal] = life(hand, fatal, "deliberates")
        hand.weighting = "equal"
        out["equal", fatal] = life(hand, fatal, "deliberates")
        hand.weighting = "hand"
        out["wanders", fatal] = life(hand, fatal, "wanders")
    network = explored(seed, weighting="network")
    lesioned = explored(seed, weighting="network", lesions=("need_goal",))
    for fatal in FATAL:
        out["network", fatal] = life(network, fatal, "deliberates")
        out["lesioned", fatal] = life(lesioned, fatal, "deliberates")
    return out


def main() -> None:
    print(f"{len(SEEDS)} agents, {MOVES} moves of exploration, lives of {DURATION / 1000:.0f} s.\n")
    results = parallel_map(run, SEEDS)
    print(f"  {'condition':<10}{'fatal':>6}{'life':>7}{'vs hand':>15}{'alive':>7}{'decisions':>13}"
          f"{'accepted':>14}{'strongest':>14}{'reached':>14}")
    for fatal in FATAL:
        for condition in CONDITIONS:
            rows = [r[condition, fatal] for r in results]
            mean = {k: np.nanmean([r[k] for r in rows]) if any(not np.isnan(r[k]) for r in rows) else np.nan for k in rows[0]}
            # Life less the same agent's life with the hand rule, and its standard error over agents.
            gap = np.array([r[condition, fatal]["life"] - r["hand", fatal]["life"] for r in results])
            versus = f"{gap.mean():+.2f} ± {gap.std(ddof=1) / np.sqrt(len(gap)):.2f}"
            def se(key):  # standard error over the agents that have a value
                values = np.array([r[key] for r in rows if not np.isnan(r[key])])
                return values.std(ddof=1) / np.sqrt(len(values)) if len(values) > 1 else np.nan
            shares = "".join(f"{mean[k]:7.2f} ± {se(k):.2f}" for k in ("accepted", "strongest", "reached"))
            print(f"  {condition:<10}{fatal / 1000:>5.0f}s{mean['life']:7.2f}{versus:>15}{mean['alive']:7.2f}"
                  f"{mean['decisions']:7.1f} ± {se('decisions'):.1f}{shares}", flush=True)


if __name__ == "__main__":
    main()
