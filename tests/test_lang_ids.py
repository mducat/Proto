"""Ids, titles and names of the experiments written as text (`proto.lif.lang.experiments.ids`, docs/design/experiment_naming.md)."""

from pathlib import Path

from proto.lif.lang.experiments.ids import ALIASES, LIF, description_of, find, id_of, index, title_of
from proto.lif.lang.viewer.page import resolve
from proto.lif.lang.compiler.parse import translate

TOKENS = LIF / "08_tokens"
MAP = LIF / "09_map"
DOCS = Path(__file__).resolve().parents[1] / "docs" / "experiments" / "lif"


def test_ids_come_from_the_path():
    assert id_of(TOKENS / "l64_bound_walk") == "L64"
    assert id_of(TOKENS / "l65a_four_relations") == "L65a"
    assert id_of(MAP / "l66_closed_loop" / "2_world") == "L66.2"
    assert id_of(TOKENS / "l62_bound_links" / "faithful") == "L62.faithful"
    assert id_of(LIF.parent / "playground") is None


def test_every_circuit_has_an_id_a_title_and_a_doc():
    known = index()  # stops on two folders with one id
    assert {"L62", "L62.faithful", "L63", "L64", "L65", "L65a", "L66.1", "L66.2", "L66.3", "L67.1", "L67.2"} <= set(known)
    for ident, folder in known.items():
        if ident[0] in "GS":  # tests/test_gate_folder.py, tests/test_emergent_folder.py
            continue
        assert title_of(folder), f"{ident}: no title"
        assert description_of(folder), f"{ident}: no description"
        family, experiment = folder.relative_to(LIF).parts[:2]
        slug = experiment.split("_", 1)[1]
        assert (DOCS / family / f"{experiment.split('_')[0]}_lif_{slug}.md").is_file(), f"{ident}: no doc"


def test_old_names_and_ids_find_the_same_folders():
    for old, ident in ALIASES.items():
        assert find(old) == find(ident) == resolve(old) == resolve(ident.lower())
    assert resolve("2_world") == MAP / "l66_closed_loop" / "2_world"


def test_the_title_makes_nothing():
    assert translate('title "A circuit"\nx = a & b').splitlines()[0].strip() == "pass"


def test_no_pinned_copy_is_left_unused(monkeypatch):
    from proto.lif.lang.experiments import pins

    monkeypatch.setattr(pins, "PINS", pins.ROOT / "experiments" / ".pins")  # the store itself, not the tests' own

    needed = pins.pinned()
    assert [c.name for c in sorted(pins.PINS.iterdir()) if c.is_dir() and c not in needed] == []


def test_experiments_use_only_libraries():
    """One level of `use`: an experiment builds on `lib/`, never on another experiment, so that reading it takes one
    look (docs/netlang.md, "Libraries")."""
    for f in LIF.rglob("circuit.*"):
        if "__pycache__" in f.parts:
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("use "):
                assert line.split('"')[1].startswith("lib/"), f"{f}: {line}"


def test_libraries_use_only_libraries_pinned():
    """A library builds only on other libraries, pinned, so that no change to an experiment reaches it and a change to
    a library reaches another only once it is pinned again (docs/netlang.md, "Libraries")."""
    for f in (LIF.parent / "lib").rglob("circuit.*"):
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("use "):  # a protocol's `use` takes no pin (`runner.protocol.expand`): a library only
                pinned = "@" in line or f.suffix == ".protocol"
                assert line.split('"')[1].startswith("lib/") and pinned, f"{f}: {line}"


def test_a_stray_copy_does_not_shadow_an_experiment():
    import shutil
    from proto.lif.lang.viewer import page
    stray = page.EXPERIMENTS / "_stray_copy_test" / "l65"
    try:
        shutil.copytree(MAP / "l66_closed_loop" / "2_world", stray)
        assert resolve("l65") == TOKENS / "l65_tour_walk"
        assert resolve("2_world") == MAP / "l66_closed_loop" / "2_world"
    finally:
        shutil.rmtree(stray.parent, ignore_errors=True)


def test_pages_folder_follows_the_families():
    from proto.lif.lang.experiments.ids import TRACES, index, pages_folder
    from proto.lif.lang.viewer.pages import order

    known = index()
    assert pages_folder(known["L62"]) == TRACES / "lif" / "08_tokens"
    assert pages_folder(known["L66.2"]) == TRACES / "lif" / "09_map"
    assert pages_folder(LIF.parent / "playground") == TRACES
    assert sorted(["L66.2", "L120", "L66.3", "L65a", "L65"], key=order) == ["L120", "L66.2", "L66.3", "L65", "L65a"]
