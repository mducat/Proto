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
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDER = Path(os.environ.get("PROTO_JOBS") or ROOT / "results" / "scratch" / "jobs")  # the variable: for the tests
RAM = 12.0  # GB a job may hold, itself and all it starts, and all jobs together: Mathias works on this machine (32 GB)
NIGHT_RAM = 20.0  # the most `--ram` may ask at night; it ends at the next MORNING
NIGHT, MORNING = 1, 12  # local hours of his night (Mathias, 2026-12-25); from MORNING every ceiling is RAM again
FLOOR = 3.0  # GB: with less free on the machine, a job over RAM is stopped at any hour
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


def ceiling(state: dict, now: datetime) -> float:
    """What the job may hold now (GB): what it was given, and no more than RAM from the first morning after its launch."""
    given = state.get("ram") or RAM
    until = state.get("raised_until")
    return given if given <= RAM or (until and now < datetime.fromisoformat(until)) else RAM


def too_much(state: dict, held: float, free: float, now: datetime) -> str | None:
    """Why a job that holds `held` GB must stop, on a machine with `free` GB left."""
    allowed = ceiling(state, now)
    if held > allowed:
        return f"it held {held:.1f} GB, over the {allowed:g} GB allowed at this hour (--ram)"
    if held > RAM and free < FLOOR:
        return f"it held {held:.1f} GB with {free:.1f} GB free on the machine, under {FLOOR:g}"
    return None


def room_for(state: dict, running: list[dict], now: datetime) -> bool:
    """Whether the job may start beside those running: their ceilings with its own stay under RAM by day and NIGHT_RAM at
    night, or under the highest of them when one was raised before the night's hour. Nothing brings the sum down at noon: jobs
    meant to run past it are given ceilings that hold in RAM together."""
    all_ = [ceiling(s, now) for s in (state, *running)]
    return sum(all_) <= max(NIGHT_RAM if NIGHT <= now.hour < MORNING else RAM, *all_)


def _others(name: str) -> list[dict]:
    """The jobs of this checkout that run now."""
    names = [f.stem for f in FOLDER.glob("*.json") if f.stem != name]
    said = [n for n in names if _read(n)["status"] == "running"]
    return [s for s in map(state_of, said) if s["status"] == "running"]


def start(name: str, command: list[str], out: str | None = None, env: dict | None = None,
          after: str | None = None, ram: float = RAM, asleep: bool = False) -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    if after:
        _read(after)
        if after == name:
            raise SystemExit("a job cannot wait for itself")
    if _file(name, "json").exists() and state_of(name)["status"] not in ENDED:
        raise SystemExit(f"{name} is already running")
    if not 0 < ram <= NIGHT_RAM:
        raise SystemExit(f"--ram {ram:g}: at most {RAM:g} GB, or up to {NIGHT_RAM:g} at night")
    now = datetime.now()
    if ram > RAM and not (asleep or NIGHT <= now.hour < MORNING):
        raise SystemExit(f"--ram {ram:g}: over {RAM:g} GB only from {NIGHT}:00 to {MORNING}:00, or with --asleep once Mathias has said so")
    morning = now.replace(hour=MORNING, minute=0, second=0, microsecond=0)
    raised_until = morning if now < morning else morning + timedelta(days=1)
    if command[0] == "python":
        command = [sys.executable, *command[1:]]
    _write(name, {"name": name, "status": "starting", "command": command, "env": env or {}, "after": after, "ram": ram,
                  "raised_until": raised_until.isoformat() if ram > RAM else None,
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


def _watched(state: dict, every: float = 5.0, **options) -> tuple[int, float, str | None]:
    """The job's command run to its end, or stopped with all it started once they hold too much private memory
    (`too_much`): its exit code, the most it held (GB, looked at every few seconds) and why it was stopped."""
    job = subprocess.Popen(state["command"], **options)
    peak = 0.0
    while True:
        try:
            return job.wait(timeout=every), peak, None
        except subprocess.TimeoutExpired:
            pass
        if sys.platform != "win32":
            continue
        from .memory import memory, tree_memory

        held = tree_memory(job.pid)
        peak = max(peak, held)
        why = too_much(state, held, memory()[0], datetime.now())
        if why:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(job.pid)], capture_output=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)
            return job.wait(), peak, why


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
        while state["status"] != "running":
            with _lock("_start") as mine:  # one job looks for room at a time, or two would take the same
                if mine and room_for(state, _others(name), datetime.now()):
                    _write(name, state := {**state, "status": "running", "started": _now()})
                    break
            if state["status"] != "queued":
                _write(name, state := {**state, "status": "queued"})
            time.sleep(2)
        code, peak, cut = None, 0.0, None
        try:
            out = Path(state["out"])
            out.parent.mkdir(parents=True, exist_ok=True)
            with open(out, "wb") as table:
                table.write(f"# {subprocess.list2cmdline(state['command'][1:])} {state['env'] or ''} "
                            f"{state['started']}\n".encode())
                table.flush()
                code, peak, cut = _watched(state, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=table,
                                           env={**os.environ, "PYTHONUTF8": "1", **state["env"]})
                if cut:
                    print(f"stopped by its watch: {cut}", file=sys.stderr, flush=True)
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
                     help="the most the job may hold, with all it starts (default %(default)g); above, up to "
                          f"{NIGHT_RAM:g} at night, from {NIGHT}:00 to {MORNING}:00")
    one.add_argument("--asleep", action="store_true", help="Mathias has said he is going to sleep: the night has begun before its hour")
    many = sub.add_parser("wait", help="exit when one of the jobs ends, or after --pulse minutes")
    many.add_argument("names", nargs="+")
    many.add_argument("--pulse", type=float, default=PULSE)
    sub.add_parser("status")
    sub.add_parser("_run").add_argument("name")
    args = parser.parse_args(argv)
    if args.action == "start":
        if not command:
            parser.error("the command goes after --")
        start(args.name, command, args.out, dict(pair.split("=", 1) for pair in args.env), args.after, args.ram, args.asleep)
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
