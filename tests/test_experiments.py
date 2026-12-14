"""The spiking core's experiments, a folder per family (`proto.experiments`)."""

import re
from pathlib import Path

from proto.experiments import FAMILIES, LIF, ROOT, family_of, lif_path


def test_every_experiment_and_its_doc_sit_in_their_family_s_folder():
    scripts = sorted(LIF.rglob("l[0-9][0-9]_*.py"))
    assert len(scripts) >= 49
    for script in scripts:
        family = family_of(int(script.name[1:3]))
        assert script.parent.name == family
        assert lif_path(script.stem) == script
        assert (ROOT / "docs" / "experiments" / "lif" / family / f"{script.stem}.md").exists()
    for family in FAMILIES:
        assert (ROOT / "docs" / "experiments" / "lif" / family / "README.md").exists()
    assert not list(LIF.glob("l[0-9][0-9]_*.py"))  # none left outside a family


def test_every_experiment_written_as_text_sits_in_its_family_s_folder():
    folders = [f for f in LIF.glob("*/l[0-9]*") if f.is_dir()]
    assert len(folders) >= 40
    for folder in folders:
        assert folder.parent.name == family_of(int(re.match(r"l(\d+)", folder.name)[1])), folder


def test_the_families_cover_every_number_once():
    numbers = [n for first, last, _ in FAMILIES.values() for n in range(first, last + 1)]
    assert numbers == list(range(1, 1000))
    assert Path(__file__).parents[1] == ROOT
