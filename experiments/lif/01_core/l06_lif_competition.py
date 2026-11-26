"""Experiment L06: saturating assemblies that compete again.

L05's saturating core holds states at low rates, but two assemblies driven together both stay on: with
an open share of 0.6 per spike, recurrence is nearly saturated by about 12 Hz, so a losing assembly gets
almost as much recurrent input as the winner and inhibition can't separate them. Selection, the first
property of the workspace (experiments 01 and L01), was lost. Here each spike opens a smaller share
(0.15) of a higher ceiling (200 mV), so that recurrent input still grows with rate where states live,
with stronger shared inhibition (1.8 mV) and adaptation (7 mV) to keep states short
(`competitive_config`).

A. Selection: two equal inputs of 25 mV for 300 ms. Share of active time with both active, winner and
   loser rates. Against L05's core and the L01 core, and without shared inhibition.
B. Holding after a 30 ms cue, end cells, and takeover by a new input (as in L05).
C. Chains: A B C D E with pauses of 0 to 200 ms, against L05's core.
D. Specificity after 20 trials with 50 ms pauses.

Parameters were picked on one network of 8 replicas (seed 0); results use 4 networks (seeds 1000 to
1003) of 5 replicas. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l06_lif_competition.py
"""

from collections import Counter
from dataclasses import replace

import numpy as np

from l05_lif_saturation import CHECKPOINTS, REPLICAS, SEEDS, chain_batch, holding_batch, pooled, takeover_batch
from proto.lif import LIFConfig, LIFCore, Stimulus, competitive_config, saturating_config


def selection_batch(config: LIFConfig, replicas: int, seed: int) -> list[tuple[float, float, float]]:
    """Per replica: share of active bins with both assemblies active, and mean winner and loser rates."""
    core = LIFCore(replace(config, concepts=2), seed, replicas)
    core.run(100)
    core.run(300, (Stimulus(0, 25.0), Stimulus(1, 25.0)))
    rows = []
    for r in range(replicas):
        _, rates = core.rates(150, 400, r)
        active = rates >= config.active_rate
        rows.append(((active.sum(0) == 2).sum() / max(1, active.any(0).sum()), rates.max(0).mean(), rates.min(0).mean()))
    return rows


def main() -> None:
    new, old = competitive_config(), saturating_config()
    print(f"{len(SEEDS) * REPLICAS} agents per condition ({len(SEEDS)} networks of {REPLICAS} replicas).\n")

    print("A. Two equal inputs (25 mV): share of active time with both active, winner and loser (Hz)")
    for name, c in (("competitive", new), ("L05 core", old), ("L01 core", LIFConfig()),
                    ("competitive, no shared inhibition", replace(new, w_inh_exc=0.0))):
        m = np.mean(pooled(selection_batch, c), axis=0)
        print(f"  {name:<34} both {m[0]:.2f}   winner {m[1]:4.0f}   loser {m[2]:4.0f}", flush=True)

    print("\nB. After a 30 ms cue, and takeover by a new input (share, delay)")
    print("  core            first 30 ms (Hz)   holding (Hz)   held (ms)   ends during   ends after   "
          "B after A's input   B while A holds")
    for name, c in (("competitive", new), ("L05 core", old)):
        m = np.nanmean(np.vstack(pooled(holding_batch, c)), axis=0)
        cells = []
        for held in (False, True):
            rows = pooled(takeover_batch, c, held)
            share = np.mean([r[0] for r in rows])
            cells.append(f"{share:.2f} ({np.nanmean([r[1] for r in rows]) if share else float('nan'):3.0f} ms)")
        print(f"  {name:<14} {m[0]:16.0f}   {m[1]:12.0f}   {m[2]:9.0f}   {m[3]:11.1f}   {m[4]:10.1f}   "
              f"{cells[0]:>17}   {cells[1]:>15}", flush=True)

    print("\nC. Share of cues on A giving exactly A B C D E, by trials, and links after 20 trials (mV)")
    print("  core          pause " + "".join(f"{t:>7}" for t in CHECKPOINTS) + "     A>B   B>A   A>C   E>A")
    results = {}
    for name, c in (("competitive", new), ("L05 core", old)):
        for gap in (0, 25, 50, 100, 200):
            rows = results[name, gap] = pooled(chain_batch, c, gap, CHECKPOINTS)
            shares = [np.mean([r[t] == "ABCDE" for r in rows]) for t in CHECKPOINTS]
            links = np.mean([r["links"] for r in rows], axis=0)
            print(f"  {name:<12} {gap:5d} " + "".join(f"{s:7.2f}" for s in shares)
                  + "   " + "  ".join(f"{v:.2f}" for v in links), flush=True)

    print("\nD. What each cue gives after 20 trials (most common sequences, out of 20)")
    for gap in (50, 0):
        print(f"  competitive, {gap} ms pauses")
        for key, label in ((20, "A"), ("C", "C"), ("E", "E"), ("F", "F")):
            common = Counter(r[key] or "-" for r in results["competitive", gap]).most_common(3)
            print(f"    cue {label}: " + ", ".join(f"{s[:12]} {n}" for s, n in common))


if __name__ == "__main__":
    main()
