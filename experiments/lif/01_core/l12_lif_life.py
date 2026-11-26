"""Experiment L12: a life with needs, for the spiking agent of L11 (the end of experiment 08).

The hub world and agent of L11. After 600 moves of exploration the agent is kept (`LIFAgent.snapshot`)
and lives 120 s of simulated time from that same state in each condition. Food and water needs rise
from 0 and kill when either reaches 1, after `fatal` ms without the resource. At 0.6 the agent decides,
with priorities relative to its strongest need, then walks the route; a decision that led nowhere is
followed by 5 moves of wandering. Learning stays on. Plans stop 300 ms after their verdict, or when no
place is active, since thinking costs time that needs keep rising through (`stops_at_verdict`, the rate
model's `plan_stops_at_verdict`).

Conditions: deliberates (the vote of L10 and L11), first plan (goals ignored), wanders (never decides).

The fatal times and the early stop were tried on seeds 0 to 3; results use the agents of L11's final
run, seeds 1100 to 1119. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l12_lif_life.py
"""

import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import hub_world

SEEDS = range(1100, 1120)
MOVES = 600
DURATION = 120_000.0
FATAL = (40_000.0, 30_000.0, 20_000.0, 10_000.0)
MODES = ("deliberates", "first", "wanders")


def lives(seed: int) -> dict:
    agent = LIFAgent(binding_config(), hub_world(), seed, stops_at_verdict=True)
    agent.explore(MOVES)
    agent.snapshot()
    out = {}
    for fatal in FATAL:
        for mode in MODES:
            agent.rollback()
            lived, alive = agent.live(DURATION, fatal, mode)
            out[fatal, mode] = (lived / DURATION, alive)
    return out


def main() -> None:
    print(f"{len(SEEDS)} agents, {MOVES} moves of exploration, lives of {DURATION / 1000:.0f} s.\n")
    results = parallel_map(lives, SEEDS)
    print("Mean share of the life lived (share of agents surviving it)")
    print("  fatal after (s)   " + "".join(f"{m:>17}" for m in MODES))
    for fatal in FATAL:
        cells = []
        for mode in MODES:
            rows = [r[fatal, mode] for r in results]
            cells.append(f"{np.mean([x[0] for x in rows]):.2f} ({np.mean([x[1] for x in rows]):.2f})")
        print(f"  {fatal / 1000:15.0f}   " + "".join(f"{c:>17}" for c in cells), flush=True)


if __name__ == "__main__":
    main()
