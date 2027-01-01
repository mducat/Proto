"""The report in one figure: python figure_report.py OUT.png A=ROWS.json[,ROWS.json]:CONDITION B=... F=... G=...   (cells as in `report_bars.py`; F and G may be left out)
Left, acts a need along the life with two useless senses, hearing only the senses its acts need (A) or every sense (B): means of six needs with their standard error
over the lives. Middle, the need from which the order is held, by the number of useless senses (G: 0, A and B: 2, F: 5): a small point a life, a large one for the mean.
Right, the units in use over the last 24 needs: the line is four, one for each step of the order, times the values of the useless senses still heard.
Lines of the first two: the sketch, its choice measured (`habit.py`), 80 lives; nothing in them comes from these lives."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sketch  # noqa: E402
from report_bars import life  # noqa: E402

FOUND, ALL, INK, SOFT = "#1757ac", "#c4500f", "#222222", "#666666"
BLOCK, SKETCHED = 6, 80
SETTINGS = {"A": dict(habit=.04, push=4.0, step=.18), "B": dict(rule="none", habit=.13, step=.18), "F": dict(habit=.04, push=4.0, step=.18, m=4), "G": dict(habit=.04, push=4.0, step=.18, m=0, alone=1)}
USELESS = {"G": 0, "A": 2, "B": 2, "F": 5}


def first(acts, met):
    return next((i + 1 for i in range(len(acts) - 5) if all(met[i:i + 6]) and np.mean(acts[i:i + 6]) <= 4.5), None)


def sketched(cell, needs):
    """Acts a need by life (80 lives), and the need from which each holds the order."""
    told = [sketch.life(s, needs=needs, beta=12.8, **SETTINGS[cell])[1] for s in range(SKETCHED)]
    return np.array([[n for _, n in per] for per in told], float), [first([n for _, n in per], [ok for ok, _ in per]) for per in told]


def blocks(acts):
    means = np.array([acts[:, i:i + BLOCK].mean(1) for i in range(0, acts.shape[1], BLOCK)]).T
    return np.arange(0, acts.shape[1], BLOCK) + (BLOCK + 1) / 2, means.mean(0), means.std(0, ddof=1) / len(means) ** .5


def main(out, args):
    cells = {}
    for arg in args:
        name, rest = arg.split("=", 1)
        files, condition = rest.rsplit(":", 1)
        rows = [r for f in files.split(",") for r in json.loads(Path(f).read_text(encoding="utf8"))["rows"][condition]]
        cells[name] = np.array([[e[3] for e in sorted((e for e in r["trace"] if e[0] == "acts"), key=lambda e: int(e[1]))] for r in rows], float), [life(r)["six"] for r in rows], [life(r)["use"] for r in rows]
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
    fig, (left, right, last) = plt.subplots(1, 3, figsize=(13.6, 4.3), width_ratios=(1.3, 1, 1))
    theory = {name: sketched(name, acts.shape[1]) for name, (acts, *_) in cells.items()}
    for name, color in (("B", ALL), ("A", FOUND)):
        at, mean, _ = blocks(theory[name][0])
        left.plot(at, mean, color=color, linewidth=1.8, alpha=.75, zorder=2)
        at, mean, error = blocks(cells[name][0])
        left.errorbar(at, mean, error, fmt="o", markersize=6.5, color=color, markeredgecolor="white", markeredgewidth=.8, linewidth=1.3, zorder=3)
    left.set_yscale("log")
    left.set(xlim=(0, 98), ylim=(3.6, 52), yticks=[4, 6, 10, 20, 40], xticks=range(0, 97, 24), xlabel="need", ylabel="acts a need (four at the best)")
    left.set_yticklabels([4, 6, 10, 20, 40])
    left.text(62, 13, "every sense heard", color=INK)
    left.text(26, 4.75, "only the senses its acts need", color=INK)
    left.set_title("Two useless senses", loc="left", fontsize=10.5, color=INK)
    found = [n for n in ("G", "A", "F") if n in cells]
    right.plot([USELESS[n] for n in found], [np.mean([a for a in theory[n][1] if a]) for n in found], color=FOUND, linewidth=1.8, alpha=.75, zorder=2)
    top = 96
    for name in [n for n in ("B", *found) if n in cells]:
        color, at = ALL if name == "B" else FOUND, cells[name][1]
        x, held = USELESS[name] + (.3 if name == "B" else 0), [a for a in at if a]
        right.scatter(x + np.linspace(-.09, .09, len(held)) if len(held) > 1 else [x] * len(held), held, s=14, color=color, alpha=.4, linewidth=0, zorder=2)
        if held:
            right.errorbar([x], [np.mean(held)], [np.std(held, ddof=1) / len(held) ** .5 if len(held) > 1 else 0], fmt="o", markersize=8, color=color, markeredgecolor="white", markeredgewidth=1, linewidth=1.6, zorder=4)
        if len(held) < len(at):
            right.scatter([x], [top + 4], marker="^", s=48, facecolor="white", edgecolor=color, zorder=3, clip_on=False)
            right.annotate(f"{len(at) - len(held)} of {len(at)} never", (x, top + 4), xytext=(8 if name != "A" else -8, -3), textcoords="offset points",
                           ha="left" if name != "A" else "right", fontsize=8.5, color=SOFT)
        print(name, len(at), "lives, six in a row from", at, "the sketch", round(float(np.mean([a for a in theory[name][1] if a])), 1))
    right.set(xlim=(-.5, 5.5), ylim=(0, 104), xticks=[0, 2, 5], yticks=range(0, 97, 24), xlabel="senses that change nothing", ylabel="need from which the order is held")
    right.set_title("The time to learn", loc="left", fontsize=10.5, color=INK)
    values = {0: 1, 1: 3, 2: 6, 3: 12, 4: 24, 5: 48}                    # which of three things, then sides of two values each
    last.plot(list(values), [4 * v for v in values.values()], color=ALL, linewidth=1.8, alpha=.75, zorder=2)
    last.plot([0, 5], [4, 4], color=FOUND, linewidth=1.8, alpha=.75, zorder=2)
    for name in [n for n in ("B", *found) if n in cells]:
        color, use = ALL if name == "B" else FOUND, cells[name][2]
        last.scatter(USELESS[name] + np.linspace(-.12, .12, len(use)) if len(use) > 1 else [USELESS[name]], use, s=14, color=color, alpha=.4, linewidth=0, zorder=2)
        last.errorbar([USELESS[name]], [np.mean(use)], [np.std(use, ddof=1) / len(use) ** .5 if len(use) > 1 else 0], fmt="o", markersize=8, color=color, markeredgecolor="white", markeredgewidth=1, linewidth=1.6, zorder=4)
        print(name, "units in use", use)
    last.set_yscale("log")
    last.set(xlim=(-.5, 5.5), ylim=(2.8, 260), xticks=[0, 2, 5], yticks=[4, 8, 24, 48, 192], xlabel="senses that change nothing", ylabel="units in use at the end")
    last.set_yticklabels([4, 8, 24, 48, 192])
    last.set_title("The cells the order takes", loc="left", fontsize=10.5, color=INK)
    last.text(2.15, 62, "every sense heard", color=INK, ha="right")
    last.text(5.4, 4.6, "only the senses its acts need", color=INK, ha="right")
    for ax in (left, right, last):
        ax.minorticks_off()
        ax.grid(axis="y", color="#dddddd", linewidth=.7)
        ax.set_axisbelow(True)
    left.errorbar([], [], [], fmt="o", color=SOFT, markersize=6.5, label="the network (12 lives)" if len(cells["A"][1]) == 12 else f"the network ({len(cells['A'][1])} lives)")
    left.plot([], [], color=SOFT, linewidth=1.8, label="the sketch")
    left.legend(loc="upper right", frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
