"""How long the order takes to learn, by the number of senses that change nothing: python figure_scaling.py OUT.png N=ROWS.json[,ROWS.json]:CONDITION ...
A point a life (the need from which six in a row are first held), a larger one for their mean with its standard error; conditions with "heard" find which senses to hear, the others hear them all.
An empty triangle on top stands for lives that never held it in their needs. The lines are the sketch's means, its choice as measured (`sketch.py`'s `life` with beta=12.8; rule="none", habit=.13, and rule="agree", push=4, habit=.04; 8 to 80 lives a point)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ALL, FOUND = "#111111", "#1757ac"
SKETCH = {ALL: ((0, 1, 2, 3, 4), (13.2, 39.5, 98, 188, 373)),         # lives of 48, 150, 400, 900 and 1600 needs; 1 of 40 and 4 of 24 never hold it at 2 and 3
          FOUND: ((0, 1, 2, 3, 5, 9), (13.2, 15.4, 16.6, 17.4, 18.3, 19.3))}


def first(row, run=6):
    """The need (from 1) from which six in a row are met in 4.5 acts or fewer on average; None if never."""
    acts, met = ({int(label): got for kind, label, _, got, *_ in row["trace"] if kind == k} for k in ("acts", "met"))
    n = sorted(acts)
    return next((i + 1 for i in range(len(n) - run + 1) if all(met[a] for a in n[i:i + run]) and np.mean([acts[a] for a in n[i:i + run]]) <= 4.5), None)


def main(out, points):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666", "xtick.color": "#666", "ytick.color": "#666"})
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    for color, (x, y) in SKETCH.items():
        ax.plot(x, y, color=color, linewidth=1.2, linestyle=(0, (4, 2)), zorder=1)
    for n, files, condition in points:
        rows = []
        for f in files:
            f = Path(f) if Path(f).exists() else ROOT / "results" / f
            rows += json.loads(f.read_text(encoding="utf8"))["rows"].get(condition, [])
        color, at = FOUND if "heard" in condition else ALL, [first(r) for r in rows]
        held = [a for a in at if a]
        side = -.07 if color == FOUND else .07
        ax.scatter(n + side + np.linspace(-.05, .05, len(held)), held, s=16, color=color, alpha=.35, linewidth=0, zorder=2)
        if held:
            ax.errorbar(n + side, np.mean(held), np.std(held, ddof=1) / len(held) ** .5 if len(held) > 1 else 0, fmt="o", markersize=7, color=color, markeredgecolor="white", markeredgewidth=1, linewidth=1.6, zorder=3)
        if len(held) < len(at):
            ax.scatter([n + side], [600], marker="^", s=46, facecolor="white", edgecolor=color, zorder=3)
            ax.annotate(f"{len(at) - len(held)} of {len(at)} never", (n + side, 600), xytext=(7, -3), textcoords="offset points", fontsize=8.5, color="#444")
        print(n, condition, at, "mean", round(float(np.mean(held)), 1) if held else None)
    ax.set_yscale("log")
    ax.set(xlabel="senses that change nothing", ylabel="need from which the order is held", ylim=(8, 800), yticks=[10, 20, 50, 100, 200, 500], xticks=[0, 1, 2, 3, 5, 9], xlim=(-.4, 9.4))
    ax.set_yticklabels([10, 20, 50, 100, 200, 500])
    ax.minorticks_off()
    ax.grid(axis="y", color="#ddd", linewidth=.7)
    ax.set_axisbelow(True)
    ax.annotate("every sense heard", (3, 188), xytext=(9, -12), textcoords="offset points", color="#222")
    ax.annotate("only the senses its acts need", (9, 19.3), xytext=(0, 9), textcoords="offset points", ha="right", color="#222")
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    print(out)


if __name__ == "__main__":
    args = [a.split("=", 1) for a in sys.argv[2:]]
    main(sys.argv[1], [(int(n), rows.rsplit(":", 1)[0].split(","), rows.rsplit(":", 1)[1]) for n, rows in args])
