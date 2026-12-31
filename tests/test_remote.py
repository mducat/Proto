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
    monkeypatch.setattr(remote, "day", lambda: (0.0, 0.0))
    monkeypatch.setattr(remote, "free", lambda ahead: 9.0)
    monkeypatch.setattr(remote, "faults", dict)
    monkeypatch.setattr(remote, "faulty", set)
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


def test_the_day_s_spending_is_capped_over_every_machine(monkeypatch):
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    ledger = {"pods": [{"pod_id": "p0", "executor_id": "other", "days": [{"billing_day": f"{now:%Y-%m-%d}", "amount": 0.9}, {"billing_day": "2020-01-01", "amount": 5}]}]}
    open_ = [{"price_per_hour": 0.2, "removal_scheduled_at": (now + timedelta(hours=2)).replace(tzinfo=None).isoformat()}]
    node = {"price_per_hour": 0.2, "ram_gb": 64, "gpu_count": 1, "gpu_type": "RTX3090", "id": "n", "cpu_count": 8, "country_code": "FR"}
    pod = {"pod": {"id": "p", "price_per_hour": 0.2, "ip": "h", "ports": {"22": 1}}, "termination_time": "then"}
    answers = {"billing": ledger, "ps": open_, "ls": [node], "up": pod, "balance": {"balance_usd": 9.0}, "audit": []}
    asked = []
    monkeypatch.setattr(remote, "lium", lambda *args: asked.append(args[0]) or json.dumps(answers[args[0]]))
    paid, ahead = remote.day()
    assert paid == 0.9 and abs(ahead - 0.4) < 0.01
    assert remote.rent("RTX3090", 3, 30).id == "p"
    asked.clear()
    with pytest.raises(SystemExit, match="not rented"):
        remote.rent("RTX3090", 4, 30)
    assert "up" not in asked


def test_no_machine_is_rented_that_the_balance_would_not_pay_to_its_end(monkeypatch, capsys):
    node = {"price_per_hour": 0.2, "ram_gb": 64, "gpu_count": 1, "gpu_type": "RTX3090", "id": "n"}
    monkeypatch.setattr(remote, "machines", lambda *args: [node])
    monkeypatch.setattr(remote, "faulty", set)
    monkeypatch.setattr(remote, "day", lambda: (0.0, 0.5))  # 0.5 already promised to a machine rented now
    monkeypatch.setattr(remote, "lium", lambda *args: json.dumps({"balance_usd": 1.0}) if args[0] == "balance" else pytest.fail(args[0]))
    with pytest.raises(SystemExit, match="balance leaves"):
        remote.rent("RTX3090", 3, 30)
    assert "LOW BALANCE" in capsys.readouterr().err


def test_a_machine_whose_gpu_was_reported_faulty_is_not_rented_again(monkeypatch):
    said = {"audit": {"events": [{"pod_id": "p1", "sub_event_type": "pod-gpu-drop.incident", "created_at": "2026-12-30T02:50:52.1"},
                                 {"pod_id": "p2", "sub_event_type": None, "created_at": None}]},
            "billing": {"pods": [{"pod_id": "p1", "executor_id": "bad"}, {"pod_id": "p2", "executor_id": "good"}]}}
    monkeypatch.setattr(remote, "lium", lambda *args: json.dumps(said[args[0]]))
    monkeypatch.setattr(remote, "machines", lambda *args: [{"id": "bad"}])
    assert remote.faults() == {"p1": "2026-12-30T02:50"} and remote.faulty() == {"bad"}
    with pytest.raises(SystemExit, match="no machine free"):
        remote.rent("RTX3090", 1, 30)


def test_a_run_left_alone_on_its_machine_is_taken_up_again(monkeypatch):
    done = []
    pod = {"id": "abc-1", "price_per_hour": 0.2, "ip": "h", "ports": {"22": 1}}
    monkeypatch.setattr(remote, "lium", lambda *args: done.append(args[0]) or (json.dumps([pod]) if args[0] == "ps" else ""))
    monkeypatch.setattr(remote, "watch", lambda p: 0)
    monkeypatch.setattr(remote, "fetch", lambda p: done.append("fetch"))
    monkeypatch.setattr(remote, "day", lambda: (0, 0))
    monkeypatch.setattr(remote, "free", lambda ahead: 9.0)
    monkeypatch.setattr(remote, "faults", dict)
    assert remote.attach("abc") == 0 and done == ["ps", "fetch", "rm"]
    with pytest.raises(SystemExit, match="no machine rented"):
        remote.attach("zzz")


def test_tuning_rows_brought_back_are_added_to_those_kept_here(monkeypatch, tmp_path):
    import io
    import tarfile

    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:gz") as tar:
        for name, text in (("results/tuning/a.jsonl", b"1\n2\n"), ("results/b.txt", b"there")):
            info = tarfile.TarInfo(name)
            info.size = len(text)
            tar.addfile(info, io.BytesIO(text))
    (tmp_path / "results/tuning").mkdir(parents=True)
    (tmp_path / "results/tuning/a.jsonl").write_bytes(b"1\n3\n")
    monkeypatch.setattr(remote, "ROOT", tmp_path)

    class Pod:
        do = staticmethod(lambda script: out.getvalue())

    remote.fetch(Pod)
    assert (tmp_path / "results/tuning/a.jsonl").read_bytes().split() == [b"1", b"3", b"2"]
    assert (tmp_path / "results/b.txt").read_bytes() == b"there"


@pytest.mark.parametrize("refused_for", [120.0, float("inf")])
def test_a_refused_connection_is_asked_again_and_the_machine_removed_in_the_end(monkeypatch, tmp_path, refused_for):
    import subprocess

    now, calls = [0.0], []
    monkeypatch.setattr(remote.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(remote.time, "sleep", lambda s: now.__setitem__(0, now[0] + s))

    def ssh(args, **kw):  # refused from the start for a while, then a run that has ended well
        if now[0] < refused_for:
            return subprocess.CompletedProcess(args, 255, b"", b"Permission denied (publickey,password).")
        return subprocess.CompletedProcess(args, 0, b"0" if "/root/code" in args[-1] else b"", b"")
    monkeypatch.setattr(remote.subprocess, "run", ssh)
    ledger = json.dumps({"pods": [{"pod_id": "y", "executor_id": "other"}, {"pod_id": "x", "executor_id": "node-1"}]})
    monkeypatch.setattr(remote, "lium", lambda *args: ledger if args[0] == "billing" else calls.append(args[:2]) or "")
    monkeypatch.setattr(remote, "ROOT", tmp_path)
    monkeypatch.setattr(remote, "REFUSED", tmp_path / "scratch" / "refused.txt")
    monkeypatch.setattr(remote, "fetch", lambda pod: pod.do("true"))
    monkeypatch.setattr(remote, "day", lambda: (0.0, 0.0))
    monkeypatch.setattr(remote, "free", lambda ahead: 9.0)
    monkeypatch.setattr(remote, "faults", dict)
    pod = remote.Pod({"id": "x", "price_per_hour": 1.0, "ip": "h", "ports": {"22": 1}})
    if refused_for == float("inf"):
        with pytest.raises(remote.Unreachable, match="Permission denied"):
            remote.to_the_end(pod, lambda: remote.watch(pod), 0.0)
        assert remote.PATIENCE < now[0] < remote.PATIENCE + 200 and remote.refused() == {"node-1"}
    else:
        assert remote.to_the_end(pod, lambda: remote.watch(pod), 0.0) == 0 and remote.refused() == set()
    assert calls == [("rm", "x")]


def test_what_fails_on_the_machine_itself_is_not_asked_again(monkeypatch):
    asked = []

    def ask():
        asked.append(1)
        raise RuntimeError("on the machine (1)")
    with pytest.raises(RuntimeError):
        remote.patiently(ask)
    assert len(asked) == 1


def test_the_machines_left_out_are_not_rented(monkeypatch, tmp_path):
    monkeypatch.setattr(remote, "REFUSED", tmp_path / "refused.txt")
    remote.REFUSED.write_text("shut-1 2026-12-31T07:01Z\n\n", "utf-8")
    monkeypatch.setattr(remote, "faulty", set)
    monkeypatch.setattr(remote, "machines", lambda *args: [{"id": i, "price_per_hour": 100.0} for i in ("shut-1", "slow-2", "good-3")])
    monkeypatch.setattr(remote, "day", lambda: (0.0, 0.0))
    with pytest.raises(SystemExit, match="over"):  # one is left, too dear for the day
        remote.rent("RTX3090", 1, 30, ("slow",))
    with pytest.raises(SystemExit, match="no machine free"):
        remote.rent("RTX3090", 1, 30, ("slow", "good"))
