"""Experiment L32: the program of a chain held and stepped through in the network (§3, §9.7, step 3).

In L31 every input that differs from one chain to the next came from outside, step by step: which question,
under which relation, into which role the answer goes, and when to stop. Here the question is loaded once,
slot by slot, before the chain, and the network runs it on a clock that carries no content: the same pulses
at every step, four steps whatever the program's length, so that the network has to stop by itself.

The circuit is L31's, and:
  prog_op, prog_rel   the program: `role_register`s whose roles are slots (s0, s1, s2), each holding an
                      operation (op0: patient of, op1: agent of) or a relation (pr0 to pr2), written by the
                      slot's cue when the program is loaded
  ptr                 the pointer: L21's `position_register` on a line of four places (three slots and the
                      end), one move (`t_next`), and its copy (`t_settle`), as a master-slave; its items ask the
                      program registers, whose answers become buses: the operation and the relation of the slot
                      pointed at
  run                 a latch, set by `start`, through which every pulse of the clock passes (`T_*`, gates
                      by disinhibition it opens)
  commands            L31's inputs become driven from inside: the question by the operation's bus and the
                      pulse `T_ask` (`ask_pa`, `ask_ag`); the copy by the operation's bus and `T_copy`
                      (`copy_agent` and `clear_patient` before "patient of", `copy_patient` and `clear_agent`
                      before "agent of"); the relation by its bus and `T_rel`; `clear_res` by the operation's
                      bus and `T_clear` (the result is cleared only before a question, so that it is kept
                      past the end); `take`, `clear_rel` and `relation` by their pulses alone
  given               writes the object of the query into the result register, as if it were an answer:
                      the first copy then puts it in the role the first question needs
  halt                two detectors of silence: no answer while `take` is on (a dead end: the result stays
                      empty), and no operation in the slot pointed at while the copy is on (the end of the
                      program: the result keeps the last answer). Either sets a latch, `halt`, which holds
                      `run` off until the next chain is loaded (`clear_prog`): `run`'s slow recurrence outlasts
                      a brief inhibition

A chain: clear (100 ms), rest (50); each slot of the program with its operation and relation (200), rest
(100); start, the pointer set on slot 0 (200), rest (50); the object given (200), rest (100). Then four
cycles of the clock, each: copy (200), rest (100), clear the relation (100), the relation (200), rest
(100), clear the result and the pointer's next (100), rest (50), ask (200), ask and take (100), rest (100),
next (200), rest (50), settle (200), rest (150). The question needs 200 ms before `take`: it passes two gates
(the pulse through `run`, then the bus), so that it starts late.

The facts are L30's and L31's. For each of the six objects, six programs (36 chains per seed):
  one step              patient of under r0
  mixed 2               patient of under r0, then under r1
  mixed back 2          agent of under r1, then under r0
  there and back        patient of under r0, agent of under r1
  alternating 3         patient of under r0, r1, r0
  dead end              patient of under r0, then under r2 (never stored), then under r0: the chain should
                        stop at the second step and give nothing, not answer the third from what is held
An answer: the object whose answer population fires most over the last 150 ms of a question, above 5 Hz,
counted only if the network asked (`ask_pa` or `ask_ag` above 5 Hz then): the answer population holds its
last winner after the question by its own self-excitation.

  program         as above
  pointer stuck   the pointer never moves (its transitions removed): slot 0 is run again and again
  no pointer      the program registers are read whatever the pointer (their reads' holds removed)
  no halt         the detectors don't set `halt`: `run` stays on through the four cycles

Measures:
  one step, ..., alternating 3   share of chains whose every step is right and that stop after the last
  dead end          share of dead ends that stop at the second step with nothing, and nothing after
  step 1            share of first steps right
  later             share of later steps right (those with an answer to give)
  stopped           share of chains with no question asked past their last step (past the dead end)
  kept              share of chains whose result register holds the final answer at the end (nothing for
                    dead ends)
  invented          share of dead ends that answer the third step
  nothing           share of later steps with an answer to give that get none, or aren't asked
Means over 20 seeds with standard errors. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/l32_lif_program.py
L32_GPU=1 runs every condition and seed as one network on the GPU (proto.lif.gpu).
"""

import gc
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import l28_lif_facts as l28  # noqa: E402  (its settings)
import l30_lif_relations as l30  # noqa: E402  (its facts)
import l31_lif_cross_chains as l31  # noqa: E402  (its circuit)

from proto import parallel_map  # noqa: E402
from proto.lif.circuit import Circuit  # noqa: E402
from proto.lif.motifs import (Bench, excite, gated, inhibit, latch, position_register, role_register,  # noqa: E402
                              source)
from proto.report import mean_se  # noqa: E402

SEEDS = range(int(os.environ.get("L32_SEEDS", 20)))
OBJECTS, RELATIONS, ROLES, ASKS = l30.OBJECTS, l30.RELATIONS, l30.ROLES, l30.ASKS
SLOTS, CYCLES = 3, 4
TICKS = ("t_copy", "t_clear_rel", "t_rel", "t_clear", "t_ask", "t_take", "t_next", "t_settle")
LOAD = ("clear_prog", "start", "given", *[f"s{k}" for k in range(SLOTS)], "op0", "op1",
        *[f"pr{r}" for r in range(RELATIONS)])
HERE = [f"ptr_h{q}" for q in range(1, SLOTS + 1)]  # the pointer's other places, never perceived
INPUTS = (*l31.INPUTS, *TICKS, *LOAD)
# a step: (k, r), as L31's: the object in role k (0: patient of, 1: agent of), under relation r
PROGRAMS = {"one step": ((0, 0),), "mixed 2": ((0, 0), (0, 1)), "mixed back 2": ((1, 1), (1, 0)),
            "there and back": ((0, 0), (1, 1)), "alternating 3": ((0, 0), (0, 1), (0, 0)),
            "dead end": ((0, 0), (0, 2), (0, 0))}
WHOLE = [name for name in PROGRAMS if name != "dead end"]
CONDITIONS = ("program", "pointer stuck", "no pointer", "no halt")
KEYS = (*WHOLE, "dead end", "step 1", "later", "stopped", "kept", "invented", "nothing")
CMD = {"w_tick": 20.0, "w_bus": 5.0} | l28.settings("L32_CMD")  # a gate's output onto the input it drives: a pulse alone, a bus and a pulse
TICK = {"w_relay": 10.0, "w_hold": 20.0} | l28.settings("L32_TICK")  # the pulses through `run`
BUS = {"w_relay": 10.0, "w_hold": 20.0} | l28.settings("L32_BUS")  # a bus and a pulse
PTR = {"w_relay": 7.0} | l28.settings("L32_PTR")  # as L25's register, wired
HALT = {"w_in": 20.0, "w_silence": 8.0, "w_halt": 20.0, "w_reset": 40.0, "w_recurrent": 0.6, "w_ie": 16.0} | l28.settings("L32_HALT")
RUN = {"w_recurrent": 0.6} | l28.settings("L32_RUN")  # as L19's slow latch
PROG = {"w_self": 0.75, "w_clear": 35.0} | l28.settings("L32_PROG")  # the program registers: held for seconds before they are read,
# their items need more self-excitation than L28's roles (0.65, at which some fade on some seeds; 0.85 resists clear_prog),
# and so a stronger clear (35 mV against 15: a slot left over from the chain before would be run past the end)
GIVE = {"w_relay": 10.0, "w_hold": 20.0, "w_write": 32.0} | l28.settings("L32_GIVE")


def build(condition: str):
    c, circuit = l31.build("chains")
    for name in (*TICKS, *LOAD, *HERE):
        circuit = circuit + source(c, name)
    slots, ptrs = [f"s{k}" for k in range(SLOTS)], [f"ptr_{k}" for k in range(SLOTS)]
    circuit = circuit + role_register(c, "pop", ["op0", "op1"], slots, ptrs, "clear_prog", **(l28.REGISTER | PROG))
    circuit = circuit + role_register(c, "prl", [f"pr{r}" for r in range(RELATIONS)], slots, ptrs, "clear_prog",
                                      **(l28.REGISTER | PROG))
    moves = [] if condition == "pointer stuck" else [(k, 0, k + 1) for k in range(SLOTS)]
    circuit = circuit + position_register(c, "ptr", SLOTS + 1, ["T_next"], ["start", *HERE], "T_settle", moves,
                                          clear="T_clear", disinhibit=True, w_relay=PTR["w_relay"])
    circuit = circuit + latch(c, "run", "start", "halt", RUN["w_recurrent"], True, w_ei=4.0, w_ie=8.0)
    # halt: a latch of its own, set by either detector and reset as the next chain is loaded, so that `run`, whose slow
    # recurrence outlasts a brief inhibition, stays off
    circuit = circuit + latch(c, "halt", "halt_dead", "clear_prog", HALT["w_recurrent"], True, w_reset=HALT["w_reset"],
                                  w_ei=4.0, w_ie=HALT["w_ie"])
    extra = []
    for tick in TICKS:
        circuit = circuit + gated(c, "T" + tick[1:], tick, "run", TICK["w_relay"], TICK["w_hold"], p=0.5)
    T = {tick: "T" + tick[1:] for tick in TICKS}
    alone = {"t_take": ["take"], "t_clear_rel": ["clear_rel"], "t_rel": ["relation"]}
    for tick, commands in alone.items():
        extra += [excite(f"{T[tick]}_drives_{cmd}", T[tick], cmd, CMD["w_tick"], p=0.5) for cmd in commands]
    # the result is cleared only before a question: past the program's end the slot is empty, and the result
    # is kept however long `run` takes to die
    by_op = {"t_ask": (["ask_pa"], ["ask_ag"]), "t_clear": (["clear_res"], ["clear_res"]),
             "t_copy": (["copy_agent", "clear_patient"], ["copy_patient", "clear_agent"])}
    for tick, per_op in by_op.items():
        for op, commands in enumerate(per_op):
            gate = f"{tick}_op{op}"
            circuit = circuit + gated(c, gate, f"pop_ans_{op}", T[tick], BUS["w_relay"], BUS["w_hold"], p=0.5)
            extra += [excite(f"{gate}_drives_{cmd}", gate, cmd, CMD["w_bus"], p=0.5) for cmd in commands]
    for r in range(RELATIONS):
        gate = f"t_rel_r{r}"
        circuit = circuit + gated(c, gate, f"prl_ans_{r}", T["t_rel"], BUS["w_relay"], BUS["w_hold"], p=0.5)
        extra.append(excite(f"{gate}_drives_r{r}", gate, f"r{r}", CMD["w_bus"], p=0.5))
    for k in range(OBJECTS):  # the object given, written into the result as an answer would be
        gate = f"give_{k}"
        circuit = circuit + gated(c, gate, f"o{k}", "given", GIVE["w_relay"], GIVE["w_hold"], p=0.5)
        extra.append(excite(f"{gate}_writes", gate, f"res_{k}", GIVE["w_write"], p=0.5))
    # the detectors of silence: a pulse excites them, what should answer it inhibits them
    circuit = circuit + source(c, "halt_dead") + source(c, "halt_end")
    extra += [excite("halt_dead_from_take", T["t_take"], "halt_dead", HALT["w_in"], p=0.5),
              excite("halt_end_from_copy", T["t_copy"], "halt_end", HALT["w_in"], p=0.5),
              excite("halt_end_sets_halt", "halt_end", "halt", 10.0, p=0.5),
              inhibit("halt_stops_run", "halt", "run", HALT["w_halt"], p=0.5)]
    extra += [inhibit(f"halt_dead_silenced_{k}", f"f_ans_{k}", "halt_dead", HALT["w_silence"], p=0.5)
              for k in range(OBJECTS)]
    extra += [inhibit(f"halt_end_silenced_{op}", f"pop_ans_{op}", "halt_end", HALT["w_silence"], p=0.5)
              for op in range(2)]
    circuit = circuit + Circuit((), tuple(extra))
    if condition == "no pointer":
        reads = [f"{reg}_{s}_r{k}_held" for reg, n in (("pop", 2), ("prl", RELATIONS))
                 for s in range(SLOTS) for k in range(n)]
        circuit = circuit.without(*reads)
    if condition == "no halt":
        circuit = circuit.without("halt_set", "halt_end_sets_halt")
    return c, circuit


def phases_of(seed: int, pick: list[tuple[str, int]] | None = None) -> tuple:
    """The facts, the phases of the whole run (inputs on, ms, learning: True, False or None, a window read at
    its end) and the chains asked, drawn from the generator in a fixed order. `pick` replaces the chains drawn
    (the motif viewer shows a few)."""
    rng = np.random.default_rng((seed, 32))
    facts = l30.draw(rng)
    phases = []  # (inputs on, ms, learning: True, False or None, a window read at its end)

    def phase(on, ms, learn=None, read=None):
        phases.append((set(on), ms, learn, read))

    for r, a, b in facts:  # storing, as in L30 and L31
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
    asked = []
    order = rng.permutation(len(chains))
    drawn = [chains[n] for n in order[:int(os.environ.get("L32_CHAINS", len(chains)))]]  # fewer, for probes
    for name, start in pick or drawn:
        phase({"clear", "clear_res", "clear_prog", "clear_rel"}, 100, learn=False)
        phase(set(), 50)
        for k, (op, r) in enumerate(PROGRAMS[name]):
            phase({f"s{k}", f"op{op}", f"pr{r}"}, 200)
            phase(set(), 100)
        phase({"start"}, 200)
        phase(set(), 50)
        phase({"given", f"o{start}"}, 200)
        phase(set(), 100)
        for k in range(CYCLES):
            for ticks, ms in ((("t_copy",), 200), ((), 100), (("t_clear_rel",), 100), (("t_rel",), 200), ((), 100),
                              (("t_clear",), 100), ((), 50), (("t_ask",), 200)):
                phase(set(ticks), ms)
            phase({"t_ask", "t_take"}, 100, read=("answer", len(asked), k))
            for ticks, ms in (((), 100), (("t_next",), 200), ((), 50), (("t_settle",), 200)):
                phase(set(ticks), ms)
            phase(set(), 150, read=("result", len(asked), k) if k == CYCLES - 1 else None)
        asked.append((name, start))
    return facts, phases, asked


def schedule(args) -> tuple:
    """The whole run as events from the start, for `Bench.play` and `GpuBatch.play`; every phase lasts a
    multiple of 50 ms. Spikes are recorded over the windows read only."""
    facts, phases, asked = phases_of(args[1])
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, name, True) for name in sorted(on - held)] + [(t, name, False) for name in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read:
            window = 150 if read[0] == "answer" else 50
            events += [(t - window, "recording", True), (t, "recording", False)]
            reads.append((*read, t - window, t))
    return events, t, (facts, asked, reads)


def winner(bench, layer: str, start: float, end: float):
    rates = np.array([bench.rate(f"{layer}_{j}", start, end) for j in range(OBJECTS)])
    return int(np.argmax(rates)) if rates.max() > 5 else None


def measure(bench, info) -> dict:
    """The measures, read after the whole schedule from a bench, or a copy of a GpuBatch, that played it."""
    facts, asked, reads = info
    # a cycle's answer: "-" if the network asked nothing (neither ask fires); else the answer, or None. The
    # answer population holds its last winner after the question by its own self-excitation, so a rate
    # alone doesn't say that a question was asked.
    answers = {(n, k): (winner(bench, "f_ans", t0, t1)
                        if max(bench.rate(ask, t0, t1) for ask in ASKS) > 5 else "-")
               for kind, n, k, t0, t1 in reads if kind == "answer"}
    results = {n: winner(bench, "res", t0, t1) for kind, n, k, t0, t1 in reads if kind == "result"}
    out = {k: [] for k in KEYS}
    trace = []
    for n, (name, start) in enumerate(asked):
        steps = PROGRAMS[name]
        expected, _ = l31.expected_of(facts, steps, start)
        got = [answers[(n, k)] for k in range(CYCLES)]
        last = 2 if name == "dead end" else len(steps)  # the cycles that should answer, or try to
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
        out["kept"].append(results[n] == expected[last - 1])
        trace.append((name, start, expected, got, results[n]))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": (facts, trace)}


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
    """Every job on the GPU, `L32_GPU` copies at a time (all of them by default), one network per batch."""
    from proto.lif.gpu import GpuBatch

    per = int(os.environ.get("L32_GPU")) if os.environ.get("L32_GPU", "1") != "1" else len(jobs)
    results = []
    for first in range(0, len(jobs), per):
        mine = jobs[first:first + per]
        plans = [schedule(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build("program")[0])
        for copy in batch.copies:
            copy.learning(False)
        batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
        results += [measure(copy, info) for copy, (_, _, info) in zip(batch.copies, plans)]
        del batch
        gc.collect()
    return results


def main() -> None:
    print(f"{len(SEEDS)} seeds, {l30.STORED * l30.IN_FACTS} facts of {l30.STORED} relations, "
          f"{len(PROGRAMS) * l30.IN_FACTS} chains per seed of {CYCLES} cycles"
          + (", on the GPU" if os.environ.get("L32_GPU") else "") + ".\n")
    print(f"  {'condition':<16}" + "".join(f"{k:>16}" for k in KEYS))
    names = os.environ.get("L32_ONLY", ",".join(CONDITIONS)).split(",")
    jobs = [(name, s) for name in names for s in SEEDS]
    results = run_gpu(jobs) if os.environ.get("L32_GPU") else parallel_map(run, jobs)
    for k, name in enumerate(names):
        rows = results[k * len(SEEDS):(k + 1) * len(SEEDS)]
        print(f"  {name:<16}" + "".join(f"{mean_se([r[key] for r in rows], 2):>16}" for key in KEYS), flush=True)
        if os.environ.get("L32_TRACE"):
            for r in rows:
                print("    ", r["trace"])


if __name__ == "__main__":
    main()
