"""Protocols written as text (`proto.lif.lang.runner.protocol`): L62's gives the events of its Python schedule seed by seed
and the same measures, and a small experiment written as text runs on Brian2 from its folder."""

import pickle
from pathlib import Path

import numpy as np

from proto.experiments import on_path
from proto.lif.lang.runner.protocol import experiment, protocol, translate

TOKENS = Path(__file__).parent.parent / "experiments" / "lif" / "08_tokens"
NAMES = {"obj": "object", "rel": "relation", "orig": "origin", "clear_ans": "clear_answer", "ans": "answer"}


def renamed(name: str) -> str:
    """A population of L62's Python protocol by the name its text form gives it (`obj_3` is `object_3`)."""
    stem, _, rest = name.partition("_") if name.split("_")[-1].isdigit() else (name, "", "")
    return NAMES.get(stem, stem) + (f"_{rest}" if rest else "") if stem in NAMES else NAMES.get(name, name)


def test_lines_of_the_protocol():
    code = translate('pulse a, b[2] for SHOW\nwait SHOW + GAP\nread answer over 100 above 20 as "one" expect 3')
    assert code.splitlines() == ["_pulse([a, b[2]], SHOW)", "_wait(SHOW + GAP)",
                                 '_read(answer, 100, 20, "one", 3, None)']
    assert translate("on cue at 30 mV" + chr(10) + "pulse a for SHOW at 80 Hz").splitlines() == [
        "_switch([cue], True, 30)", "_pulse([a], SHOW, _hz(80))"]


def test_l62_s_protocol_gives_its_python_schedule_and_measures():
    on_path()
    import l62_lif_bound_links as l62

    spec = protocol(TOKENS / "l62_bound_links")
    assert (spec.name, spec.conditions, spec.keys) == ("L62T", list(l62.CONDITIONS), list(l62.KEYS))
    for condition in l62.CONDITIONS:
        for seed in list(l62.SEEDS)[:8] + [0, 1]:
            events, end, info = spec.schedule((condition, seed))
            theirs, their_end, their_info = l62.schedule((condition, seed))
            assert events == [(t, renamed(n), on) for t, n, on in theirs] and end == their_end
            assert [r["window"] for r in info["reads"]] == their_info["reads"]
            assert [(r["kind"], r["expected"]) for r in info["reads"]] == [(k, e) for _, _, e, k in their_info["plan"]]

    class Bench:  # rates at random, the same for both measures
        def __init__(self):
            self.rng, self.memo = np.random.default_rng(0), {}

        def rate(self, name, t0, t1):
            return self.memo.setdefault((renamed(name), t0, t1), float(self.rng.choice([0, 5, 30, 60, 90])))

    events, end, info = spec.schedule(("bound", 100))
    _, _, their_info = l62.schedule(("bound", 100))
    bench = Bench()
    mine, theirs = spec.measure(bench, info), l62.measure(bench, their_info)
    assert all(mine[k] == theirs[k] or (np.isnan(mine[k]) and np.isnan(theirs[k])) for k in spec.keys)


def test_a_small_experiment_written_as_text_runs_from_its_folder(tmp_path):
    (tmp_path / "circuit.net").write_text("input tonic, a, b\nboth = a & b\n", encoding="utf-8")
    (tmp_path / "circuit.consts").write_text("", encoding="utf-8")
    (tmp_path / "circuit.params").write_text("both : w_relay=10, w_hold=30\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text('''experiment LXT
conditions "full"
seeds "LXT"
measure on = correct("both")
measure off = correct("one")
schedule:
    on tonic
    off recording
    wait 100
    on a
    wait 300
    read both over 200 above 10 as "one" expect None
    on b
    wait 300
    read both over 200 above 10 as "both" expect 0
''', encoding="utf-8")
    e = experiment(tmp_path)
    pickle.dumps(e.run)  # sent to the processes that run the jobs on Brian2
    result = e.run(("full", 0))
    assert result["on"] == 1.0 and result["off"] == 1.0


def test_the_playground_recalls_the_light_shown_and_its_page_says_so():
    from proto.lif.lang.viewer.view import record_run

    run = record_run(Path(__file__).parent.parent / "experiments" / "playground", "intact", 0)
    assert run["expect"].count("given") == 4 and "2 expected, 2 given" in run["expect"]
    assert all(f"{a} expected, {a} given" in run["expect"] for a in ("0", "1", "2", "none"))
    assert "seen_0" in run["activity"]["rates"] and run["blueprint"]["nodes"] and run["rates"] == {}
    whole, reads = run["windows"][0], run["windows"][1:]
    assert whole["t0"] == 0 and len(reads) == 4 and all("expected" in w["label"] for w in reads)
    groups = sum(len(line["groups"]) for line in run["lines"])
    assert all(len(w["rates"]) == groups for w in run["windows"])
    assert any(line["file"] == "playground/circuit.net" for line in run["lines"])


def test_a_folder_is_named_from_here_from_experiments_or_by_its_name():
    from proto.lif.lang.viewer.page import resolve

    root = Path(__file__).parent.parent / "experiments"
    folder = root / "lif" / "08_tokens" / "l64_bound_walk"
    assert resolve("lif/08_tokens/l64_bound_walk") == resolve("l64") == resolve("L64") == resolve(str(folder))
    assert resolve("playground") == (root / "playground").resolve()


def test_l63_written_as_text_is_its_network_and_its_protocol():
    on_path()
    import l63_lif_superposed_links as l63
    from proto.lif.circuit import shape
    from proto.lif.lang import compile_net

    for condition in l63.CONDITIONS:
        c, net, _ = compile_net(TOKENS / "l63_superposed_links", condition)
        assert shape(net.circuit(condition), c) == shape(*reversed(l63.build(condition)))
    spec = protocol(TOKENS / "l63_superposed_links")
    assert (spec.conditions, spec.keys) == (list(l63.CONDITIONS), list(l63.KEYS))
    for condition in l63.CONDITIONS:
        for seed in list(l63.SEEDS)[:5] + [0]:
            events, end, info = spec.schedule((condition, seed))
            theirs, their_end, their_info = l63.schedule((condition, seed))
            assert events == [(t, renamed(n), on) for t, n, on in theirs] and end == their_end
            assert [(r["kind"], r["expected"]) for r in info["reads"]] == [(k, e) for _, _, e, k in their_info["plan"]]


def test_the_rates_of_the_playground_are_shown_beside_its_lines_and_its_gates_checked_for_leaks():
    from proto.lif.lang.viewer.rates import leaks, rates_by_line, run_one

    bench, net, logic, reads, end = run_one(Path(__file__).parent.parent / "experiments" / "playground", "intact", 0,
                                            gpu=False)
    shown = rates_by_line(bench, logic, 0.0, end)
    assert "playground/circuit.net" in shown and "seen_{k}" in shown and "Hz" in shown
    found = leaks(bench, net, 0.0, end)
    assert all(rate > 5 and hold is not None for _, rate, _, _, _, hold in found)


def test_an_input_fires_at_the_drive_or_rate_its_role_or_the_protocol_gives(tmp_path):
    from proto.lif.lang import compile_net
    from proto.lif.lang.viewer.rates import run_one
    from proto.lif.motifs import drive_for

    lib = (Path(__file__).parent.parent / "experiments" / "lib" / "inputs").as_posix()
    (tmp_path / "circuit.net").write_text("input tonic, a, b, c, d\n", encoding="utf-8")
    (tmp_path / "circuit.params").write_text(f'use "{lib}"\na : rate=100\nb : SLOW_INPUT\n', encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment DRV\nconditions "intact"\nseeds "DRV"\nmeasure wrong = wrong()\n'
        "schedule:\n    on a, b, c\n    pulse d for 1000 at 35 mV\n    wait 1000\n    on d at 150 Hz\n    wait 1000\n",
        encoding="utf-8")
    _, net, _ = compile_net(tmp_path)
    assert net.drives["c"] == 25 and abs(net.drives["a"] - drive_for(100)) < 1e-9 and net.drives["b"] < 20
    events, end, _ = protocol(tmp_path).schedule(("intact", 0))
    assert (0.0, "d", 35) in events and (1000.0, "d", False) in events
    bench, *_ = run_one(tmp_path, "intact", 0, gpu=False)
    rate = {n: bench.rate(n, 200, 1000) for n in "abcd"}
    assert 85 < rate["a"] < 115 and 12 < rate["b"] < 28 and 38 < rate["c"] < 57
    assert 75 < rate["d"] < 100 and 135 < bench.rate("d", 1200, 2000) < 165


def test_l65a_s_four_keys_keep_every_identity_read_with_another_key_off_every_identity():
    import numpy as np

    from proto.lif.lang.compiler.compile import _values

    v = _values(TOKENS / "l65a_four_relations", "soft")
    ids, keys, n = v["IDS"], [np.array(k) for k in v["KEY"]], v["ID_UNITS"]
    assert (len(ids), len(keys), n) == (12, 4, 24)
    for r, stored in enumerate(keys):
        for s, read in enumerate(keys):
            if r != s:
                back = np.argsort(read)[stored]  # a unit stored with r, read back through s
                assert all(len({int(back[u]) for u in a} & set(b)) <= 1 for a in ids for b in ids)


def test_a_slice_of_the_report_seeds_is_named_as_such(monkeypatch):
    import pytest

    from proto.lif.lang.runner.protocol import _seeds

    monkeypatch.setenv("SLC_SEEDS", "report:112:115")
    assert _seeds("SLC") == [112, 113, 114]
    for text in ("112:115", "report:98:101"):  # not named as report seeds; not all report seeds
        monkeypatch.setenv("SLC_SEEDS", text)
        with pytest.raises(SystemExit):
            _seeds("SLC")


def test_a_weight_read_now_is_that_of_the_moment(tmp_path, monkeypatch):
    (tmp_path / "circuit.net").write_text("input go, quiet\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment WNO\nconditions "intact"\nseeds "WNO"\nmeasure n = len(reads("now"))\n'
        "schedule:\n    wait 100\n    read weight now of go onto quiet as \"now\" label 1\n    pulse go for 250 at 150 Hz\n"
        "    wait until go within 1000\n    read weight now of go onto quiet as \"now\" label 2\n    wait 100\n"
        "    read weight of go onto quiet as \"end\"\n", encoding="utf-8")
    from proto.lif.sim.brian import Bench

    monkeypatch.setattr(Bench, "weights", lambda self, a, b: __import__("numpy").array([[self.t]]))  # the time as the weight
    trace = experiment(tmp_path).run(("intact", 100))["trace"]
    (_, _, _, first, _), (_, _, _, second, _), (_, _, _, end, _) = trace
    assert first == 100 and 200 <= second < end, trace


def _waiting(tmp_path):
    (tmp_path / "circuit.net").write_text("input go, quiet\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment LIV\nconditions "intact"\nseeds "LIV"\nmeasure seen = correct("a")\nmeasure none = correct("b")\n'
        "schedule:\n    wait 300\n    pulse go for 2000 at 150 Hz\n    wait until quiet, go within 5000\n"
        '    read go at onset of go over waited above 20 as "a" expect (0 if which == go else 1) label waited\n'
        "    wait until quiet within 600\n"
        '    read quiet at onset of quiet over waited above 20 as "b" expect which label waited\n', encoding="utf-8")
    return experiment(tmp_path)


def test_a_protocol_that_waits_on_the_network_goes_on_once_a_population_holds_on_brian2_and_the_gpu(
        tmp_path, monkeypatch):
    import pytest

    e = _waiting(tmp_path)
    assert e.live is not None
    with pytest.raises(RuntimeError, match="wait until"):
        protocol(tmp_path).schedule(("intact", 100))  # a fixed schedule cannot wait
    monkeypatch.setenv("LIV_GPU", "2")
    rows = {"Brian2": [e.run(("intact", s)) for s in (100, 101)]}
    try:
        rows["GPU"] = e.run_gpu([("intact", 100), ("intact", 101)])
    except ImportError:  # no GPU here
        pass
    for sim, rs in rows.items():
        for r in rs:
            assert r["seen"] == 1.0 and r["none"] == 1.0, (sim, r)
            (_, go, _, _, at), (_, quiet, _, got, _) = r["trace"]
            assert 100 <= go <= 250 and at is not None and at < go, (sim, r)  # held 100 ms, on the next tick
            assert quiet == 600 and got is None, (sim, r)  # nothing held: the whole wait


def test_a_wait_on_other_populations_than_the_wait_before_looks_at_nothing_earlier(tmp_path):
    # `quiet` holds between the first wait's end and the second wait's start, and has let go by then: looking back
    # to the first wait's end, the second wait ended before it began and the clock went back (L83, seed 12).
    (tmp_path / "circuit.net").write_text("input go, quiet\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment LIW\nconditions "intact"\nseeds "LIW"\nmeasure whole = correct("late")\n'
        "schedule:\n    pulse go for 250 at 150 Hz\n    wait until go within 1000\n"
        "    pulse quiet for 200 at 150 Hz\n    wait 600\n    before = waited\n    wait until quiet within 500\n"
        '    score waited as "late" expect 500 label which\n', encoding="utf-8")
    r = experiment(tmp_path).run(("intact", 100))
    assert r["whole"] == 1.0, r


def test_a_wait_from_now_looks_at_nothing_earlier_though_on_the_populations_of_the_wait_before(tmp_path):
    # L113: `quiet` ends the first wait, lets go, and holds again 500 ms before the second wait starts. Looking back
    # to the first wait's end, the second ended at that onset and the schedule's clock went back; `from now` it runs
    # its whole window.
    def late(tail):
        (tmp_path / "circuit.net").write_text("input go, quiet\n", encoding="utf-8")
        (tmp_path / "circuit.protocol").write_text(
            'experiment LIX\nconditions "intact"\nseeds "LIX"\nmeasure whole = correct("late")\n'
            "schedule:\n    pulse quiet for 250 at 150 Hz\n    wait until quiet, go within 1000\n"
            "    wait 300\n    pulse quiet for 200 at 150 Hz\n    wait 800\n    before = now()\n"
            f"    wait until quiet, go within 500{tail}\n"
            '    score now() - before as "late" expect 500 label which\n', encoding="utf-8")
        return experiment(tmp_path).run(("intact", 100))

    assert late(" from now")["whole"] == 1.0
    (tmp_path / "x").mkdir()
    tmp_path = tmp_path / "x"
    assert late("")["whole"] == 0.0  # as a walk's loop of waits reads it: the onset in between counts


def test_mean_averages_the_numbers_a_protocol_scored():
    from proto.lif.lang.runner import protocol as p

    p._current[:] = [("cover", None, 0.5, 0), ("cover", None, 1.0, 1), ("cover", None, None, 2), ("other", 1, 1, 3)]
    try:
        assert p.mean("cover") == 0.75 and np.isnan(p.mean("none"))
    finally:
        p._current.clear()


def test_a_read_of_a_rate_gives_a_number_and_a_measure_can_pair_the_reads_of_two_kinds(tmp_path):
    # L113: the rate of a population as a read, and a measure of the protocol's own over its reads (`reads`)
    (tmp_path / "circuit.net").write_text("input a, b\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment RAT\nconditions "intact"\nseeds "RAT"\nmeasure hz = mean("hz")\n'
        'def above(hz):\n    return float(np.mean([g > hz for _, _, g in reads("hz")]))\n'
        "measure loud = above(100)\n"
        "schedule:\n    for mv in (80, 150):\n        pulse a for 500 at mv Hz\n        wait 500\n"
        '        read rate of a over 400 as "hz" label mv\n        wait 200\n', encoding="utf-8")
    assert translate('read rate of a over 400 as "hz" label mv') == '_read(a, 400, 0, "hz", None, mv, rate=True)'
    r = experiment(tmp_path).run(("intact", 100))
    (_, low, _, got_low, _), (_, high, _, got_high, _) = r["trace"]
    assert (low, high) == (80, 150) and 65 < got_low < 95 and 130 < got_high < 170, r
    assert r["loud"] == 0.5 and abs(r["hz"] - (got_low + got_high) / 2) < 1e-9, r


def test_a_protocol_uses_another_s_constants_and_functions_not_its_header_or_schedule(tmp_path):
    from proto.lif.lang.runner.protocol import expand

    (tmp_path / "base").mkdir()
    (tmp_path / "base" / "circuit.protocol").write_text(
        'experiment BASE\nconditions "a"\nmeasure one = correct("one")\nN = 3\n\ndef show(o):\n    pulse cue for 50\n'
        '\n    wait 100\n\nschedule:\n    on tonic\n\n    show(1)\nAFTER = 4\n', encoding="utf-8")
    (tmp_path / "next").mkdir()
    path = tmp_path / "next" / "circuit.protocol"
    path.write_text(f'experiment NEXT\nuse "../base"\nschedule:\n    show(N)\n',
                    encoding="utf-8")
    assert expand(path).splitlines() == ["experiment NEXT", "N = 3", "", "def show(o):", "    pulse cue for 50", "",
                                         "    wait 100", "", "AFTER = 4", "schedule:", "    show(N)"]


def test_an_expectation_is_a_line_of_the_protocol_and_records_its_window():
    from proto.lif.lang.runner.protocol import recorded

    assert translate("expect run, found silent over 100 below 2 label d").splitlines() == [
        "_expect([run, found], \"silent\", 100, 2, d, 'expect run, found silent over 100 below 2 label d', 1)"]
    assert translate('x = 1\nexpect "t_*_at" fires over W').splitlines()[1] == (
        "_expect([\"t_*_at\"], \"fires\", W, None, None, 'expect \"t_*_at\" fires over W', 2)")
    # recording: off from 0, a read's window [400, 500], an expectation's [300, 450] and one at [800, 900]
    events = [(0.0, "a", True), (0.0, "recording", False), (400.0, "recording", True), (500.0, "recording", False)]
    assert recorded(events, [(300.0, 450.0), (820.0, 900.0)]) == [
        (0.0, "a", True), (0.0, "recording", False), (300.0, "recording", True), (500.0, "recording", False),
        (850.0, "recording", True), (900.0, "recording", False)]
    assert recorded(events, []) == events


def test_a_run_names_the_expectations_that_failed_and_what_it_saw(tmp_path):
    from proto.lif.lang.viewer.rates import run_one
    from proto.lif.lang.runner.run import failures

    (tmp_path / "circuit.net").write_text("input tonic, a, b\ninput x : 2\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment EXP\nconditions "intact"\nseeds "EXP"\nmeasure kept = expected()\nmeasure held = expected("holds")\n'
        "schedule:\n    off recording\n    on a, x[1]\n    wait 600\n"
        "    expect a, x fires over 500\n    expect b silent over 500\n    expect a holds over 500\n"
        '    expect "x_*" silent over 500\n    pulse b for 200\n    wait 400\n'
        "    expect b silent over 400 label 7\n    expect b fires over 300 above 200\n", encoding="utf-8")
    spec = protocol(tmp_path)
    events, _, info = spec.schedule(("intact", 0))
    assert (0.0, "recording", False) in events and (100.0, "recording", True) in events
    expects: list = []
    run_one(tmp_path, "intact", 0, gpu=False, expects=expects)
    ok = [e["ok"] for e in expects]
    assert ok == [True, True, True, False, False, False], [(e["text"], e["detail"]) for e in expects]
    assert "x_1" in expects[3]["detail"] and "x_0" not in expects[3]["detail"]
    assert "b " in expects[4]["detail"] and "from 600 ms" in expects[4]["detail"]
    assert "not over 200" in expects[5]["detail"] and "holds at" in expects[2]["detail"]
    row = experiment(tmp_path).run(("intact", 0))  # recorded over the expectations' windows only, as a read's
    assert [e["ok"] for e in row["expects"]] == ok and row["kept"] == 0.5 and row["held"] == 1.0
    lines = failures([row, row], [3, 4])
    assert lines[0] == "    expectations failed (6 of 12):"
    assert lines[1].startswith('    line 13: expect "x_*" silent over 500  failed 2 of 2, seeds 3, 4')
    assert any("seed 3, 600 to 1000 ms, 7: b " in line for line in lines)


def test_a_watched_population_firing_outside_its_windows_is_listed_with_the_read_it_follows(tmp_path):
    from proto.lif.lang.runner.protocol import outside
    from proto.lif.lang.viewer.rates import run_one

    (tmp_path / "circuit.net").write_text("input tonic, a, b\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment LEAK\nconditions "intact"\nseeds "LEAK"\nmeasure kept = expected()\nwatch a, b\n'
        "schedule:\n    pulse a for 300\n    allow a for 300\n    wait 600\n    pulse b for 200\n    wait 200\n"
        "    expect b fires over 200\n    pulse a for 200\n    wait 400\n", encoding="utf-8")
    kept: dict = {}
    bench, _, _, _, end = run_one(tmp_path, "intact", 0, gpu=False, keep=kept)
    assert list(kept["spec"].watched) == ["a", "b"] and kept["info"]["allowed"][0]["window"] == (0.0, 300.0)
    found = outside(bench, kept["spec"], kept["info"], end)
    assert [(f["name"], f["t0"], f["t1"]) for f in found] == [("a", 800.0, 1000.0)], found
    assert found[0]["rate"] > 20 and found[0]["context"] == "after line 12 expect b fires over 200"


def test_a_timeline_shows_the_inputs_switched_the_populations_that_start_and_stop_and_the_reads(tmp_path):
    from proto.lif.lang.viewer.rates import run_one
    from proto.lif.lang.viewer.timeline import fold, inputs_of, shown, timeline

    (tmp_path / "circuit.net").write_text("input tonic, a\nseen = any(a)\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment TL\nconditions "intact"\nseeds "TL"\nmeasure one = correct("one")\n'
        'schedule:\n    wait 200\n    pulse a for 300\n    wait 300\n    read seen over 200 as "one" expect 0\n'
        "    wait 400\n    expect seen fires over 100\n", encoding="utf-8")
    expects: list = []
    kept: dict = {}
    bench, net, _, _, end = run_one(tmp_path, "intact", 0, gpu=False, expects=expects, keep=kept)
    names = shown(bench.sizes, inputs_of(net.circuit("intact")))
    assert names == ["seen"]
    answers = kept["spec"].measure(bench, {**kept["info"], "expects": []})["trace"]
    lines = timeline(bench, kept["events"], kept["info"], names, 0.0, end, expects, answers)
    text = [t for _, t in lines]
    assert lines[0] == (200.0, "on a") and (500.0, "off a") in lines
    assert any(t.startswith("+ seen") for t in text) and "- seen" in text
    assert "read one: seen 0, 0 expected" in text
    assert any(t.startswith("FAIL line 11: expect seen fires over 100") for t in text)
    assert fold(["taken_3", "link_3_1", "link_3_4", "gap"]) == "taken 3, link 3_1, 3_4, gap"


def test_a_diff_names_the_populations_that_diverge_first_between_two_runs(tmp_path):
    from proto.lif.lang.viewer.diff import divergences, inputs_differ, run, side

    for name, at in (("a", 200), ("b", 600)):
        (tmp_path / name).mkdir()
        (tmp_path / name / "circuit.net").write_text("input tonic, x\nseen = any(x)\n", encoding="utf-8")
        (tmp_path / name / "circuit.protocol").write_text(
            f'experiment DF\nconditions "intact"\nseeds "DF"\nmeasure w = wrong()\n'
            f"schedule:\n    wait {at}\n    pulse x for 200\n    wait {1200 - at}\n", encoding="utf-8")
    assert side("L65:no search@3") == ("L65", "no search", 3) and side("D:/dev/x@2") == ("D:/dev/x", None, 2)
    bench_a, kept_a, end, _ = run(str(tmp_path / "a"), None, 0, False, None, [])
    bench_b, kept_b, _, _ = run(str(tmp_path / "b"), None, 0, False, None, [])
    assert inputs_differ(kept_a["events"], kept_b["events"])[0].strip().startswith("200 ms  x on in A only")
    found = divergences(bench_a, bench_b, ["seen"], 0.0, end)
    assert len(found) == 1 and found[0]["on"] == "A" and 200 <= found[0]["t"] <= 300, found
    same, kept_c, _, _ = run(str(tmp_path / "a"), None, 0, False, None, [])
    assert divergences(bench_a, same, ["seen"], 0.0, end) == []


def test_a_run_resumed_from_its_checkpoint_on_the_gpu_is_the_run_in_one_go(tmp_path, monkeypatch, capsys):
    import pytest

    pytest.importorskip("cupy")
    from proto.lif.lang.runner import checkpoint
    from proto.lif.lang.viewer.rates import run_one

    monkeypatch.setattr(checkpoint, "FOLDER", tmp_path / "saved")
    (tmp_path / "c").mkdir()
    (tmp_path / "c" / "circuit.net").write_text("input tonic, a, b\nseen = any(a, b)\n", encoding="utf-8")
    (tmp_path / "c" / "circuit.protocol").write_text(
        'experiment CK\nconditions "intact"\nseeds "CK"\nmeasure w = wrong()\n'
        "schedule:\n    wait 120\n    pulse a for 300\n    wait 500\n    on b\n    wait 300\n    off b\n    wait 200\n",
        encoding="utf-8")
    folder = tmp_path / "c"
    whole, *_ = run_one(folder, None, 3, gpu=True)
    first, *_ = run_one(folder, None, 3, gpu=True, checkpoint=830)  # saved at 850 (a tick), b turned on at 920
    again, *_ = run_one(folder, None, 3, gpu=True, checkpoint=830)  # loaded
    out = capsys.readouterr().out
    assert "checkpoint saved" in out and "the checkpoint saved before" in out
    assert len(list((tmp_path / "saved").glob("*.npz"))) == 1
    for name in ("seen", "b"):  # the tools read from the checkpoint on: a loaded one keeps no spikes before it
        after = whole.spike_times(name)[whole.spike_times(name) >= 850]
        assert len(after) > 0 and np.array_equal(after, again.spike_times(name))
        assert np.array_equal(whole.spike_times(name), first.spike_times(name))


def test_a_failed_question_is_put_down_to_its_first_cause_in_time_and_counted_by_condition(tmp_path):
    from proto.lif.lang.runner.triage import histogram, lines

    assert translate('cause "late" if onset(found) over W').splitlines() == [
        "_cause(\"late\", 'onset(found)', W, 1, locals())"]
    assert translate("expect a silent over 50 label d cause \"a on\"").splitlines()[0].endswith(", 1, cause=\"a on\")")
    assert translate("question = 3").splitlines() == ["question = 3"]  # Python, not a question
    (tmp_path / "circuit.net").write_text("input tonic, a, b\ninput answer : 2\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment TRI\nconditions "intact"\nseeds "TRI"\nmeasure right = correct("q")\njudge "q"\n'
        "def ask(i, wrong):\n"
        '    question "n" + str(i)\n'
        "    if wrong:\n        pulse b for 100\n        on answer[0]\n        wait 200\n        pulse a for 300\n"
        "    else:\n        on answer[1]\n    wait 400\n"
        '    read answer over 300 above 20 as "q" expect 1 label i\n'
        "    off answer[0], answer[1]\n"
        '    expect a silent over 300 cause "a fired"\n'
        '    cause f"b fired in {i}" if first(b) over 600\n'
        '    cause "never" if rate(b) > 500\n'
        '    read answer over 100 as "other" expect 0\n'  # not judged: its failure fails nothing
        "    wait 100\n"
        "schedule:\n    off recording\n    ask(0, False)\n    ask(1, True)\n", encoding="utf-8")
    spec = protocol(tmp_path)
    assert spec.triaged and spec.judged == ["q"]
    row = experiment(tmp_path).run(("intact", 0))
    q0, q1 = row["questions"]
    assert (q0["label"], q0["failed"], q0["causes"]) == ("n0", False, [])
    assert q1["label"] == "n1" and q1["failed"] and q1["kind"] == "q"
    assert [c["cause"] for c in q1["causes"]] == ["b fired in 1", "a fired"], q1  # b at 500 ms, a at 800 ms
    assert q1["causes"][0]["time"] == 500 and q1["causes"][1]["time"] == 800
    shown = histogram([row, row], [3, 4])
    assert shown[0] == "    triage: 2 of 4 questions failed, first cause of each:"
    assert shown[1].split()[:4] == ["2", "b", "fired", "in"] and "a fired 2" in shown[2]
    listed = lines([row], [3])
    assert listed[0].split()[:5] == ["seed", "3", "n1", "q", "FAIL"] and "then a fired at 800 ms" in listed[1]
    assert listed[0].endswith("(q: 0, not 1)") and shown[-1] == "      on seeds 3, 4"


def test_a_failed_question_with_no_cause_is_put_down_to_what_went_wrong_before_it():
    from proto.lif.lang.runner.triage import UNEXPLAINED, histogram, lines, reason

    def q(label, kind, failed, *causes):
        return {"label": label, "kind": kind, "failed": failed, "window": [0, 100], "wrong": [[kind, True, False]] * failed,
                "causes": [{"cause": c, "time": 50, "detail": ""} for c in causes]}

    qs = [q("goal 1", "goal", False, "the walk was lost"), q("solved 1", "solved 1", True),
          q("goal 2", "goal", False), q("solved 2", "solved 2", True),        # nothing wrong since "solved 1"
          q("goal 3", "goal", False), q("unknown 3", "unknown", True), q("solved 3", "solved 3", True)]
    assert [reason(qs, i) for i in (1, 3, 5, 6)] == ["earlier: the walk was lost", UNEXPLAINED,
                                                     "earlier: the walk was lost", "earlier: unknown wrong"]
    shown = histogram([{"questions": qs}, {"questions": qs[:1]}], [7, 8])
    assert shown[0].startswith("    triage: 4 of 8 questions failed") and shown[-1] == "      on seeds 7 (4)"
    listed = lines([{"questions": qs}], [7])
    assert listed[0].endswith("earlier: the walk was lost, question goal 1 (solved 1: False, not True)")


def test_a_run_keeps_its_rows_and_the_triage_reads_them_without_a_run(tmp_path, monkeypatch, capsys):
    import json

    from proto.lif.lang.runner import rows, run, triage

    (tmp_path / "circuit.net").write_text("input tonic\ninput answer : 2\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text(
        'experiment KEP\nconditions "intact", "other"\nseeds "KEP"\nmeasure right = correct("q")\njudge "q"\n'
        "schedule:\n    off recording\n"
        '    question "n0"\n    on answer[seed % 2]\n    wait 300\n'
        '    read answer over 200 above 20 as "q" expect 1\n    cause "an even seed" if seed % 2 == 0\n',
        encoding="utf-8")
    monkeypatch.setenv("KEP_SEEDS", "0,1")
    monkeypatch.setattr(rows, "ROWS", tmp_path / "rows")
    run.main([str(tmp_path), "--strict"])  # a question that failed is not an expectation that failed
    out = capsys.readouterr().out
    (kept,) = (tmp_path / "rows").iterdir()
    assert kept.name.startswith("KEP_") and kept.name in out and "      on seeds 0\n" in out
    data = json.loads(kept.read_text(encoding="utf-8"))
    assert data["circuits"].startswith("circuits: intact ") and list(data["rows"]) == ["intact", "other"]
    assert [(r["seed"], r["measures"]) for r in data["rows"]["intact"]] == [(0, {"right": 0.0}), (1, {"right": 1.0})]
    triage.main(["--from", str(kept), "--only", "other"])
    out = capsys.readouterr().out
    assert "an even seed at 300 ms (q: 0, not 1)" in out and "  other\n" in out and "  intact\n" not in out
    monkeypatch.setenv("KEP_ONLY", "intact")
    run.main([str(tmp_path), "--save", str(tmp_path / "mine.json")])
    assert list(rows.load(tmp_path / "mine.json")["rows"]) == ["intact"]
    # the rows are written as the batches come: a run stopped half way leaves those it had
    half = rows.Rows("KEP", "h", [0, 1], ["right"], path=tmp_path / "half.json")
    half.add([("intact", 0)], [{"right": float("nan"), "questions": [], "trace": [("q", None, 1, np.int64(0), None)]}])
    (row,) = rows.load(tmp_path / "half.json")["rows"]["intact"]
    assert row["measures"] == {"right": None} and row["trace"] == [["q", None, 1, 0, None]]
    # files `triage --save` wrote before held no seed in a row
    (tmp_path / "old.json").write_text(json.dumps({"header": "h", "seeds": [5], "rows": {"c": [{"questions": []}]}}),
                                       encoding="utf-8")
    assert rows.load(tmp_path / "old.json")["rows"]["c"][0]["seed"] == 5


def test_the_populations_a_protocol_may_read_are_those_its_text_names(tmp_path, monkeypatch):
    import ast

    from proto.lif.lang.runner.protocol import _Names, referenced

    names = ["answer_0", "answer_1", "found", "token_0_at", "token_1_at", "unit_0_3", "noise", "timer_clear", "other_2"]
    code = "\n".join(['_read(answer, 100)', '_until([found], 5)', '_expect(["token_*_at"], "fires")',
                      '_cause("gave up", "rate(timer_clear) > 5")', 'stored(f"unit_{k}")'])
    tree = _Names({"_read", "_until", "_expect", "_cause", "stored", "k"}).visit(ast.parse(code))
    assert referenced(tree, names) == names[:6] + ["timer_clear"]
    assert referenced(tree, names, ("other",)) == names[:6] + ["timer_clear", "other_2"]
    # a run on the GPU keeps the spikes of those alone, and gives the same reads; an experiment's own `watch` first
    e = _waiting(tmp_path)
    assert set(e.reads) == {"go", "quiet"}

    class Copy:
        sizes = {"go": 20, "quiet": 20, "tonic": 20}
        watched = None

        def watch(self, names):
            self.watched = list(names)

    copy = Copy()
    e._recorded(copy)
    assert sorted(copy.watched) == ["go", "quiet"]
    monkeypatch.setenv("LIV_RECORD_ALL", "1")
    copy = Copy()
    e._recorded(copy)
    assert copy.watched is None


def test_a_failed_question_is_given_the_command_that_runs_it_again_and_a_run_that_waits_stops_where_asked(tmp_path):
    from proto.lif.lang.runner.triage import lines
    from proto.lif.lang.viewer.rates import run_one

    rows = [{"questions": [{"label": "d1", "kind": "a", "failed": True, "window": [300, 2900],
                            "causes": [{"cause": "gave up", "time": 2800, "detail": ""}]},
                           {"label": "d2", "kind": "a", "failed": False, "window": [2900, 3500], "causes": []}]}]
    out = lines(rows, [100], again='run timeline X --condition "c" --gpu')
    assert out[-1].strip() == 'again, seed 100 d1: run timeline X --condition "c" --gpu --seed 100 --window 300:2900'
    assert len(out) == 2 and len(lines(rows, [100])) == 1
    # a seed of a protocol that waits, run again alone: the run it has in the experiment (a wait hears only what the
    # protocol records, though every spike is kept), stopped at the time asked
    e = _waiting(tmp_path)
    row = e.run(("intact", 100))
    kept = {}
    bench, _, _, reads, end = run_one(tmp_path, "intact", 100, gpu=False, keep=kept)
    again = kept["spec"].measure(bench, kept["info"])
    assert again["trace"] == row["trace"] and len(reads) == 2
    bench, _, _, reads, end = run_one(tmp_path, "intact", 100, gpu=False, until=reads[0]["window"][1])
    assert end == reads[0]["window"][1] and len(reads) == 1


def test_lib_kinds_names_the_ways_a_question_of_an_episode_ends_wrong():
    from proto.lif.lang.runner.protocol import Name, Run, _runtime
    from proto.lif.lang.runner.triage import evaluate

    spec = protocol(TOKENS.parent / "12_rules" / "l81_deduced_kind" / "1_questions")

    class Bench:
        sizes = {f"current_{k}": 20 for k in range(9)}

        def rate(self, name, t0, t1):
            return 90.0 if name == "current_4" else 0.0

    def found(asked, said, ended=True):
        run = Run(0)
        scope = {**spec.scope, **_runtime(run, spec.drives), "seed": 0, "condition": None}
        run.scope = scope
        exec(spec.program, scope)
        scope["ending_causes"](asked, None if said is None else Name(said), ended)
        return [(c["text"], got[1]) for c in run.causes if (got := evaluate(c, Bench(), spec.populations))]

    assert [found("goal", None), found("unknown", "doubt"), found("ready", "equipped")] == [[], [], []]
    assert found("ready", "doubt") == [("not known, with nothing lacking", "on token 4")]
    assert found("unknown", None) == [("an answer where none is known", "on token 4")]
    assert found("unknown", None, ended=False) == []


def test_report_seeds_are_asked_for():
    import pytest

    from proto.lif.lang.runner.run import asked_for

    asked_for([0, 12, 19], report=False)
    asked_for(range(100, 112), report=True)
    asked_for(range(140, 152), report=True)
    for seeds in ([3, 112], [139], [140], [179]):  # both sets, to their ends
        with pytest.raises(SystemExit, match="--report"):
            asked_for(seeds, report=False)


def test_the_second_report_seeds_are_named_never_a_default(monkeypatch):
    import pytest

    from proto.lif.config import MORE_REPORT_SEEDS, REPORT_SEEDS
    from proto.lif.lang.runner.protocol import _seeds
    from proto.lif.lang.runner.tune import seeds_of

    assert REPORT_SEEDS == range(100, 140) and not set(REPORT_SEEDS) & set(MORE_REPORT_SEEDS)
    monkeypatch.delenv("SEC_SEEDS", raising=False)
    monkeypatch.delenv("SEC_N", raising=False)
    assert list(_seeds("SEC")) == list(REPORT_SEEDS)
    monkeypatch.setenv("SEC_SEEDS", "report:140:152")
    assert _seeds("SEC") == list(range(140, 152))
    past = MORE_REPORT_SEEDS[-1]
    for text in ("140:152", "report:136:144", f"report:{past - 4}:{past + 7}"):  # not named as report seeds; over two sets; past the end
        monkeypatch.setenv("SEC_SEEDS", text)
        with pytest.raises(SystemExit):
            _seeds("SEC")
    with pytest.raises(SystemExit):
        seeds_of("140,141")


def test_a_read_takes_the_populations_its_condition_s_circuit_has(tmp_path):
    """A stem with fewer populations in one condition than in the first (S08: 16 units, or 4 written situations)."""
    (tmp_path / "circuit.consts").write_text('N = 2 if str(condition) == "few" else 4\n', encoding="utf-8")
    (tmp_path / "circuit.net").write_text("input tonic\ninput cue : N\n", encoding="utf-8")
    (tmp_path / "circuit.params").write_text("cue : rate=100\n", encoding="utf-8")
    (tmp_path / "circuit.protocol").write_text('''experiment FEW
conditions "many", "few"
seeds "FEW"
measure got = reads("cue")[0][2]
schedule:
    on cue[1]
    wait 200
    read cue over 150 above 20 as "cue" expect None
''', encoding="utf-8")
    from proto.lif.lang.runner.protocol import experiment

    e = experiment(tmp_path)
    assert e.run(("many", 0))["got"] == 1
    assert e.run(("few", 0))["got"] == 1
