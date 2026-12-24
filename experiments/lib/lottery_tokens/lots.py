"""Writes lots.npz: the sets of cells a lottery gives to assemblies, area by area (`drawn`: each set at random among all the
cells, used or not; `dealt`: packs of cells shuffled and cut into sets that share none, one pack after the other)."""
from pathlib import Path

import numpy as np

CELLS, LOTS = 800, 60
SIZES = {"shown": 50, "current": 66, "on": 70, "back": 74}    # cells over 50 Hz during a write in S03 (tuning seed 0)

rng = np.random.default_rng(3)
out = {}
for area, n in SIZES.items():
    drawn, dealt = np.zeros((LOTS, CELLS)), np.zeros((LOTS, CELLS))
    for k in range(LOTS):
        drawn[k, rng.choice(CELLS, n, replace=False)] = 1
        if k % (CELLS // n) == 0:
            pack = rng.permutation(CELLS)
        i = k % (CELLS // n)
        dealt[k, pack[i * n:(i + 1) * n]] = 1
    out[f"drawn_{area}"], out[f"dealt_{area}"] = drawn, dealt
np.savez_compressed(Path(__file__).with_name("lots.npz"), **out)
