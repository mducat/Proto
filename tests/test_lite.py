"""Circuits run as logic (`proto.lif.sim.lite`, `run --lite`): the same circuit and protocol as the LIF run, one boolean
per population. The playground recalls what it was shown and forgets it once its memory's loop is cut; L62's bound
links answer every question and fail as its lesions say; L66.3's exploration waits on the network as it goes."""

import os

import numpy as np
import pytest

from proto.lif.lang.runner.protocol import experiment, protocol
from proto.lif.sim.lite import LiteCopy, LiteNet


def rows(folder: str, conditions: list[str], seeds: int) -> dict[str, list[dict]]:
    e = experiment(folder)
    jobs = [(c, s) for c in conditions for s in list(e.seeds)[:seeds]]
    out = e.run_lite(jobs)
    return {c: [r for (cc, _), r in zip(jobs, out) if cc == c] for c in conditions}


def mean(rs: list[dict], key: str) -> float:
    return float(np.mean([r[key] for r in rs]))


def test_the_playground_recalls_and_forgets_without_its_loop():
    got = rows("experiments/playground", ["intact", "no memory"], 4)
    assert mean(got["intact"], "recall") == 1.0 and mean(got["intact"], "nothing") == 1.0
    assert mean(got["no memory"], "recall") == 0.0  # the latch's loop cut: a slot forgets once its light is off


def test_l62_answers_by_its_logic_and_fails_by_its_lesions():
    got = rows("L62", ["bound", "one key", "no veto"], 2)
    assert all(mean(got["bound"], k) == 1.0 for k in ("one", "two", "three", "four", "none"))
    assert mean(got["one key"], "none") == 0.0  # one key for both relations: a relation leading nowhere answered
    assert mean(got["no veto"], "one") == 0.0  # the decode without its veto answers no question right


def test_a_run_jumps_over_what_does_not_change():
    net = LiteNet.from_folder("experiments/playground")
    copy = LiteCopy(net)
    copy.set("tonic", True)
    copy.run(60_000.0)  # a minute where nothing moves
    assert copy.steps < 50 and copy.t == pytest.approx(60_000.0)
    copy.set("light_1", True)
    copy.run(200.0)
    copy.set("light_1", False)
    copy.run(1000.0)
    assert copy.on("seen_1") and not copy.on("seen_0")  # held after the light went off
    assert copy.rate("seen_1", copy.t - 500, copy.t) > 100


def test_a_protocol_that_waits_runs_as_it_goes():
    """L66.3 waits until the network chooses a move (`wait until go[0], ...`): curiosity covers the torus, the walk
    without the memory of the moves known goes back and forth."""
    os.environ["L66_N"] = "1"
    try:
        got = rows("L66.3", ["curiosity", "no known"], 1)
    finally:
        del os.environ["L66_N"]
    assert protocol("L66.3").waits
    assert mean(got["curiosity"], "chosen") == 1.0
    assert mean(got["curiosity"], "coverage") > mean(got["no known"], "coverage")


def test_slow_synapses_are_timers():
    """A move that reaches nothing is given up by its timer (weak slow synapses), about 200 ms for L65's ask."""
    net = LiteNet.from_folder("L65")
    assert len(net.slow_src) and float(net.slow_val.min()) > 0


def test_the_compiled_rules_toggle_as_numpy():
    """`_lite_step` (Cython) and the same rules in NumPy give the same toggles, step for step (L66.3: latches,
    selectors, slow synapses; L62: bound synapses)."""
    import proto.lif.sim.lite as lite

    if lite._compiled() is None:
        pytest.skip("no compiler for Cython here (run from PowerShell, where Brian2 finds MSVC)")
    for folder, ms in (("L66.3", 30000.0), ("L62", 30000.0)):
        from proto.lif.lang.viewer.page import resolve
        from proto.lif.lang.viewer.rates import run_one

        got = []
        for compiled in (True, False):
            lite._RULES[:] = [lite._compiled() if compiled else None]
            bench = run_one(str(resolve(folder)), None, 0, "lite", ms)[0]
            got.append([list(t) for t in bench.toggles])
        lite._RULES.clear()
        assert got[0] == got[1], folder
