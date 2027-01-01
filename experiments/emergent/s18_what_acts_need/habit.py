"""Where S07's habit comes from: with nothing learned, the act just made is made again more often than chance has it.

`push_alone` makes one choice after another between wants fed alike. This reads how often a choice is the one before it,
by the time from the end of a race (its winner fires until the act is over) to the start of the next; what a want fed a
little more than the others wins; and from both, what the last race leaves in the choice, in millivolts, and how fast it
fades.

    python experiments/emergent/s18_what_acts_need/habit.py [results/s18_habit.json]

The file holds a run a line: its rest (REST, ms), its condition, what `back` was fed more than the others (RIVAL, mV),
the winner's excitation of itself (GO_SELF, 2 in the circuit), its seed, and the choices in order.
`python habit.py --gather OUT.json RUN.json:REST:RIVAL:GO_SELF ...` makes it from saved runs."""
import json
import sys
from pathlib import Path

import numpy as np

AFTER_A_RACE = 120          # ms from the end of a race to the start of REST (the protocol's two waits of 60)
WAITS = 100                 # ms later the race begins where the choice waits for what the push comes from
BACK = 2
SELF = 2                    # GO_SELF as the circuit has it


def gather(out, runs):
    rows = []
    for run in runs:
        path, rest, rival, self_ = run.rsplit(":", 3)
        for condition, lives in json.loads(Path(path).read_text())["rows"].items():
            rows += [{"rest": int(rest), "condition": condition, "rival": float(rival), "self": float(self_),
                      "seed": life["seed"],
                      "choices": [e[3] for e in life["trace"] if e[0] == "choice"]} for life in lives]
    rows.sort(key=lambda r: (-r["self"], r["rival"], r["condition"], r["rest"], r["seed"]))
    Path(out).write_text("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n")


def told(k, n):
    return f"{k:3d} of {n:3d} = {k / n:.3f} ± {(k * (n - k) / n ** 3) ** .5:.3f}"


def won(lead):
    """How often one want of four wins, `lead` ahead of the three others in units of the choice's own noise."""
    return 1 / (1 + 3 * np.exp(-lead))


def missed(k, n, p):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return -(k * np.log(p) + (n - k) * np.log(1 - p))


def main(path):
    rows = json.loads(Path(path).read_text())
    again, ahead, lesion = {}, {}, []
    for r in rows:
        w = r["choices"]
        if r["self"] != SELF:
            lesion.append((AFTER_A_RACE + r["rest"], r["self"], w))
        elif r["rival"]:
            k, n = ahead.get(r["rival"], (0, 0))
            ahead[r["rival"]] = (k + sum(v == BACK for v in w), n + len(w))
        else:
            key = (AFTER_A_RACE + r["rest"] + WAITS * ("patient" in r["condition"]), r["condition"])
            k, n, seeds = again.get(key, (0, 0, 0))
            again[key] = (k + sum(a == b for a, b in zip(w, w[1:])), n + len(w) - 1, seeds + 1)
    print("How often a choice is the one before it (chance: 0.25), by the time from the end of a race to the next one")
    for (ms, condition), (k, n, seeds) in sorted(again.items()):
        print(f"  {ms} ms  {condition:13s} {told(k, n)}   ({seeds} seeds)")
    for ms, mv, w in lesion:
        made = [v for v in w if v is not None]
        print(f"  {ms} ms  the winner's excitation of itself at {mv:g} for {SELF}: {len(made)} choices made of {len(w)}"
              + (f"; {told(sum(a == b for a, b in zip(w, w[1:])), len(w) - 1)}" if made else ""))
    print("How often `back` wins, fed a little more than the three others")
    for mv, (k, n) in sorted(ahead.items()):
        print(f"  {mv} mV  {told(k, n)}")
    sharp = np.linspace(4, 30, 521)
    off = sum(missed(k, n, won(sharp * mv)) for mv, (k, n) in ahead.items())
    a_mv = sharp[off.argmin()]
    near = sharp[off < off.min() + .5]
    print(f"  so a millivolt is worth {a_mv:.1f} ({near.min():.1f} to {near.max():.1f}) in units of the choice's noise")
    left, fades = np.linspace(.3, 4, 371)[:, None], np.linspace(40, 300, 521)[None, :]
    off = sum(missed(k, n, won(left * np.exp(-(ms - 560) / fades))) for (ms, _), (k, n, _) in again.items())
    i, j = np.unravel_index(off.argmin(), off.shape)
    near = fades[0][off.min(0) < off.min() + .5]
    print(f"What the last race leaves: {left[i, 0] / a_mv:.2f} mV at 560 ms, fading in {fades[0, j]:.0f} ms "
          f"({near.min():.0f} to {near.max():.0f}; the winner's excitation of itself fades in 100)")
    print("  which gives " + ", ".join(f"{won(left[i, 0] * np.exp(-(ms - 560) / fades[0, j])):.2f} at {ms}"
                                       for ms, _ in sorted(again)))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--gather"]:
        gather(sys.argv[2], sys.argv[3:])
    else:
        main(sys.argv[1] if len(sys.argv) > 1 else "results/s18_habit.json")
