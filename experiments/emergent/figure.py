"""python experiments/emergent/figure.py: the figure of docs/synthesis_emergent.md. Means and standard errors over 12 report
seeds, copied from the tables of S03, S04 and S05 (docs/experiments/emergent/), which name the files they come from."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[2] / "docs" / "experiments" / "emergent" / "synthesis_emergent.png"
INK, SOFT, RULE = "#191919", "#666666", "#dddddd"
# name, (wired), (learned), (lesion), what the lesion is
ROWS = [
    ("Facts recalled and chained\n(S03, L68's questions)", (.977, .023), (.924, .022), (.053, .018), "no excitability rule"),
    ("Order of two operations\n(S04, L69's test)", (.975, .013), (.900, .044), (.59, .05), "weights frozen"),
    ("Plan, goal 1 or 2 steps away\n(S05, L67's questions)", (.88, .07), (.96, .04), (.29, .10), "no wave"),
    ("Plan, goal 3 to 5 steps away\n(S05, L67's questions)", (.88, .07), (.50, .09), (.12, .09), "no wave"),
]
STYLE = [("wired", INK, "s", -.2), ("learned", "#1757ac", "o", 0), ("learned, without its mechanism", "#f47230", "D", .2)]

fig, ax = plt.subplots(figsize=(8.2, 4.1), dpi=200)
for i, row in enumerate(ROWS):
    for (label, color, marker, dy), (mean, err) in zip(STYLE, row[1:4]):
        ax.errorbar(mean, i + dy, xerr=err, color=color, marker=marker, markersize=7, elinewidth=1.4, capsize=2.5, linestyle="",
                    markeredgecolor="white", markeredgewidth=.8, label=label if i == 0 else None)
    ax.annotate(row[4], (row[3][0] + row[3][1], i + .2), xytext=(7, 0), textcoords="offset points", va="center", fontsize=8, color=SOFT)
    if i:
        ax.axhline(i - .5, color=RULE, linewidth=.8)
ax.set_yticks(range(len(ROWS)), [r[0] for r in ROWS], fontsize=9, color=INK)
ax.set_ylim(len(ROWS) - .5, -.5)
ax.set_xlim(0, 1.02)
ax.set_xlabel("Share of questions right (mean ± standard error, 12 seeds)", fontsize=9, color=SOFT)
ax.tick_params(length=0, labelsize=9)
ax.grid(axis="x", color=RULE, linewidth=.6)
ax.set_axisbelow(True)
for side in ("top", "right", "left"):
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color(RULE)
fig.legend(loc="upper center", ncols=3, frameon=False, fontsize=9)
fig.tight_layout(rect=(0, 0, 1, .94))
fig.savefig(OUT)
print("wrote", OUT)
