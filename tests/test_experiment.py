from dataclasses import replace

from proto.lif import motifs
from proto.lif.circuit import Circuit, fingerprint
from proto.lif.config import LIFConfig
from proto.lif.experiment import Experiment, events_of


def test_fingerprint_changes_with_any_field_order_or_the_config():
    c = LIFConfig()
    circuit = motifs.source(c, "a") + motifs.source(c, "b")
    circuit = Circuit(circuit.populations, (motifs.excite("ab", "a", "b", 10.0),))
    same = Circuit(circuit.populations, (motifs.excite("ab", "a", "b", 10.0),))
    assert fingerprint(circuit, c) == fingerprint(same, c)
    assert fingerprint(circuit) != fingerprint(circuit.without("ab"))
    assert fingerprint(circuit) != fingerprint(Circuit(circuit.populations, (motifs.excite("ab", "a", "b", 11.0),)))
    assert fingerprint(circuit) != fingerprint(Circuit(circuit.populations[::-1], circuit.projections))
    assert fingerprint(circuit, c) != fingerprint(circuit, replace(c, noise=c.noise + 1))


def test_events_switch_inputs_where_the_set_held_changes_and_record_the_reads():
    phases = [({"a"}, 100, False, None), ({"a", "b"}, 50, None, ("try", 3)), (set(), 200, True, "units"),
              (set(), 10, None, 0)]
    events, end, reads = events_of(phases, lambda read, ms: ms if read == ("try", 3) else 100 if read else 10)
    assert end == 360
    assert events == [(0.0, "recording", False), (0.0, "a", True), (0.0, "learning", False), (100.0, "b", True),
                      (100.0, "recording", True), (150.0, "recording", False), (150.0, "a", False),
                      (150.0, "b", False), (150.0, "learning", True), (250.0, "recording", True),
                      (350.0, "recording", False), (350.0, "recording", True), (360.0, "recording", False)]
    # a read that is not a tuple is one item, and a question's index 0 is read
    assert reads == [("try", 3, 100.0, 150.0), ("units", 250.0, 350.0), (0, 350.0, 360.0)]


def test_main_prints_a_row_per_condition_and_returns_the_rows(monkeypatch, capsys):
    def measure(bench, info, condition):
        return {"x": float(bench[1]) + (condition == "lesion"), "trace": bench}

    class Fake(Experiment):
        def results(self, jobs, built=None, keep=None):
            return [self._measure(job, None, job[0]) for job in jobs]

        def fingerprints(self, names=None, built=None):
            return "  circuits: " + ", ".join(names)

    e = Fake("LX", None, None, measure, ("full", "lesion"), ("x",), range(3), with_condition=True, extra=("more",))
    monkeypatch.setenv("LX_TRACE", "1")
    rows = e.main("3 seeds", width=8, column=10, after=lambda name, rs: print("after", name, len(rs)))
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "3 seeds."
    assert out[2] == "  circuits: full, lesion"
    assert out[4] == "  condition          x"   # a space between columns
    assert out[5].startswith("  full") and "1.00" in out[5]
    assert "after full 3" in out and "after lesion 3" in out
    assert [r["x"] for r in rows["lesion"]] == [1.0, 2.0, 3.0]
    monkeypatch.setenv("LX_ONLY", "lesion")
    assert list(e.main("again")) == ["lesion"]
    # an extra condition is left out of a run, and said so, unless all are asked for or it is named
    assert "  not run, extra conditions (LX_ALL=1, or --all): more" in out
    monkeypatch.setenv("LX_ONLY", "more")
    assert list(e.main("named")) == ["more"]
    monkeypatch.delenv("LX_ONLY")
    monkeypatch.setenv("LX_ALL", "1")
    assert list(e.main("all")) == ["full", "lesion", "more"]


def test_a_run_with_contrasts_stops_once_each_is_established_and_says_on_how_many_seeds(monkeypatch, capsys):
    import numpy as np

    from proto.lif.experiment import EARLY_ALPHA, EARLY_FIRST
    from proto.report import paired_test

    def measure(bench, info, condition):  # a seed's value: clearly higher in "full", the same in "same"
        noise = np.random.default_rng(bench[1]).normal()
        return {"x": noise + (2.0 if condition == "full" else 0.0), "trace": bench}

    class Fake(Experiment):
        def results(self, jobs, built=None, keep=None):
            ran.append(jobs)
            return [self._measure(job, None, job[0]) for job in jobs]

        def fingerprints(self, names=None, built=None):
            return ""

    ran = []
    e = Fake("LE", None, None, measure, ("full", "lesion", "same"), ("x",), range(100, 140), with_condition=True,
             contrasts=(("x", "full", "lesion"),))
    rows = e.main("early")
    out = capsys.readouterr().out
    assert [len(r) for r in rows.values()] == [EARLY_FIRST] * 3 and len(ran) == 1  # every condition on the same seeds
    assert f"{EARLY_FIRST} of 40 seeds run (100 to {99 + EARLY_FIRST}), stopped early" in out
    assert "x: full - lesion = +2.00 ± 0.00" in out
    # a contrast that is no difference runs every seed, a few at a time
    ran.clear()
    e = Fake("LE", None, None, measure, ("full", "lesion", "same"), ("x",), range(100, 140), with_condition=True,
             contrasts=(("x", "full", "lesion"), ("x", "lesion", "same")))
    rows = e.main("to the end")
    out = capsys.readouterr().out
    assert [len(r) for r in rows.values()] == [40] * 3 and [len(j) for j in ran] == [36] + [12] * 7
    assert "40 of 40 seeds run (100 to 139), all of them" in out and "(not under 0.0063)" in out
    # every seed at once when asked, or when the conditions run leave no contrast
    ran.clear()
    monkeypatch.setenv("LE_FULL", "1")
    assert len(e.main("full")["full"]) == 40 and len(ran) == 1
    monkeypatch.delenv("LE_FULL")
    monkeypatch.setenv("LE_ONLY", "full,same")
    assert e.looks(["full", "same"]) == ([], [])
    # the test itself: Student's t on the differences, pairs with a value missing left out
    n, mean, se, t, p = paired_test([1.0, 2.0, 3.0, None, 5.0], [0.0, 2.0, 1.0, 4.0, float("nan")])
    assert (n, mean) == (3, 1.0) and abs(t - 3 ** 0.5) < 1e-9 and abs(p - 0.2254) < 1e-4
    assert paired_test([1, 1, 1], [0, 0, 0])[3:] == (float("inf"), 0.0) and paired_test([1, 1], [1, 1])[4] == 1.0
    assert EARLY_ALPHA == 0.05


def test_a_gpu_batch_is_sized_by_the_circuit_when_asked(monkeypatch):
    from proto.lif.experiment import BATCH_NEURONS

    c = LIFConfig()
    calls = []

    def build(condition):
        calls.append(condition)
        return c, motifs.source(c, "a", BATCH_NEURONS // (3 if condition == "small" else 1) - 5)

    e = Experiment("LB", build, None, None, ("small", "large"), (), range(4))
    jobs = [(name, s) for name in ("small", "large") for s in range(4)]
    assert e.batch_size(jobs) == 8  # as before: every job as one network
    monkeypatch.setenv("LB_GPU", "3")
    assert e.batch_size(jobs) == 3
    monkeypatch.setenv("LB_GPU", "auto")
    built = {}
    assert e.batch_size(jobs[:4], built) == 3 and e.batch_size(jobs, built) == 1  # by the largest circuit
    assert calls == ["small", "large"]  # each condition built once
