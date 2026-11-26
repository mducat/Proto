"""Experiment L14: a larger world that changes, for the spiking agent (experiment 10).

The 19 places of experiment 10: a corridor 0 to 7 with food at 7, a branch to water at 10, a dead end
at 13, and a longer second route to the food from 2 through 14 to 18. Each agent explores for 1500
moves and is kept; every condition starts from that state (`LIFAgent.rollback`).

A. Reaching: one decision from five far starts. Controls: goals ignored; L12's short cue and early reading.
B. Life, 120 s with needs fatal after 40 s or 20 s: is wandering still enough in a world this size?
C. Cut path: 5-6 is cut, hungry at 4, up to 6 decisions. Control: the agent doesn't forget the path.
D. Moved resource: water moves from 10 to 13, over a life. Control: it doesn't forget the resource.
E. Danger at 5 (+0.3 to every need), on a separately explored agent: hungry at 3, up to 3 decisions,
   then over a life, by aversion. Control: plans that run on past their verdict.

A cue of 100 ms and a reading 600 ms past the verdict were chosen on seeds 0 to 3 (see the file in
docs/experiments). A first run on seeds 1300 to 1319 exposed two faults, fixed since (see that file);
these results use seeds 1400 to 1419. Routes are read from the learned map. Forgetting, the vote against danger and the
reading of routes are written by hand. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l14_lif_changing_world.py
"""

import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import branching_world

SEEDS = range(1400, 1420)
MOVES = 1500
CUE, AFTER = 100.0, 600.0
PAIRS = [(2, "food"), (2, "water"), (13, "food"), (10, "food"), (7, "water")]
DURATION = 120_000.0
FATAL = (40_000.0, 20_000.0)
SLOW = FATAL[0]
AVERSIONS = (1.0, 0.3, 0.0)


def explored(danger: bool, seed: int) -> LIFAgent:
    agent = LIFAgent(binding_config(), branching_world(danger), seed, stops_at_verdict=True, cue=CUE,
                     after_verdict=AFTER, reads_map=True)
    agent.explore(MOVES)
    agent.snapshot()
    return agent


def begin_task(agent: LIFAgent, start: int) -> None:
    """Needs that don't rise, so a task measures decisions and not survival."""
    agent.rollback()
    agent.place = start
    agent.begin_needs()
    agent.need_rate, agent.last_tick = 0.0, agent.core.t
    agent.dangers_entered = agent.forgotten = 0


def pursue(agent: LIFAgent, need: str, decisions: int, learns: bool = True) -> tuple[bool, int, int]:
    """Decide and walk until the need is met. Returns whether it was, the moves and the plans."""
    moves = plans = 0
    priorities = {need: 1.0}
    if agent.danger_aversion:
        priorities["danger"] = -agent.danger_aversion
    for _ in range(decisions):
        decision = agent.decide(priorities)
        agent.core.set_learning(True)
        plans += len(decision.plans)
        moves += agent.follow(decision, learns)
        if agent.world.resources.get(agent.place) == need:
            return True, moves, plans
    return False, moves, plans


def reach(agent: LIFAgent, **options) -> list[tuple[bool, int]]:
    rows = []
    for start, need in PAIRS:
        begin_task(agent, start)
        decision = agent.decide({need: 1.0}, **options)
        rows.append((agent.reaches(decision, need), len(decision.plans)))
    return rows


def life(agent: LIFAgent, fatal: float, mode: str = "deliberates", learns: bool = True) -> tuple[float, bool, int]:
    agent.rollback()
    agent.dangers_entered = 0
    lived, alive = agent.live(DURATION, fatal, mode, learns=learns)
    return lived / DURATION, alive, agent.dangers_entered


def plain_world(seed: int) -> dict:
    agent = explored(False, seed)
    out = {"reach": reach(agent), "first": reach(agent, listen=False)}
    for fatal in FATAL:
        for mode in ("deliberates", "first", "wanders"):
            out[mode, fatal] = life(agent, fatal, mode)
    agent.cue, agent.after_verdict = 30.0, 300.0
    out["short"] = reach(agent)
    out["short", SLOW] = life(agent, SLOW)
    agent.cue, agent.after_verdict = CUE, AFTER

    agent.world.paths.discard(frozenset((5, 6)))
    for learns in (True, False):
        begin_task(agent, 4)
        out["cut", learns] = (*pursue(agent, "food", 6, learns), agent.forgotten)
    agent.world.paths.add(frozenset((5, 6)))

    del agent.world.resources[10]
    agent.world.resources[13] = "water"
    for learns in (True, False):
        agent.forgotten = 0
        out["moved", learns] = (*life(agent, SLOW, learns=learns), agent.forgotten)
    return out


def danger_world(seed: int) -> dict:
    agent = explored(True, seed)
    out = {}
    for aversion in AVERSIONS:
        agent.danger_aversion = aversion
        begin_task(agent, 3)
        out["task", aversion] = (*pursue(agent, "food", 3), agent.dangers_entered)
        out["life", aversion] = life(agent, SLOW)
    agent.danger_aversion, agent.stops_at_verdict = 1.0, False
    begin_task(agent, 3)
    out["task on"] = (*pursue(agent, "food", 3), agent.dangers_entered)
    return out


def job(args: tuple[str, int]) -> tuple[str, dict]:
    kind, seed = args
    return kind, plain_world(seed) if kind == "plain" else danger_world(seed)


def life_cell(rows: list[tuple]) -> str:
    return f"{np.mean([r[0] for r in rows]):.2f} ({np.mean([r[1] for r in rows]):.2f})"


def task_cell(rows: list[tuple]) -> str:
    met = [r for r in rows if r[0]]
    moves = f"{np.mean([r[1] for r in met]):.1f}" if met else "-"
    return f"met {len(met):2d}/{len(rows)}, moves {moves:>5}, plans {np.mean([r[2] for r in rows]):.1f}"


def main() -> None:
    print(f"{len(SEEDS)} agents, {MOVES} moves of exploration.\n")
    results = parallel_map(job, [(kind, seed) for kind in ("plain", "danger") for seed in SEEDS])
    plain = [o for kind, o in results if kind == "plain"]
    danger = [o for kind, o in results if kind == "danger"]

    print("A. Share reaching the resource with one decision")
    print("  condition      " + "".join(f"{f'{s} {n}':>10}" for s, n in PAIRS) + "      mean   plans")
    for name, key in (("intact", "reach"), ("goals ignored", "first"), ("short cue", "short")):
        runs = np.array([o[key] for o in plain], dtype=float)
        cells = runs[:, :, 0].mean(axis=0)
        print(f"  {name:<14} " + "".join(f"{v:10.2f}" for v in cells) + f"{cells.mean():10.2f}{runs[:, :, 1].mean():8.1f}")

    print(f"\nB. Life: share of {DURATION / 1000:.0f} s lived (share surviving)")
    print(f"  {'':<14}" + "".join(f"{f'fatal {f / 1000:.0f} s':>15}" for f in FATAL))
    for mode in ("deliberates", "first", "wanders"):
        print(f"  {mode:<14}" + "".join(f"{life_cell([o[mode, f] for o in plain]):>15}" for f in FATAL))
    print(f"  {'short cue':<14}{life_cell([o['short', SLOW] for o in plain]):>15}")

    print("\nC. Cut path 5-6: hungry at 4, up to 6 decisions")
    for name, learns in (("forgets the path", True), ("doesn't", False)):
        rows = [o["cut", learns] for o in plain]
        print(f"  {name:<18}{task_cell(rows)}, things forgotten {np.mean([r[3] for r in rows]):.1f}")

    print(f"\nD. Water moved from 10 to 13, fatal after {SLOW / 1000:.0f} s")
    for name, learns in (("forgets it", True), ("doesn't", False)):
        rows = [o["moved", learns] for o in plain]
        print(f"  {name:<18}{life_cell(rows)}, things forgotten {np.mean([r[3] for r in rows]):.1f}")

    print(f"\nE. Danger at 5: hungry at 3, up to 3 decisions, then a life (fatal {SLOW / 1000:.0f} s)")
    for aversion in AVERSIONS:
        rows = [o["task", aversion] for o in danger]
        lives = [o["life", aversion] for o in danger]
        print(f"  aversion {aversion:.1f}  {task_cell(rows)}, entered {np.mean([r[3] > 0 for r in rows]):.2f}"
              f"   life {life_cell(lives)}, entered per life {np.mean([x[2] for x in lives]):.1f}")
    rows = [o["task on"] for o in danger]
    print(f"  plans run on  {task_cell(rows)}, entered {np.mean([r[3] > 0 for r in rows]):.2f}", flush=True)


if __name__ == "__main__":
    main()
