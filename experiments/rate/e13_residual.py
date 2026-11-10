"""Experiment 13: the match holds a state and the residual displaces it (claim C11, essay §5.2; step 3).

Until now an input excited units by resemblance alone (`input_channels="one"`). With two channels
(`proto.channels`) the input is split against the mesh's prediction: the match supports the units that
predicted it, the residual excites other units and, beyond a floor, suppresses the active ones.

Two objects of the sensory layer (experiment 12) are made familiar first: 5 observations of each, through
one sense, imprinted with no dynamics. Then, with no learning:

  A. Familiar: an observation of object A for 1000 steps from rest. Share of steps a state holding A is
     held, states formed, and the mean residual.
  B. Unexpected: once a state holds A, the input switches to an observation of object B for 400 steps.
     Share of trials in which a state holding B forms, and how many steps it takes.
  C. Expected: once a state holds A, the input switches to a new observation of A. Share of trials in
     which the held state ends within 50 steps (an interruption the input didn't call for).

Conditions:
  one channel  resemblance alone (experiments 01 to 12)
  two          match and residual
  no reset     the residual excites but suppresses nothing
  no residual  the residual removed at the switch (from the start, nothing would ever be held: at rest
               the whole input is residual)
  no match     the match removed from the start

At sense noise 0 and 0.5. Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e13_residual.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import CognitiveSystem, Config, Stimulus, parallel_map
from proto.senses import SensoryWorld

SEEDS = range(20)
FAMILIAR = 5
HOLD = 1000
WAIT = 500  # further steps allowed for a state holding A before a switch
AFTER = 400
INTERRUPT = 50
TWO = {"input_channels": "two"}
CONDITIONS = {  # (channels before the switch, channels after it)
    "one channel": ({}, {}),
    "two": (TWO, TWO),
    "no reset": ({**TWO, "residual_reset": 0.0}, {**TWO, "residual_reset": 0.0}),
    "no residual": (TWO, {**TWO, "residual_gain": 0.0, "residual_reset": 0.0}),
    "no match": ({**TWO, "match_gain": 0.0}, {**TWO, "match_gain": 0.0}),
}
KEYS = ("held", "states", "residual", "displaced", "latency", "interrupted")


def prepared(config: Config, seed: int):
    system = CognitiveSystem(config, seed=seed)
    world = SensoryWorld(config, seed)
    for k in (0, 1):
        for _ in range(FAMILIAR):
            system.mesh.imprint(world.sample(k, 0).pattern)
    owner = np.argmax(system.mesh.patterns @ world.objects.latents.T, axis=1)
    return system, world, owner


def holds(system: CognitiveSystem, owner: np.ndarray, k: int) -> bool:
    return system.workspace.ignited and any(owner[u] == k for u in system.workspace.units)


def familiar(system, world, owner) -> tuple[dict, bool]:
    a = Stimulus(world.sample(0, 0).pattern)
    held, residual = [], []
    for _ in range(HOLD):
        system.step([a], learn=False)
        held.append(holds(system, owner, 0))
        residual.append(system.residual)
    out = {"held": float(np.mean(held)), "states": len(system.recorder.states), "residual": float(np.mean(residual))}
    for _ in range(WAIT):  # make sure a state holds A at the switch
        if holds(system, owner, 0):
            return out, True
        system.step([a], learn=False)
    return out, holds(system, owner, 0)


def switch(config: Config, before: dict, after: dict, seed: int, expected: bool) -> tuple[dict, dict]:
    system, world, owner = prepared(replace(config, **before), seed)
    out, ready = familiar(system, world, owner)
    if not ready:
        return out, {}
    system.config = replace(system.config, **after)  # only the channels read it at each step
    if expected:
        new = Stimulus(world.sample(0, 0).pattern)
        onset = system.workspace.onset
        for _ in range(INTERRUPT):
            system.step([new], learn=False)
        return out, {"interrupted": float(system.workspace.onset != onset)}
    b = Stimulus(world.sample(1, 0).pattern)
    for t in range(AFTER):
        system.step([b], learn=False)
        if holds(system, owner, 1):
            return out, {"displaced": 1.0, "latency": float(t + 1)}
    return out, {"displaced": 0.0, "latency": np.nan}


def run(config: Config, before: dict, after: dict, seed: int) -> dict:
    out, unexpected = switch(config, before, after, seed, False)
    _, expected = switch(config, before, after, seed, True)
    return {k: {**out, **unexpected, **expected}.get(k, np.nan) for k in KEYS}


def summary(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows], dtype=float)
    values = values[~np.isnan(values)]
    if values.size < 2:
        return "-"
    return f"{values.mean():.2f} ± {values.std(ddof=1) / np.sqrt(values.size):.2f}"


def main() -> None:
    print(f"{len(SEEDS)} seeds; two objects made familiar by {FAMILIAR} observations each.\n")
    for noise in (0.0, 0.5):
        print(f"Sense noise {noise}")
        print(f"  {'condition':<14}" + "".join(f"{k:>14}" for k in KEYS))
        config = replace(Config(), sense_noise=noise)
        for name, (before, after) in CONDITIONS.items():
            rows = parallel_map(partial(run, config, before, after), SEEDS)
            ready = sum(not np.isnan(r["interrupted"]) for r in rows)
            print(f"  {name:<14}" + "".join(f"{summary(rows, k):>14}" for k in KEYS)
                  + f"   (A held at the switch in {ready} of {len(rows)})", flush=True)
        print()


if __name__ == "__main__":
    main()
