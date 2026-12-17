"""Circuits run as their gates (`proto.lif.sim.gates`, `run --gates`): one node per operator, the double negations of
the motifs folded, evaluated event by event. They give what `--lite` gives, row for row, and the third door of L83
opens by its rule with its call weighed by its declared rate."""

import os

import numpy as np

from proto.lif.lang.runner.protocol import experiment
from proto.lif.sim.gates import GateCopy, GateNet, equations


def rows(folder: str, conditions: list[str], seeds: int, mode: str) -> list[dict]:
    e = experiment(folder)
    jobs = [(c, s) for c in conditions for s in list(e.seeds)[:seeds]]
    os.environ[f"{e.name}_LITE"] = mode
    try:
        return e.run_lite(jobs)
    finally:
        del os.environ[f"{e.name}_LITE"]


def same(a: list[dict], b: list[dict]) -> bool:
    return all(set(x) == set(y) and all(np.isclose(x[k], y[k], equal_nan=True) for k in x
                                        if isinstance(x[k], (int, float, np.floating))) for x, y in zip(a, b))


def test_the_playground_and_l62_as_their_gates_give_what_lite_gives():
    for folder, conditions in (("experiments/playground", ["intact", "no memory"]),
                               ("L62", ["bound", "one key", "no veto"])):
        assert same(rows(folder, conditions, 2, "1"), rows(folder, conditions, 2, "gates"))


def test_a_gate_is_its_source_and_its_opener():
    net = GateNet.from_folder("L62")
    lines = dict(line.split(" = ", 1) for line in equations(net, r"^unit_0_3_w0$|^feature_4$"))
    assert lines["unit_0_3_w0"] == "recruited_0 & feature_3"  # its hold folded: a clause, not a veto
    assert lines["feature_4"].startswith("any(object_")
    assert net.folded["hold"] == sum(1 for k in net.code if k == 3)  # every hold folded into its gate


def test_a_quiet_stretch_costs_a_step():
    copy = GateCopy(GateNet.from_folder("experiments/playground"))
    copy.set("tonic", True)
    copy.run(60_000.0)
    assert copy.steps < 50 and abs(copy.t - 60_000.0) < 1e-6
    copy.set("light_1", True)
    copy.run(200.0)
    copy.set("light_1", False)
    copy.run(1000.0)
    assert copy.on("seen_1") and not copy.on("seen_0")


def test_l83s_call_needs_its_declared_rate():
    """The call (`choose`, declared at 100 Hz in circuit.params) weighs twice an input at 47 Hz, a weight fixed when
    the gates are built: the rule written after two successes opens the third door. Every source as one, the call no
    longer passes the floor of the kinds' identities."""
    assert rows("L83", ["after two"], 1, "gates")[0]["solved_3"] == 1.0
    os.environ["GATES_RATES"] = "none"
    try:
        assert rows("L83", ["after two"], 1, "gates")[0]["solved_3"] == 0.0
    finally:
        del os.environ["GATES_RATES"]
