"""S07's figure, from the files a run keeps: `python figure.py [OUT.png FILE.json ...]`.
a: acts a need against the need's rank, a line per condition (an unmet need counts the acts made before it was given up);
b: what the errands take once learned, seconds a need less the way, a point per life over its last six needs (those met)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT, FILES = ROOT / "docs/experiments/emergent/s07_learned_errand.png", [ROOT / "results/s07_2_agent_gpu.json"]
STYLES = {"value": ("learned worth", "#1757ac", "-", "o"), "reward": ("reward alone", "#3f8f5b", "-.", "s"),
          "unpaid": ("no reward ever", "#d9541e", "--", "^"), "frozen": ("nothing learned", "#6b6b6b", ":", "D"),
          "wired": ("wired by hand", "#111111", "-", "")}
LAST = 6


def got(life, kind):
    return [float(r[3]) for r in life["trace"] if r[0] == kind]


def main(out, files):
    lives = {}
    for f in files:
        for condition, rows in json.load(open(f, encoding="utf8"))["rows"].items():
            lives.setdefault(condition, []).extend(rows)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666", "xtick.color": "#666", "ytick.color": "#666"})
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.1), width_ratios=[1.75, 1])
    names = [c for c in STYLES if c in lives]
    for c in names:
        name, color, line, marker = STYLES[c]
        acts = np.array([got(life, "acts") for life in lives[c]])
        mean, err, x = acts.mean(0), acts.std(0, ddof=1) / len(acts) ** .5, np.arange(1, acts.shape[1] + 1)
        a.fill_between(x, mean - err, mean + err, color=color, alpha=.16, linewidth=0)
        a.plot(x, mean, line, color=color, linewidth=1.4 if c == "wired" else 2, label=name, zorder=2 if c == "wired" else 3)
    a.set(title="a. Acts it takes to meet a need", xlabel="need, in the order of the life", ylabel="acts", ylim=(0, None), xticks=range(1, 17))
    a.annotate("4, the least", (16, 4), (16, 1.2), ha="right", fontsize=9, color="#666")
    for i, c in enumerate(names):
        name, color, _, marker = STYLES[c]
        over = [np.mean([s - w for s, w, m in zip(got(life, "seconds")[-LAST:], got(life, "on the way")[-LAST:], got(life, "met")[-LAST:]) if m] or [np.nan]) for life in lives[c]]
        over = [v for v in over if v == v]
        b.scatter(over, i + np.linspace(-.22, .22, len(over)), s=26, color=color, marker=marker or "o", edgecolor="white", linewidth=.6, zorder=3)
        b.plot([np.mean(over)] * 2, [i - .34, i + .34], color=color, linewidth=2)
        b.annotate(f"{np.mean(over):.1f} s", (np.mean(over), i - .36), ha="center", va="bottom", fontsize=9, color="#333")
    b.set(title="b. Seconds a need beyond the walk", xlabel="seconds", yticks=range(len(names)), xlim=(0, None), ylim=(len(names) - .4, -.75))
    b.set_yticklabels([STYLES[c][0] for c in names], color="#222")
    for ax in (a, b):
        ax.grid(axis="y" if ax is a else "x", color="#ddd", linewidth=.7)
        ax.set_axisbelow(True)
        ax.title.set(fontweight="bold", fontsize=11)
    fig.legend(*a.get_legend_handles_labels(), frameon=False, fontsize=10, loc="upper center", ncols=5, handlelength=3)
    n = {len(v) for v in lives.values()}
    fig.tight_layout(rect=(0, 0, 1, .93))
    fig.savefig(out, dpi=200)
    print(out, {c: len(v) for c, v in lives.items()}, n)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT, sys.argv[2:] or FILES)
