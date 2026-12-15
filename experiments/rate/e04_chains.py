"""Experiment 04: does the succession of states follow learned links?

Example target: "planning" -> "open door" -> "enter room", where each step is its own
coalition. Successions seen during training strengthen directed successor links.

A. Learning: after how many trials does one cue unroll the whole chain?
B. Specificity: does a cue start from the right place and never run backward?
C. Controls: no successor drive, no successor learning, and shuffled training order.
D. Fragility: how much does this depend on successor gain?
E. No input: does the spontaneous stream follow the learned links?
F. Bound coalition: can a state made of two bound concepts be one step of a chain?
G. Branching: if A leads to B in half of trials and C in the other half, what does a cue do?

Run from the project root:  python experiments/rate/e04_chains.py
"""

from collections import Counter
from dataclasses import replace
from functools import partial
from pathlib import Path

import numpy as np

from proto import parallel_map
from proto.rate import CognitiveSystem, Config, Stimulus

SEEDS = range(20)
RESULTS = Path(__file__).resolve().parents[2] / "results"
CHAIN = (0, 1, 2, 3, 4)  # A to E; F and G are distractors never shown in training
LETTERS = "ABCDEFG"
NAMES = ["Planning", "Open door", "Enter room", "Close door", "Sit down"]
TRAIN_STRENGTH = 1.2
CUE_STRENGTH = 0.8
HOLD = 100


def make_system(config: Config, seed: int):
    system = CognitiveSystem(config, seed=seed)
    basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, len(LETTERS))))
    concepts = basis.T
    for concept in concepts:
        system.mesh.imprint(concept)
    return system, concepts


def show(system, concepts, steps) -> None:
    """Present the steps one after another, for HOLD steps each, then 400 steps of silence.

    Each step is a tuple of concepts. Those in the same tuple are presented together.
    """
    for step in steps:
        system.run(HOLD, [Stimulus(concepts[i], TRAIN_STRENGTH) for i in step])
    system.run(400)


def rest(system) -> None:
    system.run(1000, learn=False)
    system.recorder.states.clear()
    system.history.clear()


def sequence(system) -> list[str]:
    """Each state as the sorted letters of the concepts in its coalition."""
    n = system.config.replication
    return ["".join(sorted({LETTERS[u // n] for u in s.units})) for s in system.recorder.states if s.units]


def cue(system, concepts, concept: int, steps: int = 1500) -> str:
    rest(system)
    system.run(30, [Stimulus(concepts[concept], CUE_STRENGTH)], learn=False)
    system.run(steps, learn=False)
    return " ".join(sequence(system))


def trained(config: Config, seed: int, trials: int, rng_order: bool = False):
    system, concepts = make_system(config, seed)
    order_rng = np.random.default_rng(seed)
    for _ in range(trials):
        order = order_rng.permutation(CHAIN) if rng_order else CHAIN
        show(system, concepts, [(int(i),) for i in order])
    return system, concepts


def cue_after_training(config: Config, trials: int, rng_order: bool, concept: int, seed: int) -> str:
    system, concepts = trained(config, seed, trials, rng_order)
    return cue(system, concepts, concept)


def exact_rate(config: Config, trials: int, rng_order: bool = False) -> float:
    outcomes = parallel_map(partial(cue_after_training, config, trials, rng_order, 0), SEEDS)
    return float(np.mean([outcome == "A B C D E" for outcome in outcomes]))


def most_common(outcomes: list[str]) -> str:
    return ", ".join(f"'{text}' x{count}" for text, count in Counter(outcomes).most_common(3))


def spontaneous(config: Config, seed: int, trials: int, arousal: float) -> str:
    system, concepts = trained(config, seed, trials)
    rest(system)
    # Only the mesh reads arousal, so this leaves training at the default level.
    system.mesh.config = replace(config, arousal=arousal)
    system.run(4000, learn=False)
    return "".join(s[0] for s in sequence(system))


def along_chain(sequences: list[str]) -> tuple[int, float]:
    steps = {(LETTERS[a], LETTERS[b]) for a, b in zip(CHAIN, CHAIN[1:])}
    pairs = [pair for s in sequences for pair in zip(s, s[1:])]
    if not pairs:
        return 0, float("nan")
    return len(pairs), float(np.mean([pair in steps for pair in pairs]))


def bound_coalition(config: Config, seed: int) -> str:
    system, concepts = make_system(config, seed)
    system.run(2000, [Stimulus(concepts[0], 1.5), Stimulus(concepts[1], 1.5)])
    system.run(1000)
    for _ in range(20):
        show(system, concepts, [(0, 1), (2,), (3,)])
    return cue(system, concepts, 0)


def alternating_branches(config: Config, seed: int) -> str:
    system, concepts = make_system(config, seed)
    for trial in range(40):
        show(system, concepts, [(0,), (1 + trial % 2,), (3,)])
    return cue(system, concepts, 0)


def chain_trace(config: Config) -> np.ndarray:
    system, concepts = trained(config, 0, 20)
    rest(system)
    system.run(30, [Stimulus(concepts[0], CUE_STRENGTH)], learn=False)
    system.run(770, learn=False)
    n = config.replication
    activity = np.array([r.activation for r in system.history])
    return np.array([activity[:, i * n:(i + 1) * n].mean(axis=1) for i in CHAIN])


def plot(trace: np.ndarray, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    INK, MUTED, GRID = "#1f1e1b", "#6b6963", "#e4e2dc"
    COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]

    plt.rcParams.update({
        "font.size": 10, "text.color": INK, "axes.edgecolor": GRID,
        "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    })
    fig, axis = plt.subplots(figsize=(11, 3.8), constrained_layout=True)
    for curve, color, name in zip(trace, COLORS, NAMES):
        axis.plot(curve, color=color, lw=2, label=name)
    axis.axvspan(0, 30, color=GRID, alpha=0.6, lw=0)
    axis.annotate("Cue", (15, 1.07), ha="center", color=MUTED)
    axis.set(xlabel="Step", ylabel="Mean unit activity", ylim=(-0.03, 1.15), xlim=(0, trace.shape[1]))
    axis.set_title("One cue unrolls the chain", loc="left", fontsize=10.5)
    axis.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 1), ncols=5, borderaxespad=0)
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path, dpi=160)


def main() -> None:
    config = Config()
    print(f"{len(SEEDS)} seeds per condition. Chain trained: A B C D E. F and G are never trained.\n")

    print("A. Learning: share of runs where a brief cue on A gives exactly A B C D E")
    print("  trials   exact")
    for trials in [1, 2, 5, 8, 10, 20, 50]:
        print(f"  {trials:6d}   {exact_rate(config, trials):5.2f}")

    print("\nB. Specificity, after 20 trials: most common sequences of states")
    print("  cue   sequence")
    for concept in [0, 2, 4, 5]:
        outcomes = parallel_map(partial(cue_after_training, config, 20, False, concept), SEEDS)
        print(f"  {LETTERS[concept]:<3}   {most_common(outcomes)}")

    print("\nC. Controls, 20 trials, cue on A: share of exact A B C D E")
    print(f"  intact                 {exact_rate(config, 20):5.2f}")
    print(f"  no successor drive     {exact_rate(replace(config, successor_gain=0.0), 20):5.2f}")
    print(f"  no successor learning  {exact_rate(replace(config, successor_lr=0.0), 20):5.2f}")
    print(f"  shuffled training      {exact_rate(config, 20, rng_order=True):5.2f}")

    print("\n  Long training: share of exact A B C D E")
    print("  trials   intact   no link depression")
    no_depression = replace(config, link_depression=0.0)
    for trials in [50, 100, 300]:
        print(f"  {trials:6d}   {exact_rate(config, trials):6.2f}   {exact_rate(no_depression, trials):18.2f}")

    print("\nD. Fragility: share of exact A B C D E, by successor gain and trials")
    trial_counts = [5, 10, 20, 100]
    print("  gain   " + "".join(f"{t:>8d}" for t in trial_counts))
    for gain in [1.0, 1.25, 1.5, 2.0, 2.5]:
        rates = [exact_rate(replace(config, successor_gain=gain), t) for t in trial_counts]
        print(f"  {gain:4.2f}   " + "".join(f"{r:8.2f}" for r in rates))

    print("\nE. No input, 4000 steps: share of transitions that are steps of the trained chain")
    print("  arousal   trials   transitions   along chain")
    for arousal in [0.6, 0.8]:
        for trials in [0, 20]:
            sequences = parallel_map(partial(spontaneous, config, trials=trials, arousal=arousal), SEEDS)
            count, share = along_chain(sequences)
            print(f"  {arousal:7.1f}   {trials:6d}   {count:11d}   {share:11.2f}")

    print("\nF. Bound coalition: A+B bound first, then A+B -> C -> D trained for 20 trials")
    print(f"  cue A: {most_common(parallel_map(partial(bound_coalition, config), SEEDS))}")

    print("\nG. Branching: A B D and A C D in alternation, 40 trials, cue on A")
    print(f"  {most_common(parallel_map(partial(alternating_branches, config), SEEDS))}")

    path = RESULTS / "e04_chains.png"
    plot(chain_trace(config), path)
    print(f"\nFigure saved to {path}")


if __name__ == "__main__":
    main()
