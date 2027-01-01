"""S19 in one figure: python figure.py OUT.png ROWS.json [...]   (the conditions `again`, `deaf` and `every sense`, whichever the files hold, those of the repaired circuit, `sure`, under the same names: not both in one figure; the change after the 48th need)
Left, acts a need along the life, means of six needs with their standard error over the lives; lines, the sketch (40 lives), in which nothing comes from these lives. A need given up counts the acts made for it.
Right, which senses the lives of `again` hear, need by need: a strip a life."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sketch  # noqa: E402
from bars import life  # noqa: E402

INK, SOFT = "#222222", "#666666"
CELLS = {"every sense": ("every sense heard for good", "#8a6d3b", dict(heard="all")), "deaf": ("a sense given up is given up for good (S18)", "#c4500f", {}), "again": ("an act that fails unforeseen listens again", "#1757ac", dict(give=9.0))}
SENSES = ("at the thing", "at the store", "thing in hand", "which thing\nis wanted", "the light")
BLOCK, TURN, SKETCHED = 6, 48, 40


def blocks(acts):
    means = np.array([acts[:, i:i + BLOCK].mean(1) for i in range(0, acts.shape[1], BLOCK)]).T
    return np.arange(0, acts.shape[1], BLOCK) + (BLOCK + 1) / 2, means.mean(0), means.std(0, ddof=1) / len(means) ** .5


def main(out, files):
    cells = {}
    for f in files:
        for name, rows in json.loads(Path(f).read_text(encoding="utf8"))["rows"].items():
            cells.setdefault(name.removesuffix(" sure"), {}).update({r["seed"]: life(r, TURN) for r in rows})
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT})
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.4, 4.4), width_ratios=(1.2, 1))
    for name, (label, color, how) in CELLS.items():
        if name not in cells:
            continue
        lives = [cells[name][s] for s in sorted(cells[name])]
        needs = len(lives[0]["acts"])
        told = np.array([[p[1] for p in sketch.life(s, turn=TURN, needs=needs, **how)[1]] for s in range(SKETCHED)], float)
        at, mean, _ = blocks(told)
        for part in (at < TURN, at > TURN):
            a.plot(at[part], mean[part], color=color, linewidth=1.8, alpha=.7, zorder=2)
        at, mean, error = blocks(np.array([lf["acts"] for lf in lives], float))
        a.errorbar(at, mean, error, fmt="o", markersize=6.5, color=color, markeredgecolor="white", markeredgewidth=.8, linewidth=1.3, zorder=3, label=f"{label}, {len(lives)} lives")
    a.set_yscale("log")
    a.plot([0, TURN], [4, 4], color="#999999", linewidth=1, linestyle=":")
    a.plot([TURN, 2 * TURN], [5, 5], color="#999999", linewidth=1, linestyle=":")
    a.set(xlim=(0, 98), ylim=(3.6, 260), yticks=[4, 6, 10, 20, 40], xticks=range(0, 97, 24), xlabel="need", ylabel="acts a need (dotted: the fewest there can be)")
    a.set_yticklabels([4, 6, 10, 20, 40])
    a.axvline(TURN + .5, ymax=.76, color=SOFT, linewidth=1)
    a.text(TURN - .8, 58, "from here on the store opens\nwith the light on the left only", fontsize=8.5, color=INK, va="center", ha="right")
    a.legend(loc="upper left", frameon=False, fontsize=8.8, handletextpad=.3, borderaxespad=.2)
    a.set_title("Acts it takes to meet a need", loc="left", fontsize=10.5, color=INK)
    lives = [cells["again"][s] for s in sorted(cells["again"])]
    n, needs = len(lives), len(lives[0]["acts"])
    heard = np.full((5 * (n + 1) - 1, needs), np.nan)
    for i, lf in enumerate(lives):
        for need, senses in enumerate(lf["hears"]):
            for q in range(5):
                heard[q * (n + 1) + i, need] = q in senses
    b.pcolormesh(np.arange(needs + 1) + .5, np.arange(heard.shape[0] + 1), np.ma.masked_invalid(heard), cmap=ListedColormap(["#eef1f5", "#1757ac"]), vmin=0, vmax=1, edgecolor="white", linewidth=.2)
    b.invert_yaxis()
    b.axvline(TURN + .5, color=SOFT, linewidth=1)
    b.set(xlabel="need", xticks=[1, 24, 48, 72, 96], yticks=[q * (n + 1) + n / 2 for q in range(5)])
    b.set_yticklabels(SENSES, color=INK)
    b.tick_params(axis="y", length=0)
    b.spines["left"].set_visible(False)
    b.set_title("The senses it hears (blue), a strip a life", loc="left", fontsize=10.5, color=INK)
    for ax in (a, b):
        ax.minorticks_off()
        ax.set_axisbelow(True)
    a.grid(axis="y", color="#dddddd", linewidth=.7)
    fig.tight_layout()
    fig.savefig(out, dpi=180)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
