"""A moment of one life, seen on its spikes: the life replayed from its start on the GPU (alone it repeats itself to the bit: a copy's noise is its seed's), a few hundred populations recorded in the window alone.
moment.py CONDITION SEED T0 T1 OUT.npz [--along REGEX] [--only REGEX] [--folder FOLDER] [--brian]     (ms of the life; the environment as in the run: THING, TOSS, NEEDS_MET, WEIGH ...)
Printed: the window as a timeline (`proto.lif.lang.viewer.timeline`), and since the life's start each time a population of `--along` came on. OUT.npz: each population's rate in bins of 10 ms (Hz), and what the protocol switched.
When a need starts, from a run's rows: at 2.2 s, and for each need before it its `seconds` and 1.2 s more."""
import argparse
import re
from pathlib import Path

import numpy as np

from proto.lif.lang.compiler.compile import compile_net
from proto.lif.lang.runner.protocol import protocol
from proto.lif.lang.viewer.timeline import inputs_of, timeline
from proto.lif.live import AllRecorded, play_live

FOLDER, BIN = Path(__file__).resolve().parent / "1_bench", 10.0
KEPT = re.compile(r"^(at_thing|at_store|holding|left|right|errand|errand_over|arrived|moving|gained|met_any|reward|tonic|came_to_\w+|acted|some_fired|fired_\d|hanging_on|wait_over|lull_due|lull|hand_down|rested_hand|renewed|still_long|rehanded|waited"
                  r"|pausing_hand|choosing|any_held|aims_\d|any_aim|opened_\d|go_\d|settled_go|urging_\d|strange|known|answer_\d+|held_case_\d+|noted_\d+|told_\d+|was_\d+|clear_of_\d|chosen_any|brought|heeding|compared|did_\d|works_\d|keeping_\d|comparing_\d"
                  r"|worked_before_\d|(odd|alike|asks|changed|alone|failed_so|settled|tempting)_\d_\d|heard_\d|nothing_came|missed_\d|better|worse"
                  r"|lasting|unforeseen_\d|surprised_\d|blaming_\d|blamed_\d_\d|again_\d|replaced_\d_\d+|other_\d+|new_question|settle)$")      # the last line: S19's
QUIET = re.compile(r"(told|go|tonic|asks|alike|heard|clear_of)")    # kept, but left out of what is printed: on nearly always


def replay(condition, seed, t0, t1, brian, along, folder=FOLDER):
    """The life up to t1: (the bench, its circuit, the populations kept, those kept from the start, what the protocol switched, the end)."""
    spec = protocol(folder)
    config, net, _ = compile_net(folder, condition)
    circuit, live = net.network(condition), spec.live((condition, seed))
    always = [p.name for p in circuit.populations if along and re.search(along, p.name)]
    if brian:
        from proto.lif.sim.brian import Bench

        bench = Bench(circuit, config, seed=seed)
        advance, hear = bench.run, lambda k, name, since: bench.spike_times(name)
    else:
        from proto.lif.sim.gpu import GpuBatch, listen

        batch = GpuBatch([(circuit, seed)], config)
        bench = batch.copies[0]
        start = {n for n in spec.reads if n in bench.sizes} | set(always)
        bench.watch(sorted(start))                                  # what the protocol waits on from the start, the rest in the window
        advance, hear = listen(batch.net, batch.copies)
    names = [n for n in bench.sizes if KEPT.match(n)]
    bench.learning(False)
    kept, now, wide = AllRecorded(bench), [0.0], [brian]

    def on(ms):
        if not wide[0] and now[0] >= t0 - 1000:
            bench.watch(sorted({*start, *names}))
            wide[0] = True
        advance(ms)
        now[0] += ms

    end = play_live([live], [kept], on, lambda k, name, since: kept.heard(hear(k, name, since)), stop=t1)
    if not brian:
        batch.net._flush(only_if_full=False)
    return bench, net.circuit(condition), names, always, live.run.events, end


def comes_on(times, size, end, bin=50.0, on=50.0, quiet=6):
    """When a population comes on after 300 ms at least without: [(ms, how long it holds, ms)]."""
    high = np.histogram(times, np.arange(0, end + bin, bin))[0] / size / bin * 1000 >= on
    at = np.flatnonzero(high)
    if not len(at):
        return []
    first = np.flatnonzero(np.diff(at, prepend=-quiet - 1) > quiet)
    return [(at[a] * bin, (at[b - 1] - at[a] + 1) * bin) for a, b in zip(first, [*first[1:], len(at)])]


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("condition")
    ask.add_argument("seed", type=int)
    ask.add_argument("t0", type=float)
    ask.add_argument("t1", type=float)
    ask.add_argument("out")
    ask.add_argument("--along")
    ask.add_argument("--brian", action="store_true")
    ask.add_argument("--only")
    ask.add_argument("--folder", type=Path, default=FOLDER)            # another bench than S18's own, S19's for instance
    a = ask.parse_args()
    bench, circuit, names, always, events, end = replay(a.condition, a.seed, a.t0, a.t1, a.brian, a.along, a.folder)
    edges = np.arange(a.t0, end + 1e-6, BIN)
    rates = np.array([np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / BIN * 1000 for n in names])
    said = [f"{t:.0f} {'off' if v is False else 'on'} {n}" for t, n, v in events if a.t0 - 50 <= t < end and n not in ("recording", "learning", "weigh")]
    np.savez_compressed(a.out, names=np.array(names), rates=np.round(rates).astype(np.int16), edges=edges, said=np.array(said))
    given = {n for _, n, _ in events} | inputs_of(circuit)
    shown = [n for n in names if n not in given and (re.search(a.only, n) if a.only else not QUIET.match(n))]
    print(f"{a.condition}, seed {a.seed}, {a.t0:.0f} to {end:.0f} ms: {len(shown)} populations shown of {len(names)} kept in {a.out}")
    for t, text in timeline(bench, events, {}, shown, a.t0, end):
        print(f"{t:9.0f} ms  {text}")
    for n in always:
        on = comes_on(bench.spike_times(n), bench.sizes[n], end)
        print(f"{n} came on {len(on)} times: " + ", ".join(f"{t / 1000:.2f} s for {held / 1000:.2f}" for t, held in on[:60]))
