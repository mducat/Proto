"""Experiment L08: states with no input, on the competitive core (as experiment 03).

Six unrelated assemblies, no stimuli and no training, for 4000 ms. Arousal is a uniform background
drive to every excitatory neuron (`LIFConfig.arousal`), like a neuromodulatory tone, with no onset
transient. Noise is the membrane noise. A state is a single assembly active above 20 Hz for at least
20 ms; one that comes back within 30 ms is counted once, since a held state's rate can dip briefly.

A. By arousal and noise: states, how many of the six they reach, immediate repeats, share of time
   held, and how cyclic the order is (share of states that repeat the state a fixed number of places
   back, for the best period from 2 to 6).
B. Controls at arousal 14 mV and noise 4 mV: no adaptation, no shared inhibition.

The grid was explored on one network of 8 replicas (seed 0); results use 4 networks (seeds 1000 to
1003) of 5 replicas. Functional markers only (§9.3, §9.4).

Run from the project root:  python experiments/lif/01_core/l08_lif_spontaneous.py
"""

from dataclasses import replace

import numpy as np

from l05_lif_saturation import REPLICAS, SEEDS, pooled
from proto.lif import LIFConfig, LIFCore, competitive_config

DURATION = 4000
START = 200  # ms left out at the start


def merged(states, gap: float = 30.0) -> list[tuple[int, float, float]]:
    """Single-assembly states, with an assembly that comes back within `gap` ms counted once."""
    out: list[tuple[int, float, float]] = []
    for s in states:
        if len(s.concepts) != 1:
            continue
        if out and out[-1][0] == s.concepts[0] and s.onset - out[-1][2] < gap:
            out[-1] = (out[-1][0], out[-1][1], s.offset)
        else:
            out.append((s.concepts[0], s.onset, s.offset))
    return out


def cyclic(sequence: list[int]) -> float:
    """Best share, over periods 2 to 6, of states equal to the state that many places back."""
    shares = [np.mean([a == b for a, b in zip(sequence[p:], sequence)]) for p in range(2, 7) if len(sequence) > p + 2]
    return max(shares) if shares else np.nan


def stream_batch(config: LIFConfig, replicas: int, seed: int) -> list[tuple]:
    core = LIFCore(replace(config, concepts=6), seed, replicas)
    core.run(DURATION)
    rows = []
    for r in range(replicas):
        states = merged(core.states(START, core.t, r))
        sequence = [k for k, _, _ in states]
        _, rates = core.rates(START, core.t, r)
        both = ((rates >= config.active_rate).sum(0) >= 2).mean()
        rows.append((len(sequence), len(set(sequence)),
                     np.mean([a == b for a, b in zip(sequence, sequence[1:])]) if len(sequence) > 1 else np.nan,
                     sum(b - a for _, a, b in states) / (DURATION - START), cyclic(sequence), both,
                     "".join("ABCDEF"[k] for k in sequence)))
    return rows


def line(rows: list[tuple]) -> str:
    m = np.nanmean(np.array([r[:6] for r in rows], dtype=float), axis=0)
    return (f"{m[0]:6.1f} {m[1]:9.1f} {m[2]:8.2f} {m[3]:6.2f} {m[4]:7.2f} {m[5]:11.2f}   "
            f"{rows[0][6][:14]}")


def main() -> None:
    base = competitive_config()
    print(f"{len(SEEDS) * REPLICAS} agents per condition ({len(SEEDS)} networks of {REPLICAS} replicas), "
          f"{DURATION} ms with no input.\n")
    header = "  states  concepts  repeats   held  cyclic  two active   example"
    print("A. By arousal and noise (mV)")
    print("  arousal noise " + header)
    for arousal in (0.0, 4.0, 8.0, 14.0, 19.0):
        for noise in (2.0, 4.0, 8.0):
            rows = pooled(stream_batch, replace(base, arousal=arousal, noise=noise))
            print(f"  {arousal:7.0f} {noise:5.0f} {line(rows)}", flush=True)

    print("\nB. Controls at arousal 14 and noise 4")
    print("  condition               " + header)
    for name, c in (("intact", replace(base, arousal=14.0)),
                    ("no adaptation", replace(base, arousal=14.0, adaptation=0.0)),
                    ("no shared inhibition", replace(base, arousal=14.0, w_inh_exc=0.0))):
        print(f"  {name:<22}  {line(pooled(stream_batch, c))}", flush=True)


if __name__ == "__main__":
    main()
