"""The suite (`proto.lif.suite`): its mirror task pairs with "as tuned" question by question, and a run is saved
and compared with another."""

import json
import os
import subprocess
import sys
import textwrap

import numpy as np

from proto.lif import suite

import l30_lif_relations as l30  # noqa: E402  (on the path through proto.lif.suite)
import l39_lif_path_search as l39  # noqa: E402


def test_the_mirror_draws_every_fact_reversed_in_its_place():
    for seed in range(5):
        forward = l30.draw(np.random.default_rng((seed, 39)), reversed_=False)
        backward = l30.draw(np.random.default_rng((seed, 39)), reversed_=True)
        assert backward == [(r, b, a) for r, a, b in forward]
        for r in range(l30.STORED):  # still a permutation with no fixed point, two relations nowhere equal
            step = {a: b for q, a, b in backward if q == r}
            assert sorted(step) == sorted(step.values()) == list(range(l30.IN_FACTS))
            assert all(a != b for a, b in step.items())
        assert all(len({b for q, a2, b in backward if a2 == a}) == l30.STORED for a in range(l30.IN_FACTS))


def test_every_linked_question_has_its_mirror_with_the_programs_reversed():
    swap = {p: l39.PROGRAMS.index((second, first)) for p, (first, second) in enumerate(l39.PROGRAMS)}
    for seed in range(5):
        rng = np.random.default_rng((seed, 39))
        forward = l39.questions_of(l30.draw(rng, reversed_=False), rng)
        rng = np.random.default_rng((seed, 39))
        backward = {(a, c): programs for a, c, programs in l39.questions_of(l30.draw(rng, reversed_=True), rng)}
        for a, c, programs in forward:
            if programs:
                assert backward[(c, a)] == {swap[p] for p in programs}


def test_agreement_against_chance():
    forward = {(0, 1): True, (0, 2): True, (1, 3): False, (2, 4): True}
    backward = {(1, 0): True, (2, 0): False, (3, 1): False}
    out = suite.mirrored(forward, backward)
    assert out["paired"] == 3 and np.isclose(out["agree"], 2 / 3)
    assert np.isclose(out["chance"], 2 / 3 * 1 / 3 + 1 / 3 * 2 / 3)
    assert suite.none_of([(0, 1, [0], 0, None), (0, 2, [], None, None), (0, 3, [1], 1, 1)]) == 1


FAKE = """
    from dataclasses import dataclass
    import os

    @dataclass(frozen=True)
    class Fake:
        name: str
        conditions: tuple
        keys: tuple
        seeds: range

        def results(self, jobs):
            reversed_ = os.environ["L30_REVERSED"] == "1"
            out = []
            for condition, seed in jobs:
                hit = condition == "whole" or seed % 2 == 0
                trace = [((1, 0) if reversed_ else (0, 1)) + ([0], 0 if hit else None, 0 if hit else None),
                         ((2, 0) if reversed_ else (0, 2)) + ([], None, None)]
                out.append({"linked": float(hit), "unlinked": 1.0, "trace": ([], trace)})
            return out

    EXPERIMENT = Fake("LF", ("whole", "lesioned"), ("linked", "unlinked"), range(3))
"""


def test_a_run_is_saved_and_compared(tmp_path, monkeypatch):
    (tmp_path / "fake_suite_circuit.py").write_text(textwrap.dedent(FAKE), encoding="utf-8")
    monkeypatch.setattr(suite, "OUT", tmp_path / "out")
    env = os.environ | {"PYTHONPATH": os.pathsep.join([str(tmp_path), os.environ.get("PYTHONPATH", "")]),
                         "PYTHONIOENCODING": "utf-8"}  # its tables print ± and −, which a pipe in cp1252 cannot take
    script = (f"import sys; sys.path.insert(0, {str(tmp_path)!r}); from proto.lif import suite; "
              f"from pathlib import Path; suite.OUT = Path({str(tmp_path / 'out')!r}); "
              "suite.main(sys.argv[1:])")
    done = subprocess.run([sys.executable, "-c", script, "fake_suite_circuit", "--seeds=4",
                           "--against=fake_suite_circuit:whole"], env=env, capture_output=True, text=True,
                          encoding="utf-8", check=True)
    assert "systematicity" in done.stdout and "failed" not in done.stdout, done.stdout
    saved = json.loads((tmp_path / "out" / "fake_suite_circuit.json").read_text(encoding="utf-8"))
    assert set(saved["tasks"]) == {"as tuned", "mirror"} and saved["seeds"] == [100, 101, 102, 103]
    assert [r["none"] for r in saved["tasks"]["as tuned"]["lesioned"]] == [0, 1, 0, 1]
    assert "lost 2" in done.stdout  # the lesion misses on seeds 101 and 103 what the whole finds


def test_awake_runs_its_block_and_lets_errors_through():
    import pytest

    from proto.awake import awake

    with awake():
        ran = True
    assert ran
    with pytest.raises(ValueError), awake():
        raise ValueError
