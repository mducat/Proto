"""Experiment 24: does cutting the shared inhibition between two halves of the mesh give two streams (§9.2)?

There is one workspace because one inhibitory layer covers the whole mesh: unity is built in, not explained. The
essay predicts that cutting the shared inhibition between two halves would give two streams. Here e03's stream
with no input (six unrelated concepts, arousal 0.8, noise 0.05, 4000 steps) is run with the concepts split into
two halves of three, each an area of its own (`area_inhibition`), and the share of inhibition one half takes from
the other's activity (`inhibition_across`) set from 1 (shared, as in e03: every unit inhibited by every other) to
0 (cut).

The system's own workspace still observes the whole mesh. Beside it, two observers each see one half only: a
workspace of the same settings (`Workspace`) reading the half's units, which broadcasts nothing and changes no
dynamics. They say whether a half on its own holds states, which the one workspace cannot say. The halves have
the same time constants, so started together they would keep in step with no coupling at all: the second half is
held silent for 100 to 400 steps at the start (a drive of -2 on its units, drawn per seed), and the onsets are
compared from then on. Uncoupled halves keep that offset; coupled ones are pulled back into step or out of it.

  shared    inhibition_across 1: e03's mesh, its concepts in two areas
  0.5       half of the other half's activity
  0.25
  cut       inhibition_across 0: each half inhibited by itself only

Measures:
  states      states the system's workspace records
  both on     share of steps in which each half has a concept active (its units' mean above `active_threshold`)
  per half    states each observer records, averaged over the two halves
  concepts    concepts each observer's states reach (of 3), averaged over the two halves
  together    share of steps in which both observers hold a state
  locked      share of one half's state onsets within 25 steps of an onset in the other, less that share with the
              other half's onsets shifted in time by a random offset (around 0: the halves start states
              independently; above, in step; below, kept apart), from the end of the silence on
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e24_two_streams.py
"""

from dataclasses import dataclass, replace
from functools import partial

import numpy as np

from proto import parallel_map
from proto.rate import CognitiveSystem, Config
from proto.rate.workspace import Workspace
from proto.report import mean_se

SEEDS = range(20)
STEPS = 4000
CONCEPTS = 6
ACROSS = {"shared": 1.0, "0.5": 0.5, "0.25": 0.25, "cut": 0.0}
WINDOW = 25  # steps within which two onsets count as locked
DELAY = (100, 400)  # steps the second half is held silent at the start, drawn per seed
KEYS = ("states", "both on", "per half", "concepts", "together", "locked")


@dataclass
class HalfView:
    """One half of a mesh, as a workspace reads it: its units' activity, patterns and links."""

    mesh: object
    units: np.ndarray
    concepts = ()

    @property
    def activation(self) -> np.ndarray:
        return self.mesh.activation[self.units]

    @property
    def patterns(self) -> np.ndarray:
        return self.mesh.patterns[self.units]

    @property
    def links(self) -> np.ndarray:
        return self.mesh.links[np.ix_(self.units, self.units)]


def config_of(across: float) -> Config:
    return replace(Config(), arousal=0.8, noise=0.05, area_inhibition=True, inhibition_across=across)


def locked(onsets: list[list[int]], rng: np.random.Generator, shifts: int = 50) -> float:
    """Share of each half's onsets within WINDOW steps of one in the other, less its mean under random shifts."""
    a, b = (np.asarray(x) for x in onsets)
    if a.size == 0 or b.size == 0:
        return np.nan

    def near(x, y):
        return float(np.mean([np.min(np.abs(y - t)) <= WINDOW for t in x]))
    observed = (near(a, b) + near(b, a)) / 2
    chance = []
    for _ in range(shifts):
        s = (b + rng.integers(STEPS)) % STEPS
        chance.append((near(a, s) + near(s, a)) / 2)
    return observed - float(np.mean(chance))


def run(across: float, seed: int) -> dict:
    config = config_of(across)
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, CONCEPTS)))
    held = []
    for k, concept in enumerate(basis.T):
        units = system.mesh.imprint(concept)
        if k >= CONCEPTS // 2:
            system.mesh.mark_area(units, 1)
        held.append(np.asarray(units))
    halves = [np.concatenate(held[:CONCEPTS // 2]), np.concatenate(held[CONCEPTS // 2:])]
    concept_of = [{int(u): k for k, units in enumerate(held[h * 3:(h + 1) * 3]) for u in units} for h in range(2)]
    local = [{int(u): i for i, u in enumerate(half)} for half in halves]
    observers = [Workspace(config) for _ in halves]
    views = [HalfView(system.mesh, half) for half in halves]
    states = [[], []]
    holding = np.zeros((STEPS, 2), dtype=bool)
    on = np.zeros((STEPS, 2), dtype=bool)
    rng = np.random.default_rng((seed, 24))
    delay = int(rng.integers(*DELAY))  # the second half held silent this long, so the halves don't start in phase
    silence = np.zeros(system.mesh.n_units)
    silence[halves[1]] = -2.0
    for t in range(STEPS):
        system.held = silence if t < delay else None
        system.step((), learn=False)
        a = system.mesh.activation
        for h in range(2):
            group = held[h * 3:(h + 1) * 3]
            on[t, h] = max(a[units].mean() for units in group) > config.active_threshold
            ended = observers[h].update(t, views[h])
            if ended is not None:
                states[h].append(ended)
            holding[t, h] = observers[h].ignited
    visited = []
    for h in range(2):
        inverse = {i: u for u, i in local[h].items()}
        visited.append(len({concept_of[h][inverse[s.units[0]]] for s in states[h] if s.units}))
    return {"states": len(system.recorder.states),
            "both on": float(np.mean(on.all(axis=1))),
            "per half": float(np.mean([len(x) for x in states])),
            "concepts": float(np.mean(visited)),
            "together": float(np.mean(holding.all(axis=1))),
            "locked": locked([[s.onset for s in x if s.onset >= delay] for x in states], rng)}


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STEPS} steps, {CONCEPTS} concepts in two halves of three, no input, arousal 0.8, "
          "noise 0.05\n")
    print(f"  {'inhibition across':<20}" + "".join(f"{k:>14}" for k in KEYS))
    for name, across in ACROSS.items():
        rows = parallel_map(partial(run, across), SEEDS)
        print(f"  {name:<20}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)


if __name__ == "__main__":
    main()
