"""Experiment L10: goal units that evaluate, and a vote among them that chooses a plan (as 06 and 07).

Paths A B D and A C E are trained in a ratio (40 trials, 100 ms per step, 50 ms between steps), under
the slower STDP of L09, so the frequent path is a habit. Goal units (`LIFConfig.goals`) are small
populations outside the mesh, each excited by the core of the assembly it wants and sending nothing
back; which assembly is given by hand, as in experiment 06. A goal's voice is its peak smoothed rate
during a plan, divided by 30 Hz and capped at 1.

A. Goals evaluate (06): voices at the end of each plan, voices before the plan reaches a goal, and
   whether the network runs exactly as without goals.
B. The vote (07): a cue on A unrolls a plan with learning off; support is the sum of each goal's
   voice times its priority. At 0.8 or above the plan is accepted. Otherwise the assemblies the plan
   reached (except A) lose trust (inhibitory weight 3) and the others gain it (weight 0), and the cue
   comes back, for at most 6 attempts. This loop is written by hand, as in experiment 07.
   Controls: no goals (the first plan is kept), and a goal that reads nothing.

The voice scale and the trust weights were picked on one network of 8 replicas (seed 0); results use
4 networks (seeds 1000 to 1003) of 5 replicas. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l10_lif_goals_vote.py  (--vote-only skips section A)
"""

import sys
from collections import Counter
from dataclasses import replace

import numpy as np

from l05_lif_saturation import REPLICAS, SEEDS, pooled
from l09_lif_branching import SLOW
from proto.lif import LIFConfig, LIFCore, Stimulus, competitive_config

LETTERS = "ABCDE"
A, B, C, D, E = range(5)
FULL_VOICE = 30.0  # Hz
ACCEPT = 0.8
ATTEMPTS = 6


def timed_order(core: LIFCore, start: float, end: float, replica: int) -> list[tuple[int, float]]:
    """The assemblies in the order they become the most active one, with the time each does."""
    bins, rates = core.rates(start, end, replica)
    sequence: list[tuple[int, float]] = []
    for t, column in zip(bins, rates.T):
        if column.max() >= core.config.active_rate:
            k = int(column.argmax())
            if not sequence or sequence[-1][0] != k:
                sequence.append((k, float(t)))
    return sequence


def order(core: LIFCore, start: float, end: float, replica: int) -> list[int]:
    return [k for k, _ in timed_order(core, start, end, replica)]


def trained(goals: tuple[int, ...], ratio: int, replicas: int, seed: int, w_goal: float = 0.6) -> LIFCore:
    config = replace(competitive_config(), concepts=5, stdp_plus=SLOW, goals=goals, w_goal=w_goal)
    core = LIFCore(config, seed, replicas)
    block = [(A, B, D)] * ratio + [(A, C, E)]
    for path in (block * 40)[:40]:
        for k in path:
            core.run(100, (Stimulus(k, 25.0),))
            core.run(50)
        core.run(800)
    core.set_learning(False)
    return core


def unroll(core: LIFCore) -> tuple[float, float]:
    core.run(1500)
    start = core.t
    core.run(30, (Stimulus(A, 25.0),))
    core.run(1200)
    return start, core.t


def voices(core: LIFCore, start: float, end: float, replica: int) -> np.ndarray:
    if not core.config.goals:
        return np.zeros(0)
    _, trace = core.voice_trace(start, end, replica)
    return np.minimum(1.0, trace.max(axis=1) / FULL_VOICE)


def evaluate_batch(ratio: int, replicas: int, seed: int) -> list[dict]:
    """Section A: goals D and E on unrolled plans, and the same network without goals."""
    core = trained((D, E), ratio, replicas, seed)
    rows = [{"plans": [], "early": []} for _ in range(replicas)]
    for _ in range(6):
        start, end = unroll(core)
        for r in range(replicas):
            sequence = timed_order(core, start, end, r)
            plan = "".join(LETTERS[k] for k, _ in sequence)
            # Voices before the plan reaches its last step, up to the time that step becomes the most active.
            early = voices(core, start, sequence[-1][1], r) if len(sequence) >= 3 else np.full(2, np.nan)
            rows[r]["plans"].append((plan, voices(core, start, end, r)))
            rows[r]["early"].append((plan, early))
    # The same network without goals, run only now: all networks share Brian2's generator, which each
    # network resets when it is built, so two networks run side by side would draw each other's noise.
    plain = trained((), ratio, replicas, seed)
    for _ in range(6):
        unroll(plain)
    for r in range(replicas):
        rows[r]["identical"] = bool(np.array_equal(
            np.asarray(core.spikes.i)[core._replica[np.asarray(core.spikes.i)] == r],
            np.asarray(plain.spikes.i)[plain._replica[np.asarray(plain.spikes.i)] == r]))
    return rows


def vote_batch(goals: tuple[int, ...], priorities: tuple[float, ...], ratio: int, w_goal: float, replicas: int,
               seed: int) -> list[dict]:
    """Section B: deliberate in every replica at once; each replica stops when it accepts."""
    core = trained(goals, ratio, replicas, seed, w_goal)
    done = [None] * replicas
    tried = [[] for _ in range(replicas)]
    for attempt in range(1, ATTEMPTS + 1):
        start, end = unroll(core)
        for r in range(replicas):
            if done[r]:
                continue
            sequence = order(core, start, end, r)
            plan = "".join(LETTERS[k] for k in sequence)
            tried[r].append(plan)
            support = float(np.dot(voices(core, start, end, r), priorities)) if goals else 1.0
            if support >= ACCEPT:
                done[r] = (plan, attempt)
                continue
            # Trust moves (§3): the plan's assemblies are suppressed, the others protected. The weights
            # are per replica, since each replica deliberates on its own.
            reached = set(sequence) - {A}
            for k in range(1, 5):
                mask = (core._replica == r) & (core._concept == k)
                core.exc.inh_weight[mask] = 3.0 if k in reached else 0.0
    return [{"accepted": done[r], "tried": tried[r]} for r in range(replicas)]


def main() -> None:
    print(f"{len(SEEDS) * REPLICAS} agents per condition ({len(SEEDS)} networks of {REPLICAS} replicas).\n")

    if "--vote-only" not in sys.argv:
        evaluate_section()
    vote_section()


def evaluate_section() -> None:
    print("A. Goals D and E on 6 unrolled plans per agent, paths trained 1:1")
    rows = pooled(evaluate_batch, 1)
    for plan in ("ABD", "ACE"):
        found = [v for r in rows for p, v in r["plans"] if p == plan]
        early = [v for r in rows for p, v in r["early"] if p == plan]
        if found:
            m, e = np.mean(found, axis=0), np.nanmean(early, axis=0)
            print(f"  plan {plan} ({len(found)} plans): voice D {m[0]:.2f}, E {m[1]:.2f}; "
                  f"before its last step D {e[0]:.2f}, E {e[1]:.2f}")
    others = Counter(p for r in rows for p, _ in r["plans"] if p not in ("ABD", "ACE")).most_common(3)
    print(f"  other plans: {others}")
    print(f"  network identical to one without goals: {np.mean([r['identical'] for r in rows]):.2f}\n", flush=True)


def vote_section() -> None:
    print("B. The vote: accepted plan, and attempts")
    print("  condition                                   accepted ABD   accepted ACE   none   mean attempts   accepted plans")
    for name, goals, priorities, ratio, w_goal in (
            ("3:1, goal D (1.0)", (D,), (1.0,), 3, 0.6),
            ("3:1, goal E (1.0)", (E,), (1.0,), 3, 0.6),
            ("3:1, no goals", (), (), 3, 0.6),
            ("3:1, goals D 0.6 and E 1.0", (D, E), (0.6, 1.0), 3, 0.6),
            ("3:1, goals D 0.6 and E 0.6", (D, E), (0.6, 0.6), 3, 0.6),
            ("1:1, goal D (1.0)", (D,), (1.0,), 1, 0.6),
            ("9:1, goal E (1.0)", (E,), (1.0,), 9, 0.6),
            ("3:1, goal E that reads nothing", (E,), (1.0,), 3, 0.0)):
        rows = pooled(vote_batch, goals, priorities, ratio, w_goal)
        accepted = [r["accepted"] for r in rows]
        share = lambda plan: np.mean([a is not None and a[0] == plan for a in accepted])
        attempts = [a[1] for a in accepted if a is not None]
        print(f"  {name:<42} {share('ABD'):12.2f}   {share('ACE'):12.2f}   "
              f"{np.mean([a is None for a in accepted]):4.2f}   {np.mean(attempts) if attempts else float('nan'):13.1f}   "
              + ", ".join(f"{plan} {n}" for plan, n in Counter(a[0] for a in accepted if a).most_common(3)),
              flush=True)


if __name__ == "__main__":
    main()
