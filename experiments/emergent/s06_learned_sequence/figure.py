"""python experiments/emergent/s06_learned_sequence/figure.py [OUT.png [CHAINS.json]]: S06's figure on the chains, drawn from the
rows saved in results/. Lines are means over the lives, bands one standard error."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "experiments" / "emergent" / "s06_learned_sequence.png"
CHAINS = ROOT / "results" / "s06_1_bench_gpu.json"
INK, SOFT, RULE = "#191919", "#666666", "#dddddd"
VALUE = dict(color="#1757ac", linestyle="-")
ALONE = dict(color="#f47230", linestyle="--")
NAMES = {"value": "paid by the rise of what the situation is worth", "marks alone": "paid by the reward alone (S04)"}
LENGTHS = (4, 8, 12)


def series(rows, kind):
    """Lives by episodes."""
    return np.array([[np.nan if x[3] is None else x[3] for x in r["trace"] if x[0] == kind] for r in rows], float)


def band(ax, y, style, label=None):
    mean, err = y.mean(axis=0), y.std(axis=0, ddof=1) / np.sqrt(len(y))
    x = np.arange(1, y.shape[1] + 1)
    ax.fill_between(x, mean - err, mean + err, color=style["color"], alpha=0.18, linewidth=0)
    ax.plot(x, mean, linewidth=1.8, label=label, **style)


def settled(acts, length, run=10):
    """The first episode from which `run` in a row take half an act too many at most on average, nan if none."""
    good = [i + 1 for i in range(len(acts) - run + 1) if acts[i:i + run].mean() < length + 0.5]
    return good[0] if good else np.nan


def main(out, chains):
    plt.rcParams.update({"font.size": 9, "font.family": "sans-serif", "axes.edgecolor": SOFT, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.titlesize": 10})
    rows = json.loads(Path(chains).read_text(encoding="utf-8"))["rows"]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.9), dpi=200, layout="constrained")

    for rule, style in (("value", VALUE), ("marks alone", ALONE)):
        band(a, series(rows[f"{rule} 12"], "acts"), style, NAMES[rule])
    a.axhline(12, color=SOFT, linewidth=0.8, linestyle=":")
    a.text(60, 11.4, "the shortest: 12", ha="right", va="top", fontsize=8, color=SOFT)
    a.set(title="a. Twelve choices, one reward at the end", xlabel="episode", ylabel="acts to the end of the chain", ylim=(0, None))

    episodes = series(rows["value 12"], "acts").shape[1]
    top = episodes * 1.12
    for rule, style, shift in (("value", VALUE, -0.25), ("marks alone", ALONE, 0.25)):
        for n in LENGTHS:
            if f"{rule} {n}" not in rows:
                continue
            at = np.array([settled(y, n) for y in series(rows[f"{rule} {n}"], "acts")])
            done = at[~np.isnan(at)]
            if len(done):
                b.errorbar(n + shift, done.mean(), done.std(ddof=1) / np.sqrt(len(done)) if len(done) > 1 else 0, marker="o",
                           color=style["color"], markersize=7, elinewidth=1.4, capsize=3, markeredgecolor="white")
            if len(done) < len(at):
                b.plot(n + shift, episodes, marker="o", markersize=7, markerfacecolor="white", markeredgecolor=style["color"],
                       markeredgewidth=1.6)
                b.text(n + shift - 0.35, episodes, f"not in {episodes}\n({len(at) - len(done)} lives of {len(at)})", ha="right", va="center",
                       fontsize=8, color=INK)
    b.set(title="b. Episodes before it is learned", xlabel="choices in the chain", ylabel="episode from which it stays short",
          xticks=LENGTHS, xlim=(2.5, 14), ylim=(0, top * 1.03))

    band(c, series(rows["value 12"], "rise reward"), dict(color=SOFT, linestyle="-"), "at the reward")
    band(c, series(rows["value 12"], "rise start"), dict(color=INK, linestyle="-"), "at the start")
    c.set(title="c. The signal of a rise moves to the start", xlabel="episode", ylabel="rate of the 'better' cells (Hz)", ylim=(0, None))
    c.legend(frameon=False, fontsize=8, loc="center left", bbox_to_anchor=(0.06, 0.6))

    for ax in (a, b, c):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color=RULE, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.title.set_fontweight("bold")
    lines, names = a.get_legend_handles_labels()
    fig.legend(lines, names, frameon=False, loc="outside upper center", ncols=2)
    fig.savefig(out, facecolor="white")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT, sys.argv[2] if len(sys.argv) > 2 else CHAINS)
