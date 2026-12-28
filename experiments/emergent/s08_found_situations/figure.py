"""S08's figure, from the files the report keeps: `python figure.py [OUT.png]`.
a: acts a need against the need's rank, a line per condition (an unmet need counts the acts made before it was given up);
b: the need from which the order holds, life by life, found against written: a line joins a seed's two lives."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/experiments/emergent/s08_found_situations.png"
STYLES = {"recruited": ("situations found", "#1757ac", "-"), "named": ("situations written by hand", "#111111", "-"),
          "unpaid": ("found, no reward ever", "#d9541e", "--"), "drawn": ("units drawn by lot", "#3f8f5b", "-.")}


def main(out):
    lives = {}
    for f in sorted((ROOT / "results").glob("s08_3_agent_report_*_gpu.json")):
        for condition, rows in json.loads(f.read_text(encoding="utf8"))["rows"].items():
            lives.setdefault(condition, {}).update({r["seed"]: r for r in rows})
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666", "xtick.color": "#666", "ytick.color": "#666"})
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.1), width_ratios=[1.75, 1])
    for c in [c for c in STYLES if c in lives]:
        name, color, line = STYLES[c]
        acts = np.array([[float(x[3]) for x in r["trace"] if x[0] == "acts"] for r in lives[c].values()])
        mean, err, x = acts.mean(0), acts.std(0, ddof=1) / len(acts) ** .5, np.arange(1, acts.shape[1] + 1)
        a.fill_between(x, mean - err, mean + err, color=color, alpha=.16, linewidth=0)
        a.plot(x, mean, line, color=color, linewidth=1.4 if c == "named" else 2, label=f"{name} ({len(acts)} lives)")
    a.axhline(4, color="#999", linewidth=.8, linestyle=":")
    a.annotate("4, the least", (24, 4), (24, 1.2), ha="right", fontsize=9, color="#666")
    a.set(title="a. Acts it takes to meet a need", xlabel="need, in the order of the life", ylabel="acts", ylim=(0, None), xlim=(.5, 24.5), xticks=[1, 4, 8, 12, 16, 20, 24])
    after = {c: {s: r["measures"]["after"] for s, r in lives[c].items()} for c in ("named", "recruited")}
    seeds = sorted(set(after["named"]) & set(after["recruited"]))
    for i, s in enumerate(seeds):
        shift = (i - (len(seeds) - 1) / 2) * .012
        b.plot([0 + shift, 1 + shift], [after["named"][s] + shift * 2, after["recruited"][s] + shift * 2], color="#bbb", linewidth=.9, zorder=1)
        for x, c in enumerate(("named", "recruited")):
            b.scatter(x + shift, after[c][s] + shift * 2, s=26, color=STYLES[c][1], edgecolor="white", linewidth=.6, zorder=3)
    for x, c in enumerate(("named", "recruited")):
        v = [after[c][s] for s in seeds]
        side = -1 if x == 0 else 1
        b.errorbar(x + side * .22, np.mean(v), np.std(v, ddof=1) / len(v) ** .5, color=STYLES[c][1], marker="_", markersize=14, linewidth=1.6, capsize=0)
        b.annotate(f"{np.mean(v):.1f}", (x + side * .32, np.mean(v)), ha="right" if x == 0 else "left", va="center", color="#333")
    b.set(title="b. The need from which the order holds", ylabel="need", xticks=[0, 1], xlim=(-.6, 1.6), ylim=(0, 14))
    b.set_xticklabels(["written by hand", "found"], color="#222")
    for ax in (a, b):
        ax.grid(axis="y", color="#ddd", linewidth=.7)
        ax.set_axisbelow(True)
        ax.title.set(fontweight="bold", fontsize=11)
    fig.legend(*a.get_legend_handles_labels(), frameon=False, fontsize=9.5, loc="upper center", ncols=4, handlelength=3)
    fig.tight_layout(rect=(0, 0, 1, .93))
    fig.savefig(out, dpi=200)
    print(out, {c: len(v) for c, v in lives.items()})


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
