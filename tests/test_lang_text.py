"""The text form of circuits (`proto.lif.lang`): its statements, its values files, and L62 written as text giving
the circuit of its `net_of`, to the fingerprint."""

from pathlib import Path

import pytest

from proto.experiments import on_path
from proto.lif.circuit import fingerprint, shape
from proto.lif.lang import compile_net
from proto.lif.lang.compiler.parse import translate

TOKENS = Path(__file__).parent.parent / "experiments" / "lif" / "08_tokens"

def gated(net: str) -> str:
    """The text of a test's circuit with `&` as the gate by disinhibition, as these tests were written (a file with
    no declaration reads it as a conjunction by a veto); one that declares what its `&` is is left."""
    return net if " conjunctions" in net else net + "\ngate conjunctions\n"


def folder(tmp_path, net: str, consts: str = "", params: str = "") -> Path:
    (tmp_path / "circuit.net").write_text(gated(net), encoding="utf-8")
    (tmp_path / "circuit.consts").write_text(consts, encoding="utf-8")
    (tmp_path / "circuit.params").write_text(params, encoding="utf-8")
    return tmp_path


def test_statements_expand_as_the_logic_does(tmp_path):
    net = """
part "a block"
    input tonic, a, b
    input v : N
    g = a & b & !any(v) : GATE, veto=30   # a gated relay, vetoed
    n = !a
    o = slow(any(v)) : w=W.on
    l <- g reset b : LATCH
    l until n : w=5
    l floor : w=2
    o += g : w=W.on
    m[1, 0] = v[1] & a : GATE
"""
    params = "GATE = {w_relay: 8, w_hold: 30} ?NETLANG_GATE\nW = {on: 3}\nLATCH = {w_recurrent: 1, w_set: 60}"
    c, net_, L = compile_net(folder(tmp_path, net, "N = 2", params))
    links = {(p.source, p.target, p.weight) for p in net_.circuit().projections}
    assert {("a", "g", 8.0), ("b", "g_hold", 8.0), ("v_1", "g", 30.0), ("tonic", "n", 12.0), ("a", "n", 8.0),
            ("v_0", "o", 3.0), ("g", "l", 60.0), ("n", "l", 5.0), ("tonic", "l", 2.0), ("g", "o", 3.0),
            ("v_1", "m_1_0", 8.0)} <= links
    assert "  g = a & b & !any(v_*)" in L.view()  # an any of a whole array


def test_a_module_block_runs_for_each_copy_and_a_function_is_called(tmp_path):
    net = """
input tonic, on
module tok : 3
def pool(gate):
    in tok:
        bus taken
        free = !taken
    in tok:
        rec = on & free & !any(tok[<k].free) : gate, veto=30
pool(GATE)
names y "y{}"
for k in tok_count:
    y[k] = on & tok[k].rec : GATE
"""
    c, net_, L = compile_net(folder(tmp_path, net, "tok_count = 3", "GATE = {w_relay: 8, w_hold: 30}"))
    pops = [p.name for p in net_.circuit().populations]
    assert pops.index("free_2") < pops.index("rec_0")  # one block for every copy, then the next block
    links = {(p.source, p.target) for p in net_.circuit().projections}
    assert {("taken_1", "free_1"), ("free_0", "rec_2"), ("free_1", "rec_2"), ("on", "y1")} <= links
    assert ("free_2", "rec_2") not in links and ("free_2", "rec_2_hold") in links  # its own free opens it
    assert ("rec_1", "y1_hold") in links


def test_the_names_of_a_functions_arguments_are_its_own(tmp_path):
    """Outside the function (a library's, called by a circuit that does not know how it names them) they are populations'."""
    net = """
def pair(source, clear):
    made = any(source) : w=9
    other = any(clear) : w=9
input source, x
pair(x, source)
last = any(source, made) : w=9
"""
    plain = """
input source, x
made = any(x) : w=9
other = any(source) : w=9
last = any(source, made) : w=9
"""
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    assert fingerprint(compile_net(folder(tmp_path / "a", net))[1].circuit()) == fingerprint(compile_net(folder(tmp_path / "b", plain))[1].circuit())


def test_an_override_from_the_environment_changes_the_values(tmp_path, monkeypatch):
    net = "input a, b\ng = a & b : GATE\n"
    params = "GATE = {w_relay: 8 ?NETLANG_RELAY, w_hold: 30} ?NETLANG_GATE\n"
    before = fingerprint(compile_net(folder(tmp_path, net, "", params))[1].circuit())
    monkeypatch.setenv("NETLANG_RELAY", "9")
    relay = {p.weight for p in compile_net(tmp_path)[1].circuit().projections if p.source == "a"}
    monkeypatch.setenv("NETLANG_GATE", "w_hold=40")
    hold = {p.weight for p in compile_net(tmp_path)[1].circuit().projections if p.source == "g_hold"}
    assert relay == {9.0} and hold == {40.0}
    assert fingerprint(compile_net(tmp_path)[1].circuit()) != before


def test_a_line_that_is_no_statement_is_refused():
    with pytest.raises(SyntaxError, match="not a statement"):
        translate("a b c")


def test_states_registers_and_patterns(tmp_path):
    net = """
input tonic, clear, go, ask
input object : 2
module tok : 2, cleared by clear
bus wire : 3
wire += encode(object, CODES)
register item : 2 cleared by clear
in tok:
    state unit : 3
    state seen until go & ask
    unit <- permute(go & wire, KEY)
    seen <- go
item[1] <- ask & go
"""
    params = """GATE = {w_relay: 8, w_hold: 30}
wire : w=10
tok.unit : w_set=20, w_recurrent=1, floor=2, write=GATE
tok.seen : w_set=60, w_recurrent=1, until=GATE, until_w=150
item : w_write=20, w_self=1, w_ei=4, w_ie=8, clear=150, write=GATE, relay=20"""
    consts = "CODES = [(0, 1), (2,)]\nKEY = [2, 0, 1]"
    c, net_, L = compile_net(folder(tmp_path, net, consts, params))
    links = {(p.source, p.target, p.weight) for p in net_.circuit().projections}
    # unit u of the wire written into unit KEY[u]: wire_0 opens the write into unit_k_2
    assert {("object_0", "wire_1", 10.0), ("go", "unit_1_2_w0", 8.0), ("wire_0", "unit_1_2_w0_hold", 8.0),
            ("unit_1_2_w0", "unit_1_2", 20.0), ("tonic", "unit_1_2", 2.0), ("clear", "unit_1_2", 15.0),
            ("go", "seen_0", 60.0), ("seen_0_until", "seen_0", 150.0), ("clear", "item_1", 150.0),
            ("item_in_1_w0", "item_in_1", 20.0)} <= links


def test_a_ring_is_a_phase_ring_with_one_hold_or_one_a_phase(tmp_path):
    net = """
input tonic, go, halt
ring beat : 4 started by go stopped by halt
late = slow(any(beat[2], beat[3]))
beat[3] until go
lesion "no hold": beat.hold
"""
    params = "beat : hold=6, w_start=30\nbeat.until : w=150\nlate : w=1"
    c, net_, L = compile_net(folder(tmp_path, net, "", params))
    links = {(p.source, p.target, p.weight) for p in net_.circuit().projections}
    assert {("go", "beat_0", 30.0), ("halt", "beat_2", 40.0), ("beat_1_inh", "beat_2", 6.0), ("beat_3", "beat_0", 0.8),
            ("beat_1_inh", "beat_3", 16.0), ("go", "beat_3", 150.0), ("beat_2", "late", 1.0)} <= links
    lesioned = {(p.source, p.target) for p in compile_net(folder(tmp_path, net, "", params), "no hold")[1]
                .circuit("no hold").projections}
    assert ("beat_1_inh", "beat_2") not in lesioned and ("beat_1_inh", "beat_3") in lesioned
    several = "beat : hold=[4, 16, 4, 16]\nbeat.until : w=150\nlate : w=1"
    links = {(p.source, p.target, p.weight) for p in compile_net(folder(tmp_path, net, "", several))[1].circuit().projections}
    assert {("beat_0_inh", "beat_1", 4.0), ("beat_1_inh", "beat_2", 16.0)} <= links
    with pytest.raises(KeyError, match="no hold"):
        compile_net(folder(tmp_path, net, "", "beat : w_start=30\nbeat.until : w=150\nlate : w=1"))


def test_l62_written_line_for_line_is_its_circuit():
    on_path()
    import l62_lif_bound_links as l62

    for condition in l62.CONDITIONS:
        c, net, _ = compile_net(TOKENS / "l62_bound_links" / "faithful", condition)
        assert fingerprint(net.circuit(condition), c) == fingerprint(*reversed(l62.build(condition)))


def test_l62_written_for_reading_is_its_network_with_other_names():
    on_path()
    import l62_lif_bound_links as l62

    for condition in l62.CONDITIONS:
        c, net, _ = compile_net(TOKENS / "l62_bound_links", condition)
        assert shape(net.circuit(condition), c) == shape(*reversed(l62.build(condition)))
    assert shape(compile_net(TOKENS / "l62_bound_links", "bound")[1].circuit()) != shape(l62.build("one key")[1])


def test_a_lesion_names_its_cut_points_by_role_and_part(tmp_path):
    net = """
input tonic, clear, cue
input light : 2
module slot : 2, cleared by clear
in slot:
    state seen
    seen <- light[k]
    told = cue & seen
lesion "no memory": slot.seen.recurrent
lesion "one deaf": slot[1].told.opener
lesion "all told": slot.told
"""
    params = "slot.seen : w_set=60, w_recurrent=1\nslot.told : w_relay=20, w_hold=30"
    c, net_, L = compile_net(folder(tmp_path, net, "", params))
    assert sorted(net_.lesions("no memory")) == ["seen_0_recurrent", "seen_1_recurrent"]
    assert net_.lesions("one deaf") == ["told_1_release"]
    assert set(net_.lesions("all told")) == {"told_0_from_cue", "told_0_held", "told_0_release", "told_1_from_cue",
                                             "told_1_held", "told_1_release"}
    (tmp_path / "circuit.net").write_text(net + 'lesion "bad": slot.seen.nothing\n', encoding="utf-8")
    with pytest.raises(KeyError, match="slot.seen.recurrent"):  # the error lists the cut points there are
        compile_net(tmp_path)


def test_a_bus_sums_an_array_and_asks_for_its_weight_by_name(tmp_path):
    net = "input tonic, light : 3\nbus lit\nlit += light\n"
    with pytest.raises(KeyError, match=r"`lit.light : w=...`.*`lit : w=...`"):
        compile_net(folder(tmp_path, net))
    c, net_, L = compile_net(folder(tmp_path, net, "", "lit : w=10"))
    assert {(p.source, p.target, p.weight) for p in net_.circuit().projections} == \
        {(f"light_{i}", "lit", 10.0) for i in range(3)}


def test_two_lists_of_indices_link_two_arrays_unit_with_unit(tmp_path):
    net = "input tonic, light : 3\nbus code : 2\ncode[TO] += light[FROM]\n"
    consts = "FROM = [0, 1, 2, 2]\nTO = [0, 1, 0, 1]"
    c, net_, L = compile_net(folder(tmp_path, net, consts, "code.light : w=10"))
    assert {(p.source, p.target) for p in net_.circuit().projections} == \
        {("light_0", "code_0"), ("light_1", "code_1"), ("light_2", "code_0"), ("light_2", "code_1")}


def test_while_is_a_gate_and_a_fast_source_is_warned_of(tmp_path, recwarn):
    net = """input tonic, clear, cue
module slot : 1, cleared by clear
in slot:
    state seen
    seen <- cue
    told = cue while seen
    leak = seen while cue
"""
    params = "slot.seen : w_set=60, w_recurrent=1\nslot.told : w_relay=20, w_hold=30\nslot.leak : w_relay=20, w_hold=30"
    c, net_, L = compile_net(folder(tmp_path, net, "", params))
    links = {(p.source, p.target) for p in net_.circuit().projections}
    assert ("cue", "told_0") in links and ("seen_0", "told_0_hold") in links  # the left operand the source
    told = [str(w.message) for w in recwarn.list]
    assert len(told) == 1 and "leak_0" in told[0] and "seen_0 is a state" in told[0]


def test_a_name_never_defined_is_an_error_with_the_nearest_names(tmp_path):
    with pytest.raises(NameError, match="`leave` is used .* did you mean `left`"):
        compile_net(folder(tmp_path, "input tonic, a\nbus left\nleave += a\n", "", "left : w=1"))
    with pytest.raises(NameError, match="`ligth` is used .* did you mean `light`"):
        compile_net(folder(tmp_path, "input tonic, light\ng = ligth & tonic\n", "", "g : w_relay=8, w_hold=30"))


def test_use_includes_another_circuit_pins_its_shape_and_points_at_its_lines(tmp_path):
    base, top = tmp_path / "base", tmp_path / "top"
    base.mkdir(), top.mkdir()
    folder(base, "input tonic, a, b\ng = a while b\n", "", "g : w_relay=8, w_hold=30")
    from proto.lif.lang.compiler.compile import shape_of
    pin = shape_of(base)
    folder(top, f'use "../base" @ {pin}\nh = g while a\n', "", 'use "../base"\nh : w_relay=8, w_hold=30')
    c, net_, L = compile_net(top)
    assert {"g", "h"} <= {p.name for p in net_.circuit().populations}
    (top / "circuit.net").write_text('use "../base" @ 000000000000\nh = g while a\n', encoding="utf-8")
    with pytest.raises(ValueError, match="no copy is kept"):
        compile_net(top)
    (base / "circuit.net").write_text("input tonic, a, b\ng = a while b\nx = nothing(a)\n", encoding="utf-8")
    (top / "circuit.net").write_text('use "../base"\nh = g while a\n', encoding="utf-8")
    with pytest.raises(Exception) as caught:
        compile_net(top)
    assert any("base" in note and "line 3" in note for note in getattr(caught.value, "__notes__", []))


def test_a_pin_covers_the_parts_a_switch_leaves_off(tmp_path):
    from proto.lif.lang.compiler.compile import shape_of

    net = "input tonic, a, b\n{}if MORE == 1:\n    g = a while {}\n"
    folder(tmp_path, net.format("", "b"), "MORE = 0", "g : w_relay=8, w_hold=30")
    plain = shape_of(tmp_path)
    (tmp_path / "circuit.net").write_text(net.format("", "tonic"), encoding="utf-8")
    assert shape_of(tmp_path) == plain                  # `g` is off: the shape says nothing of it
    (tmp_path / "circuit.net").write_text(net.format("switches MORE\n", "b"), encoding="utf-8")
    pin = shape_of(tmp_path)
    (tmp_path / "circuit.net").write_text(net.format("switches MORE  # a comment\n\n", "b"), encoding="utf-8")
    assert shape_of(tmp_path) == pin != plain
    (tmp_path / "circuit.net").write_text(net.format("switches MORE\n", "tonic"), encoding="utf-8")
    assert shape_of(tmp_path) != pin


def test_a_pin_covers_the_functions_a_library_gives(tmp_path):
    """A library of functions makes nothing alone: what its pin says is whether its statements changed."""
    from proto.lif.lang.compiler.compile import shape_of
    given = "def pair(source):\n    made = any(source) : w=9\n"
    pins = []
    for i, net in enumerate((given, given + "# a comment\n", given.replace("made", "made_so"), given + "input a\npair(a)\n")):
        (tmp_path / str(i)).mkdir()
        pins.append(shape_of(folder(tmp_path / str(i), net)))
    assert pins[0] == pins[1] != pins[2]          # a comment changes nothing, a name does
    (tmp_path / "4").mkdir()                      # a function the file calls itself is in its shape, as before
    assert pins[3] == shape_of(folder(tmp_path / "4", "input a\nmade = any(a) : w=9\n"))


def test_use_without_takes_out_the_library_lines_that_name_a_population(tmp_path):
    base, top = tmp_path / "base", tmp_path / "top"
    base.mkdir(), top.mkdir()
    folder(base, "input tonic, a, b\ng = a while b\nh = g while a\nother = a while b\n", "",
           "g, h, other : w_relay=8, w_hold=30")
    from proto.lif.lang.compiler.compile import shape_of
    pin = shape_of(base)
    # `g` is taken out with the line that reads it; the user writes its own `h`, the rest of the library stands
    folder(top, f'use "../base" @ {pin} without g\nh = b while a\n', "", 'use "../base"')
    c, net_, L = compile_net(top)
    names = {p.name for p in net_.circuit().populations}
    assert {"h", "other"} <= names and "g" not in names
    (top / "circuit.net").write_text('use "../base" without nothing_named_so\n', encoding="utf-8")
    with pytest.raises(NameError, match="no line of the library names"):
        compile_net(top)
    (base / "circuit.net").write_text("input tonic, a, b\nstate s, t\n", encoding="utf-8")
    (top / "circuit.net").write_text('use "../base" without s\n', encoding="utf-8")
    with pytest.raises(SyntaxError, match="several names"):
        compile_net(top)
    # inputs declared together: the one named goes, the others stay declared
    (base / "circuit.net").write_text("input tonic, a, b\ng = a while b\n", encoding="utf-8")
    (top / "circuit.net").write_text('use "../base" without b\ninput c\ng = a while c\n', encoding="utf-8")
    names = {p.name for p in compile_net(top)[1].circuit().populations}
    assert {"a", "c", "g"} <= names and "b" not in names


def test_a_pinned_use_whose_folder_changed_takes_the_copy_kept_at_its_pin(tmp_path):
    """`use "../base" @ shape` keeps a copy of base at that shape; once base changes, the copy is used, with a
    warning, and the circuit is as it was; the values files likewise, at their print."""
    from proto.lif.lang.experiments import pins
    from proto.lif.lang.compiler.compile import shape_of
    from proto.lif.lang.compiler.values import read_values, values_print

    base, top = tmp_path / "base", tmp_path / "top"
    base.mkdir(), top.mkdir()
    folder(base, "input tonic, a, b\ng = a while b\n", "", "G = 30\ng : w_relay=8, w_hold=G")
    pin = shape_of(base)
    vpin = values_print(base / "circuit.params", {})
    folder(top, f'use "../base" @ {pin}\nh = g while a\n', "", f'use "../base" @ {vpin}\nh : w_relay=8, w_hold=30')
    before = fingerprint(compile_net(top)[1].circuit())
    assert (pins.PINS / f"net_{pin[:12]}" / "circuit.net").is_file()
    assert (pins.PINS / f"params_{vpin[:12]}" / "circuit.params").is_file()
    (base / "circuit.net").write_text("input tonic, a, b\ng = a while b\nk = a while b\n", encoding="utf-8")
    (base / "circuit.params").write_text("G = 40\ng : w_relay=8, w_hold=G\nk : w_relay=8, w_hold=G", encoding="utf-8")
    with pytest.warns(UserWarning, match="the copy kept at"):
        after = compile_net(top)[1].circuit()
    assert fingerprint(after) == before and "k" not in {p.name for p in after.populations}
    assert read_values(top / "circuit.params", {})["G"] == 30


def test_a_size_a_conjunction_does_not_take_is_warned_of(tmp_path, recwarn):
    (tmp_path / "circuit.net").write_text("input tonic, a, b\ng = a & b\n", encoding="utf-8")
    (tmp_path / "circuit.consts").write_text("", encoding="utf-8")
    (tmp_path / "circuit.params").write_text("a : size=40\ng : w=10, veto=250, size=40", encoding="utf-8")
    sizes = compile_net(tmp_path)[1].sizes()
    said = [str(w.message) for w in recwarn if "is not taken" in str(w.message)]
    assert (sizes["a"], sizes["g"]) == (40, 20)
    assert len(said) == 1 and said[0].startswith("g: size=40")


def _fingerprint(tmp_path, name, net, consts="", params=""):
    path = tmp_path / name
    path.mkdir()
    return fingerprint(compile_net(folder(path, net, consts, params))[1].circuit())


def test_atleast_free_indices_and_defaults_are_the_lines_they_stand_for(tmp_path):
    """`x = atleast(n, ...)` is `bus x`, `x floor`, `x += ...`; a free index is a loop; `default gate : ...` the
    values written in each role: the same circuit, to the fingerprint."""
    head = "input tonic, go\ninput a : 3, b : 3\nmodule m : 2, cleared by go\n"
    written = head + """in m:
    bus y
    y floor
    y += a & b
    for r in N:
        z[r] = go & b[r]
"""
    short = head + """index r : N
in m:
    y = atleast(2, a & b)
    z[r] = go & b[r]
"""
    params = "GATE = {w_relay: 8, w_hold: 30}\nm.y : floor=17\nm.y.a : gate=GATE, w=3\n"
    assert _fingerprint(tmp_path, "written", written, "N = 3", params + "m.z : GATE") == \
        _fingerprint(tmp_path, "short", short, "N = 3", params + "default gate : GATE")
    (tmp_path / "short" / "circuit.net").write_text(short.replace("atleast(2", "atleast(4"), encoding="utf-8")
    with pytest.raises(ValueError, match="3 inputs"):
        compile_net(tmp_path / "short")


def test_all_but_this_copy_of_an_array_and_the_views_of_a_circuit(tmp_path):
    net = """input tonic, go
input a : 3
module m : 3, cleared by go
in m:
    bus y
    y += a[!=k]
    w = go & a[k]
"""
    c, net_, L = compile_net(folder(tmp_path, net, "", "m.y : w=2\nm.w : w_relay=8, w_hold=30"))
    links = {(p.source, p.target) for p in net_.circuit().projections}
    assert {("a_0", "y_1"), ("a_2", "y_1")} <= links and ("a_1", "y_1") not in links
    view = L.view()
    assert "  y_{k} += a_{j}" in view or "  y_{k} += a_{u}" in view  # the copy named by its loop variable, k
    assert "  w_{k} = go & a_{k}   (x3)" in view
    sources = L.origin_view()
    assert "circuit.net:7  w = go & a[k]\n    w_{k} (x3), w_{k}_hold (x3)" in sources


def test_atleast_or_an_input_and_the_view_names_indices_by_what_they_count(tmp_path):
    head = "input tonic, go\ninput a : N, b : N\nmodule m : 2, cleared by go\n"
    params = "GATE = {w_relay: 8, w_hold: 30}\nm.y : floor=17\nm.y.a : gate=GATE, w=3\nm.y.go : w=20\n"
    written = head + "in m:\n    bus y\n    y floor\n    y += a & b\n    y += go\n"
    short = head + "in m:\n    y = atleast(2, a & b) | go          # two of a & b, or go alone\n"
    assert _fingerprint(tmp_path, "written", written, "N = 3", params) == \
        _fingerprint(tmp_path, "short", short, "N = 3", params)
    L = compile_net(tmp_path / "short")[2]
    assert "  y_{k}_w{n} = a_{n} & b_{n}   (x6)" in L.view()  # an index by the first letter of what it counts


def test_use_finds_a_shared_folder_above_and_names_a_missing_one(tmp_path):
    (tmp_path / "lib" / "sets").mkdir(parents=True)
    (tmp_path / "lib" / "sets" / "circuit.params").write_text("GATE = {w_relay: 8, w_hold: 30}\n", encoding="utf-8")
    here = tmp_path / "family" / "x1"
    here.mkdir(parents=True)
    net = "input tonic, a, b\ng = a & b\n"
    c, net_, L = compile_net(folder(here, net, "", 'use "lib/sets"\ng : GATE\n'))
    assert ("a", "g", 8.0) in {(p.source, p.target, p.weight) for p in net_.circuit().projections}
    (here / "circuit.params").write_text('use "lib/nothing"\ng : GATE\n', encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="lib/nothing"):
        compile_net(here)


def test_params_group_roles_under_a_module_and_on_one_line(tmp_path):
    net = "input tonic, go, a\nmodule m : 2, cleared by go\nin m:\n    x = a & go\n    y = go & a\n"
    long = "GATE = {w_relay: 8, w_hold: 30}\nm.x : GATE\nm.y : GATE, veto=30\n"
    short = "GATE = {w_relay: 8, w_hold: 30}\nin m:\n    x, y : GATE      # both\n    y    : GATE, veto=30\n"
    assert _fingerprint(tmp_path, "long", net, "", long) == _fingerprint(tmp_path, "short", net, "", short)
    (tmp_path / "short" / "circuit.params").write_text(short + "    Z = 3\n", encoding="utf-8")
    with pytest.raises(SyntaxError, match="only roles"):
        compile_net(tmp_path / "short")


def test_states_declared_on_one_line_share_their_size_and_clears(tmp_path):
    head = "input tonic, go, again, start\ninput a : 2\n"
    one = head + "state fresh, moved : 2 cleared by again, start\nfresh <- go & a\nmoved <- a & go\n"
    two = head + ("state fresh : 2 cleared by again, start\nstate moved : 2 cleared by again, start\n"
                  "fresh <- go & a\nmoved <- a & go\n")
    params = "GATE = {w_relay: 8, w_hold: 30}\nfresh, moved : w_set=60, w_recurrent=1, write=GATE, clear=150\n"
    assert _fingerprint(tmp_path, "one", one, "", params) == _fingerprint(tmp_path, "two", two, "", params)


def test_netlang_keys_match_the_code():
    """The tables of `docs/netlang.md` under `<!-- keys: module:function ... -->` give each key's default as the
    first function naming that key has it (`required`: no default)."""
    import importlib
    import inspect
    import pathlib
    import re

    doc = (pathlib.Path(__file__).parent.parent / "docs" / "netlang.md").read_text(encoding="utf-8")
    tables = re.findall(r"<!-- keys: (.+?) -->\n((?:\|.*\n)+)", doc)
    assert len(tables) == 5
    for refs, table in tables:
        signatures = []
        for ref in refs.split():
            module, name = ref.split(":")
            f = importlib.import_module(module)
            for part in name.split("."):
                f = getattr(f, part)
            signatures.append(inspect.signature(f).parameters)
        for row in table.splitlines()[2:]:
            key, _, default = (c.strip() for c in row.strip("|").split("|")[:3])
            key = key.strip("`")
            found = [s[key] for s in signatures if key in s]
            if not found:
                continue  # a key of the text form, not of the motif
            p = found[0]
            if default == "required":
                assert p.default is inspect.Parameter.empty, key
            elif default == "none":
                assert p.default is None, key
            elif default in ("true", "false"):
                assert p.default is (default == "true"), key
            else:
                assert float(default) == p.default, (refs, key, default, p.default)


def test_use_of_values_pinned(tmp_path):
    """`use "folder" @ print` in a values file: its values' print checked, blind to the environment and to how the
    values are written; a value changed stops the compilation with the new print."""
    import pytest

    from proto.lif.lang.compiler.values import read_values, values_print

    base = tmp_path / "base"
    base.mkdir()
    (base / "circuit.params").write_text("A = {w: 1}\nB = A | {v: 2} ?TEST_B\nx, y : B\n", encoding="utf-8")
    found = values_print(base / "circuit.params", {})
    (base / "circuit.params").write_text("A = {w: 1}\nB = A | {v: 2} ?TEST_B\nx : B\ny : B\n", encoding="utf-8")
    assert values_print(base / "circuit.params", {}) == found  # written otherwise, the same values
    top = tmp_path / "top"
    top.mkdir()
    (top / "circuit.params").write_text(f'use "../base" @ {found}\nz : B\n', encoding="utf-8")
    import os
    os.environ["TEST_B"] = "v=3"
    try:
        scope = read_values(top / "circuit.params", {})
    finally:
        del os.environ["TEST_B"]
    assert scope["_roles"]["z"]["v"] == 3  # the environment still overrides
    (base / "circuit.params").write_text("A = {w: 1}\nB = A | {v: 4}\nx, y : B\n", encoding="utf-8")
    with pytest.warns(UserWarning, match="the copy kept at"):  # the values as they were pinned (proto.lif.lang.experiments.pins)
        assert read_values(top / "circuit.params", {})["_roles"]["z"]["v"] == 2
    import shutil

    from proto.lif.lang.experiments import pins

    for copy in pins.PINS.glob("params_*"):  # no copy: a value changed stops the compilation with the new print
        shutil.rmtree(copy)
    with pytest.raises(ValueError, match="changed since it was pinned"):
        read_values(top / "circuit.params", {})


def test_until_several_sources_is_one_inhibition_from_each_as_separate_lines():
    assert translate("x until a, b : w=40") == translate("x until a : w=40") + "; " + translate("x until b : w=40")
    assert "any" not in translate("x until a, any(b, c)").split(";")[0]


def test_statement_graph():
    """The blueprint by statements: a node per line of circuit.net and copy, every population in one, every projection
    once (inside a node or in a link), the copies of a module's line in one group, a gate's opener a link of its own."""
    import warnings

    from proto.lif.lang import compile_net
    from proto.lif.lang.viewer.graph import statement_graph

    warnings.filterwarnings("ignore")
    _, net, logic = compile_net(Path(__file__).parent.parent / "experiments" / "lif" / "08_tokens" / "l62_bound_links")
    g = statement_graph(net, logic)
    circuit = net.circuit()
    pops = [p for n in g["nodes"] for p in n["pops"]]
    assert sorted(pops) == sorted(p.name for p in circuit.populations)
    inside = sum(len(n["internal"]) for n in g["nodes"])
    assert inside + sum(len(link["projections"]) for link in g["links"]) == len(circuit.projections)
    recruited = [n for n in g["nodes"] if n["text"].startswith("recruited =")]
    assert len(recruited) == 8 and {n["group"] for n in recruited} == {"recruited"}
    assert recruited[0]["kind"] == "gate" and set(recruited[0]["inputs"]) == {"in", "opener", "inhibits"}
    assert any(link["kind"] == "opens" for link in g["links"])
    unit = next(n for n in g["nodes"] if n["text"] == "state unit : UNITS")
    assert unit["part"] != "the states, made once everything is written into them"
    assert recruited[0]["values"]["token.recruited"]["veto"] == 30  # its role's values, resolved
    write = next(n for n in g["nodes"] if n["text"].startswith("unit <- "))
    assert write["name"] == "unit · k=0" and "write" in write["values"]["token.unit"]
    assert recruited[0]["part"] == unit["part"] == "in token ×8"  # a module's lines in one block
    assert all(n["frame"] for n in g["nodes"] if n["part"] == "in token ×8") and "in token ×8" in g["parts"]
    assert g["modules"]["in token ×8"] == {"name": "token", "count": 8, "cleared_by": ["clear_prog"]} and sorted({n["copy"] for n in recruited}) == list(range(8))
    assert any(n["name"] == "tonic, clear_prog, clear_x, copy, clear_answer" for n in g["nodes"])


SAFE = """safe conjunctions
input tonic, a, b, clear
state held cleared by clear
held <- a
x = held & b
y = a while b
z = held & !b
"""
SAFE_PARAMS = "held : w_set=60, w_recurrent=1\ny : w_relay=20, w_hold=30\nz : w=20, veto=30"


def test_safe_conjunctions_make_and_a_veto_and_keep_while_a_gate(tmp_path):
    c, net_, L = compile_net(folder(tmp_path, SAFE, "", SAFE_PARAMS))
    links = {(p.source, p.target) for p in net_.circuit().projections}
    assert ("held", "x") in links and ("x_off", "x") in links and ("b", "x_off") in links  # x = held & !(!b)
    assert not any(target == "x_hold" for _, target in links)
    assert ("a", "y") in links and ("b", "y_hold") in links  # `while` still the gate by disinhibition
    shown = L.view()
    assert "x = held & b" in shown and "y = a while b" in shown


def test_a_file_with_no_declaration_reads_and_as_a_conjunction_by_a_veto(tmp_path):
    path = folder(tmp_path, "", "", SAFE_PARAMS)
    (path / "circuit.net").write_text(SAFE.replace("safe conjunctions\n", ""), encoding="utf-8")
    c, net_, L = compile_net(path)
    links = {(p.source, p.target) for p in net_.circuit().projections}
    assert ("x_off", "x") in links and ("b", "x_off") in links and ("b", "y_hold") in links


def test_a_file_that_declares_gate_conjunctions_reads_and_as_the_gate_it_was(tmp_path):
    c, net_, L = compile_net(folder(tmp_path, SAFE.replace("safe conjunctions", "gate conjunctions"), "",
                                    SAFE_PARAMS + "\nx : w_relay=20, w_hold=30"))
    links = {(p.source, p.target) for p in net_.circuit().projections}
    assert ("b", "x_hold") in links and not any(source == "x_off" for source, _ in links)


def test_a_while_on_a_held_state_asks_for_a_firm_hold_under_safe_conjunctions(tmp_path):
    with pytest.raises(SyntaxError, match="held"):
        compile_net(folder(tmp_path, SAFE + "leak = held while b\n", "", SAFE_PARAMS + "\nleak : w_relay=20, w_hold=30"))
    compile_net(folder(tmp_path, SAFE + "leak = held while b\n", "",
                       SAFE_PARAMS + "\nleak : w_relay=20, w_hold=220, w_release=110"))


def test_a_clear_added_to_synapses_bound_elsewhere(tmp_path):
    # `layer <~ port cleared by x` with no `when`: the synapses a `<~` made before the line take one clear more (an OR
    # of the one they had and of these); the other bound synapses keep theirs, and with no `<~ ... when` before it the
    # line is refused
    net = ("input tonic, port, writing, wipe, refuted\nbus layer : 2\nlayer <~ port when writing cleared by wipe\n"
           "bus other\nother <~ port when writing cleared by wipe\n")
    params = "default bind : w=6"
    c, net_, L = compile_net(folder(tmp_path, net + "layer <~ port cleared by refuted\n", "", params))
    bound = {p.name: p for p in net_.circuit().projections if p.gate}
    wipe = bound["port_binds_layer_0"].clear
    assert wipe == bound["port_binds_layer_1"].clear and wipe != "wipe"
    assert {p.source for p in net_.circuit().projections if p.target == wipe} == {"wipe", "refuted"}
    assert bound["port_binds_other"].clear == "wipe"
    assert bound["port_binds_layer_0"].on_pre == compile_net(folder(tmp_path, net, "", params))[1].circuit().projections[
        [p.name for p in compile_net(folder(tmp_path, net, "", params))[1].circuit().projections].index(
            "port_binds_layer_0")].on_pre
    with pytest.raises(KeyError, match="no synapses written by"):
        compile_net(folder(tmp_path, "input tonic, port, refuted\nbus layer\nlayer <~ port cleared by refuted\n"))


def test_a_link_bound_in_synapses_names_its_gate_and_its_clear(tmp_path):
    # `layer <~ port when writing cleared by ...`: a bound projection (motifs.bind) from the port onto each population
    # of the layer, its gate and clear by name; several clears make one OR; the weight once written from the edge's
    # role or `default bind`; a lesion cuts them by `layer.bind`
    net = ("input tonic, port, writing, wipe, again\nbus layer : 3\nlayer <~ port when writing cleared by wipe\n"
           "bus other : 2\nother <~ port when writing cleared by wipe, again\nbus bare\nbare <~ port when writing\n"
           'lesion "no links": layer.bind\n')
    with pytest.raises(KeyError, match=r"`layer.port : w=...`"):
        compile_net(folder(tmp_path, net))
    params = "default bind : w=6\nother.port : w=4, window=10, p=1"
    c, net_, L = compile_net(folder(tmp_path, net, "", params))
    bound = {p.name: p for p in net_.circuit().projections if p.gate}
    assert set(bound) == {f"port_binds_layer_{u}" for u in range(3)} | {"port_binds_other_0", "port_binds_other_1",
                                                                        "port_binds_bare"}
    link = bound["port_binds_layer_1"]
    assert (link.source, link.target, link.gate, link.clear, link.weight, link.p) == \
        ("port", "layer_1", "writing", "wipe", 0.0, 0.5)
    assert "(6.0*mV - w)" in link.on_pre and "<= 20.0*ms" in link.on_pre
    other = bound["port_binds_other_0"]
    assert "(4.0*mV - w)" in other.on_pre and "<= 10.0*ms" in other.on_pre and other.connect == "all"
    wipe = other.clear  # an OR of the two clears, made for the line
    assert {p.source for p in net_.circuit().projections if p.target == wipe} == {"wipe", "again"}
    assert bound["port_binds_bare"].clear == ""
    assert "layer_{u} <~ port when writing cleared by wipe" in L.view()
    assert not any(p.name.startswith("port_binds_layer") for p in net_.circuit("no links").projections)
    # a circuit without bound synapses keeps the fingerprint it had before they were: the new fields are not in it
    import hashlib
    import json
    from dataclasses import asdict

    plain = compile_net(folder(tmp_path, "input tonic, a\nbus b\nb += a\n", "", "b : w=5"))[1].circuit()
    # (nor what a population and a projection say of themselves since: `kind`, `of`, `synapse`, `role`)
    projections = [{k: v for k, v in asdict(p).items() if k not in ("gate", "clear", "scaler", "ender", "matrix", "synapse", "role")}
                   for p in plain.projections]
    populations = [{k: v for k, v in asdict(p).items() if k not in ("kind", "of")} for p in plain.populations]
    data = {"populations": populations, "projections": projections}
    text = json.dumps(data, sort_keys=True, separators=(",", ":"), default=repr)
    assert fingerprint(plain) == hashlib.sha256(text.encode()).hexdigest()[:12]
    assert fingerprint(net_.circuit()) != fingerprint(net_.circuit("no links"))
