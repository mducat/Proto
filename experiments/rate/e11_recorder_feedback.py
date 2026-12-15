"""Experiment 11: does the recorder's feedback change which states form next (claim C9, essay §5.3)?

The recorder keeps a decaying trace of recent states and feeds it back to every unit
(`feedback_gain`, 0.05). Experiments 01, 03 and 04 ran with it in place and never without. Here the
measures of those three are run again with the feedback removed (gain 0, the lesion) and raised four
times (0.2), on the same seeds. Only the feedback changes: the recorder still logs states, so
successor links are learned as before.

  A. Ignition (e01): the weakest 30-step pulse that ignites a state.
  B. Succession under sustained input (e01): how many states, how long they last.
  C. A stream with no input (e03, arousal 0.8, noise 0.05): states, concepts reached, and how often a
     state returns to a concept held in one of the three states before it.
  D. Chains (e04): a cue on A gives exactly A B C D E after 5 and 20 trials, and with no input after
     20 trials, the share of transitions that are steps of the chain (arousal 0.8).

Means over 20 seeds with their standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e11_recorder_feedback.py
"""

from dataclasses import replace
from functools import partial

import numpy as np

import e01_workspace as e01
import e03_spontaneous as e03
import e04_chains as e04
from proto import parallel_map
from proto.rate import Config

SEEDS = range(20)
GAINS = {"intact": 0.05, "lesioned": 0.0, "4 x": 0.2}
STRENGTHS = np.round(np.arange(0.30, 0.501, 0.02), 2)
RECENT = 3


def ignition(config: Config, seed: int) -> dict:
    """The weakest pulse that ignites a state for this seed."""
    for strength in STRENGTHS:
        if e01.ignition_run(config, strength, seed)[0]:
            return {"threshold": float(strength)}
    return {"threshold": float("nan")}


def stream(config: Config, seed: int) -> dict:
    states = e03.run(replace(config, arousal=0.8, noise=0.05), seed)
    returns = [s in states[max(0, k - RECENT):k] for k, s in enumerate(states) if k > 0]
    return {"states": len(states), "concepts": len(set(states)),
            "repeated": np.mean([a == b for a, b in zip(states, states[1:])]) if len(states) > 1 else np.nan,
            "returns": np.mean(returns) if returns else np.nan}


def chains(config: Config, seed: int) -> dict:
    out = {f"exact {t}": float(e04.cue_after_training(config, t, False, 0, seed) == "A B C D E") for t in (5, 20)}
    _, out["along chain"] = e04.along_chain([e04.spontaneous(config, seed, 20, 0.8)])
    return out


def succession(config: Config, seed: int) -> dict:
    r = e01.succession_run(config, 3000, seed)
    return {"states": r["count"], "duration": np.mean(r["durations"]) if r["durations"] else np.nan}


def summary(rows: list[dict], key: str) -> str:
    values = np.array([r[key] for r in rows], dtype=float)
    values = values[~np.isnan(values)]
    if values.size == 0:
        return "      -      "
    se = values.std(ddof=1) / np.sqrt(values.size) if values.size > 1 else np.nan
    return f"{values.mean():6.2f} ± {se:4.2f}"


def main() -> None:
    print(f"{len(SEEDS)} seeds per condition; feedback gain: "
          + ", ".join(f"{name} {gain}" for name, gain in GAINS.items()) + "\n")
    probes = [("A. Ignition", ignition, ["threshold"]),
              ("B. Succession, 3000 steps of two sustained inputs", succession, ["states", "duration"]),
              ("C. No input, 4000 steps", stream, ["states", "concepts", "repeated", "returns"]),
              ("D. Chains", chains, ["exact 5", "exact 20", "along chain"])]
    for title, probe, keys in probes:
        print(title)
        print("  " + f"{'condition':<10}" + "".join(f"{k:>16}" for k in keys))
        for name, gain in GAINS.items():
            rows = parallel_map(partial(probe, replace(Config(), feedback_gain=gain)), SEEDS)
            print("  " + f"{name:<10}" + "".join(f"{summary(rows, k):>16}" for k in keys), flush=True)
        print()


if __name__ == "__main__":
    main()
