"""Experiment 26: with the shared inhibition cut, does a workspace per half record each half's stream (§9.2)?

Experiment 24 cut the inhibition between two halves of the mesh: each half then ran its own stream, but the one
workspace recorded neither, since two unrelated concepts active at once bind at about 0.71, below ignition. Its
observers of each half were measures that fed nothing back. Here each half gets a workspace and a recorder of its
own, part of the system: each reads its half only, broadcasts its held content and feeds its trace back to its
half's units, and the system's single workspace is removed. The test is whether there are then two recorded
successions, each reporting its own half's content, rather than two oscillations that only an observer sees.

e24's setup otherwise: six unrelated concepts in two halves of three (`area_inhibition`), no input, arousal 0.8,
noise 0.05, 4000 steps, no learning, the second half held silent for 100 to 400 steps at the start.

  one, cut            e24's cut condition: one workspace over the whole mesh, the halves read by observers
  two, cut            a workspace and recorder per half, broadcasting and feeding back into it; across 0
  two, lesioned       the same per-half workspaces with no broadcast and no feedback (they record only); across 0
  no feedback         a workspace per half that broadcasts, its recorder feeding nothing back; across 0
  two, shared         a workspace per half with the inhibition shared (across 1)

Measures:
  recorded    states the system's workspaces record in all (with one workspace, its states; the observers' don't count)
  per half    states each half's workspace (or observer) records, averaged over the halves
  concepts    concepts each half's states reach (of 3)
  held        share of steps each half's workspace holds a state, averaged over the halves
  together    share of steps both hold a state
  duration    mean length of a half's states, in steps
  returns     share of a half's states (after the first) whose concept is one of the two states before (3 per half)
  locked      onsets in step beyond chance, as in e24 (0: independent)
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root:  .venv\\Scripts\\python experiments/rate/e26_workspace_per_half.py
"""

from functools import partial

import numpy as np

from e24_two_streams import CONCEPTS, DELAY, HalfView, config_of, locked
from proto import parallel_map
from proto.rate import CognitiveSystem
from proto.rate.recorder import Recorder
from proto.rate.workspace import Workspace
from proto.report import mean_se

SEEDS = range(20)
STEPS = 4000
RECENT = 2  # a return: the concept of one of the two states before (of three concepts per half)
CONDITIONS = {  # (inhibition across, a workspace per half, it broadcasts, its recorder feeds back)
    "one, cut": (0.0, False, False, False),
    "two, cut": (0.0, True, True, True),
    "two, lesioned": (0.0, True, False, False),
    "no feedback": (0.0, True, True, False),
    "two, shared": (1.0, True, True, True),
}


class Half(HalfView):
    """e24's view of one half, which a workspace can also broadcast to."""

    @property
    def n_units(self) -> int:
        return self.units.size


KEYS = ("recorded", "per half", "concepts", "held", "together", "duration", "returns", "locked")


def run(condition: str, seed: int) -> dict:
    across, split, broadcasts, feeds = CONDITIONS[condition]
    config = config_of(across)
    system = CognitiveSystem(config, seed=seed)
    mesh = system.mesh
    basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, CONCEPTS)))
    held = []
    for k, concept in enumerate(basis.T):
        units = mesh.imprint(concept)
        if k >= CONCEPTS // 2:
            mesh.mark_area(units, 1)
        held.append(np.asarray(units))
    mesh.presentation_over()
    mesh.perceiving = False
    halves = [np.concatenate(held[:CONCEPTS // 2]), np.concatenate(held[CONCEPTS // 2:])]
    concept_of = [{i: k for k, units in enumerate(held[h * 3:(h + 1) * 3])
                   for i, u in enumerate(halves[h]) if u in set(units.tolist())} for h in range(2)]
    views = [Half(mesh, half) for half in halves]
    workspaces = [Workspace(config) for _ in halves]  # per half: the system's own, or observers with one workspace
    recorders = [Recorder(config) for _ in halves]
    main = None if split else system.workspace
    holding = np.zeros((STEPS, 2), dtype=bool)
    rng = np.random.default_rng((seed, 26))
    delay = int(rng.integers(*DELAY))
    silence = np.zeros(mesh.n_units)
    silence[halves[1]] = -2.0
    for t in range(STEPS):
        external = -system.inhibition(mesh.activation, mesh.areas(), across)
        if main is not None:
            external += main.broadcast(mesh) + system.recorder.feedback(mesh)
        for h in range(2):
            if broadcasts:
                external[halves[h]] += workspaces[h].broadcast(views[h])
            if feeds:
                external[halves[h]] += recorders[h].feedback(views[h])
        if t < delay:
            external += silence
        mesh.update(external)
        if main is not None:
            ended = main.update(t, mesh)
            if ended is not None:
                system.recorder.record(ended)
            system.recorder.step()
        for h in range(2):
            ended = workspaces[h].update(t, views[h])
            if ended is not None:
                recorders[h].record(ended)
            recorders[h].step()
            holding[t, h] = workspaces[h].ignited
    states = [r.states for r in recorders]
    sequences = [[concept_of[h][s.units[0]] for s in states[h] if s.units] for h in range(2)]
    returns = [np.mean([s in seq[max(0, k - RECENT):k] for k, s in enumerate(seq) if k > 0]) if len(seq) > 1
               else np.nan for seq in sequences]
    durations = [np.mean([s.offset - s.onset for s in x]) if x else np.nan for x in states]
    return {"recorded": float(sum(len(x) for x in states) if split else len(system.recorder.states)),
            "per half": float(np.mean([len(x) for x in states])),
            "concepts": float(np.mean([len(set(seq)) for seq in sequences])),
            "held": float(holding.mean()),
            "together": float(np.mean(holding.all(axis=1))),
            "duration": float(np.nanmean(durations)),
            "returns": float(np.nanmean(returns)),
            "locked": locked([[s.onset for s in x if s.onset >= delay] for x in states], rng)}


def main() -> None:
    print(f"{len(SEEDS)} seeds, {STEPS} steps, {CONCEPTS} concepts in two halves of three, no input, arousal 0.8, "
          "noise 0.05\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>14}" for k in KEYS))
    for name in CONDITIONS:
        rows = parallel_map(partial(run, name), SEEDS)
        print(f"  {name:<16}" + "".join(f"{mean_se([r[k] for r in rows], 2):>14}" for k in KEYS), flush=True)


if __name__ == "__main__":
    main()
