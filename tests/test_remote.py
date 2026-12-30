"""A run on a rented machine (proto.remote): what is sent, and that the machine is removed whatever happens."""

import io
import json
import tarfile

import pytest

from proto import remote


def test_only_the_code_is_sent():
    names = tarfile.open(fileobj=io.BytesIO(remote.archive())).getnames()
    assert "src/proto/remote.py" in names and "COMMIT.json" in names
    assert {n.split("/")[0] for n in names} == {*remote.SENT, "COMMIT.json"}


def test_the_cheapest_whole_machine_with_enough_memory_comes_first(monkeypatch):
    def node(price, ram, count=1, gpu="RTX3090"):
        return {"price_per_hour": price, "ram_gb": ram, "gpu_count": count, "gpu_type": gpu}

    nodes = [node(0.3, 64), node(0.1, 16), node(0.2, 32), node(0.2, 64), node(0.1, 64, count=2), node(0.1, 64, gpu="RTX3090Ti")]
    monkeypatch.setattr(remote, "lium", lambda *args: json.dumps(nodes))
    assert [(n["price_per_hour"], n["ram_gb"]) for n in remote.machines()] == [(0.2, 64), (0.2, 32), (0.3, 64)]


@pytest.mark.parametrize("fails", ["install", "follow", "fetch", None])
def test_the_machine_is_removed_whatever_happens(monkeypatch, fails):
    calls = []
    pod = type("P", (), {"id": "x", "price": 1.0})()
    monkeypatch.setattr(remote, "rent", lambda *args: pod)
    monkeypatch.setattr(remote, "lium", lambda *args: calls.append(args) or "")
    for name in ("install", "follow", "fetch"):
        def step(*args, name=name):
            if name == fails:
                raise RuntimeError(name)
            return 0
        monkeypatch.setattr(remote, name, step)
    if fails:
        with pytest.raises(RuntimeError, match=fails):
            remote.run(["python"], {}, "RTX3090", 1, 30)
    else:
        assert remote.run(["python"], {}, "RTX3090", 1, 30) == 0
    assert [c[:2] for c in calls] == [("rm", "x")]


def test_no_key_is_sent(monkeypatch):
    monkeypatch.setattr(remote, "rent", lambda *args: pytest.fail("rented"))
    with pytest.raises(SystemExit):
        remote.run(["python"], {"LIUM_API_KEY": "sk"}, "RTX3090", 1, 30)
