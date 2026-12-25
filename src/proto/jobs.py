"""Long runs that outlive the session that starts them, and a wait that outlives its silence.

    python -m proto.jobs start L101 --out results/l101_gpu.txt --env L101_N=12 -- python -m proto.lif.lang run L101 --gpu
    python -m proto.jobs start L102 --after L101 -- python -m proto.lif.lang run L102 --gpu
    python -m proto.jobs wait L102
    python -m proto.jobs status

`start` runs a command detached, with no window; `--after` queues it behind another job, whether that one ends well
or not, so that the GPU is never left idle. `wait` is for a Claude session, as a background command: the session is
woken when it exits. It exits when a job ends (0), when one fails or disappears (1), or after `--pulse` minutes with
everything still running (3). The last case is there because the app closes a session left silent for about an hour,
and its background commands with it: a longer wait is never heard of (`docs/tools.md`, "Waiting for a long run")."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "results" / "scratch" / "jobs"
RAM = 12.0  # GB a job may hold, itself and all it starts, before it is stopped (Mathias works on this machine, 32 GB)
PULSE = 40.0  # minutes: waits of 48 and 56 silent minutes were heard of, those of 63 and more were not
ENDED = ("done", "failed", "lost")


def _file(name: str, kind: str) -> Path:
    if not re.fullmatch(r"[\w.-]+", name):
        raise SystemExit(f"job name {name!r}: letters, digits, '_', '-' and '.' only")
    return FOLDER / f"{name}.{kind}"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _write(name: str, state: dict) -> None:
    """The state replaced in one step, so that a reader never finds half of it."""
    part = _file(name, f"{os.getpid()}.part")
    part.write_text(json.dumps(state, indent=1), encoding="utf-8")
    for _ in range(50):
        try:
            part.replace(_file(name, "json"))
            return
        except PermissionError:  # Windows: a reader has it open
            time.sleep(0.05)
    part.replace(_file(name, "json"))


@contextmanager
def _lock(name: str):
    """Yields whether the job's lock was free. The system drops a dead process's lock, so it tells a job that runs
    from one that was killed or cut by a restart, which a process id (reused) does not."""
    with open(_file(name, "lock"), "a+b") as held:
        held.seek(0)
        try:
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(held.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            yield False
            return
        try:
            yield True
        finally:
            if sys.platform == "win32":
                held.seek(0)
                msvcrt.locking(held.fileno(), msvcrt.LK_UNLCK, 1)


def _read(name: str) -> dict:
    for _ in range(50):
        try:
            return json.loads(_file(name, "json").read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise SystemExit(f"no job named {name} in {FOLDER}") from None
        except PermissionError:
            time.sleep(0.05)
    raise SystemExit(f"{_file(name, 'json')} cannot be read")


def state_of(name: str) -> dict:
    """The job's state; "lost" if it says it runs and no process holds its lock."""
    state = _read(name)
    if state["status"] in ENDED:
        return state
    with _lock(name) as free:
        if not free:
            return state
    state = _read(name)  # it may have ended between the two
    return state if state["status"] in ENDED else {**state, "status": "lost"}


def start(name: str, command: list[str], out: str | None = None, env: dict | None = None,
          after: str | None = None, ram: float = RAM) -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    if after:
        _read(after)
        if after == name:
            raise SystemExit("a job cannot wait for itself")
    if _file(name, "json").exists() and state_of(name)["status"] not in ENDED:
        raise SystemExit(f"{name} is already running")
    if command[0] == "python":
        command = [sys.executable, *command[1:]]
    _write(name, {"name": name, "status": "starting", "command": command, "env": env or {}, "after": after, "ram": ram,
                  "out": str((ROOT / out) if out else _file(name, "out")), "err": str(_file(name, "err"))})
    options = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "cwd": ROOT}
    if sys.platform == "win32":
        options["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        options["start_new_session"] = True
    with open(_file(name, "err"), "wb") as err:
        subprocess.Popen([sys.executable, "-m", "proto.jobs", "_run", name], stderr=err, **options)
    for _ in range(300):
        if _read(name)["status"] != "starting":
            print(f"{name}: {_read(name)['status']}; errors in {_file(name, 'err')}")
            return
        time.sleep(0.1)
    raise SystemExit(f"{name} did not start: see {_file(name, 'err')}")


def _watched(command: list[str], ram: float | None, every: float = 5.0, **options) -> tuple[int, float, bool]:
    """The command run to its end, or stopped with all it started once they hold more than `ram` GB of private memory:
    its exit code, the most it held (GB, looked at every few seconds) and whether it was stopped."""
    job = subprocess.Popen(command, **options)
    peak = 0.0
    while True:
        try:
            return job.wait(timeout=every), peak, False
        except subprocess.TimeoutExpired:
            pass
        if sys.platform != "win32":
            continue
        from .memory import tree_memory

        peak = max(peak, tree_memory(job.pid))
        if ram and peak > ram:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(job.pid)], capture_output=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)
            return job.wait(), peak, True


def _run(name: str) -> None:
    """The detached process: waits for its turn, runs the command and writes how it ended."""
    with _lock(name) as free:
        if not free:
            raise SystemExit(f"{name} is already running")
        state = _read(name)
        if state["after"]:
            _write(name, state := {**state, "status": "queued"})
            while state_of(state["after"])["status"] not in ENDED:
                time.sleep(2)
        _write(name, state := {**state, "status": "running", "started": _now()})
        code, peak, cut = None, 0.0, False
        try:
            out = Path(state["out"])
            out.parent.mkdir(parents=True, exist_ok=True)
            with open(out, "wb") as table:
                table.write(f"# {subprocess.list2cmdline(state['command'][1:])} {state['env'] or ''} "
                            f"{state['started']}\n".encode())
                table.flush()
                code, peak, cut = _watched(state["command"], state.get("ram"), cwd=ROOT, stdin=subprocess.DEVNULL,
                                           stdout=table, env={**os.environ, "PYTHONUTF8": "1", **state["env"]})
                if cut:
                    print(f"stopped by its watch: it held {peak:.1f} GB, over the {state['ram']:g} GB allowed (--ram)",
                          file=sys.stderr, flush=True)
        finally:
            _write(name, {**state, "status": "done" if code == 0 and not cut else "failed", "code": code, "ended": _now(),
                          "peak_gb": round(peak, 1)})


def _tail(path: str, lines: int) -> str:
    try:
        return "\n".join(Path(path).read_text(encoding="utf-8", errors="replace").splitlines()[-lines:])
    except OSError:
        return "(no file)"


def wait(names: list[str], pulse: float = PULSE, poll: float = 5.0) -> int:
    """Until one of the jobs ends, or `pulse` minutes; prints what to do next, for the session it wakes."""
    until = time.monotonic() + 60 * pulse
    while True:
        states = {name: state_of(name) for name in names}
        ended = [name for name in names if states[name]["status"] in ENDED]
        if ended or time.monotonic() >= until:
            break
        time.sleep(min(poll, max(0.0, until - time.monotonic())))
    left = [name for name in names if name not in ended]
    for name in ended:
        state = states[name]
        print(f"{name}: {state['status']} (exit code {state.get('code')}), {state.get('peak_gb', '?')} GB at most, "
              f"output in {state['out']}")
        print(_tail(state["out"], 40))
        if state["status"] != "done":
            print(f"--- last errors, {state['err']}\n{_tail(state['err'], 25)}")
    if left:
        print("STILL RUNNING: " + ", ".join(f"{name} ({states[name]['status']})" for name in left))
        print("Wait again now, in the background, before ending the turn: "
              f".venv/Scripts/python -m proto.jobs wait {' '.join(left)}")
    if any(states[name]["status"] != "done" for name in ended):
        return 1
    return 0 if ended else 3


def status() -> None:
    for file in sorted(FOLDER.glob("*.json"), key=lambda f: f.stat().st_mtime):
        state = state_of(file.stem)
        print(f"{state['name']:24} {state['status']:9} {state.get('started', ''):20} {state.get('ended', ''):20} "
              + (f"{state['peak_gb']} GB" if "peak_gb" in state else ""))


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    command: list[str] = []
    if argv[:1] == ["start"] and "--" in argv:
        cut = argv.index("--")
        argv, command = argv[:cut], argv[cut + 1:]
    parser = argparse.ArgumentParser(prog="python -m proto.jobs", description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one = sub.add_parser("start", help="run a command detached: start NAME [options] -- COMMAND")
    one.add_argument("name")
    one.add_argument("--out", help="file for its output, from the root (default: results/scratch/jobs/NAME.out)")
    one.add_argument("--env", action="append", default=[], metavar="KEY=VALUE")
    one.add_argument("--after", metavar="JOB", help="start when this job has ended, well or not")
    one.add_argument("--ram", type=float, default=RAM, metavar="GB",
                     help="stop the job, and all it started, once they hold more memory than this (default %(default)g)")
    many = sub.add_parser("wait", help="exit when one of the jobs ends, or after --pulse minutes")
    many.add_argument("names", nargs="+")
    many.add_argument("--pulse", type=float, default=PULSE)
    sub.add_parser("status")
    sub.add_parser("_run").add_argument("name")
    args = parser.parse_args(argv)
    if args.action == "start":
        if not command:
            parser.error("the command goes after --")
        start(args.name, command, args.out, dict(pair.split("=", 1) for pair in args.env), args.after, args.ram)
    elif args.action == "wait":
        return wait(args.names, args.pulse)
    elif args.action == "status":
        status()
    else:
        _run(args.name)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
