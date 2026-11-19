"""Experiment L33: the clock inside the network (§3, §9.7, step 3).

In L32 the program of a chain was held and stepped through in the network, but its clock came from outside:
eight pulses per cycle (copy, clear the relation, the relation, clear, ask, take, next, settle), the same at
every step, with their lengths and the rests between them. Here the network makes them: a ring of phases, one
at a time, each lasting its own time and handing over to the next, and the pulses are read from the phases.

The circuit is L32's, with its pulses (`t_*`) no longer inputs, and:
  clk           a `phase_ring` of fourteen phases, the cycle of L32's clock: a rest, copy, a rest, clear the
                relation, the relation, a rest, clear, a rest, ask, ask and take, a rest, next, a rest, settle.
                Each phase holds by slow self-excitation through depressing synapses, and collapses when they
                run down; its inhibition holds the next phase off (the longer, the later it collapses: 100 to 200
                ms) and silences the others; its slow excitation of the next outlasts that inhibition and carries
                the next phase on. `start` sets the first phase; `clear_prog` stops the ring.
  t_*           the pulses, populations driven by their phases (`t_ask` by ask and by ask-and-take) through slow
                synapses, so that they hold while a phase's rate falls; the next phase's inhibition ends them,
                and an inhibition of their own (`t_*_cap`) caps their rate near an input's. They open L32's gates
                through `run` as the inputs did
No timer is coded: a phase lasts as long as its own synapses take to run down. One of L32's settings changes:
what should answer silences a detector of silence by 12 mV (8 in L32).

A chain is L32's, but the object is given before `start`, which now starts the clock as well as `run` and the
pointer: clear (100 ms), rest (50); each slot of the program (200), rest (100); the object given (200), rest
(100); start (200); then the network runs, for 10 s, before the next chain clears it. The cycles are found from
the clock's own phases: the dominant phase every 10 ms.

The facts, the programs and the measures are L32's (36 chains per seed). A cycle's answer: the object whose
answer population fires most over the last 150 ms of its ask-and-take phase, above 5 Hz, counted only if the
network asked. The result is read over the 150 ms after the fourth cycle's settle phase. Of the clock:
  cycle ms    the mean length of a cycle (from a copy phase to the next) in the chains' first four cycles
  jitter ms   the standard deviation of a phase's length across the cycles, averaged over the phases
  clock ok    share of chains whose clock ran four cycles, every phase in order

  clock          as above
  no hold-off    no phase holds the next off (its hold removed): the phases rush on
  open ring      the last phase doesn't carry the first on: one cycle, then the clock stops
  no carry-on    no phase carries the next on (its forward excitation removed): the first phase, then nothing

Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l33_lif_clock.py
L33_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu); L33_GPU=n, n copies at a time.
"""

import gc
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l30_lif_relations as l30  # noqa: E402  (its facts)
import l31_lif_cross_chains as l31  # noqa: E402  (its expected answers)
import l32_lif_program as l32  # noqa: E402  (its circuit)

from proto import parallel_map  # noqa: E402
from proto.lif.motifs import Bench  # noqa: E402
from proto.lif.net import Names  # noqa: E402
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L33_SEEDS", 20)))
OBJECTS, ROLES, ASKS, SLOTS, CYCLES, PROGRAMS = l30.OBJECTS, l30.ROLES, l30.ASKS, l32.SLOTS, l32.CYCLES, l32.PROGRAMS
# The cycle: each phase with the mV by which it holds the next off (4: about 100 ms, 16: about 200, 10: about
# 150), as L32's clock had them (its rests of 50 ms are 100 here: the shortest phase the ring gives well).
PHASES = (("rest", 10.0), ("copy", 16.0), ("rest", 4.0), ("clear_rel", 4.0), ("rel", 16.0), ("rest", 4.0),
          ("clear", 4.0), ("rest", 4.0), ("ask", 16.0), ("take", 10.0), ("rest", 4.0), ("next", 16.0),
          ("rest", 4.0), ("settle", 16.0))
LABELS = [f"{k} {name}" for k, (name, _) in enumerate(PHASES)]
AT = {name: k for k, (name, _) in enumerate(PHASES) if name != "rest"}
# which phases drive each pulse
DRIVES = {"t_copy": ["copy"], "t_clear_rel": ["clear_rel"], "t_rel": ["rel"], "t_clear": ["clear"],
          "t_ask": ["ask", "take"], "t_take": ["take"], "t_next": ["next"], "t_settle": ["settle"]}
RUN_MS = 10000.0  # the time a chain is left to run after start
CONDITIONS = ("clock", "no hold-off", "open ring", "no carry-on")
KEYS = (*l32.KEYS, "cycle ms", "jitter ms", "clock ok")
# Settings, as in L32 (`L33_RING="use=0.2"` changes one for a probe). The ring's were found on probes of the ring
# alone (6 seeds, 10 s): every one ran without a wrong transition, a phase's length within 5 to 18 ms.
RING = {"w_recurrent": 1.2, "use": 0.15, "recovery": 500.0, "w_forward": 0.8, "w_others": 16.0} | l28.settings("L33_RING")
# The pulses: driven through slow synapses, so that a pulse holds while its phase's rate falls (it falls as the
# phase's synapses run down); the next phase's inhibition ends it; its own inhibition caps its rate near an
# input's (about 47 Hz), whatever the rate of its phase. Found on probes of 3 seeds (8 chains) on the GPU.
WIRE = {"pulse": 0.4,  # a phase onto its pulse (slow)
        "edge": 8.0,  # the next phase's inhibition onto a pulse
        "cap": 48.0,  # a pulse's own inhibition onto it
        } | l28.settings("L33_WIRE")
# L32's wiring changed: what should answer silences its detector of silence more strongly (12 mV against 8),
# without which the end of the program was detected at a copy on some seeds, the operation of the slot pointed at
# on: the network's pulses aren't the square ones L32's settings were tuned on
L32_WIRE = {"silence": 12.0} | l28.settings("L33_L32_WIRE")
WATCH = ([f"clk_{k}" for k in range(len(PHASES))] + [f"f_ans_{k}" for k in range(OBJECTS)]
         + [f"res_{k}" for k in range(OBJECTS)] + list(ASKS))


def clock(net, load) -> Names:
    """The ring and the pulses read from it, for `l32.net_of`."""
    with net.part("the clock: a ring of phases, each ended by its own synapses running down"):
        ring = net.phase_ring("clk", [hold for _, hold in PHASES], start=load.start, stop=load.clear_prog,
                              labels=LABELS, **RING)
    with net.part("the pulses: each driven by its phases, held off by the phases beside them"):
        pulses, n = {}, len(PHASES)
        for tick, names in DRIVES.items():
            pulses[tick] = net.population(tick)
            cap = net.population(f"{tick}_cap", 5)  # an inhibition of its own: its rate capped
            pulses[tick].excites(cap, 4.0)
            cap.inhibits(pulses[tick], WIRE["cap"])
            mine = [AT[name] for name in names]
            for k in mine:
                ring.phases[k].excites(pulses[tick], WIRE["pulse"], slow=True)
            # while a phase hands over, both it and the next fire: the next one's inhibition ends the pulse
            for k in sorted({(k + 1) % n for k in mine} - set(mine)):
                net[f"clk_{k}_inh"].inhibits(pulses[tick], WIRE["edge"])
    net.lesion("no hold-off", *ring.hold)
    net.lesion("open ring", ring.closing)
    net.lesion("no carry-on", *ring.forward)
    return Names(pulses)


def net_of(condition: str):
    """L32's circuit with the clock inside (see the module's docstring), as a `Net`."""
    return l32.net_of(condition, clock=clock, wire=L32_WIRE)


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def phases_of(seed: int, pick: list[tuple[str, int]] | None = None) -> tuple:
    """The facts, the phases of the whole run (inputs on, ms, learning: True, False or None, a chain's run at its
    start) and the chains asked, drawn as in L32 (the same facts and chains for a seed)."""
    rng = np.random.default_rng((seed, 32))
    facts = l30.draw(rng)
    phases = []

    def phase(on, ms, learn=None, chain=None):
        phases.append((set(on), ms, learn, chain))

    for r, a, b in facts:  # storing, as in L30 to L32
        phase({"clear", "clear_res"}, 100, learn=False)
        phase(set(), 50)
        phase({"relation", f"r{r}"}, 200)
        phase(set(), 100)
        order = [(0, a), (1, b)] if rng.random() < 0.5 else [(1, b), (0, a)]
        phase({ROLES[order[0][0]], f"o{order[0][1]}"}, 200)
        phase(set(), 100)
        phase({ROLES[order[1][0]], f"o{order[1][1]}"}, 200, learn=True)
        phase(set(), 300)
    chains = [(name, start) for name in PROGRAMS for start in range(l30.IN_FACTS)]
    order = rng.permutation(len(chains))
    drawn = [chains[n] for n in order[:int(os.environ.get("L33_CHAINS", len(chains)))]]
    asked = []
    for name, start in pick or drawn:
        phase({"clear", "clear_res", "clear_prog", "clear_rel"}, 100, learn=False)
        phase(set(), 50)
        for k, (op, r) in enumerate(PROGRAMS[name]):
            phase({f"s{k}", f"op{op}", f"pr{r}"}, 200)
            phase(set(), 100)
        phase({"given", f"o{start}"}, 200)
        phase(set(), 100)
        phase({"start"}, 200, chain=len(asked))
        phase(set(), RUN_MS - 200)
        asked.append((name, start))
    return facts, phases, asked


def schedule(args) -> tuple:
    """The whole run as events, for `Bench.play` and `GpuBatch.play`; the populations read are recorded over
    each chain's run."""
    facts, phases, asked = phases_of(args[1])
    events, t, held, runs = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, chain in phases:
        events += [(t, name, True) for name in sorted(on - held)] + [(t, name, False) for name in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        if chain is not None:
            events += [(t, "recording", True), (t + RUN_MS, "recording", False)]
            runs.append((t, t + RUN_MS))
        held = on
        t += ms
    return events, t, (facts, asked, runs)


def cycles_of(bench, start: float, end: float) -> tuple[list, bool]:
    """The clock's phases over a chain's run, from its dominant phase every 10 ms (above 15 Hz): a list of
    (phase, onset, offset) in order, cut at the first transition out of order; and whether it ran CYCLES cycles.
    While a phase hands over, the one before can lead again for a bin: that is not counted as going back."""
    bins = np.arange(start, end + 1e-6, 10.0)
    rates = np.array([np.histogram(bench.spike_times(f"clk_{k}"), bins)[0] for k in range(len(PHASES))]) / 0.4
    act = np.where(rates.max(0) > 15, rates.argmax(0), -1)
    seq, ok, n = [], True, len(PHASES)
    for i, a in enumerate(act):
        if a < 0 or (seq and a == (seq[-1][0] - 1) % n):
            continue
        t = bins[i]
        if seq and seq[-1][0] == a:
            seq[-1][2] = t + 10
        elif not seq or a == (seq[-1][0] + 1) % n:
            seq.append([int(a), t, t + 10])
        else:
            ok = False
            break
    settles = [s for s in seq if s[0] == AT["settle"]]
    return seq, ok and len(settles) >= CYCLES


def measure(bench, info) -> dict:
    """The measures, read after the whole schedule from a bench, or a copy of a GpuBatch, that played it."""
    facts, asked, runs = info
    out = {k: [] for k in KEYS}
    trace, lengths = [], {k: [] for k in range(len(PHASES))}
    for n, ((name, start), (t0, t1)) in enumerate(zip(asked, runs)):
        seq, ok = cycles_of(bench, t0, t1)
        takes = [s for s in seq if s[0] == AT["take"]][:CYCLES]
        settles = [s for s in seq if s[0] == AT["settle"]]
        got = []
        for k in range(CYCLES):
            if k >= len(takes):
                got.append("-")  # the clock gave no such cycle: nothing asked
                continue
            a, b = takes[k][2] - 150, takes[k][2]
            asked_ = max(bench.rate(ask, a, b) for ask in ASKS) > 5
            got.append(l32.winner(bench, "f_ans", a, b) if asked_ else "-")
        r0 = settles[CYCLES - 1][2] if len(settles) >= CYCLES else t1 - 150
        result = l32.winner(bench, "res", r0, r0 + 150)
        steps = PROGRAMS[name]
        expected, _ = l31.expected_of(facts, steps, start)
        last = 2 if name == "dead end" else len(steps)
        stopped = all(g == "-" for g in got[last:])
        right = all(g == e for g, e in zip(got[:last], expected[:last]))
        if name == "dead end":
            out["dead end"].append(right and stopped)
            out["invented"].append(got[2] not in ("-", None))
        else:
            out[name].append(right and stopped)
        out["step 1"].append(got[0] == expected[0])
        for k in range(1, last):
            if expected[k] is not None:
                out["later"].append(got[k] == expected[k])
                out["nothing"].append(got[k] in (None, "-"))
        out["stopped"].append(stopped)
        out["kept"].append(result == expected[last - 1])
        out["clock ok"].append(ok)
        copies = [s for s in seq if s[0] == AT["copy"]][:CYCLES + 1]
        if ok and len(copies) > CYCLES:
            out["cycle ms"].append((copies[CYCLES][1] - copies[0][1]) / CYCLES)
            for s in seq[1:-1]:  # whole phases only
                if s[1] < copies[CYCLES][1]:
                    lengths[s[0]].append(s[2] - s[1])
        trace.append((name, start, expected, got, result, ok))
    jitter = [np.std(v) for v in lengths.values() if len(v) > 1]
    res = {k: float(np.mean(v)) if v else np.nan for k, v in out.items() if k != "jitter ms"}
    res["jitter ms"] = float(np.mean(jitter)) if jitter else np.nan
    res["phase ms"] = {LABELS[k]: (float(np.mean(v)) if v else np.nan) for k, v in lengths.items()}
    return res | {"trace": (facts, trace)}


def run(args) -> dict:
    """On Brian2: the schedule played on one bench."""
    condition, seed = args
    c, circuit = build(condition)
    bench = Bench(circuit, c, seed=seed)
    bench.learning(False)
    events, end, info = schedule(args)
    bench.play([e for e in events if e[1] != "recording"], end)
    return measure(bench, info)


def run_gpu(jobs: list[tuple]) -> list[dict]:
    """Every job on the GPU, `L33_GPU` copies at a time (all of them by default), one network per batch; only the
    populations read are recorded."""
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L33_GPU")) if os.environ.get("L33_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("clock")[0])
        for copy in batch.copies:
            copy.learning(False)
            copy.watch(WATCH)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {l30.STORED * l30.IN_FACTS} facts of {l30.STORED} relations, "
          f"{len(PROGRAMS) * l30.IN_FACTS} chains per seed, {RUN_MS / 1000:.0f} s each on the network's clock"
          + (", on the GPU" if os.environ.get("L33_GPU") else "") + ".\n")
    print(f"  {'condition':<14}" + "".join(f"{k:>15}" for k in KEYS))
    names = os.environ.get("L33_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L33_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        digits = {"cycle ms": 0, "jitter ms": 1}
        print(f"  {name:<14}" + "".join(f"{mean_se([r[key] for r in rows], digits.get(key, 2)):>15}" for key in KEYS),
              flush=True)
        if name == "clock":
            print("    phase ms:", ", ".join(f"{label} {mean_se([r['phase ms'][label] for r in rows], 0)}"
                                         for label in LABELS), flush=True)
        if os.environ.get("L33_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
