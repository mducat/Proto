"""S07's figure, from the files a run keeps: `python figure.py [OUT.png FILE.json ...]`.
a: acts a need against the need's rank, a line per condition (an unmet need counts the acts made before it was given up);
b: what the errands take once learned, seconds a need less the way, a point per life over its last six needs (those met).
`python figure.py kept [OUT.png]`: the second report, whether a learned order is kept, with and without marks that need a burst."""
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


def kept(out):
    """The second report's two runs of 48 needs, side by side: acts a need, a line a life; under it the strongest wrong want at the store."""
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666", "xtick.color": "#666", "ytick.color": "#666"})
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.2), sharex=True, sharey="row", height_ratios=[1.25, 1])
    for column, (run, title) in enumerate((("burst", "With the burst rule"), ("noburst", "Without it"))):
        (rows,) = json.load(open(ROOT / f"results/s07_2_agent_burst_report_{run}_gpu.json", encoding="utf8"))["rows"].values()
        top, low = axes[:, column]
        lost = 0
        for life in rows:
            acts, met = got(life, "acts"), got(life, "met")
            on = next(i for i in range(len(acts) - LAST + 1) if all(met[i:i + LAST]) and np.mean(acts[i:i + LAST]) <= 4.5)
            loses = any(a > 4 or not m for a, m in zip(acts[on + LAST:], met[on + LAST:]))
            lost += loses
            look = dict(color="#c2410c" if loses else "#1757ac", linewidth=1.5 if loses else 1, alpha=.95 if loses else .6, zorder=4 if loses else 3)
            top.plot(range(1, len(acts) + 1), acts, **look)
            now = {(r[0], int(r[1])): r[3] for r in life["trace"] if r[0].startswith("now 3 ")}
            read = sorted({n for _, n in now})
            low.plot(read, [max(now[f"now 3 {j}", n] for j in range(3)) for n in read], marker="o", markersize=3.5, **look)
            low.plot(read, [now["now 3 3", n] for n in read], color="#9a9a9a", linewidth=.8, alpha=.6, zorder=2)
        top.set_title(f"{title}: {lost} of {len(rows)} lose the order", fontweight="bold", fontsize=11, loc="left")
        top.set(yscale="log", ylim=(3.5, 80), yticks=[4, 10, 20, 40, 80])
        top.set_yticklabels(["4", "10", "20", "40", "80"])
        top.minorticks_off()
        low.set(xlabel="need, in the order of the life", xticks=range(8, 49, 8), ylim=(0, 9), xlim=(0, 49))
        for ax in (top, low):
            ax.grid(axis="y", color="#ddd", linewidth=.7)
            ax.set_axisbelow(True)
    axes[0, 0].set_ylabel("acts a need (4 is the least)")
    axes[1, 0].set_ylabel("weight at the store, mV")
    key = [plt.Line2D([], [], color=c, linewidth=w, label=t) for c, w, t in (("#1757ac", 1.5, "a life that keeps the order"), ("#c2410c", 1.8, "a life that loses it"), ("#9a9a9a", 1.2, "below: the right want (use)"))]
    fig.legend(handles=key, frameon=False, loc="upper center", ncols=3, handlelength=2.5)
    fig.tight_layout(rect=(0, 0, 1, .95))
    fig.savefig(out, dpi=200)
    print(out)


if __name__ == "__main__" and sys.argv[1:2] == ["kept"]:
    kept(Path(sys.argv[2]) if len(sys.argv) > 2 else OUT.with_name("s07_kept_order.png"))
elif __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT, sys.argv[2:] or FILES)
