"""What the signals fire round each reward, in one life with its spikes.

    python at_reward.py CONDITION SEED END_MS [--gpu]

By 50 ms, from 300 ms before a reward to 1200 ms after it: the reward, `better`, `worse`, the situations held, the worth and its two copies (Hz); then the spikes a cell of `better` and `worse` in all, and what the store was worth as each reward came
(mV, from the rate of `worth`, by the rates that given worths make on the signal alone: `results/s13_signal_reward.txt`)."""
import re
import sys
from pathlib import Path

import numpy as np

from proto.lif.lang.viewer.rates import run_one

if __name__ == "__main__":
    condition, seed, end = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    bench, *_ = run_one(str(Path(__file__).parent / "1_bench"), condition, seed, "--gpu" in sys.argv, end, [], {})
    edges = np.arange(0, end + 1, 10)
    rate = lambda n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] * 100
    names = ("reward", "better", "worse", "worth", "now", "lately")
    rates = {n: rate(n) for n in names}
    rates["sights"] = sum(rate(n) for n in bench.sizes if re.fullmatch(r"sight_\d+", n))
    on = rates["reward"] > 30
    starts = [t for t in range(30, len(on) - 130) if on[t] and not on[t - 30:t].any()]
    print(f"{condition}, seed {seed}: {len(starts)} rewards, at " + " ".join(f"{t / 100:.0f}" for t in starts) + " s")
    print("   from the reward (ms) " + " ".join(f"{i * 10:4d}" for i in range(-30, 120, 5)))
    for n, x in rates.items():
        print(f"   {n:8s} (Hz)        " + " ".join(f"{np.mean([x[t + i:t + i + 5].mean() for t in starts]):4.0f}" for i in range(-30, 120, 5)))
    for n in ("better", "worse"):
        v = [rates[n][t - 5:t + 120].sum() / 100 for t in starts]
        print(f"   {n}: {np.mean(v):.1f} spikes a cell a reward (" + " ".join(f"{x:.1f}" for x in v) + ")")
    before = [rates["worth"][t - 30:t - 5].mean() for t in starts]
    print("   the store's worth at each reward: " + " ".join(f"{np.interp(x, [37, 69, 93, 119, 148, 183], [0.7, 1.5, 2.2, 3, 4, 5.5]):.1f}" for x in before) + " mV")
