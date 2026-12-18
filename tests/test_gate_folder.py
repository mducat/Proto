"""Gate experiments (`experiments/gate/gNN_<slug>/`): ids `G01`, run only as their gates (`proto.lif.sim.gates`),
whatever simulator a tool is asked for (`proto.lif.lang.experiments.ids.gate_only`)."""

from pathlib import Path

from proto.lif.lang.experiments.ids import (GATE, LIF, TRACES, description_of, find, gate_only, id_of, index,
                                             normal, pages_folder, title_of)

DOCS = Path(__file__).resolve().parents[1] / "docs" / "experiments" / "gate"


def test_gate_ids_come_from_the_path():
    assert id_of(GATE / "g01_push_one_box") == "G01"
    assert id_of(GATE / "g02b_two_boxes" / "2_said") == "G02b.2"
    assert id_of(GATE / "push_one_box") is None  # not named gNN_
    assert normal("g1") == "G01" and normal("l66.2") == "L66.2"
    assert gate_only(GATE / "g01_push_one_box") and not gate_only(LIF / "08_tokens" / "l62_bound_links")
    assert pages_folder(GATE / "g01_push_one_box") == TRACES / "gate"


def test_every_gate_experiment_has_a_title_a_doc_and_uses_only_libraries():
    gates = {i: f for i, f in index().items() if i.startswith("G")}
    for ident, folder in gates.items():
        assert find(ident) == folder
        assert title_of(folder) and description_of(folder), f"{ident}: no title or description"
        top = folder.relative_to(GATE).parts[0]
        assert (DOCS / f"{top}.md").is_file(), f"{ident}: no doc {top}.md in docs/experiments/gate/"
        for f in folder.rglob("circuit.*"):
            for line in f.read_text(encoding="utf-8").splitlines():
                if line.strip().startswith("use "):
                    assert line.split('"')[1].startswith("lib/"), f"{f}: {line}"


def test_a_gate_experiment_runs_only_as_its_gates(monkeypatch):
    from proto.lif.experiment import Experiment

    e = Experiment("G99", None, None, None, ("a",), ("k",), (0,), gates_only=True)
    monkeypatch.setenv("G99_LITE", "1")
    monkeypatch.setenv("G99_GPU", "auto")
    assert e.env("LITE") == "gates"
    assert Experiment("L99", None, None, None, ("a",), ("k",), (0,)).env("LITE") is None
