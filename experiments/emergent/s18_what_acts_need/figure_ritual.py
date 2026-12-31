"""How each need of a life ends, by the side of the light at the store: python figure_ritual.py OUT.png [--known 0] [--from 12] TITLE=ROWS.json[,ROWS.json]:CONDITION ...
A panel a condition, a line a life, a column a need. `use` opened the store: with the light on the side it knew, at once (grey); on that side, but after going back from the other (orange: the ritual); on the other side (blue).
The side it knew is `--known` (0, the left: the one of the coincidence); without it, the side the life's first need was met on. `--from`: a line drawn after that need (the end of the coincidence)."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

ROOT = Path(__file__).resolve().parents[3]
LOST, KNOWN, WAITED, OTHER = 0, 1, 2, 3
SHOWN = {KNOWN: ("the light on the side it knows", "#c6cad1"), WAITED: ("on that side, after going back from the other: the ritual", "#d9541e"), OTHER: ("the light on the other side", "#1757ac"), LOST: ("need not met", "#ffffff")}


def ends(row, known):
    """Each need: how it ended (LOST, KNOWN, WAITED or OTHER)."""
    met, last, turned = {}, {}, {}
    for kind, label, _, got, *_ in row["trace"]:
        if kind == "choice":
            n, act = int(label.split()[0]), got
        elif kind == "pattern" and got is not None and got % 6 == 5:       # at the store, the thing in hand
            side = got // 18 % 2
            if act == 3:
                last[n] = side
            elif act == 2:
                turned.setdefault(n, set()).add(side)
        elif kind == "met":
            met[int(label)] = bool(got)
    if known is None:
        known = next(last[n] for n in sorted(last) if met.get(n))
    return [LOST if not met[n] else OTHER if last[n] != known else WAITED if 1 - known in turned.get(n, ()) else KNOWN for n in sorted(met)]


def main(out, panels, known, since):
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#666", "xtick.color": "#666", "ytick.color": "#666"})
    lives = []
    for title, files, condition in panels:
        rows = {}
        for f in files:
            f = Path(f) if Path(f).exists() else ROOT / "results" / f
            rows |= {r["seed"]: r for r in json.loads(f.read_text(encoding="utf8"))["rows"].get(condition, [])}
        lives.append((title, sorted(rows), np.array([ends(rows[s], known) for s in sorted(rows)])))
        print(title, {s: "".join(".ox#"[c] if c else "-" for c in line) for s, line in zip(sorted(rows), lives[-1][2])})
    fig, axes = plt.subplots(len(lives), 1, figsize=(9.5, .9 + sum(.62 + .2 * len(s) for _, s, _ in lives)), height_ratios=[len(s) for _, s, _ in lives], sharex=True, squeeze=False)
    for ax, (title, seeds, grid) in zip(axes[:, 0], lives):
        ax.pcolormesh(np.arange(grid.shape[1] + 1) + .5, np.arange(len(seeds) + 1) + .5, grid, cmap=ListedColormap([SHOWN[k][1] for k in range(4)]), vmin=-.5, vmax=3.5, edgecolor="white", linewidth=1)
        ax.invert_yaxis()
        ax.set_yticks(range(1, len(seeds) + 1), [str(k) for k in range(1, len(seeds) + 1)], fontsize=8)
        ax.set_ylabel("life")
        ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold")
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
        if since:
            ax.axvline(since + .5, color="#111", linewidth=1.2, linestyle=(0, (4, 2)))
    if since:
        axes[0, 0].annotate("from here the side is drawn by lot", (since + .5, 1), xytext=(5, 4), xycoords=("data", "axes fraction"), textcoords="offset points", fontsize=9, color="#111")
        axes[0, 0].set_title(lives[0][0], loc="left", fontsize=10.5, fontweight="bold", pad=18)
    last = axes[-1, 0]
    last.set_xlabel("need, in the order of the life")
    last.set_xticks([1] + list(range(12, lives[0][2].shape[1] + 1, 12)))
    fig.legend([plt.Rectangle((0, 0), 1, 1, facecolor=SHOWN[k][1], edgecolor="#999", linewidth=.5) for k in (KNOWN, WAITED, OTHER, LOST)], [SHOWN[k][0] for k in (KNOWN, WAITED, OTHER, LOST)],
               loc="lower center", ncols=4, frameon=False, fontsize=8.5, handlelength=1, columnspacing=1.2, handletextpad=.5)
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(out, dpi=200)
    print(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    take = lambda name, other: int(args.pop(args.index(name) + 1)) if name in args else other
    known, since = take("--known", None), take("--from", 0)
    args = [a for a in args if not a.startswith("--")]
    panels = []
    for a in args[1:]:
        title, rest = a.split("=", 1)
        files, condition = rest.rsplit(":", 1)
        panels.append((title, files.split(","), condition))
    main(Path(args[0]), panels, known, since)
