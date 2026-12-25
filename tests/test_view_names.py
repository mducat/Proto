"""The pages' short names and groups of a circuit's parts (`proto.lif.view.names`), and the leaks by family."""

import re
from pathlib import Path

import pytest

from proto.lif.lang.viewer.rates import leak_families
from proto.lif.view.names import FILE, cut, named, of_folder, read

EXPERIMENTS = Path(__file__).parent.parent / "experiments"


def graph(parts, modules=None):
    return {"nodes": [{"part": p, "where": f"{lib}/circuit.net:{n}"} for n, (p, lib) in enumerate(parts)],
            "parts": [p for p, _ in parts], "modules": modules or {}}


def test_a_part_with_no_entry_is_named_by_its_sentence_and_grouped_by_its_file():
    assert cut("the next supposition: the least doubted token listed") == "the next supposition"
    assert cut("where the agent is, moved: `at` let go") == "where the agent is"
    assert cut("the world seen (L66.2)") == "the world seen"
    assert cut("in token ×10") == "token ×10"
    long = cut("a word that goes on and on without any stop at all in it")
    assert len(long) <= 35 and long.endswith("…") and " " in long
    got = named(graph([("the step: one", "bound_links"), ("the step: another", "bound_links"), ("done", "l1")]))
    assert got["names"]["the step: one"] == ["the step", "bound_links"]
    assert got["names"]["the step: another"] == ["the step: another", "bound_links"]  # not twice the same name
    assert got["groups"] == ["bound_links", "l1"]


def test_an_entry_names_a_part_by_its_start_and_a_module_with_its_count():
    g = graph([("the step: one", "lib"), ("in token ×10", "lib"), ("left", "lib")],
              {"in token ×10": {"name": "token", "count": 10, "cleared_by": []}})
    got = named(g, [("the step", "first", "A"), ("the step", "step", "B"), ("module token", "tokens", "A"), ("gone", "x", "C")])
    assert got["names"] == {"the step: one": ["step", "B"], "in token ×10": ["tokens ×10", "A"], "left": ["left", "lib"]}
    assert got["groups"] == ["A", "B", "lib"]  # a group nothing is in is not shown


def test_a_names_file_is_read_and_a_wrong_line_refused(tmp_path):
    (tmp_path / FILE).write_text("# why\ngroup Senses\n    the eye = the eye (L82\n", encoding="utf-8")
    assert read(tmp_path / FILE) == [("the eye (L82", "the eye", "Senses")]
    for wrong in ("the eye = the eye\n", "group A\n  the eye\n"):
        (tmp_path / FILE).write_text(wrong, encoding="utf-8")
        with pytest.raises(ValueError):
            read(tmp_path / FILE)


def test_every_entry_names_one_part_of_its_own_circuit():
    files = sorted(EXPERIMENTS.rglob(FILE))
    assert files
    for f in files:
        text = (f.parent / "circuit.net").read_text(encoding="utf-8")
        parts = re.findall(r'^\s*part "(.*)"', text, re.M)
        modules = re.findall(r"^\s*module (\w+)", text, re.M)
        for part, short, _ in read(f):
            if part.startswith("module "):
                assert part.split()[1] in modules, f"{f}: {part}"
            else:
                assert sum(p.startswith(part) for p in parts) == 1, f"{f}: {part}"


def test_names_come_with_the_libraries_and_change_no_run():
    folder = EXPERIMENTS / "lif" / "17_agent" / "l128_acts_in_order"
    shorts = [short for _, short, _ in of_folder(folder)]
    assert shorts.index("tokens") < shorts.index("next supposition") < shorts.index("what is wanted next")
    # what the compiler, the pins and the cache's keys read of a folder is `circuit.*`: the names are not in it
    from proto.lif.lang.viewer.view import _sources

    assert not any(name.endswith(FILE) for name in _sources(folder)) and not FILE.startswith("circuit.")
    assert not list((EXPERIMENTS / ".pins").rglob(FILE))


def test_leaks_are_grouped_by_the_name_without_its_indices():
    leak = lambda gate, rate: [gate, rate, "o", "s", 100, 90.0]
    got = leak_families([leak("match_7_w5", 69), leak("taken_1_w0", 25), leak("match_8_w0", 40), leak("taken_2_w0", 30),
                         leak("want", 17)])
    assert [(f["name"], f["rows"], f["top"]) for f in got] == [("match_k_wj", [0, 2], 69), ("taken_k_w0", [1, 3], 30),
                                                               ("want", [4], 17)]
    assert leak_families([]) == []
