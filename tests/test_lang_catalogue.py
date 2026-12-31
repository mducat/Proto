"""The catalogue of the libraries (`proto.lif.lang.experiments.catalogue`): what it reads of a circuit, and that
`experiments/lib/CATALOGUE.md` is current."""

from proto.lif.lang.experiments.catalogue import CATALOGUE, _tree, defined, knobs, parts, render, touched

LIB = '''
module token : 4, cleared by clear_prog
part "inputs"
    input go, clear_prog, object : 3
    shown = any(object)
    in token:
        state taken
        free = !taken
part "the walk"
    state run cleared by go
    run <- go
    sel = wta([run, shown])
'''

USER = '''
use "lib/x"
part "added"
    input stop
    sel[0] until stop
    quiet = !run
    in token:
        taken <- stop
    seen = any(token.free)
'''


def test_what_a_library_defines():
    names = defined(_tree(LIB))
    assert names["go"] == "input" and names["object"] == "input"
    assert names["token"] == "module" and names["taken"] == "state" and names["run"] == "state"
    assert names["shown"] == "population" and names["sel"] == "population"


def test_what_a_user_reads_and_bends():
    from proto.lif.lang.experiments.catalogue import _own

    used = touched("\n".join(line for line in USER.splitlines() if not line.startswith("use")), defined(_tree(LIB)))
    assert used["sel"] == {"until"}
    assert used["taken"] == {"<-"}
    assert used["run"] == {"read"}
    assert used["free"] == {"read"}  # token.free, outside the module
    assert "stop" not in used and "token" not in used
    assert callable(_own)


def test_parts_and_knobs(tmp_path):
    assert [t for t, _ in parts(LIB)] == ["inputs", "the walk"]
    assert parts(LIB)[1][1] == ["state run cleared by go", "run <- go", "sel = wta([run, shown])"]
    params = tmp_path / "circuit.params"
    params.write_text("A = 3 ?K_A   # why A\nT = {x: 1,\n     y: 2} ?K_T\n", encoding="utf-8")
    assert knobs(params) == [("K_A", "A = 3 ?K_A", "why A"), ("K_T", "T = {x: 1, y: 2} ?K_T", "")]


def test_a_file_whose_local_changes_git_ignores_is_not_read(tmp_path, monkeypatch):
    """A `use` written in the playground's own copy of a file (`skip-worktree`) is no user of the library: the catalogue
    would differ from one machine to the next."""
    from proto.lif.lang.experiments import catalogue

    kept, local = tmp_path / "circuit.consts", tmp_path / "circuit.params"
    kept.write_text("A = 1\n", encoding="utf-8")
    local.write_text('use "lib/inputs"\n', encoding="utf-8")
    monkeypatch.setattr(catalogue, "_folders", lambda: [tmp_path])
    monkeypatch.setattr(catalogue, "_sort_key", str)
    monkeypatch.setattr(catalogue, "_tracked", lambda: {kept.resolve()})
    assert catalogue.users(catalogue.LIB / "inputs") == {}
    monkeypatch.setattr(catalogue, "_tracked", lambda: {kept.resolve(), local.resolve()})
    assert catalogue.users(catalogue.LIB / "inputs") == {tmp_path: {"params": None}}


def test_the_catalogue_is_current():
    assert render() == CATALOGUE.read_text(encoding="utf-8"), \
        "experiments/lib/CATALOGUE.md is not current: run `python -m proto.lif.lang catalogue`"
