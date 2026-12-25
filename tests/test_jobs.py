"""Detached jobs: how each way of ending is told to the session that waits."""

import json
import subprocess
import sys
import time

import pytest

from proto import jobs


@pytest.fixture
def name():
    """A job name of its own in the real folder (the detached process finds it there), removed afterwards."""
    base = f"test-{time.time_ns()}"
    yield base
    for file in jobs.FOLDER.glob(f"{base}*"):
        for _ in range(50):
            try:
                file.unlink(missing_ok=True)
                break
            except PermissionError:
                time.sleep(0.1)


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
