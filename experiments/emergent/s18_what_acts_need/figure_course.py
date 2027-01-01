"""Acts a need along the life, the network against the sketch: python figure_course.py OUT.png
Four circuits of eight tuning lives each (points: means of six needs, with their standard error over the lives) and the sketch of each (lines: 80 lives),
its choice as measured on the small bench (`habit.py`: 12.8 a millivolt; what the last act leaves, 0.13 mV, or 0.04 where the choice waits). Nothing is fitted on the last three."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sketch  # noqa: E402

RESULTS = Path(__file__).resolve().parents[3] / "results"
LIVES, SKETCH, INK, SOFT = "#1757ac", "#c4500f", "#222222", "#666666"
CELLS = (   # title, rows, condition, the sketch's settings
    ("Every sense heard", ("s13_1_two_senses_gpu",), "recruited", dict(rule="none", habit=.13)),
    ("Every sense heard, a vain act costs more", ("s17_2_recruited_fee_gpu",), "recruited fee", dict(rule="none", habit=.13, step=.18)),
    ("Only the senses its acts need", ("s18_1_heard_a_gpu", "s18_1_heard_b_gpu"), "heard", dict(habit=.13)),
    ("The same, misled for 12 needs, and trying its acts", ("s18_2_curious_patient_coincidence_a_gpu", "s18_2_curious_patient_coincidence_b_gpu"),
     "heard curious patient coincidence", dict(habit=.04, push=4.0, same=12)),
)
BLOCK = 6


def lived(files, condition):
    rows = [r for f in files for r in json.loads((RESULTS / f"{f}.json").read_text(encoding="utf8"))["rows"][condition]]
    return np.array([[got for _, _, got in sorted((int(label), 0, got) for kind, label, _, got, *_ in r["trace"] if kind == "acts")] for r in rows], float)


def blocks(acts):
    means = np.array([acts[:, i:i + BLOCK].mean(1) for i in range(0, acts.shape[1], BLOCK)]).T
    return means.mean(0), means.std(0, ddof=1) / len(means) ** .5


def main(out, lives=80):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 6.0), sharex=True, sharey=True)
    for ax, (title, files, condition, how) in zip(axes.flat, CELLS):
        mine = lived(files, condition)
        needs = mine.shape[1]
        at = np.arange(0, needs, BLOCK) + (BLOCK + 1) / 2
        theirs = np.array([[n for _, n in sketch.life(s, needs=needs, beta=12.8, **how)[1]] for s in range(lives)], float)
        ax.plot(at, blocks(theirs)[0], color=SKETCH, linewidth=2, zorder=2)
        mean, error = blocks(mine)
        ax.errorbar(at, mean, error, fmt="o", markersize=6, color=LIVES, markeredgecolor="white", markeredgewidth=.8, linewidth=1.3, zorder=3)
        ax.set_title(title, loc="left", fontsize=10.5, color=INK)
        ax.text(1, 1.0, f"acts a life: {mine.sum(1).mean():,.0f} ± {mine.sum(1).std(ddof=1) / len(mine) ** .5:.0f}, the sketch {theirs.sum(1).mean():,.0f}", transform=ax.transAxes,
                ha="right", va="top", fontsize=8.5, color=SOFT)
        ax.set_yscale("log")
        ax.set(xlim=(0, 98), ylim=(3.6, 52), yticks=[4, 6, 10, 20, 40], xticks=range(0, 97, 24))
        ax.set_yticklabels([4, 6, 10, 20, 40])
        ax.minorticks_off()
        ax.grid(axis="y", color="#dddddd", linewidth=.7)
        ax.set_axisbelow(True)
        print(title, len(mine), "lives", np.round(mean, 1).tolist(), "the sketch", np.round(blocks(theirs)[0], 1).tolist())
    axes[0, 0].plot([], [], "o", color=LIVES, markersize=6, label="the network, 8 lives")
    axes[0, 0].plot([], [], color=SKETCH, linewidth=2, label="the sketch, its choice measured")
    axes[0, 0].legend(loc="lower left", frameon=False, fontsize=9)
    for ax in axes[1]:
        ax.set_xlabel("need")
    for ax in axes[:, 0]:
        ax.set_ylabel("acts a need (four at the best)")
    fig.tight_layout()
    fig.savefig(out, dpi=170)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
