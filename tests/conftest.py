import pytest


@pytest.fixture(autouse=True)
def _pins_store(tmp_path_factory, monkeypatch):
    """Each test keeps the copies of pinned folders (`proto.lif.lang.experiments.pins`) in a store of its own, not in
    experiments/.pins."""
    from proto.lif.lang.experiments import pins

    monkeypatch.setattr(pins, "PINS", tmp_path_factory.mktemp("pins"))
