"""Experiment 02: can learned links make different concepts one coherent state?

The first coherence measure only rewarded activity on a single pattern, so a state
binding different concepts ("cup on table") could never count as coherent. The
measure now also counts learned links. This asks whether that works end to end:

A. Learning: links only form while a state is ignited. Can a first binding still form,
   from simultaneous input, or from B arriving during a state already holding A?
B. Measure: what does each measure score for the same activity patterns?
C. Binding: do A+B ignite together after training, while untrained C+D still compete?
D. Recall: does a cue of A alone bring B into the state?
E. Circularity: links come from co-activity and raise coherence. Does prolonged
   indiscriminate activity end up scoring as coherent, with and without the gate?

Concepts A and B are trained together. C and D never are, so they are the control
inside each system. Other controls: the old measure, and training with no learning.

Run from the project root:  python experiments/rate/e02_binding.py
"""

from dataclasses import replace
from functools import partial
from pathlib import Path

import numpy as np

from proto import parallel_map
from proto.rate import CognitiveSystem, Config, Stimulus
from proto.rate.workspace import binding

SEEDS = range(20)
RESULTS = Path(__file__).resolve().parents[2] / "results"
TRAIN_STEPS = 2000
TRAIN_STRENGTH = 1.5
TEST_STRENGTH = 0.8


def groups(config: Config) -> list[np.ndarray]:
    n = config.replication
    return [np.arange(i * n, (i + 1) * n) for i in range(4)]


def train(config: Config, seed: int, strength: float = TRAIN_STRENGTH, steps: int = TRAIN_STEPS):
    """Imprint A, B, C and D, then co-present A and B. Then clear activity for testing."""
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, 4)))
    concepts = basis.T
    for concept in concepts:
        system.mesh.imprint(concept)
    system.run(steps, [Stimulus(concepts[0], strength), Stimulus(concepts[1], strength)])
    system.run(1000, learn=False)  # let activity and adaptation settle back to rest
    system.history.clear()
    system.recorder.states.clear()
    return system, concepts


def cross_link(system, first: np.ndarray, second: np.ndarray) -> float:
    return float(system.mesh.links[np.ix_(first, second)].mean())


def learning_run(config: Config, strength: float, seed: int) -> tuple[float, float]:
    a, b, c, d = groups(config)
    system, _ = train(config, seed, strength)
    return cross_link(system, a, b), cross_link(system, c, d)


def probe_learning(config: Config, strengths: list[float]) -> list[tuple[float, float, float]]:
    rows = []
    for strength in strengths:
        ab, cd = zip(*parallel_map(partial(learning_run, config, strength), SEEDS))
        rows.append((strength, float(np.mean(ab)), float(np.mean(cd))))
    return rows


def staggered_run(config: Config, strength: float, trials: int, seed: int) -> tuple[float, float]:
    a, b, _, _ = groups(config)
    system, concepts = train(config, seed, steps=0)
    for _ in range(trials):
        system.run(30, [Stimulus(concepts[0], strength)])
        system.run(70, [Stimulus(concepts[0], strength), Stimulus(concepts[1], strength)])
        system.run(300)
    link = cross_link(system, a, b)
    system.run(1000, learn=False)
    system.run(60, [Stimulus(concepts[0], TEST_STRENGTH)], learn=False)
    return link, system.mesh.activation[b].mean()


def probe_staggered(config: Config, strength: float, trials: int) -> tuple[float, float]:
    """Repeat trials of A alone, then A+B, then silence. Return the A-B link and recall of B."""
    links, recalled = zip(*parallel_map(partial(staggered_run, config, strength, trials), SEEDS))
    return float(np.mean(links)), float(np.mean(recalled))


def probe_measures(config: Config) -> list[tuple[str, float, float]]:
    system, _ = train(config, 0)
    mesh = system.mesh
    a, b, c, d = groups(config)
    cases = {
        "one concept (A)": [a],
        "trained pair (A+B)": [a, b],
        "untrained pair (C+D)": [c, d],
        "everything on": [a, b, c, d],
    }
    rows = []
    for name, active in cases.items():
        activation = np.zeros(mesh.n_units)
        activation[np.concatenate(active)] = 1.0
        rows.append((
            name,
            binding(mesh.patterns, None, activation),
            binding(mesh.patterns, mesh.links, activation),
        ))
    return rows


def pair_run(config: Config, pair: tuple[int, int], steps: int, seed: int) -> tuple[bool, bool, float, float]:
    all_groups = groups(config)
    first, second = all_groups[pair[0]], all_groups[pair[1]]
    system, concepts = train(config, seed)
    both = [Stimulus(concepts[pair[0]], TEST_STRENGTH), Stimulus(concepts[pair[1]], TEST_STRENGTH)]
    system.run(steps, both, learn=False)
    activity = system.mesh.activation
    units = set(system.workspace.units)
    return (
        bool(units & set(first)) and bool(units & set(second)),
        system.workspace.ignited,
        system.history[-1].coherence,
        min(activity[first].mean(), activity[second].mean()),
    )


def probe_pair(config: Config, pair: tuple[int, int], steps: int = 60) -> dict:
    """Present two concepts together and see whether they hold one joint state."""
    joint, ignited, coherence, lo = zip(*parallel_map(partial(pair_run, config, pair, steps), SEEDS))
    return {
        "ignited": float(np.mean(ignited)),
        "joint": float(np.mean(joint)),
        "weaker": float(np.mean(lo)),
        "coherence": float(np.mean(coherence)),
    }


def recall_run(config: Config, cue: int, partner: int, steps: int, seed: int) -> tuple[float, bool]:
    partner_units = groups(config)[partner]
    system, concepts = train(config, seed)
    system.run(steps, [Stimulus(concepts[cue], TEST_STRENGTH)], learn=False)
    return system.mesh.activation[partner_units].mean(), bool(set(system.workspace.units) & set(partner_units))


def probe_recall(config: Config, cue: int, partner: int, steps: int = 60) -> dict:
    recalled, in_state = zip(*parallel_map(partial(recall_run, config, cue, partner, steps), SEEDS))
    return {"partner": float(np.mean(recalled)), "in_state": float(np.mean(in_state))}


def release_run(config: Config, pair: tuple[int, int], steps: int, seed: int) -> int:
    system, concepts = train(config, seed)
    both = [Stimulus(concepts[pair[0]], TEST_STRENGTH), Stimulus(concepts[pair[1]], TEST_STRENGTH)]
    system.run(steps, both, learn=False)
    return len(system.recorder.states)


def probe_release(config: Config, pair: tuple[int, int], steps: int = 3000) -> float:
    """Sustain a pair and report how many states end. Zero means the first is pinned."""
    return float(np.mean(parallel_map(partial(release_run, config, pair, steps), SEEDS)))


def overbinding_run(config: Config, strength: float, steps: int, seed: int) -> tuple[float, float, float]:
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, 4)))
    stimuli = [Stimulus(concept, strength) for concept in basis.T]
    system.run(steps, stimuli)
    return (
        np.mean([r.coherence for r in system.history[50:150]]),
        np.mean([r.coherence for r in system.history[-100:]]),
        np.mean(system.mesh.activation >= config.active_threshold),
    )


def probe_overbinding(config: Config, strength: float, steps: int = 3000) -> dict:
    """Drive all four concepts at once, with learning on, and track coherence."""
    early, late, active = zip(*parallel_map(partial(overbinding_run, config, strength, steps), SEEDS))
    return {
        "early": float(np.mean(early)),
        "late": float(np.mean(late)),
        "active": float(np.mean(active)),
    }


def pair_trace(config: Config, pair: tuple[int, int], steps: int = 700) -> tuple[np.ndarray, np.ndarray]:
    system, concepts = train(config, 0)
    both = [Stimulus(concepts[pair[0]], TEST_STRENGTH), Stimulus(concepts[pair[1]], TEST_STRENGTH)]
    system.run(steps, both, learn=False)
    activity = np.array([r.activation for r in system.history])
    all_groups = groups(config)
    return activity[:, all_groups[pair[0]]].mean(axis=1), activity[:, all_groups[pair[1]]].mean(axis=1)


def plot(trained, untrained, path: Path) -> None:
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
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True, constrained_layout=True)
    for axis, (x, y), names, title in [
        (left, trained, ("Concept A", "Concept B"), "Trained: one joint state"),
        (right, untrained, ("Concept C", "Concept D"), "Untrained: they take turns"),
    ]:
        axis.plot(x, color=BLUE, lw=2, label=names[0])
        axis.plot(y, color=ORANGE, lw=2, label=names[1])
        axis.set(xlabel="Step", ylim=(-0.03, 1.05), xlim=(0, x.size))
        axis.set_title(title, loc="left", fontsize=10.5)
        axis.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 1), ncols=2, borderaxespad=0)
    left.set_ylabel("Mean unit activity")
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=160)


def main() -> None:
    config = Config()
    a, b, c, d = 0, 1, 2, 3
    print(f"{len(SEEDS)} seeds per condition\n")

    ungated = replace(config, gate_plasticity=False)
    strengths = [0.8, 1.0, 1.2, 1.5, 1.75, 2.0, 3.0]

    print(f"A. Learning: mean link after {TRAIN_STEPS} steps of simultaneous A and B")
    print("  strength   A-B gated   C-D gated   A-B ungated")
    gated_rows = probe_learning(config, strengths)
    ungated_rows = probe_learning(ungated, strengths)
    for (strength, ab, cd), (_, ab_ungated, _) in zip(gated_rows, ungated_rows):
        print(f"  {strength:8.2f}   {ab:9.3f}   {cd:9.3f}   {ab_ungated:11.3f}")

    print("\n  Staggered trials, gated: A alone for 30 steps, then A+B for 70, then 300 of silence")
    print("  strength   trials   A-B link   recall of B")
    for strength in [1.0, 1.5, 2.0, 3.0]:
        for trials in [5, 20]:
            link, recalled = probe_staggered(config, strength, trials)
            print(f"  {strength:8.2f}   {trials:6d}   {link:8.3f}   {recalled:11.3f}")

    print("\nB. Measure: score for the same activity, one trained system")
    print("  activity               patterns only   patterns + links")
    for name, old, new in probe_measures(config):
        print(f"  {name:<22} {old:13.3f}   {new:16.3f}")

    print(f"\nC. Binding: pair presented at {TEST_STRENGTH} for 60 steps")
    print("  condition                       ignited   joint state   weaker concept   coherence")
    no_learning = replace(config, hebbian_lr=0.0)
    old_measure = replace(config, bind_by_links=False)
    for name, r in [
        ("trained A+B", probe_pair(config, (a, b))),
        ("untrained C+D", probe_pair(config, (c, d))),
        ("A+B, learning off in training", probe_pair(no_learning, (a, b))),
        ("A+B, old measure", probe_pair(old_measure, (a, b))),
    ]:
        print(f"  {name:<31} {r['ignited']:7.2f}   {r['joint']:11.2f}"
              f"   {r['weaker']:14.3f}   {r['coherence']:9.3f}")

    print("\n  States ended during 3000 steps of sustaining the pair:")
    print(f"  trained A+B {probe_release(config, (a, b)):.1f}, untrained C+D {probe_release(config, (c, d)):.1f}")

    print("\nD. Recall: one concept cued alone")
    print("  condition                       partner activity   partner in state")
    for name, r in [
        ("cue A, partner B (trained)", probe_recall(config, a, b)),
        ("cue C, partner D (untrained)", probe_recall(config, c, d)),
        ("cue A, partner C (never paired)", probe_recall(config, a, c)),
        ("cue A, B, learning off", probe_recall(no_learning, a, b)),
    ]:
        print(f"  {name:<31} {r['partner']:16.3f}   {r['in_state']:16.2f}")

    print("\nE. Circularity: all four concepts driven at once for 3000 steps, learning on")
    print("  condition                          coherence early   coherence late   units active at end")
    for name, r in [
        ("gated, strength 0.8", probe_overbinding(config, 0.8)),
        ("gated, strength 2.0", probe_overbinding(config, 2.0)),
        ("gated, no inhibition, 0.8", probe_overbinding(replace(config, inhibition=0.0), 0.8)),
        ("ungated, strength 2.0", probe_overbinding(ungated, 2.0)),
        ("ungated, no inhibition, 0.8", probe_overbinding(replace(ungated, inhibition=0.0), 0.8)),
    ]:
        print(f"  {name:<34} {r['early']:15.3f}   {r['late']:14.3f}   {r['active']:19.2f}")

    path = RESULTS / "e02_binding.png"
    plot(pair_trace(config, (a, b)), pair_trace(config, (c, d)), path)
    print(f"\nFigure saved to {path}")


if __name__ == "__main__":
    main()
