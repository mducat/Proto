"""Experiment 15: a world where wandering fails (claim C10, essay §9.10; roadmap step 5).

In the hub world a random walk finds food and water often enough to live, and in the spiking core it
outlives deliberating (L12 to L14, L16). Here the same hub has its food and water behind doors, and a
key at the end of the third arm (`proto.world.key_world`). A key opens one door once, from outside, so
every meal needs a trip to the key first.

Three walkers, simulated on the graph with the agent's timing (a move is 300 steps: travel and
perception, `proto.worlds.agent`), lives of at most 200 000 steps, needs rising together from 0 and fatal at 1,
a resource resetting its need, as in experiment 08:

  wanders    a random walk, in the hub world and in the key world
  knows      an agent that knows the world, key and doors included: from a need of 0.6 (`DECIDE_AT`)
             it takes the shortest way to the resource most needed, through the key if it must, and
             thinking costs it nothing (an upper bound for any deliberation)

A walk needs no mesh, so these don't run the cognitive system. 100 walkers per condition; means
with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e15_key_world.py
"""

from collections import deque

import numpy as np

from proto.worlds.agent import DECIDE_AT, PLACE_STEPS, RESOURCES, TRAVEL_STEPS
from proto.worlds.places import KeyWorld, PlaceWorld, hub_world, key_world

WALKERS = range(100)
LIFE = 200_000
MOVE = TRAVEL_STEPS + PLACE_STEPS
FULL_IN = (40_000, 20_000, 10_000, 5_000)


def shortest_step(world: PlaceWorld, start: int, resource: str) -> int | None:
    """The first move of a shortest way to a resource, over places and the key held."""
    keyed = isinstance(world, KeyWorld)
    origin = (start, world.has_key if keyed else False)
    first = {origin: None}
    queue = deque([origin])
    while queue:
        place, key = queue.popleft()
        if world.resources.get(place) == resource and (place, key) != origin:
            state = (place, key)
            while first[state] is not None and first[state] != origin:
                state = first[state]
            return state[0]
        for other in PlaceWorld.neighbours(world, place):
            if keyed and world.doors.get(place) == other and not key:
                continue
            next_key = (key and world.doors.get(place) != other) or (keyed and other == world.key_place)
            state = (other, next_key)
            if state not in first:
                first[state] = (place, key) if (place, key) != origin else origin
                queue.append(state)
    return None


def life(world: PlaceWorld, full_in: int, knows: bool, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    place, t, meals = world.places[0], 0, 0
    needs = {r: 0.0 for r in RESOURCES}
    while t < LIFE:
        target = max(RESOURCES, key=needs.get)
        step = shortest_step(world, place, target) if knows and needs[target] >= DECIDE_AT else None
        if step is None:
            step = int(rng.choice(world.neighbours(place)))
        world.enter(place, step)
        place = step
        t += MOVE
        for r in RESOURCES:
            needs[r] += MOVE / full_in
        if max(needs.values()) >= 1:
            return {"life": t / LIFE, "alive": 0.0, "meals": meals}
        resource = world.resources.get(place)
        if resource in needs:
            needs[resource] = 0.0
            meals += 1
    return {"life": 1.0, "alive": 1.0, "meals": meals}


def summary(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows], dtype=float)
    return f"{values.mean():.2f} ± {values.std(ddof=1) / np.sqrt(values.size):.2f}"


def main() -> None:
    print(f"{len(WALKERS)} walkers per condition, lives of at most {LIFE} steps, {MOVE} steps a move.\n")
    conditions = {"hub, wanders": (hub_world, False), "key, wanders": (key_world, False),
                  "key, knows": (key_world, True), "hub, knows": (hub_world, True)}
    print(f"  {'fatal after':>11}  {'condition':<14}{'life':>14}{'alive':>14}{'meals':>16}")
    for full_in in FULL_IN:
        for name, (make, knows) in conditions.items():
            rows = [life(make(), full_in, knows, seed) for seed in WALKERS]
            print(f"  {full_in:>11}  {name:<14}" + "".join(f"{summary(rows, k):>15}" for k in ("life", "alive", "meals")))
        print()


if __name__ == "__main__":
    main()
