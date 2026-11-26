"""Experiment L48: a register held in its synapses and read by pulses (§3, §9.7; roadmap, working memory held by
the synapses).

L47 found the registers' self-excitation the fragile setting of L45's circuit: it holds from −5 % to +10 % of its
value, near the floor where an item stops holding itself by firing. Here a register of four items is held instead
by facilitating synapses (`motifs.pulsed_register`, after Mongillo, Barak and Tsodyks 2008): a write's burst
leaves the item's self-excitation facilitated for about 1.5 s while it falls silent; a pulse to every item, every
400 ms, ignites the item written last and no other, and its burst refreshes its synapses. The register alone, not
yet in L45's circuit.

Each seed writes item A (1.4 s: an item written over another needs about the facilitation's decay), holds it
over 15 pulses (6 s), writes item B over it and holds it over 10 pulses, then skips 3 pulses and gives 3 more:
  facilitating             the register as built: use at rest 0.03, facilitation's decay 1.5 s, recovery 200 ms,
                           its self-excitation 80 mV, pulses of 6.5 mV for 50 ms
  no facilitation          the lesion: the same synapses at the use at rest, depressing only
  self-excitation          L44's register, as in L45's circuit: items held by slow self-excitation of 0.7, the
                           same writes, no pulses
  self-excitation pulsed   the same, given the pulses too
and the margins: the facilitating register's self-excitation and pulses, and the self-excitation register's,
scaled one at a time.

Measures, at each pulse (the 100 ms from its start): the held item *wins* if it fires above 10 Hz and twice as
fast as any other; another item *takes* the register if the reverse holds.
  won A, won B     share of the pulses won while A, then B, is held
  taken            share of the pulses taken by another item, over both
  held A, held B   the held item first over the last two pulses of its hold (above 5 Hz)
  after a gap      the same after the 3 pulses skipped
  between          the held item's rate between pulses (Hz): what holding costs in spikes
Means over the seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/06_memory/l48_lif_pulsed_register.py
L48_SEEDS=tuning runs the tuning seeds (0 to 19) instead of the report seeds (100 to 139); L48_ONLY the
conditions, L48_TRACE prints each seed's trace.
"""

import os

import numpy as np

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS, LIFConfig
from proto.lif.experiment import Experiment
from proto.lif.net import Net

SEEDS = TUNING_SEEDS if os.environ.get("L48_SEEDS") == "tuning" else REPORT_SEEDS
ITEMS = 4
PERIOD, PULSE, WRITE = 400.0, 50.0, 1400.0
FACILITATION = (0.03, 1500.0, 200.0)  # use at rest, facilitation's decay and recovery (ms)
HOLD_A, HOLD_B, GAP, AFTER = 15, 10, 3, 3  # pulses
FACILITATING = {"w_self": 80.0, "w_pulse": 6.5, "w_ei": 3.0, "w_ie": 20.0}
SELF = {"w_self": 0.7, "w_pulse": 0.0}  # L44's register (`motifs.written_register`), given the same writes
KINDS = ("no facilitation", "facilitating", "self-excitation pulsed", "self-excitation")  # longest prefix first
MARGINS = {"facilitating": [("w_self", 0.5), ("w_self", 0.75), ("w_self", 1.25), ("w_self", 1.5),
                            ("w_pulse", 0.9), ("w_pulse", 1.1)],
           "self-excitation": [("w_self", 0.8), ("w_self", 0.9), ("w_self", 1.1), ("w_self", 1.2)]}
CONDITIONS = ("facilitating", "no facilitation", "self-excitation", "self-excitation pulsed",
              *[f"{kind} {key} x{level:g}" for kind, levels in MARGINS.items() for key, level in levels])
KEYS = ("won A", "won B", "taken", "held A", "held B", "after a gap", "between")
WRITE_W = 20.0


def parse(condition: str) -> tuple[str, dict]:
    """The register's kind and its settings."""
    for kind in KINDS:
        if condition.startswith(kind):
            settings = dict(SELF if kind.startswith("self") else FACILITATING)
            if kind == "self-excitation pulsed":
                settings["w_pulse"] = FACILITATING["w_pulse"]
            rest = condition[len(kind):].strip()
            if rest:
                key, level = rest.rsplit(" x", 1)
                settings[key] *= float(level)
            return kind, settings
    raise ValueError(condition)


def net_of(condition: str):
    """The register of `condition`, its writes and pulses as inputs."""
    c = LIFConfig()
    kind, s = parse(condition)
    net = Net(c)
    with net.part("inputs: a pulse to every item, a write per item"):
        pulse = net.source("pulse")
        cues = [net.source(f"cue_{k}") for k in range(ITEMS)]
    if kind.startswith("self"):
        with net.part("L44's register: held by firing"):
            register = net.written_register("r", cues, w_write=WRITE_W, w_self=s["w_self"])
            for k, item in enumerate(register.items if s["w_pulse"] else []):
                pulse.excites(item, s["w_pulse"], name=f"r_{k}_pulsed")
    else:
        with net.part("L48: held in facilitating synapses, read at each pulse"):
            net.pulsed_register("r", cues, pulse, w_write=WRITE_W, w_self=s["w_self"], w_pulse=s["w_pulse"],
                                w_ei=s["w_ei"], w_ie=s["w_ie"],
                                facilitate=None if kind == "no facilitation" else FACILITATION)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def items_of(seed: int) -> tuple[int, int]:
    a = seed % ITEMS
    return a, (a + 1 + (seed // ITEMS) % (ITEMS - 1)) % ITEMS


def schedule(job):
    _, seed = job
    a, b = items_of(seed)
    events, t = [(0.0, f"cue_{a}", True), (WRITE, f"cue_{a}", False)], WRITE
    phases = {}

    def pulses(name, count, start):
        nonlocal events
        times = [start + PERIOD * i for i in range(1, count + 1)]
        events += [e for time in times for e in ((time, "pulse", True), (time + PULSE, "pulse", False))]
        phases[name] = times
        return times[-1]

    t = pulses("A", HOLD_A, t)
    t += PERIOD / 2
    events += [(t, f"cue_{b}", True), (t + WRITE, f"cue_{b}", False)]
    t = pulses("B", HOLD_B, t + WRITE)
    t = pulses("gap", AFTER, t + PERIOD * GAP)
    return events, t + PERIOD, {"a": a, "b": b, "phases": phases}


def measure(bench, info) -> dict:
    def rates(t, end):
        return [bench.rate(f"r_{j}", t, end) for j in range(ITEMS)]

    out, taken, between = {}, [], []
    for name, item in (("A", info["a"]), ("B", info["b"]), ("gap", info["b"])):
        won = []
        for t in info["phases"][name]:
            r = rates(t, t + 100)
            other = max(r[j] for j in range(ITEMS) if j != item)
            won.append(r[item] > 10 and r[item] > 2 * other)
            taken.append(other > 10 and other > 2 * r[item])
            between.append(bench.rate(f"r_{item}", t + 100, t + PERIOD))
        last = rates(info["phases"][name][-2], info["phases"][name][-1] + 100)
        held = float(int(np.argmax(last)) == item and max(last) > 5)
        if name == "gap":
            out["after a gap"] = held
        else:
            out[f"won {name}"], out[f"held {name}"] = float(np.mean(won)), held
    out |= {"taken": float(np.mean(taken)), "between": float(np.mean(between)),
            "trace": (info["a"], info["b"])}
    return out


EXPERIMENT = Experiment("L48", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS == TUNING_SEEDS else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), a register of {ITEMS} items read by a pulse every {PERIOD:g} ms",
                    width=34, column=13)


if __name__ == "__main__":
    main()
