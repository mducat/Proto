"""S18's figure, from the rows the repository keeps: python figure.py [OUT.png] [--heard ROWS.json ...]
a: acts a need along the life, the mean of six needs in a row, a line per condition, beside the world that has no useless sense (dotted: four acts, the least; an unmet need counts the acts made before it was given up);
b: which senses are heard along the life: for each sense a strip per life, as dark as the acts that still ask for it are many (none: white)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/experiments/emergent/s18_what_acts_need.png"
KEPT = {"as written": (["s13_1_two_senses_192a_gpu.json", "s13_1_two_senses_192b_gpu.json"], "recruited", "every sense heard (S13", "#111111", "-"),
        "step": (["s17_2_recruited_fee_gpu.json"], "recruited fee", "the same, a fruitless act costs a step (S17", "#d9541e", "--"),
        "plain": (["s13_1_report_recruited_gpu.json"], "recruited", "a world with no useless sense (S13", "#7a7a7a", "-.")}
SENSES = ("at the thing", "at the store", "thing in hand", "which thing\nis wanted", "side of\nthe light")
NEEDS, RUN = 96, 6


def lives(files, condition):
    out = {}
    for f in files:
        f = Path(f) if Path(f).exists() else ROOT / "results" / f
        out |= {r["seed"]: r for r in json.loads(f.read_text(encoding="utf8"))["rows"].get(condition, [])}
    return [out[s] for s in sorted(out)]


def acts(rows):
    v = np.array([[float(x[3]) for x in r["trace"] if x[0] == "acts"][:NEEDS] for r in rows])
    return np.array([np.convolve(x, np.ones(RUN) / RUN, "valid") for x in v])


def main(out, heard):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666", "xtick.color": "#666", "ytick.color": "#666"})
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.3), width_ratios=[1.25, 1])
    mine = lives(heard, "heard")
    for rows, name, color, line in [(lives(f, c), n, col, ln) for f, c, n, col, ln in KEPT.values()] + [(mine, "only the senses its acts need (S18", "#1757ac", "-")]:
        if not rows:
            continue
        v = acts(rows)
        mean, err, x = v.mean(0), v.std(0, ddof=1) / len(v) ** .5, np.arange(RUN, RUN + v.shape[1])
        a.fill_between(x, mean - err, mean + err, color=color, alpha=.16, linewidth=0)
        a.plot(x, mean, line, color=color, linewidth=1.4 if line == "-." else 2, label=f"{name}, {len(v)} lives)")
    a.axhline(4, color="#999", linewidth=.8, linestyle=":")
    a.set(title="a. Acts it takes to meet a need", xlabel=f"need, in the order of the life (mean of the last {RUN})", ylabel="acts", ylim=(0, 56), yticks=[0, 4, 10, 20, 30, 40], xlim=(RUN, NEEDS), xticks=[RUN] + list(range(24, NEEDS + 1, 24)))
    a.grid(axis="y", color="#ddd", linewidth=.7)
    a.set_axisbelow(True)
    asked = np.full((5 * len(mine) + 4, NEEDS), np.nan)                      # a strip per life, a blank one between two senses
    for i, r in enumerate(mine):
        for kind, label, _, mv, *_ in r["trace"]:
            if kind.startswith("hears") and 1 <= int(label) <= NEEDS:
                q, at = int(kind.split()[2]), (int(kind.split()[2]) * (len(mine) + 1) + i, int(label) - 1)
                asked[at] = np.nan_to_num(asked[at]) + (mv > 3)
    edges = np.r_[np.arange(0, 25), np.arange(28, NEEDS + 1, 4)]              # drawn need by need to 24, then every four
    wide = asked[:, np.r_[np.arange(0, 24), np.arange(27, NEEDS, 4)]]
    blues = ListedColormap(["#ffffff", "#c9d9ee", "#8fb1dc", "#4c80c2", "#1757ac"])
    b.pcolormesh(np.arange(wide.shape[1] + 1), np.arange(wide.shape[0] + 1), np.ma.masked_invalid(wide), cmap=blues, vmin=-.5, vmax=4.5, edgecolor="white", linewidth=.25)
    b.invert_yaxis()
    b.axvline(24, color="#999", linewidth=.8, linestyle=":")
    b.set(title="b. The acts that still ask for each sense", xlabel="need (a column each up to 24, then one for four)", yticks=[q * (len(mine) + 1) + len(mine) / 2 for q in range(5)], xticks=[int(np.flatnonzero(edges == n)[0]) for n in (4, 12, 24, 48, 72, 96)])
    b.set_xticklabels([4, 12, 24, 48, 72, 96])
    b.set_yticklabels(SENSES, color="#222")
    b.tick_params(axis="y", length=0)
    b.spines["left"].set_visible(False)
    for ax in (a, b):
        ax.title.set(fontweight="bold", fontsize=11)
    a.legend(frameon=False, fontsize=9.5, loc="upper right", handlelength=3)
    keys = [plt.Rectangle((0, 0), 1, 1, facecolor=blues(n), edgecolor="#999", linewidth=.5) for n in range(5)]
    b.legend(keys, ["none: not heard", "1 act", "2", "3", "4"], frameon=False, fontsize=9, ncols=5, loc="upper center", bbox_to_anchor=(.45, -.16), handlelength=1, columnspacing=1, handletextpad=.5)
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    print(out, len(mine), "lives")


if __name__ == "__main__":
    args = sys.argv[1:]
    heard = args[args.index("--heard") + 1:] if "--heard" in args else [str(f) for f in sorted((ROOT / "results").glob("s18_1_heard*_gpu.json"))]
    first = args[:args.index("--heard")] if "--heard" in args else args
    main(Path(first[0]) if first else OUT, heard)
