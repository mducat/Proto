"""The race that finds a unit for a new situation (`pick = wta(free)`), alone and in numpy: how long until one unit is alone, by their number.

Every free unit gets the same drive, excites itself and pushes one shared brake. The cells are the circuit's (`circuit.MOTIF`), its weights
S18's. `units_alone` is the same part on spikes with what comes before and after; this one is quick enough for many races.

    python race.py 16 32 64 96 160                 as it was written: each unit pushes the brake with 4 mV
    python race.py 96 160 --brake law              4 mV up to 64 units, 4 * 64 / units past them
    python race.py 160 --own 4                     each unit excites itself with 4 mV and not 2
"""
import argparse

import numpy as np

from proto.lif.config import LIFConfig

C = LIFConfig()
DRIVE, SELF, HOLD_DOWN = 3.0, 2.0, 12.0     # mV: from a unit's `free` cells, of a unit on itself (slow), of the brake on every unit
FREE, CELLS, BRAKE = 20, 40, 20             # cells of each
FREE_DRIVE = 480.0                          # mV: what makes the `free` cells fire at their 365 Hz
SEEN = 20.0                                 # ms: the window of a rate
OPEN = 1 + C.mg / 3.57 * np.exp(-0.062 * C.threshold)


def even(rng, units, pre, post):
    """Each target gets inputs from half of the cells, as `WIRING = "even"` draws them."""
    return (np.argsort(np.argsort(rng.random((units, pre, post)), axis=1), axis=1) < pre // 2).astype(np.float32)


def race(units, brake, seed, within, own=SELF):
    """ms until one unit fires over 80 Hz and no other over 12, two windows in a row (None: not within the time), the mean rate of a unit
    from 100 to 400 ms, and how many fire over 80 Hz at the end."""
    rng = np.random.default_rng([seed, units])
    from_free, on_itself = DRIVE * even(rng, units, FREE, CELLS), own * even(rng, units, CELLS, CELLS)
    on_brake, from_brake = brake * even(rng, units, CELLS, BRAKE), HOLD_DOWN * even(rng, units, BRAKE, CELLS)
    free, free_rest = rng.uniform(C.reset, C.threshold, (units, FREE)), np.zeros((units, FREE), int)
    v, rest = C.rest + C.noise * rng.standard_normal((units, CELLS)), np.zeros((units, CELLS), int)
    fast, slow, held = (np.zeros((units, CELLS)) for _ in range(3))
    b, b_rest, b_fast = np.full(BRAKE, C.rest), np.zeros(BRAKE, int), np.zeros(BRAKE)
    step, noise, pause = C.dt / C.tau_m, C.noise * np.sqrt(2 * C.dt / C.tau_m), round(C.refractory / C.dt)
    fade = {t: np.exp(-C.dt / t) for t in (C.tau_ampa, C.tau_nmda, C.tau_inh)}
    count, rates, alone = np.zeros(units), [], 0
    for k in range(1, int(within / C.dt) + 1):
        free += step * (C.rest - free + FREE_DRIVE)
        free[free_rest > 0] = C.reset
        opened = OPEN / (1 + C.mg / 3.57 * np.exp(-0.062 * v))
        v = np.where(rest > 0, v, v + step * (C.rest - v + fast + slow * opened - held) + noise * rng.standard_normal(v.shape))
        b = np.where(b_rest > 0, b, b + step * (C.rest - b + b_fast) + noise * rng.standard_normal(BRAKE))
        free_rest, rest, b_rest = free_rest - 1, rest - 1, b_rest - 1
        fast, slow, held, b_fast = fast * fade[C.tau_ampa], slow * fade[C.tau_nmda], held * fade[C.tau_inh], b_fast * fade[C.tau_ampa]
        (fu, fc), (u, c), (i,) = np.nonzero(free > C.threshold), np.nonzero(v > C.threshold), np.nonzero(b > C.threshold)
        free[fu, fc], v[u, c], b[i] = C.reset, C.reset, C.reset
        free_rest[fu, fc], rest[u, c], b_rest[i] = pause, pause, pause
        np.add.at(fast, fu, from_free[fu, fc])
        np.add.at(slow, u, on_itself[u, c])
        np.add.at(count, u, 1)
        b_fast += on_brake[u, c].sum(0)
        held += from_brake[:, i].sum(1)
        if k % round(SEEN / C.dt) == 0:
            rate = count / CELLS / SEEN * 1000
            rates.append(rate)
            count = np.zeros(units)
            alone = alone + 1 if rate.max() > 80 and (rate > 12).sum() == 1 else 0
            if alone == 2:
                break
    low = np.mean(rates[5:20]) if len(rates) > 5 else np.nan
    return (k * C.dt - SEEN if alone == 2 else None), low, int((rates[-1] > 80).sum())


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("units", type=int, nargs="+")
    ask.add_argument("--brake", default="4", help="mV of each unit on the shared brake, or `law`")
    ask.add_argument("--own", type=float, default=SELF, help="mV of a unit on itself")
    ask.add_argument("--races", type=int, default=12)
    ask.add_argument("--within", type=float, default=2500, help="ms")
    asked = ask.parse_args()
    print(f"{'units':>5} {'brake':>6} {'found':>8} {'ms':>12} {'Hz of a unit':>13} {'two or more on at the end':>26}")
    for units in asked.units:
        brake = 4 * min(1, 64 / units) if asked.brake == "law" else float(asked.brake)
        got = [race(units, brake, seed, asked.within, asked.own) for seed in range(asked.races)]
        times = [t for t, _, _ in got if t is not None]
        took = f"{np.mean(times):.0f} ± {np.std(times, ddof=1) / np.sqrt(len(times)):.0f}" if len(times) > 1 else "-"
        print(f"{units:5} {brake:6.2f} {len(times):3} of {len(got):2} {took:>12} {np.nanmean([r for _, r, _ in got]):13.2f} {sum(n > 1 for _, _, n in got):26}", flush=True)
