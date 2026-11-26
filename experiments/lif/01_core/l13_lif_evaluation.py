"""Experiment L13: what goals evaluate and what a rejection blames, for the spiking agent (experiment 09).

The hub world and agent of L11 and L12. Each agent explores for 600 moves and is kept; every rule then
starts from that same state (`LIFAgent.rollback`).

Evaluation:
  peak  each goal's best voice at any point in the plan
  last  each goal's best voice from the plan's last new state on

Blame, when a plan is rejected:
  all     every place of the plan
  last    only its last place, so repeated rejection backs up along the plan
  branch  the places after its last open branch

A. Share of decisions reaching the resource, from starts 0, 2 and 9, for each need.
B. Life: 120 s with needs fatal after 30 s or 20 s, the two times where L12's conditions differ most,
   compared with an agent that only wanders.

Plans stop at their verdict or when no place is active, as in L12. No parameter was chosen here, and
these are new seeds, so the row peak + branch + 6 also repeats L11 and L12. Functional markers only
(§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l13_lif_evaluation.py
"""

import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import hub_world

SEEDS = range(1200, 1220)
MOVES = 600
STARTS = (0, 2, 9)
NEEDS = ("food", "water")
DURATION = 120_000.0
FATAL = (30_000.0, 20_000.0)
RULES = [
    ("peak", "all", 6), ("peak", "last", 6), ("peak", "last", 12), ("peak", "branch", 6),
    ("last", "all", 6), ("last", "last", 6), ("last", "last", 12), ("last", "branch", 6),
]


def run(seed: int, rules=RULES, fatal_times=FATAL) -> dict:
    agent = LIFAgent(binding_config(), hub_world(), seed, stops_at_verdict=True)
    agent.explore(MOVES)
    agent.snapshot()
    out = {}
    for evaluation, blame, attempts in rules:
        rule = {"evaluation": evaluation, "blame": blame, "attempts": attempts}
        rows = []
        agent.rollback()
        for start in STARTS:
            for need in NEEDS:
                agent.place = start
                decision = agent.decide({need: 1.0}, **rule)
                rows.append((agent.reaches(decision, need), len(decision.plans)))
        out[evaluation, blame, attempts] = rows
        for fatal in fatal_times:
            agent.rollback()
            lived, alive = agent.live(DURATION, fatal, "deliberates", **rule)
            out[evaluation, blame, attempts, fatal] = (lived / DURATION, alive)
    for fatal in fatal_times:
        agent.rollback()
        lived, alive = agent.live(DURATION, fatal, "wanders")
        out["wanders", fatal] = (lived / DURATION, alive)
    return out


def life_cell(results: list[dict], key: tuple) -> str:
    rows = [r[key] for r in results]
    return f"{np.mean([x[0] for x in rows]):.2f} ({np.mean([x[1] for x in rows]):.2f})"


def main() -> None:
    print(f"{len(SEEDS)} agents, {MOVES} moves of exploration, lives of {DURATION / 1000:.0f} s.\n")
    results = parallel_map(run, SEEDS)
    header = "".join(f"{f'{s} {n[0]}':>7}" for s in STARTS for n in NEEDS)
    fatal_header = "".join(f"{f'fatal {f / 1000:.0f} s':>14}" for f in FATAL)
    print(f"  {'evaluation':<11}{'blame':<8}{'tries':>5}{header}{'mean':>7}{'plans':>7}{fatal_header}")
    for rule in RULES:
        runs = np.array([r[rule] for r in results], dtype=float)
        reached = runs[:, :, 0].mean(axis=0)
        cells = "".join(f"{value:7.2f}" for value in reached)
        lives = "".join(f"{life_cell(results, (*rule, f)):>14}" for f in FATAL)
        print(f"  {rule[0]:<11}{rule[1]:<8}{rule[2]:>5}{cells}{reached.mean():7.2f}{runs[:, :, 1].mean():7.1f}{lives}",
              flush=True)
    lives = "".join(f"{life_cell(results, ('wanders', f)):>14}" for f in FATAL)
    print(f"  {'wanders':<24}{'':>49}{lives}")


if __name__ == "__main__":
    main()
