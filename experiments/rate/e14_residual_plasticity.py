"""Experiment 14: plasticity driven by the residual, without attention (claim C16, essay §2; step 4).

Links have changed only while a state is held (`plasticity="gate"`), a placeholder that opens for every
active unit (known problem 1), and the agent switches perceiving and thinking by hand: learning off
during a plan, the recorder cleared after it (known problem 11). With `plasticity="residual"` every
change of a link is multiplied by the input's surprise (its residual beyond the floor, experiment 13),
at any time. The essay draws three consequences, each probed here:

  A. A first binding is possible. Four concepts are made familiar, then trained as in experiment 02:
     A and B together from rest for 2000 steps (simultaneous), or 10 trials of A alone for 30 steps,
     then A and B for 70, then 300 of rest (staggered). Measured: the mean A-B link and the activity
     of B's units after a 60-step cue of A.
  B. Sustained input stops being learned. Two familiar concepts are presented together at 0.7 for 3000
     steps, with learning: they take turns, as in experiment 01. Measured: the A-B link at the end
     (over-binding, known problem 1) and the number of states (a bound pair is pinned, known problem 3).
  C. A thought is not learned as a perception. A successor link W -> X is set by hand. A 30-step cue of
     W lets X follow with no input (a thought), and as soon as X's state ends, P is perceived for 100
     steps. Measured: the successor link X -> P (it should stay 0: P doesn't follow X in the world),
     and, as a check that perception is still learned, the link Q -> P when Q is perceived just
     before P.

Conditions:
  gate           links change while a state is held, one input channel (experiments 01 to 13)
  gate, cleared  the same, with the recorder cleared after the thought, as the agent does (C only)
  residual       residual plasticity, two input channels
  always         two input channels, links change at any time at full rate (the residual's lesion)

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e14_residual_plasticity.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

from proto import parallel_map
from proto.rate import CognitiveSystem, Config, Stimulus

SEEDS = range(20)
STRENGTH = 1.5  # training, as in experiment 02
CUE = 0.8
TWO = {"input_channels": "two"}
CONDITIONS = {
    "gate": {},
    "gate, cleared": {},
    "residual": {**TWO, "plasticity": "residual"},
    "always": {**TWO, "gate_plasticity": False},
}


def familiar(config: Config, seed: int, n: int = 4):
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, n)))
    concepts = basis.T
    for concept in concepts:
        system.mesh.imprint(concept)
    r = config.replication
    return system, concepts, [np.arange(i * r, (i + 1) * r) for i in range(n)]


def link(system, first, second) -> float:
    return float(system.mesh.links[np.ix_(first, second)].mean())


def binding(config: Config, staggered: bool, seed: int) -> dict:
    system, concepts, groups = familiar(config, seed)
    a, b = (Stimulus(concepts[0], STRENGTH), Stimulus(concepts[1], STRENGTH))
    if staggered:
        for _ in range(10):
            system.run(30, [a])
            system.run(70, [a, b])
            system.run(300)
    else:
        system.run(2000, [a, b])
    out = {"link": link(system, groups[0], groups[1])}
    system.run(1000, learn=False)
    system.run(60, [Stimulus(concepts[0], CUE)], learn=False)
    out["recall"] = float(system.mesh.activation[groups[1]].mean())
    return out


def sustained(config: Config, seed: int) -> dict:
    system, concepts, groups = familiar(config, seed, 2)
    system.run(3000, [Stimulus(c, 0.7) for c in concepts])
    return {"link": link(system, groups[0], groups[1]), "states": float(len(system.recorder.states))}


def thought(config: Config, cleared: bool, seed: int) -> dict:
    system, concepts, groups = familiar(config, seed)
    w, x, p, q = groups
    for _ in range(10):
        system.mesh.link_successors(tuple(w), tuple(x))
    system.run(30, [Stimulus(concepts[0], CUE)])
    out = {"x followed": 0.0}
    for _ in range(1000):  # until a state holding X has ended
        system.step()
        states = system.recorder.states
        if states and set(states[-1].units) & set(x):
            out["x followed"] = 1.0
            break
    if cleared:
        system.recorder.states.clear()
    system.run(100, [Stimulus(concepts[2], STRENGTH)])
    out["thought -> P"] = float(system.mesh.successors[np.ix_(x, p)].mean())
    system.run(300)
    system.run(100, [Stimulus(concepts[3], STRENGTH)])
    system.run(100, [Stimulus(concepts[2], STRENGTH)])
    out["Q -> P"] = float(system.mesh.successors[np.ix_(q, p)].mean())
    return out


def simultaneous(config: Config, name: str, seed: int) -> dict:
    return binding(config, False, seed)


def staggered(config: Config, name: str, seed: int) -> dict:
    return binding(config, True, seed)


def held_together(config: Config, name: str, seed: int) -> dict:
    return sustained(config, seed)


def thought_then_perception(config: Config, name: str, seed: int) -> dict:
    return thought(config, name == "gate, cleared", seed)


def summary(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows], dtype=float)
    return f"{values.mean():.3f} ± {values.std(ddof=1) / np.sqrt(values.size):.3f}"


def table(title: str, probe, keys, names) -> None:
    print(title)
    print(f"  {'condition':<15}" + "".join(f"{k:>18}" for k in keys))
    for name in names:
        config = replace(Config(), **CONDITIONS[name])
        rows = parallel_map(partial(probe, config, name), SEEDS)
        print(f"  {name:<15}" + "".join(f"{summary(rows, k):>18}" for k in keys), flush=True)
    print()


def main() -> None:
    print(f"{len(SEEDS)} seeds; familiar concepts.\n")
    learned = ("gate", "residual", "always")
    table("A. A first binding, simultaneous", simultaneous, ["link", "recall"], learned)
    table("A. A first binding, staggered", staggered, ["link", "recall"], learned)
    table("B. Two concepts taking turns for 3000 steps", held_together, ["link", "states"], learned)
    table("C. A thought, then a perception", thought_then_perception, ["x followed", "thought -> P", "Q -> P"],
          CONDITIONS)


if __name__ == "__main__":
    main()
