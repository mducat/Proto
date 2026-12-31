"""Emergent experiments (`experiments/emergent/sNN_<slug>/`, ids `S01`) and what the language gained for them: inhibition
whose weight is learned (`x until y balanced`), `facilitate` on `x += y`, `read weight of x onto y`."""

from pathlib import Path

import pytest

from proto.lif.lang import compile_net
from proto.lif.lang.compiler.lint import lint
from proto.lif.lang.experiments.ids import (EMERGENT, TRACES, description_of, find, gate_only, id_of, index, normal,
                                             pages_folder, title_of)
from proto.lif.lang.runner.protocol import experiment, translate

DOCS = Path(__file__).resolve().parents[1] / "docs" / "experiments" / "emergent"
S01 = EMERGENT / "s01_one_column"
S02 = EMERGENT / "s02_tone_learned"
S03 = EMERGENT / "s03_recruited_tokens"

NET = "input a, b\nbus x\nx += a\nx until b balanced\n"
PARAMS = "x.a : w=9, facilitate=(0.1, 700, 20)\nx.b : w=0, rate=5, eta=0.1, w_max=40\n"


def write(folder, net=NET, params=PARAMS, protocol=""):
    for name, text in (("net", net), ("params", params), ("protocol", protocol)):
        if text:
            (folder / f"circuit.{name}").write_text(text, encoding="utf-8")
    return folder


def test_emergent_ids_come_from_the_path():
    assert id_of(S01) == "S01" == normal("s1") and find("S01") == S01
    assert not gate_only(S01) and pages_folder(S01) == TRACES / "emergent"


def test_every_emergent_experiment_has_a_title_and_a_doc():
    for ident, folder in index().items():
        if ident.startswith("S"):
            assert title_of(folder) and description_of(folder), f"{ident}: no title or description"
            assert (DOCS / f"{folder.relative_to(EMERGENT).parts[0]}.md").is_file(), f"{ident}: no doc"


def test_a_balanced_inhibition_and_a_facilitating_input_are_the_motifs(tmp_path):
    _, net, _ = compile_net(write(tmp_path))
    by_ends = {(p.source, p.target): p for p in net.circuit().projections}
    learned, driven = by_ends["b", "x"], by_ends["a", "x"]
    assert learned.inhibitory and learned.weight == 0
    assert (learned.synapse.rule, learned.synapse.rate, learned.synapse.tau) == ("balance", 5, 20.0)
    assert not driven.inhibitory and driven.synapse.rule == "depress" and driven.synapse.decay == 700
    assert not lint(tmp_path)["weights"]  # a learned weight may start at 0


def test_a_balanced_inhibition_asks_for_its_rate(tmp_path):
    with pytest.raises(Exception, match="rate"):
        compile_net(write(tmp_path, params="x.a : w=9\nx.b : w=0, eta=0.1, w_max=40\n"))


def test_a_protocol_reads_a_weight(tmp_path):
    assert translate('read weight of b onto x as "w"') == '_weight(b, x, "w", None)'
    write(tmp_path, params=PARAMS.replace("w=0,", "w=3,"), protocol=(
        'experiment WGT\nconditions "intact"\nseeds "WGT"\nmeasure w = mean("w")\n'
        'schedule:\n    wait 50\n    read weight of b onto x as "w"\n'))
    assert experiment(tmp_path).run(("intact", 100))["trace"][0][3] == pytest.approx(3.0)


def test_the_operators_of_the_column_differ_only_by_the_drive_of_one_population():
    """S01's claim: the four benches run on one circuit, and the tones moved in the sweep move no weight."""
    shapes = {c: sorted((p.name, p.weight) for p in compile_net(S01, c)[1].circuit().projections)
              for c in ("column", "TONE_AND x0.8", "TONE_TIMER x1.2", "W_IN x1.2")}
    assert shapes["column"] == shapes["TONE_AND x0.8"] == shapes["TONE_TIMER x1.2"] != shapes["W_IN x1.2"]


def test_a_tone_moved_by_its_condition_reaches_the_bench():
    """The values a protocol takes from `.params` are its first condition's: S01 moves its tones itself."""
    from proto.lif.lang.runner.protocol import protocol

    spec = protocol(S01)
    spec = spec[0] if isinstance(spec, tuple) else spec

    def tones(condition):
        events = spec.schedule((condition, 0))[0]
        return {round(e[-1], 2) for e in events if "som" in e and isinstance(e[-1], float)}

    plain, moved = tones("frozen"), tones("frozen TONE_AND x0.8")
    assert 17.6 in plain and 14.08 in moved and 17.6 not in moved


def test_a_depressing_input(tmp_path):
    _, net, _ = compile_net(write(tmp_path, params=PARAMS.replace("facilitate=(0.1, 700, 20)", "depress=(0.5, 800)")))
    driven = next(p for p in net.circuit().projections if (p.source, p.target) == ("a", "x"))
    assert (driven.synapse.rule, driven.synapse.use, driven.synapse.recovery) == ("depress", 0.5, 800)
    assert driven.synapse.decay is None


def test_the_contexts_of_s02_are_given_nothing_of_their_operator():
    """S02's claim: the three SOM groups and their contexts have the same values; only what is lived differs."""
    _, net, _ = compile_net(S02, "column")
    circuit = net.circuit()

    def of(g):
        own = {f"som_{g}", f"context_{g}"}
        strip = lambda name: name.replace(f"_{g}", "_g")
        return sorted((strip(p.source), strip(p.target), p.weight, p.p, repr(p.synapse)) for p in circuit.projections
                      if own & {p.source, p.target})

    assert of(0) == of(1) == of(2) and len(of(0)) > 4
    learned = [p for p in circuit.projections if p.synapse.rule == "balance" and p.source.startswith("som")]
    assert len(learned) == 3 and all(p.weight == 0 for p in learned)


def test_a_drive_takes_its_probability(tmp_path):
    def of(params):
        _, net, _ = compile_net(write(tmp_path, params=params))
        return next(p for p in net.circuit().projections if (p.source, p.target) == ("a", "x")).p

    assert of(PARAMS) == 0.5 and of(PARAMS.replace("x.a : w=9", "x.a : w=9, p=1")) == 1


def test_no_cell_of_s03_is_given_to_a_token_or_a_link():
    """S03's claim: the areas are pools; only the probe and its teacher, which nothing hears, are counted by tokens."""
    _, net, _ = compile_net(S03 / "1_load", "load 12")
    circuit = net.circuit()
    probes = {p.name for p in circuit.populations if p.name.startswith(("name_", "called_"))}
    assert probes and not [p for p in circuit.projections if p.source in probes and p.target not in probes]
    onto = [p for p in circuit.projections if p.target in ("shown", "current", "link_on", "link_back")]
    assert len({p.target for p in onto}) == 4
    learned = [p for p in circuit.projections if p.synapse.rule == "balance"]
    assert len(learned) == 4 and all(p.weight == 0 for p in learned)


def test_the_lottery_of_s03_has_no_recruitment_of_its_own():
    """The control's claim: the cells come from the sets drawn beforehand, and nothing the protocol drives recruits others."""
    from proto.lif.lang.runner.protocol import protocol

    spec = protocol(S03 / "3_lottery_load")
    spec = spec[0] if isinstance(spec, tuple) else spec
    on = {name for _, name, value in spec.schedule(("drawn load 6", 0))[0] if value is not False}
    assert any(name.startswith("lot_shown") for name in on) and {"others_shown", "others_current", "others_link"} <= on
    assert not [name for name in on if name.startswith("new")]


@pytest.mark.parametrize("step", ["1_bench", "2_types"])
def test_s04_learns_which_channel_opens_and_starts_from_equal_weights(step, monkeypatch):
    from proto.lif.lang.experiments import pins

    monkeypatch.setattr(pins, "PINS", EMERGENT.parent / ".pins")  # step 2 uses kept copies, as L69 does
    _, net, _ = compile_net(EMERGENT / "s04_learned_order" / step, "learned")
    learned = [p for p in net.circuit().projections if p.synapse.rule == "reward"]
    assert {(p.source, p.target) for p in learned} == {(f"fact_{f}", f"go_{c}") for f in range(3) for c in range(2)}
    assert len({p.weight for p in learned}) == 1


def test_a_pulse_can_start_later():
    assert translate("pulse reward for 200 after LATE") == "_pulse([reward], 200, after=LATE)"


def test_a_futile_choice_is_punished_through_the_synapses_the_library_made():
    from proto.lif.lang.compiler.parse import translate
    from proto.lif.lang.runner.protocol import experiment

    assert translate("go[k] += fact punished by futile[k] : dip=DIP").startswith("_punished(")
    root = Path(__file__).resolve().parents[1] / "experiments" / "emergent" / "s04_learned_order"
    plain, dipped = ({(p.source, p.target): p for p in experiment(str(root / folder)).build("learned")[1].projections
                      if p.synapse.rule == "reward"} for folder in ("1_bench", "4_futile"))
    assert plain.keys() == dipped.keys()
    assert all(not p.clear and not p.synapse.dip for p in plain.values())
    assert all(p.clear == p.target.replace("go", "futile") and p.synapse.dip > 0 for p in dipped.values())


def test_what_ends_the_marks_is_told_by_a_line_of_its_own_and_changes_nothing_else(tmp_path):
    from proto.lif.circuit import fingerprint
    from proto.lif.lang.compiler.parse import translate
    from proto.lif.lang.runner.protocol import experiment

    assert translate("go += fact unmarked by over").startswith("_unmarked(")
    root = Path(__file__).resolve().parents[1] / "experiments" / "emergent" / "s13_steady_signal" / "1_bench"
    for file in root.glob("circuit.*"):
        (tmp_path / file.name).write_text(file.read_text(encoding="utf-8"), encoding="utf-8")
    plain = experiment(str(root)).build("recruited")[1]
    assert not any(p.ender for p in plain.projections)
    text = (tmp_path / "circuit.net").read_text(encoding="utf-8")
    line = next(l for l in text.splitlines() if "punished by" in l and "+=" in l and not l.strip().startswith("#"))
    ended = line.split(" punished by")[0].split(":")[0] + " unmarked by tonic"
    (tmp_path / "circuit.net").write_text(text.replace(line, line + "\n" + ended), encoding="utf-8")
    made = experiment(str(tmp_path)).build("recruited")[1]
    ends = {p.target.split("_")[0]: p.ender for p in made.projections if p.synapse.rule == "reward"}
    assert ends == {"go": "tonic", "worth": ""}
    assert fingerprint(made) != fingerprint(plain)
    from dataclasses import replace

    assert fingerprint(replace(made, projections=tuple(replace(p, ender="") for p in made.projections))) == fingerprint(plain)


def test_a_modulator_scales_the_synapses_the_library_made():
    from proto.lif.lang.compiler.parse import translate
    from proto.lif.lang.runner.protocol import experiment

    assert translate("link_on <~ current scaled by replay : by=RECALL").startswith("_scaled(")
    root = Path(__file__).resolve().parents[1] / "experiments" / "emergent" / "s05_learned_plan" / "1_wave"
    made = {p.name: p for p in experiment(str(root)).build("wave")[1].projections}
    link, trace = made["current_binds_link_on"], made["shown_traces_link_on"]
    assert link.scaler == "replay" and link.synapse.scale > 1 and "scaled" in link.on_pre
    assert trace.synapse.after > 0 and trace.scaler == "replay" and trace.synapse.scale == 0
