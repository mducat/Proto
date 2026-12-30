"""Detached jobs: how each way of ending is told to the session that waits."""

import json
import subprocess
import sys
import time
from datetime import datetime

import pytest

from proto import jobs


@pytest.fixture
def name(tmp_path, monkeypatch):
    """A job name in a folder of the test's own, which the detached process finds by the variable: the jobs that really run
    would make the test's wait for room."""
    monkeypatch.setenv("PROTO_JOBS", str(tmp_path))
    monkeypatch.setattr(jobs, "FOLDER", tmp_path)
    return f"test-{time.time_ns()}"


def test_done_failed_and_queued(name, capsys):
    jobs.start(name, ["python", "-c", "import time, sys; time.sleep(2); print('é table'); sys.exit(4)"])
    jobs.start(f"{name}-b", ["python", "-c", "import os; print('second', os.environ['SEEDS'])"], env={"SEEDS": "12"},
               after=name)
    with pytest.raises(SystemExit, match="already running"):
        jobs.start(name, ["python", "-c", "0"])
    assert jobs.wait([name], pulse=0) == 3
    assert "STILL RUNNING" in capsys.readouterr().out
    assert jobs.wait([name], pulse=1, poll=0.1) == 1
    printed = capsys.readouterr().out
    assert "failed (exit code 4)" in printed and "é table" in printed
    assert jobs.wait([f"{name}-b"], pulse=1, poll=0.1) == 0  # queued behind a failure, run all the same
    assert "second 12" in capsys.readouterr().out


def test_killed_job_is_lost(name, capsys):
    jobs.FOLDER.mkdir(parents=True, exist_ok=True)
    state = {"name": name, "status": "starting", "command": [sys.executable, "-c", "import time; time.sleep(5)"],
             "env": {}, "after": None, "out": str(jobs._file(name, "out")), "err": str(jobs._file(name, "err"))}
    jobs._file(name, "json").write_text(json.dumps(state), encoding="utf-8")
    # The base interpreter: on Windows the venv's python.exe is a launcher, and killing it is not killing the job.
    code = f"import sys; sys.path[:0] = {sys.path!r}; from proto import jobs; jobs._run({name!r})"
    job = subprocess.Popen([getattr(sys, "_base_executable", sys.executable), "-c", code])
    while jobs._read(name)["status"] != "running":
        time.sleep(0.05)
    assert jobs.state_of(name)["status"] == "running"
    job.kill()
    job.wait()
    assert jobs.wait([name], pulse=0.2, poll=0.1) == 1
    assert "lost" in capsys.readouterr().out


def test_unknown_job():
    with pytest.raises(SystemExit, match="no job named"):
        jobs.wait(["never-started"])


@pytest.mark.skipif(sys.platform != "win32", reason="the memory is read through Windows")
def test_a_job_over_its_memory_is_stopped(name, capsys):
    jobs.start(name, ["python", "-c", "import time; x = b'1' * 300_000_000; time.sleep(60)"], ram=0.2)
    assert jobs.wait([name], pulse=1, poll=0.1) == 1
    printed = capsys.readouterr().out
    assert "failed" in printed and "stopped by its watch" in printed
    assert jobs._read(name)["peak_gb"] >= 0.2


def test_the_ceiling_of_the_night_ends_in_the_morning():
    day = {"ram": 12.0, "raised_until": None}
    night = {"ram": 20.0, "raised_until": "2026-12-26T12:00:00"}
    before, after = datetime(2026, 12, 26, 11, 59), datetime(2026, 12, 26, 12, 0)
    assert jobs.ceiling(night, before) == 20 and jobs.ceiling(night, after) == 12
    assert jobs.ceiling({"ram": 3.0}, after) == 3 and jobs.ceiling({}, before) == 12
    assert jobs.too_much(night, 18, 8, before) is None
    assert "12 GB allowed" in jobs.too_much(night, 18, 8, after)
    assert "free on the machine" in jobs.too_much(night, 13, 2.5, before)
    assert jobs.too_much(day, 11, 1, before) is None  # under 12 GB the floor is not its doing


def test_jobs_share_the_memory():
    night = {"ram": 20.0, "raised_until": "2026-12-26T12:00:00"}
    at_night, by_day = datetime(2026, 12, 26, 3), datetime(2026, 12, 26, 14)
    assert jobs.room_for({"ram": 12.0}, [], by_day)
    assert not jobs.room_for({"ram": 12.0}, [{"ram": 3.0}], by_day)
    assert jobs.room_for({"ram": 6.0}, [{"ram": 3.0}, {"ram": 3.0}], by_day)
    assert jobs.room_for(night, [], by_day)
    assert not jobs.room_for({"ram": 3.0}, [night], at_night)
    assert jobs.room_for({"ram": 8.0}, [{"ram": 12.0}], at_night) and not jobs.room_for({"ram": 9.0}, [{"ram": 12.0}], at_night)
    assert not jobs.room_for({"ram": 8.0}, [{"ram": 12.0}], by_day)


def test_more_than_the_day_allows_is_for_the_night(name, monkeypatch):
    class At(datetime):
        hour_now = 0

        @classmethod
        def now(cls):
            return cls(2026, 12, 26, cls.hour_now, 30)

    monkeypatch.setattr(jobs, "datetime", At)
    with pytest.raises(SystemExit, match="at most 12 GB"):
        jobs.start(name, ["python", "-c", "0"], ram=24, asleep=True)
    for At.hour_now in (0, 12, 23):
        with pytest.raises(SystemExit, match="only from 1:00 to 12:00"):
            jobs.start(name, ["python", "-c", "0"], ram=20)
    for At.hour_now, asleep, end in ((1, False, "2026-12-26T12:00:00"), (0, True, "2026-12-26T12:00:00"), (23, True, "2026-12-27T12:00:00")):
        jobs.start(f"{name}-{At.hour_now}", ["python", "-c", "0"], ram=20, asleep=asleep)
        assert jobs._read(f"{name}-{At.hour_now}")["raised_until"] == end
        jobs.wait([f"{name}-{At.hour_now}"], pulse=1, poll=0.1)


def test_a_job_waits_for_room(name, monkeypatch):
    running = [{"ram": 12.0}]
    monkeypatch.setattr(jobs, "_others", lambda _: running)
    monkeypatch.setattr(jobs.time, "sleep", lambda _: running.clear())  # the other job ends while this one waits
    jobs.FOLDER.mkdir(parents=True, exist_ok=True)
    jobs._write(name, {"name": name, "status": "starting", "command": [sys.executable, "-c", "print('ran')"], "env": {},
                       "after": None, "ram": 12.0, "out": str(jobs._file(name, "out")), "err": str(jobs._file(name, "err"))})
    jobs._run(name)
    assert jobs._read(name)["status"] == "done" and not running


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_the_memory_of_a_tree_counts_its_children():
    from proto.memory import tree_memory

    inner = "import time; x = bytearray(300 << 20); print('up', flush=True); time.sleep(30)"
    outer = f"import subprocess, sys; subprocess.run([sys.executable, '-c', {inner!r}])"
    held = subprocess.Popen([sys.executable, "-c", outer], stdout=subprocess.PIPE)
    try:
        held.stdout.readline()
        assert 0.3 < tree_memory(held.pid) < 0.6
    finally:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(held.pid)], capture_output=True)
