"""python experiments/emergent/s06_learned_sequence/figure.py [OUT.png [PAID_AND_UNPAID.json FROZEN.json]]: S06's figure, the repaired rule and its two
controls, from the lives saved in results/. Lines are means over the lives, bands one standard error. A condition that never gets shorter stops at 900
acts: it is drawn as far as every one of its lives goes."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "experiments" / "emergent" / "s06_learned_sequence.png"
FILES = [ROOT / "results" / "s06_1_bench_repaired_gpu.json", ROOT / "results" / "s06_1_bench_repaired_frozen_gpu.json"]
INK, SOFT, RULE = "#191919", "#666666", "#dddddd"
STYLES = {"paid": ("with the reward", dict(color="#1757ac", linestyle="-")),
          "frozen": ("with the reward, the learned worth frozen", dict(color="#3f8f5b", linestyle="-.")),
          "unpaid": ("without any reward", dict(color="#d9541e", linestyle="--"))}


def cell(life):
    s = life["setting"]
    return "unpaid" if s.get("REWARDED") == "0" else "frozen" if s.get("ETA_V") == "0" else "paid"


def series(lives, kind):
    """Lives by episodes, as far as all go."""
    rows = [[np.nan if r["got"] is None else r["got"] for r in life["reads"] if r["kind"] == kind] for life in lives]
    n = min(map(len, rows))
    return np.array([r[:n] for r in rows], float)


def settled_at(life, n):
    """For each choice of the chain, the first episode from which the first try is right five times running, nan if none."""
    first = {}
    for r in life["reads"]:
        if r["kind"] == "choice":
            episode, place = map(int, r["label"].split())
            first.setdefault((place, episode), r["got"])
    last = max(episode for _, episode in first)
    return [next((e + 1 for e in range(last - 3) if all(first.get((p, k)) == p % 4 for k in range(e, e + 5))), np.nan) for p in range(n)]


def band(ax, y, style, label=None):
    mean, err = y.mean(axis=0), y.std(axis=0, ddof=1) / np.sqrt(len(y))
    x = np.arange(1, y.shape[1] + 1)
    ax.fill_between(x, mean - err, mean + err, color=style["color"], alpha=0.18, linewidth=0)
    ax.plot(x, mean, linewidth=1.8, label=label, **style)


def main(out, files):
    plt.rcParams.update({"font.size": 9, "font.family": "sans-serif", "axes.edgecolor": SOFT, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.titlesize": 10})
    cells = {}
    for file in files:
        for life in json.loads(Path(file).read_text(encoding="utf-8")):
            cells.setdefault((life["condition"], cell(life)), []).append(life)
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.9), dpi=200, layout="constrained")

    for ax, task, least in ((a, "value 12", 12), (b, "value door", 4)):
        for key, (name, style) in STYLES.items():
            if (task, key) in cells:
                band(ax, series(cells[task, key], "acts"), style, name)
        ax.axhline(least, color=SOFT, linewidth=0.8, linestyle=":")
        ax.text(40, least * 0.93, f"the fewest: {least}", ha="right", va="top", fontsize=8, color=SOFT)
        ax.set(xlabel="episode", ylim=(0, None), xlim=(0, 41))
    a.set(title="a. Twelve choices, one reward at the end", ylabel="acts in the episode")
    b.set(title="b. Four choices, where a wrong one undoes", ylabel="acts in the episode")

    at = np.array([settled_at(life, 12) for life in cells["value 12", "paid"]])
    mean, err = np.nanmean(at, axis=0), np.nanstd(at, axis=0, ddof=1) / np.sqrt((~np.isnan(at)).sum(axis=0))
    c.errorbar(np.arange(1, 13), mean, err, marker="o", markersize=6, linewidth=1.4, elinewidth=1.4, capsize=3, markeredgecolor="white",
               color=STYLES["paid"][1]["color"])
    c.set(title="c. The last choice is learned first", xlabel="place of the choice in the chain", ylabel="episode from which it is right",
          xticks=range(1, 13), ylim=(0, None))

    for ax in (a, b, c):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color=RULE, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.title.set_fontweight("bold")
    lines, names = a.get_legend_handles_labels()
    fig.legend(lines, names, frameon=False, loc="outside upper center", ncols=3)
    fig.savefig(out, facecolor="white")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT, sys.argv[2:] or FILES)
