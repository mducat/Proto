"""Experiment 01: does the minimal workspace show its three predicted behaviours?

A. Ignition: a brief stimulus either ignites a state or leaves no trace (all or none).
B. Selection: of two equal stimuli, one wins, and only because of inhibition.
C. Succession: constant input gives a sequence of states, not one frozen state.

Each probe has a lesioned control. These are functional markers of the architecture
in the essay. They say nothing about experience (essay §9.3, §9.4).

Run from the project root:  python experiments/rate/e01_workspace.py
"""

from dataclasses import replace
from functools import partial
from pathlib import Path

import numpy as np

from proto import parallel_map
from proto.rate import CognitiveSystem, Config, Stimulus

SEEDS = range(20)
PULSE = 30
RESULTS = Path(__file__).resolve().parents[2] / "results"


def make_system(config: Config, seed: int, n_concepts: int):
    """A system with orthogonal concepts already imprinted, so results aren't about learning."""
    system = CognitiveSystem(config, seed=seed)
    random = np.random.default_rng(1000 + seed)
    basis, _ = np.linalg.qr(random.normal(size=(config.dim, n_concepts)))
    concepts = basis.T
    for concept in concepts:
        system.mesh.imprint(concept)
    return system, concepts


def ignition_run(config: Config, strength: float, seed: int) -> tuple[bool, float]:
    system, concepts = make_system(config, seed, n_concepts=6)
    system.run(PULSE, [Stimulus(concepts[0], strength)], learn=False)
    system.run(10, learn=False)
    return (
        any(r.ignited for r in system.history),
        system.history[-1].activation[:config.replication].mean(),
    )


def probe_ignition(config: Config, strengths: np.ndarray) -> dict[str, np.ndarray]:
    """Pulse one concept. Measure ignition rate and activity after the pulse has ended."""
    ignited, after = [], []
    for strength in strengths:
        runs = parallel_map(partial(ignition_run, config, strength), SEEDS)
        ignited.append(np.mean([r[0] for r in runs]))
        after.append(np.mean([r[1] for r in runs]))
    return {"strength": strengths, "ignition_rate": np.array(ignited), "activity_after": np.array(after)}


def selection_run(config: Config, steps: int, seed: int) -> tuple[float, float, float]:
    n = config.replication
    system, concepts = make_system(config, seed, n_concepts=2)
    system.run(steps, [Stimulus(concepts[0], 0.8), Stimulus(concepts[1], 0.8)], learn=False)
    last = system.history[-1]
    loser, winner = sorted([last.activation[:n].mean(), last.activation[n:2 * n].mean()])
    return winner, loser, last.coherence


def probe_selection(config: Config, steps: int = 100) -> dict[str, float]:
    """Present two equal stimuli and see whether activity converges on one of them."""
    winner, loser, final_coherence = zip(*parallel_map(partial(selection_run, config, steps), SEEDS))
    return {
        "winner": float(np.mean(winner)),
        "loser": float(np.mean(loser)),
        "coherence": float(np.mean(final_coherence)),
    }


def succession_run(config: Config, steps: int, seed: int) -> dict:
    system, concepts = make_system(config, seed, n_concepts=2)
    system.run(steps, [Stimulus(concepts[0], 0.7), Stimulus(concepts[1], 0.7)], learn=False)
    states = [s for s in system.recorder.states if s.units]
    winners = [s.units[0] // config.replication for s in states]
    n = config.replication
    activity = np.array([r.activation for r in system.history])
    return {
        "count": len(states),
        "switches": sum(a != b for a, b in zip(winners, winners[1:])),
        "durations": [s.offset - s.onset for s in states],
        "held": np.mean([r.ignited for r in system.history]),
        "trace": (activity[:, :n].mean(axis=1), activity[:, n:2 * n].mean(axis=1)),
    }


def probe_succession(config: Config, steps: int = 3000) -> dict:
    """Sustain two equal stimuli and count the coherent states that follow one another."""
    runs = parallel_map(partial(succession_run, config, steps), SEEDS)
    durations = [d for r in runs for d in r["durations"]]
    return {
        "states": float(np.mean([r["count"] for r in runs])),
        "switches": float(np.mean([r["switches"] for r in runs])),
        "duration": float(np.mean(durations)) if durations else 0.0,
        "held": float(np.mean([r["held"] for r in runs])),
        "trace": runs[0]["trace"],
    }


def plot(ignition, no_broadcast, succession, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    INK, MUTED, GRID = "#1f1e1b", "#6b6963", "#e4e2dc"
    BLUE, ORANGE = "#2a78d6", "#eb6834"

    plt.rcParams.update({
        "font.size": 10, "text.color": INK, "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    })
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(11, 3.8), width_ratios=[1, 1.7], constrained_layout=True
    )

    left.plot(ignition["strength"], ignition["activity_after"], color=BLUE, lw=2, marker="o", ms=5)
    left.plot(no_broadcast["strength"], no_broadcast["activity_after"], color=ORANGE, lw=2, marker="s", ms=5)
    left.annotate("Intact", (ignition["strength"][-1], ignition["activity_after"][-1]),
                  xytext=(-4, 8), textcoords="offset points", ha="right")
    left.annotate("No broadcast", (no_broadcast["strength"][-1], no_broadcast["activity_after"][-1]),
                  xytext=(-4, 8), textcoords="offset points", ha="right")
    left.set(xlabel="Stimulus strength", ylabel="Activity 10 steps after pulse", ylim=(-0.03, 1))
    left.set_title("A. Activity outlasts the pulse only above a threshold", loc="left", fontsize=10.5)

    a, b = succession["trace"]
    window = np.arange(1500)
    right.plot(window, a[window], color=BLUE, lw=2, label="Concept A")
    right.plot(window, b[window], color=ORANGE, lw=2, label="Concept B")
    right.set(xlabel="Step", ylabel="Mean unit activity", ylim=(-0.03, 1.05), xlim=(0, 1500))
    right.set_title("C. Constant input, alternating coherent states", loc="left", fontsize=10.5)
    right.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 1), ncols=2, borderaxespad=0)

    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=160)


def main() -> None:
    config = Config()
    strengths = np.round(np.arange(0.20, 0.61, 0.02), 2)

    print(f"{len(SEEDS)} seeds per condition\n")

    ignition = probe_ignition(config, strengths)
    no_broadcast = probe_ignition(replace(config, broadcast_gain=0.0), strengths)
    crossing = strengths[np.argmax(ignition["ignition_rate"] >= 0.5)]
    print("A. Ignition")
    print(f"  50% ignition at strength {crossing:.2f}")
    print("  strength   ignition   after (intact)   after (no broadcast)")
    for i in range(0, strengths.size, 2):
        print(f"  {strengths[i]:8.2f}   {ignition['ignition_rate'][i]:8.2f}"
              f"   {ignition['activity_after'][i]:14.3f}   {no_broadcast['activity_after'][i]:20.3f}")

    print("\nB. Selection between two equal stimuli")
    print("  condition        winner   loser   coherence")
    for name, cfg in [("intact", config), ("no inhibition", replace(config, inhibition=0.0))]:
        r = probe_selection(cfg)
        print(f"  {name:<15}  {r['winner']:6.3f}  {r['loser']:6.3f}   {r['coherence']:9.3f}")

    print("\nC. Succession under sustained input (3000 steps)")
    print("  States are counted when they end, so 0 states with high 'time ignited' means pinned.")
    print("  condition            states   switches   mean duration   time ignited")
    succession = probe_succession(config)
    conditions = [
        ("intact", succession),
        ("no inhibition", probe_succession(replace(config, inhibition=0.0))),
        ("no adaptation", probe_succession(replace(config, adaptation_strength=0.0))),
        ("no broadcast fatigue", probe_succession(replace(config, broadcast_tau=1e12))),
    ]
    for name, r in conditions:
        print(f"  {name:<20} {r['states']:6.1f}   {r['switches']:8.1f}   {r['duration']:13.1f}   {r['held']:12.2f}")

    path = RESULTS / "e01_workspace.png"
    plot(ignition, no_broadcast, succession, path)
    print(f"\nFigure saved to {path}")


if __name__ == "__main__":
    main()
