"""python experiments/emergent/s04_learned_order/figure.py [OUT.png]: S04's figure, drawn from the rows saved in results/.
Every point is a mean over the 12 report seeds (100 to 111), every bar one standard error; a time is over the lives that
answered. The learned lives are of 64 questions, their controls of 32."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "experiments" / "emergent" / "s04_learned_order.png"
INK, SOFT, RULE = "#191919", "#666666", "#dddddd"
WIRED = dict(color=INK, marker="s", linestyle="-", label="wired (L69)")
FIRST = dict(color="#1757ac", marker="o", linestyle="--", label="learned")
WAIT = dict(color="#f47230", marker="D", linestyle="-", label="learned, each choice pays for its wait")
KINDS = ["own", "inherited", "second", "none", "new"]
NAMES = {"own": "own\nfact", "inherited": "one\nclimb", "second": "two\nclimbs", "none": "no\nanswer", "new": "new\nthing"}


def rows(name, condition):
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))["rows"][condition]


def summary(table):
    """Means and standard errors over the seeds (first axis), a seed without a value left out."""
    table = np.array(table, float)
    n = np.sum(~np.isnan(table), axis=0)
    return np.nanmean(table, axis=0), np.nanstd(table, axis=0, ddof=1) / np.sqrt(n)


def measures(data, names):
    return summary([[np.nan if r["measures"][k] is None else r["measures"][k] for k in names] for r in data])


def cut(data, kinds):
    """The questions right with no climb allowed, by kind, from the reads of each seed."""
    return summary([[np.mean([x[2] == x[3] for x in r["trace"] if x[0] == f"cut {k}"]) for k in kinds] for r in data])


def curve(data, block=8):
    right = np.array([[x[3] for x in r["trace"] if x[0] == "life right"] for r in data])
    blocks = right.reshape(len(right), -1, block).mean(axis=2)
    return np.arange(blocks.shape[1]) * block + (block + 1) / 2, *summary(blocks)


def draw(ax, x, mean, err, style, **more):
    ax.errorbar(x, mean, err, **{"linewidth": 1.8, "markersize": 6, "elinewidth": 1.2, "capsize": 2.5,
                                 "markeredgecolor": "white", "markeredgewidth": 0.8, **style, **more})


def bars(ax, series, kinds):
    width = 0.8 / len(series)
    for i, (style, (mean, err)) in enumerate(series):
        x = np.arange(len(kinds)) + (i - (len(series) - 1) / 2) * width
        ax.bar(x, mean, width * 0.9, color=style["color"], label=style["label"])
        ax.errorbar(x, mean, err, linestyle="none", ecolor=SOFT, elinewidth=1.2, capsize=2.5)
        for a, m in zip(x, mean):
            if m == 0:
                ax.text(a, 0.02, "0", ha="center", va="bottom", fontsize=8, color=SOFT)
    ax.set_xticks(range(len(kinds)), [NAMES[k] for k in kinds])


def main(out):
    plt.rcParams.update({"font.size": 9, "font.family": "sans-serif", "axes.edgecolor": SOFT, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.titlesize": 10})
    wired = rows("l69_types_individuals_s04_seeds_gpu.json", "inherit")
    no_climb = rows("l69_types_individuals_s04_seeds_gpu.json", "no climb")
    first, wait = rows("s04_2_types_long_gpu.json", "learned"), rows("s04_3_waiting_long_gpu.json", "learned")
    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(9.6, 7.6), dpi=200, layout="constrained")

    for data, style in ((first, FIRST), (wait, WAIT)):
        x, mean, err = curve(data)
        draw(a, x + (0.7 if style is WAIT else 0), mean, err, style)  # moved aside: the two end on the same points
    for name, grey, dash, mark in (("any moment", "#777777", "-.", "^"), ("shuffled", "#999999", ":", "v"),
                                   ("frozen", "#bbbbbb", "-", "x")):
        label = {"any moment": "reward at a random moment", "shuffled": "reward whatever the answer",
                 "frozen": "weights frozen"}[name]
        more = {"markeredgecolor": grey, "markeredgewidth": 1.4} if mark == "x" else {}
        draw(a, *curve(rows("s04_2_types_gpu.json", name)), dict(color=grey, linestyle=dash, marker=mark, label=label), **more)
    a.set(title="a. The order is learned from the reward", xlabel="question of the life (blocks of 8)", ylabel="questions right",
          xlim=(0, 65), ylim=(0, 1.05))
    lines, names = a.get_legend_handles_labels()
    a.legend(lines[2:], names[2:], frameon=False, fontsize=8, loc="lower left", title="controls of \"learned\"", alignment="left")

    bars(b, [(s, measures(x, KINDS)) for s, x in ((WIRED, wired), (FIRST, first), (WAIT, wait))], KINDS)
    b.set(title="b. The test, learning off", ylabel="questions right", ylim=(0, 1.05), yticks=np.arange(0, 1.1, 0.2))

    for data, style in ((wired, WIRED), (first, FIRST), (wait, WAIT)):
        mean, err = measures(data, ["ms_0", "ms_1", "ms_2"])
        draw(c, [0, 1, 2], mean / 1000, err / 1000, style)
    c.set(title="c. The time to an answer", xlabel="levels climbed", ylabel="seconds", xticks=[0, 1, 2], xlim=(-0.2, 2.2))
    c.set_ylim(bottom=0)

    kinds = KINDS[:4]
    bars(d, [(WIRED, measures(no_climb, kinds)), (FIRST, cut(first, kinds)), (WAIT, cut(wait, kinds))], kinds)
    d.set(title="d. The same lesion: no climb allowed", ylabel="questions right", ylim=(0, 1.05), yticks=np.arange(0, 1.1, 0.2))

    for ax in (a, b, c, d):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color=RULE, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.title.set_fontweight("bold")
    lines, names = c.get_legend_handles_labels()
    fig.legend(lines, names, frameon=False, loc="outside upper center", ncols=3)
    fig.savefig(out, facecolor="white")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
