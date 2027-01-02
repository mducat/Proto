"""What every experiment of the spiking core repeats (L33 on), written once.

An experiment is its circuit (`build`), its trials (`schedule`, often from phases through `events_of`) and its
measures (`measure`); the rest is mechanics: a job (condition, seed) played on Brian2 (`Bench`) or, many at a
time, on the GPU (`GpuBatch`), the jobs run in parallel or in batches, and the table of means with standard errors.

    EXPERIMENT = Experiment("L45", build, schedule, measure, CONDITIONS, KEYS, SEEDS)

    def main():
        EXPERIMENT.main("40 seeds, ...")

Environment, for an experiment named "L45": `L45_GPU=auto` runs the jobs on the GPU in batches sized by the circuit
(`BATCH_NEURONS` neurons a batch, where the simulator is fastest: one copy at a time for a circuit that large),
`L45_GPU=n` n copies at a time, `L45_GPU=1` every job as one network; `L45_ALL` runs the `extra` conditions too; `L45_FULL` runs every seed of an experiment that has `contrasts` (else it
may stop early: `Experiment.main`); `L45_RECORD_ALL` keeps
every population's spikes on the GPU (else only those of `reads`, if given); `L45_ONLY` picks conditions (comma-separated); `L45_TRACE` prints each seed's trace. The seeds
are the experiment's own (`L45_SEEDS` in the experiments that read it).
"""

from __future__ import annotations

import gc
import os
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field


EARLY_FIRST, EARLY_STEP, EARLY_ALPHA = 12, 4, 0.05  # a run with contrasts: the seeds before its first look, between two
# looks, and the chance, over all its looks, of calling a contrast established where there is no difference

BATCH_NEURONS = int(os.environ.get("PROTO_BATCH_NEURONS", 400_000))  # neurons in a GPU batch sized by
# `{name}_GPU=auto`: past it, on the RTX 4070 Laptop, a copy's step costs more; `proto.remote` sets more for its cards
# (the neurons' kernel is bound by the device's memory: `docs/tools.md`, the batch's size)


def events_of(phases, window: Callable[[object, float], float]) -> tuple[list, float, list]:
    """Phases (inputs on, ms, learning on/off or None, read or None) as events for `Bench.play` and
    `GpuBatch.play`: each input switched on or off where the set held changes, learning where it is given, and
    spikes recorded over the last `window(read, ms)` ms of each phase whose read is not None. Returns the events,
    the end, and the reads: (*read, start, end) each, a read that is not a tuple (a name, an index) taken as one
    item."""
    events, t, held, reads = [(0.0, "recording", False)], 0.0, set(), []
    for on, ms, learn, read in phases:
        events += [(t, x, True) for x in sorted(on - held)] + [(t, x, False) for x in sorted(held - on)]
        if learn is not None:
            events.append((t, "learning", learn))
        held = on
        t += ms
        if read is not None:
            span = window(read, ms)
            events += [(t - span, "recording", True), (t, "recording", False)]
            reads.append((*(read if isinstance(read, (tuple, list)) else (read,)), t - span, t))
    return events, t, reads


def _looked_from(live) -> float:
    """Where a wait of `live` may look back to (`proto.lif.live.play_live`): its start, or the onset before it."""
    if live.waiting is None:
        return 0.0
    t0 = live.waiting[1]
    return min(t0, live.since) if live.since is not None and not getattr(live, "fresh", False) else t0


@dataclass(frozen=True)
class Experiment:
    """An experiment's circuit, trials and measures, and how its jobs are run and reported.

    `build(condition)` gives (config, circuit); `schedule((condition, seed))` gives (events, end, info);
    `measure(bench, info)` gives a dict of measures (with `with_condition`, `measure(bench, info, condition)`).
    The GPU's batches take their config from the first condition's. `watch` lists populations whose spikes the
    GPU keeps over the whole run (by default only the recorded windows). With `live`, `live((condition, seed))`
    gives the job's schedule as it goes (`proto.lif.lang.runner.protocol.Live`), run by `proto.lif.live.play_live` in
    place of `schedule`: a schedule that waits on the network. `extra` names conditions that `main` leaves out
    unless `{name}_ALL` is set or `{name}_ONLY` names them: controls that add little to a report (a lesion already
    shown by an earlier experiment), kept runnable. `contrasts` names the comparisons the experiment is run for,
    (measure, condition, condition) each: with any, `main` runs the seeds a few at a time and stops once each is
    established (`looks`, `established`). `gates_only`: a gate experiment (`experiments/gate/`), whose jobs run
    only as its gates (`proto.lif.sim.gates`) whatever `{name}_GPU` or `{name}_LITE` say."""

    name: str
    build: Callable
    schedule: Callable
    measure: Callable
    conditions: Sequence[str]
    keys: Sequence[str]
    seeds: Sequence[int]
    with_condition: bool = False
    watch: Sequence[str] = field(default=())
    live: Callable | None = None
    extra: Sequence[str] = field(default=())
    contrasts: Sequence[tuple[str, str, str]] = field(default=())
    reads: Sequence[str] = field(default=())  # the populations the measures may read: on the GPU, and in a live run on Brian2, the spikes of these
    # alone are kept (over the windows recorded), unless `{name}_RECORD_ALL`; none given: every population's
    gates_only: bool = False

    def __post_init__(self) -> None:
        commas = [c for c in (*self.conditions, *self.extra) if "," in c]
        if commas:  # `main` splits `{name}_ONLY` (and so the conditions) on commas
            raise ValueError(f"{self.name}: condition names may not hold a comma: {commas}")

    def env(self, key: str, default: str | None = None) -> str | None:
        if key == "LITE" and self.gates_only:  # a gate experiment runs only as its gates
            return "gates"
        return os.environ.get(f"{self.name}_{key}", default)

    def _measure(self, bench, info, condition: str) -> dict:
        return self.measure(bench, info, condition) if self.with_condition else self.measure(bench, info)

    def run(self, job: tuple) -> dict:
        """One job (condition, seed) on Brian2."""
        from .sim.brian import Bench

        condition, seed = job
        c, circuit = self.build(condition)
        bench = Bench(circuit, c, seed=seed)
        bench.learning(False)
        if self.live is not None:
            from .live import play_live

            live = self.live(job)
            self._recorded(bench)

            def advance(ms):
                bench.run(ms)
                bench.take_spikes()

            play_live([live], [bench], advance, lambda k, name, since: bench.spike_times(name))
            return self._measure(bench, live.info, condition)
        events, end, info = self.schedule(job)
        # Brian2 keeps the spikes of the windows recorded only, as the GPU does; with `watch`, every spike (its one
        # monitor cannot pick populations), where the GPU keeps the watched populations' throughout
        bench.play([e for e in events if e[1] != "recording"] if self.watch else events, end)
        return self._measure(bench, info, condition)

    def _built(self, condition: str, built: dict | None) -> tuple:
        """`build(condition)`, made once per run when `built` is given: a circuit written as text takes seconds."""
        if built is None:
            return self.build(condition)
        if condition not in built:
            built[condition] = self.build(condition)
        return built[condition]

    def batch_size(self, jobs: list[tuple], built: dict | None = None) -> int:
        """The copies of a GPU batch, from `{name}_GPU`: all the jobs with 1, n with n, and with `auto` as many
        as hold in `BATCH_NEURONS` neurons (at least one), by the largest of the jobs' circuits."""
        how = self.env("GPU", "1")
        if how == "1":
            return len(jobs)
        if how != "auto":
            return int(how)
        neurons = max(sum(p.size for p in self._built(condition, built)[1].populations)
                      for condition in dict.fromkeys(c for c, _ in jobs))
        return max(1, BATCH_NEURONS // max(neurons, 1))

    def _recorded(self, copy) -> None:
        """Which of a copy's populations have their spikes kept, on the GPU and in a live run on Brian2: `watch`'s, else
        `reads`' (a batch's memory on the host is its spikes: L67.1's, 3.1 GB a copy with every population), else all."""
        names = self.watch or (() if self.env("RECORD_ALL") else self.reads)
        if names:
            copy.watch([name for name in names if name in copy.sizes])

    def run_gpu(self, jobs: list[tuple], built: dict | None = None, keep=None) -> list[dict]:
        """Every job on the GPU, `batch_size` copies at a time, one network per batch; `keep.add(jobs, rows)` after each."""
        from .sim.gpu import GpuBatch

        built = {} if built is None else built
        per = self.batch_size(jobs, built)
        results = []

        def build(condition):
            return self._built(condition, built)

        for first in range(0, len(jobs), per):
            mine = jobs[first:first + per]
            if self.live is not None:
                results += self._run_gpu_live(mine, build, keep)
                if keep:
                    keep.add(mine, results[first:])
                continue
            plans = [self.schedule(job) for job in mine]
            batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build(self.conditions[0])[0])
            for copy in batch.copies:
                copy.learning(False)
                self._recorded(copy)
            batch.play([events for events, _, _ in plans], max(end for _, end, _ in plans))
            results += [self._measure(copy, info, condition)
                        for copy, (_, _, info), (condition, _) in zip(batch.copies, plans, mine)]
            if keep:
                keep.add(mine, results[first:])
            del batch
            gc.collect()
        return results

    def _run_gpu_live(self, mine: list[tuple], build: Callable, keep=None) -> list[dict]:
        """A batch of jobs whose schedules wait on the network, as they go (`proto.lif.live`): the spikes of the
        populations a copy waits on are tapped from the GPU's record as they come. `keep.early(job, row)` is given a copy's row
        as its schedule ends, so that a batch stopped later loses only the lives that had not ended; the batch's own rows
        are read at its end, as without it."""
        from .live import play_live
        from .sim.gpu import GpuBatch, listen

        lives = [self.live(job) for job in mine]
        batch = GpuBatch([(build(condition)[1], seed) for condition, seed in mine], build(self.conditions[0])[0])
        net = batch.net
        for copy in batch.copies:
            copy.learning(False)
            self._recorded(copy)
        advance, times = listen(net, batch.copies)

        def ended(k):
            if len(mine) > 1:
                net._flush(only_if_full=False)
                keep.early(mine[k], self._measure(batch.copies[k], lives[k].info, mine[k][0]))

        play_live(lives, batch.copies, advance, times, ended=ended if hasattr(keep, "early") else None)
        net._flush(only_if_full=False)
        results = [self._measure(copy, live.info, condition)
                   for copy, live, (condition, _) in zip(batch.copies, lives, mine)]
        del batch
        gc.collect()
        return results

    def run_lite(self, jobs: list[tuple], keep=None) -> list[dict]:
        """Every job as logic, one boolean per population (`proto.lif.sim.lite`): a circuit written as text only (its
        `build` knows its folder). Never a result to report: what it checks is the logic."""
        from .live import play_live
        from .sim.lite import LiteCopy, LiteNet

        folder = getattr(self.build, "folder", None)
        if folder is None:
            raise ValueError(f"{self.name}: --lite runs a circuit written as text")
        if self.env("LITE") == "gates":  # as its gates (`proto.lif.sim.gates`, `run --gates`)
            from .sim.gates import GateCopy, GateNet

            Net, Copy = GateNet, GateCopy
        else:
            Net, Copy = LiteNet, LiteCopy
        nets: dict = {}
        results = []
        for condition, seed in jobs:
            if condition not in nets:
                compiled = getattr(self.build, "compiled", {}).get(condition)  # compiled for the fingerprints
                nets[condition] = (Net.from_compiled(*compiled, condition) if compiled
                                   else Net.from_folder(folder, condition))
            copy = Copy(nets[condition])
            if self.live is not None:
                live = self.live((condition, seed))
                play_live([live], [copy], copy.run, lambda k, name, since: copy.spike_times(name, _looked_from(live)))
                info = live.info
            else:
                events, end, info = self.schedule((condition, seed))
                copy.play(events, end)
            results.append(self._measure(copy, info, condition))
            if keep:
                keep.add([(condition, seed)], results[-1:])
        return results

    def results(self, jobs: list[tuple], built: dict | None = None, keep=None) -> list[dict]:
        """The jobs on the GPU if `{name}_GPU` is set, else on Brian2 in parallel processes; the computer kept
        from sleeping meanwhile (`proto.awake`). `keep.add(jobs, rows)` is given the rows as they come: after each
        batch on the GPU, at the end on Brian2."""
        from .. import parallel_map
        from ..awake import awake

        with awake():
            if self.env("LITE"):
                return self.run_lite(jobs, keep)
            if self.env("GPU"):
                return self.run_gpu(jobs, built, keep)
            rows = parallel_map(self.run, jobs)
            if keep:
                keep.add(jobs, rows)
            return rows

    def looks(self, names: Sequence[str]) -> tuple[list[int], list[tuple[str, str, str]]]:
        """How many seeds are run before each look at the contrasts between the conditions `names`, and those
        contrasts: after `EARLY_FIRST` seeds, then every `EARLY_STEP`, and all of them. No look (the seeds run at once)
        with `{name}_FULL`, without a contrast between these conditions, or with too few seeds."""
        contrasts = [c for c in self.contrasts if c[1] in names and c[2] in names]
        n = len(self.seeds)
        if self.env("FULL") or not contrasts or n <= EARLY_FIRST:
            return [], contrasts
        return [*range(EARLY_FIRST, n, EARLY_STEP), n], contrasts

    @staticmethod
    def established(rows: dict[str, list[dict]], contrasts: Sequence[tuple], looks: int) -> tuple[bool, list[str]]:
        """Whether every contrast is established on the seeds run so far, and a line for each: the two conditions'
        values of the measure compared seed by seed (`report.paired_test`), established when the two-sided p is
        under `EARLY_ALPHA / looks`. Dividing by the number of looks keeps the chance of ever calling a contrast that
        is no difference under `EARLY_ALPHA`, however the looks depend on each other (Bonferroni)."""
        from ..report import paired_test

        level, every, lines = EARLY_ALPHA / max(looks, 1), True, []
        for key, a, b in contrasts:
            n, mean, se, t, p = paired_test([r[key] for r in rows[a]], [r[key] for r in rows[b]])
            ok = n >= min(EARLY_FIRST, len(rows[a])) and p < level
            every = every and ok
            lines.append(f"    {key}: {a} - {b} = {mean:+.2f} ± {se:.2f} on {n} seeds, p = {p:.2g}"
                         + ("" if ok else f" (not under {level:.2g})"))
        return every, lines

    def fingerprints(self, names: Sequence[str] | None = None, built: dict | None = None) -> str:
        """Each condition's circuit and configuration as a fingerprint (`circuit.fingerprint`), on one line: which
        circuits gave the numbers below it. `built` keeps the circuits made, for the run that follows."""
        from .circuit import fingerprint

        prints = []
        for name in names or self.conditions:
            c, circuit = self._built(name, built)
            prints.append(f"{name} {fingerprint(circuit, c)}")
        return "  circuits: " + ", ".join(prints)

    def main(self, header: str, width: int = 16, column: int = 14, digits: dict[str, int] | None = None,
             after: Callable[[str, list[dict]], None] | None = None, keep=None) -> dict[str, list[dict]]:
        """Run every condition (or `{name}_ONLY`'s) on every seed and print a row of means with standard errors
        per condition; `after(condition, rows)` prints more below a row. Returns the rows by condition. `keep`
        (`proto.lif.lang.runner.rows.Rows`) is told the circuits (`start`), then the rows as they come (`add`).

        With `contrasts`, the seeds are run in their order a few at a time (`looks`), every condition on the same
        ones, and the run stops at the first look where each contrast is established; the lines under the table
        say how many seeds were run and what each contrast gave. A run stopped early stopped because the
        difference looked large, so its means overstate it somewhat: the claim it supports is the difference's
        sign. `{name}_FULL=1` runs every seed."""
        from ..report import mean_se

        digits = digits or {}
        print(header + (", as its gates (a gate experiment)" if self.gates_only else
                        ", as its gates (--gates: a check, not a result)" if self.env("LITE") == "gates" else
                        ", as logic (--lite: a check, not a result)" if self.env("LITE") else ", on the GPU" if self.env("GPU")
                        else "") + ".\n")
        names = self.env("ONLY", ",".join((*self.conditions, *(self.extra if self.env("ALL") else ())))).split(",")
        built: dict[str, tuple] = {}  # each condition's circuit, made once for its fingerprint and its run
        circuits = self.fingerprints(names, built)
        print(circuits + "\n")
        if keep:
            keep.start(circuits)
        print(f"  {'condition':<{width}}" + "".join(f" {k:>{column}}" for k in self.keys))
        seeds = list(self.seeds)
        looks, contrasts = self.looks(names)
        out: dict[str, list[dict]] = {name: [] for name in names}
        done, verdict = 0, []
        for upto in looks or [len(seeds)]:
            new = seeds[done:upto]
            results = self.results([(name, s) for name in names for s in new], built, keep)
            for k, name in enumerate(names):
                out[name] += results[k * len(new):(k + 1) * len(new)]
            done = upto
            if looks:
                stop, verdict = self.established(out, contrasts, len(looks))
                if stop:
                    break
        for name in names:
            rows = out[name]
            print(f"  {name:<{width}}" + "".join(f" {mean_se([r[key] for r in rows], digits.get(key, 2)):>{column}}"
                                                 for key in self.keys), flush=True)
            if after:
                after(name, rows)
            if self.env("TRACE"):
                for r in rows:
                    print("    ", r["trace"])
        if looks:
            print(f"  {done} of {len(seeds)} seeds run ({seeds[0]} to {seeds[done - 1]}), "
                  + ("stopped early: every contrast established" if done < len(seeds) else "all of them")
                  + f" (paired, two-sided, {EARLY_ALPHA:g} over {len(looks)} looks; {self.name}_FULL=1 or --full: "
                  "every seed)")
            print(*verdict, sep=chr(10))
        if [c for c in self.extra if c not in names] and not self.env("ONLY"):
            print(f"  not run, extra conditions ({self.name}_ALL=1, or --all): "
                  + ", ".join(c for c in self.extra if c not in names))
        return out
