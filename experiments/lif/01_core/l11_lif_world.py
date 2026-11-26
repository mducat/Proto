"""Experiment L11: an agent with a spiking core in the small world of experiment 08.

The hub world: a hub (0) with three arms of three places, food at 3, water at 6, nothing at 9. Each
place is an assembly of L07's binding core, and so are food and water. The agent wanders at random
for 600 moves, each showing the new place for 100 ms (with its resource, if any) and then 50 ms of
pause, with learning on. Successor links form only between places and associations only between a
place and a resource (`association_groups`). A need sets the
priority of its goal unit; deciding is the vote of L10 with the branch blame of experiment 09, and an
accepted plan is read back from where its goal spoke and walked until the resource is found
(`proto.lif.agent`). "Reached" means that walk ends at the resource.

A. The map: learned links between neighbours and between places that aren't neighbours, and which
   place each resource is associated with.
B. From starts 0, 2 and 9, for food and for water: share reaching the resource, and plans used.
C. Controls, from the same explored agents where possible: goals ignored (the first plan stands),
   goals that read nothing, a rejected plan blamed whole; and separately explored agents with no
   STDP, and with links that transmit only while a plan unrolls (`LIFCore.set_link_gain`, a hand
   switch like the rate model's `Mesh.recalling`).

The agent's readings and weights were picked on seeds 0 to 7, with links gated. A first run on seeds
1000 to 1019 found the gate did worse than links that always transmit (0.42 against 0.75 reaching), so
the default changed, and these results use new seeds, 1100 to 1119, one network each. Functional
markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l11_lif_world.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import parallel_map
from proto.lif import binding_config
from proto.lif.agent import LIFAgent
from proto.worlds.places import hub_world

SEEDS = range(1100, 1120)
MOVES = 600
STARTS = (0, 2, 9)
NEEDS = ("food", "water")


def map_summary(agent: LIFAgent) -> dict:
    world, core, half = agent.world, agent.core, agent.core.config.link_max / 2
    pairs = [(a, b) for a in world.places for b in world.places if a != b]
    neighbour = [core.link_strength(a, b) >= half for a, b in pairs if b in world.neighbours(a)]
    other = [core.link_strength(a, b) >= half for a, b in pairs if b not in world.neighbours(a)]
    bound = {r: agent.bound_places(r)[:1] for r in agent.resources}
    return {"neighbours known": np.mean(neighbour), "others linked": np.mean(other),
            "food bound to 3": bound["food"] == [3], "water bound to 6": bound["water"] == [6]}


def decisions(agent: LIFAgent, **options) -> list[tuple]:
    rows = []
    for start in STARTS:
        for need in NEEDS:
            agent.place = start
            decision = agent.decide({need: 1.0}, **options)
            rows.append((start, need, agent.reaches(decision, need), len(decision.plans)))
    return rows


def run(kind: str, seed: int) -> dict:
    world = hub_world()
    if kind == "intact":
        agent = LIFAgent(binding_config(), world, seed)
        agent.explore(MOVES)
        out = {"map": map_summary(agent), "intact": decisions(agent),
               "goals ignored": decisions(agent, listen=False),
               "blamed whole": decisions(agent, blame="all")}
        blind = LIFAgent(replace(binding_config(), w_goal=0.0), world, seed)  # same walk: same seed
        blind.explore(MOVES)
        out["goals read nothing"] = decisions(blind)
        return out
    if kind == "no STDP":
        agent = LIFAgent(replace(binding_config(), stdp_plus=0.0), world, seed)
    else:
        agent = LIFAgent(binding_config(), world, seed, gated_links=True)
    agent.explore(MOVES)
    return {"map": map_summary(agent), kind: decisions(agent)}


def table(rows: list[tuple]) -> str:
    cells = []
    for start in STARTS:
        for need in NEEDS:
            chosen = [r for r in rows if r[0] == start and r[1] == need]
            cells.append(f"{np.mean([r[2] for r in chosen]):5.2f}")
    return "  ".join(cells) + f"   {np.mean([r[2] for r in rows]):5.2f}   {np.mean([r[3] for r in rows]):5.1f}"


def main() -> None:
    print(f"{len(SEEDS)} agents per condition, {MOVES} moves of exploration.\n")
    results = parallel_map(partial(_job), [(kind, seed) for kind in ("intact", "no STDP", "links gated")
                                           for seed in SEEDS])
    by_kind: dict[str, list[dict]] = {}
    for kind, out in results:
        by_kind.setdefault(kind, []).append(out)

    print("A. The map after exploring (shares of agents, or of links)")
    for kind, outs in by_kind.items():
        m = {key: np.mean([o["map"][key] for o in outs]) for key in outs[0]["map"]}
        print(f"  {kind:<16} " + ", ".join(f"{key} {value:.2f}" for key, value in m.items()))

    print("\nB and C. Share reaching the resource, by start and need, then overall and plans used")
    print("  condition            " + "  ".join(f"{s}:{n[0]}" for s in STARTS for n in NEEDS) + "   all    plans")
    for name, kind in (("intact", "intact"), ("goals ignored", "intact"), ("goals read nothing", "intact"),
                       ("blamed whole", "intact"), ("no STDP", "no STDP"), ("links gated", "links gated")):
        rows = [row for out in by_kind[kind] for row in out[name]]
        print(f"  {name:<20} {table(rows)}", flush=True)


def _job(args: tuple[str, int]) -> tuple[str, dict]:
    kind, seed = args
    return kind, run(kind, seed)


if __name__ == "__main__":
    main()
