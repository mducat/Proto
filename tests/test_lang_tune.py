"""proto.lif.lang.runner.tune: the settings tried, the paired comparison with the base and its verdict."""

import numpy as np
import pytest

from proto.lif.config import REPORT_SEEDS, SEARCH_SEEDS, TUNING_SEEDS, VALIDATION_SEEDS
from proto.lif.lang.runner import tune


def test_seeds_are_split_and_apart_from_the_report():
    assert sorted([*SEARCH_SEEDS, *VALIDATION_SEEDS]) == list(TUNING_SEEDS)
    assert not set(SEARCH_SEEDS) & set(VALIDATION_SEEDS)
    assert tune.seeds_of("search") == list(SEARCH_SEEDS) and tune.seeds_of("validation") == list(VALIDATION_SEEDS)
    assert tune.seeds_of("2:5") == [2, 3, 4] and tune.seeds_of("1,3") == [1, 3]
    with pytest.raises(SystemExit):
        tune.seeds_of(f"{REPORT_SEEDS[0]}:{REPORT_SEEDS[3]}")


def test_settings_one_knob_at_a_time_or_a_grid():
    knobs = {"A": ["1", "2"], "B": ["x"]}
    assert tune.settings_of(knobs, grid=False) == [{"A": "1"}, {"A": "2"}, {"B": "x"}]
    assert tune.settings_of(knobs, grid=True) == [{"A": "1", "B": "x"}, {"A": "2", "B": "x"}]
    assert tune.name_of({}) == "as written" and tune.name_of({"A": "1", "B": "x"}) == "A=1, B=x"


def test_paired_difference_ignores_what_the_seeds_share():
    seed_level = np.array([0.0, 0.5, 1.0, 0.25, 0.75, 0.5])     # spread between seeds, far above the effect
    base, other = seed_level, seed_level + np.array([0.1, 0.12, 0.08, 0.1, 0.11, 0.09])
    diff, se, n = tune.paired(base, other)
    assert n == 6 and diff == pytest.approx(0.1) and se < 0.01
    assert tune.verdict(diff, se) == "gain" and tune.verdict(-diff, se) == "loss"
    # the same means, unpaired: a difference of 0.1 between two sets whose error is about 0.15
    assert seed_level.std(ddof=1) / np.sqrt(6) > 0.1


def test_paired_skips_seeds_without_a_number_and_noise_is_noise():
    diff, se, n = tune.paired([0.5, np.nan, 1.0, 0.0], [1.0, 1.0, 0.5, 0.0])
    assert n == 3 and diff == pytest.approx(0.0)
    assert tune.verdict(0.0, 0.1) == "same"
    assert tune.verdict(0.15, 0.1) == "noise" and tune.verdict(0.25, 0.1) == "gain"
    assert tune.verdict(0.3, float("nan")) == "noise"            # one seed: no error, nothing shown
    assert tune.paired([np.nan], [1.0]) [2] == 0


def test_objective_a_measure_or_a_gain_over_a_control():
    conditions, keys = ["tokens", "types"], ["before", "past"]
    assert tune.objective_terms("before", conditions, keys) == [(1.0, "tokens", "before")]
    terms = tune.objective_terms("tokens:before - types:before", conditions, keys)
    assert terms == [(1.0, "tokens", "before"), (-1.0, "types", "before")]
    rows = {("tokens", 0): {"before": 0.75}, ("types", 0): {"before": 0.5},
            ("tokens", 1): {"before": 1.0}, ("types", 1): {"before": 1.0}}
    assert tune.objective(rows, terms, [0, 1]) == [0.25, 0.0]
    with pytest.raises(SystemExit):
        tune.objective_terms("nowhere", conditions, keys)


def test_table_judges_each_setting_against_the_base():
    seeds, keys = [0, 1, 2, 3], ["hit"]
    base = {("c", s): {"hit": v} for s, v in zip(seeds, [0.2, 0.4, 0.6, 0.8])}
    better = {("c", s): {"hit": v + d} for s, v, d in zip(seeds, [0.2, 0.4, 0.6, 0.8], [0.2, 0.18, 0.22, 0.2])}
    mixed = {("c", s): {"hit": v + d} for s, v, d in zip(seeds, [0.2, 0.4, 0.6, 0.8], [0.2, -0.2, 0.1, -0.05])}
    text, judged = tune.table([{}, {"K": "2"}, {"K": "3"}], [base, better, mixed], seeds, ["c"], keys,
                              [(1.0, "c", "hit")], 2.0)
    assert [j[3] for j in judged] == ["gain", "noise"]
    assert "as written" in text and "K=2" in text and "+0.20 ± 0.01" in text


def test_store_keys_tell_settings_circuits_and_simulators_apart(tmp_path):
    import json

    a = {"circuit": "f1", "protocol": "p", "knobs": {"K": "2"}, "condition": "c", "seed": 0, "simulator": "gpu",
         "measures": {"hit": 1.0}}
    b = {**a, "simulator": "brian2"}
    path = tmp_path / "x.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in (a, b, a)) + "\n", encoding="utf-8")
    assert len(tune.load(path)) == 2 and tune.load(tmp_path / "none.jsonl") == {}
