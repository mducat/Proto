"""Experiment 25: does one parameter, the strength of inhibition on the loops, move the duration of states and the
looseness of the associations that follow together (§6.3)?

The essay's hypothesis: attention regulates the speed of feedback loops through inhibition, so that the strength of
inhibition should move two measures together, how long a state holds and how loosely the next one follows from it.
Here e04's chain A to E is learned in 20 trials at the default settings (F and G are never shown), then, after a
rest, the stream runs with no input for 4000 steps (arousal 0.8, as e04's part E), with the strength of inhibition
set for that run only (`InhibitoryLayer.strength`, 0.25 by default). Training is the same for every level, so only
the loops' inhibition differs while the stream unrolls.

Control: another parameter that changes how long a state holds, the strength of adaptation
(`adaptation_strength`, 1.0 by default), set the same way. If the looseness follows the duration whichever
parameter moves it, the two measures move together through duration, not through inhibition as such.

Measures:
  states      states in the stream
  duration    mean steps a state holds
  along       share of transitions that are a step of the chain (A to B, ..., D to E): the tight associations
  loose       share of transitions that are neither a step of the chain nor a return to the state before:
              to a distractor, a skip, or backward
  concepts    concepts the stream reaches (of 7)
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e25_loop_inhibition.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

import e04_chains as e04
from proto import parallel_map
from proto.rate import Config
from proto.report import mean_se

SEEDS = range(20)
STEPS = 4000
INHIBITION = (0.15, 0.20, 0.25, 0.30, 0.35)
ADAPTATION = (0.7, 0.85, 1.0, 1.15, 1.3)
KEYS = ("states", "duration", "along", "loose", "concepts")


def run(what: str, level: float, seed: int) -> dict:
    config = Config()
    system, _ = e04.trained(config, seed, 20)
    e04.rest(system)
    system.mesh.config = replace(config, arousal=0.8,  # only the mesh reads arousal and adaptation
                                 **({"adaptation_strength": level} if what == "adaptation" else {}))
    if what == "inhibition":
        system.inhibition.strength = level
    system.run(STEPS, learn=False)
    states = [s for s in system.recorder.states if s.units]
    letters = e04.sequence(system)
    steps = {(e04.LETTERS[a], e04.LETTERS[b]) for a, b in zip(e04.CHAIN, e04.CHAIN[1:])}
    pairs = list(zip(letters, letters[1:]))
    back = [letters[k - 2] if k >= 2 else None for k in range(1, len(letters))]
    return {"states": len(states),
            "duration": float(np.mean([s.offset - s.onset for s in states])) if states else np.nan,
            "along": float(np.mean([p in steps for p in pairs])) if pairs else np.nan,
            "loose": float(np.mean([p not in steps and p[1] != b for p, b in zip(pairs, back)])) if pairs else np.nan,
            "concepts": len({c for x in letters for c in x})}


def main() -> None:
    print(f"{len(SEEDS)} seeds, e04's chain learned in 20 trials, then {STEPS} steps with no input at arousal 0.8\n")
    for what, levels, default in (("inhibition", INHIBITION, 0.25), ("adaptation", ADAPTATION, 1.0)):
        print(f"  {what:<14}" + "".join(f"{k:>14}" for k in KEYS))
        for level in levels:
            rows = parallel_map(partial(run, what, level), SEEDS)
            name = f"{level:.2f}" + (" (default)" if level == default else "")
            print(f"  {name:<14}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)
        print()


if __name__ == "__main__":
    main()
