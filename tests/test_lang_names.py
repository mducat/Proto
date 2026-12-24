"""A name is one file's: what the compiler refuses when two files of a circuit define one name, `homonyms`,
`shared names`, and what `module.name` reads. No simulation."""

from pathlib import Path

import pytest

from proto.lif.lang import compile_net
from proto.lif.lang.compiler.compile import shape_of
from proto.lif.lang.compiler.parse import switched

LIB = """
input tonic, a, b
module token : 2
module slot : 2
in token:
    bus m
    m += a
    landing = !m
    if DEEP == 1:
        deep = !m
in slot:
    gone = !a
kept = wta(token.m)
spent = any(slot.gone)
ready = any(landing)
"""
LIB_PARAMS = """
default gate : w_relay=8, w_hold=30
default wta : w_in=5, w_self=1
default drive : w=3
default any : w=8
token.landing : w=99
"""


@pytest.fixture
def circuit(tmp_path):
    """`circuit(own, use=..., params=..., lib=...)`: the text of an experiment on a library, compiled."""
    def write(folder: Path, net: str, consts: str = "", params: str = ""):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "circuit.net").write_text(net, encoding="utf-8")
        (folder / "circuit.consts").write_text(consts, encoding="utf-8")
        (folder / "circuit.params").write_text(params, encoding="utf-8")
        return folder

    def make(own: str, use: str = 'use "lib/base"', params: str = "", lib: str = LIB, consts: str = "", mid: str | None = None):
        write(tmp_path / "lib" / "base", lib, "DEEP = 0\n", LIB_PARAMS)
        if mid is not None:
            write(tmp_path / "lib" / "mid", 'use "lib/base"\n' + mid, 'use "lib/base"\n', 'use "lib/base"\n')
        base = "lib/mid" if mid is not None else "lib/base"
        here = write(tmp_path / "here", f"{use}\n{own}\n", f'use "{base}"\n{consts}', f'use "{base}"\n{params}')
        return compile_net(here)[1].circuit()

    return make


def inputs(circuit, target: str) -> dict[str, float]:
    return {p.source: p.weight for p in circuit.projections if p.target == target}


def test_a_name_of_the_library_defined_again_is_refused_with_both_places(circuit):
    with pytest.raises(NameError, match=r"(?s)`ready` \(.*base.circuit.net, line 15\) and `ready` \(.*here.circuit.net, line 2\)"
                                        r".*without ready.*homonyms ready"):
        circuit("ready = !b")


def test_a_name_defined_at_two_levels_is_refused(circuit):
    with pytest.raises(NameError, match="`token.landing`.* and `landing`"):
        circuit("bus landing")
    with pytest.raises(NameError, match="`slot.gone`.* and `token.gone`"):  # L130's
        circuit("in token:\n    gone[0] = !a\n    gone[1] = !a")


def test_an_item_assigned_over_a_librarys_array_is_refused(circuit):
    with pytest.raises(NameError, match="`kept`"):  # L118's first circuit
        circuit("for q in range(2):\n    kept[q] = !b")
    with pytest.raises(NameError, match="`kept`"):  # and an item the array does not have
        circuit("kept[0, 1] = !b")


def test_a_clash_between_two_libraries_is_refused_and_says_where_they_meet(circuit):
    with pytest.raises(NameError, match=r"(?s)homonyms landing` in .*mid.circuit.net"):
        circuit("", use='use "lib/mid"', mid="bus landing\n")


def test_a_definition_under_an_if_that_is_off_does_not_count(circuit):
    c = circuit("deep = !b")
    assert inputs(c, "deep")["b"] == 8
    with pytest.raises(NameError, match="`token.deep`.* and `deep`"):
        circuit("deep = !b", consts="DEEP = 1\n")


def test_without_takes_the_librarys_away(circuit):
    c = circuit("ready = !b", use='use "lib/base" without ready')
    assert set(inputs(c, "ready")) == {"tonic", "b"}


def test_homonyms_are_read_apart_each_by_its_own_file(circuit):
    c = circuit("""homonyms landing, gone   # another thing than the library's
bus landing
landing += a
in token:
    landing += m             # this file's, not the token's
    gone[0] = !landing
    gone[1] = !token[k].landing
mine = any(landing)
theirs = any(token.landing)
new = any(token.gone)""", params="landing : w=7\n")
    assert set(inputs(c, "ready")) == {"landing_0", "landing_1"}  # the library reads its own
    assert set(inputs(c, "spent")) == {"gone_0", "gone_1"}  # slot's, with nothing of token's
    assert inputs(c, "landing") == {"a": 7, "m_0": 7, "m_1": 7} and "m_1" not in inputs(c, "landing_0")  # nor token.landing's 99
    assert set(inputs(c, "mine")) == {"landing"} and set(inputs(c, "theirs")) == {"landing_0", "landing_1"}
    assert "landing" in inputs(c, "gone_1_0") and "landing_1" in inputs(c, "gone_1_1")
    assert set(inputs(c, "new")) == {"gone_0_0", "gone_0_1", "gone_1_0", "gone_1_1"}


def test_homonyms_at_one_level_or_of_one_population_are_refused(circuit):
    with pytest.raises(NameError, match="at one level"):
        circuit("homonyms ready\nready[0] = !b")
    with pytest.raises(NameError, match=r"one population \(gone_0\)"):
        circuit("homonyms gone\nin token:\n    gone = !b")


def test_a_module_named_as_a_population_or_a_module_of_the_library_is_refused(circuit):
    with pytest.raises(NameError, match="`ready`"):
        circuit("module ready : 2")
    with pytest.raises(NameError, match="`slot`"):
        circuit("module slot : 3")
    with pytest.raises(NameError, match="one is a module"):
        circuit("homonyms gone\nmodule gone : 2")


def test_a_homonym_of_two_modules_must_be_read_by_its_module(circuit):
    with pytest.raises(NameError, match="say which"):
        circuit("""homonyms landing
in slot:
    landing[0] = !a
in token:
    other = !a
module third : 2
in third:
    landing[0, 0] = !a
x = any(landing)""")


def test_a_module_reads_only_its_own(circuit):
    with pytest.raises(NameError, match=r"`token.kept`: the module token defines no `kept`; `kept` is defined outside "
                                        r"modules: write `kept`"):
        circuit("x = any(token.kept)")
    with pytest.raises(NameError, match="did you mean `token.landing`"):
        circuit("x = any(token[<1].landin)")
    with pytest.raises(NameError, match="`token.gone`.*`slot.gone` is defined"):
        circuit("x = any(token[0].gone)")


def test_shared_names_keeps_an_old_file_as_it_was(circuit):
    c = circuit("shared names\nin token:\n    gone[0] = !a\nx = any(token.kept)")
    assert set(inputs(c, "spent")) == {"gone_0", "gone_1", "gone_0_0", "gone_1_0"}  # L130: the library reads both
    assert set(inputs(c, "x")) == {"kept_0", "kept_1"}


def test_a_library_of_shared_names_does_not_loosen_its_users(circuit):
    mid = "shared names\nin token:\n    gone[0] = !a\n"
    circuit("new = !a", use='use "lib/mid"', mid=mid)
    with pytest.raises(NameError, match="`ready`"):
        circuit("ready = !a", use='use "lib/mid"', mid=mid)


def test_declarations_change_neither_a_shape_nor_a_pin_of_switches(tmp_path):
    net = "switches ON\ninput tonic, a\nx = !a\n"
    prints = []
    for text in (net, "shared names\n" + net, "homonyms p, q  # why\n" + net):
        (tmp_path / "circuit.net").write_text(text, encoding="utf-8")
        prints.append((shape_of(tmp_path), switched(text)))
    assert prints[0] == prints[1] == prints[2]
