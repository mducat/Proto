"""S19's report: twelve lives of `again sure` and twelve of `deaf sure`, its lesion, seeds 340 to 351 (the page's section on the report).

    python experiments/emergent/s19_listening_again/report.py [--code FOLDER] [--after JOB [--free 00:50]] [--lives 2] [--ram 8] [--dry]

`--code`: a frozen copy of `src/` and `experiments/` to play (else this checkout).   `--after`: waits for the end of this job of `proto.jobs`, and starts nothing before,
but for the batches that will have ended by `--free`, with ten minutes to spare.
`--lives`: lives a batch, each batch a job of its own, memory watched.   `--ram`: the most a batch may hold, GB.
Started as a job itself, it holds next to nothing while it waits, and it leaves no job queued: S18's Brian2 check lets queued jobs go first.
No report seed is read if a circuit is not the one written here. The cells alternate, so a report cut short is paired seed by seed. A batch whose rows are there is not
played again; one that fails is tried once more, a life at a time. Rows: results/s19_r_<cell>_<first seed>_gpu.json, read by `bars.py`."""
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BENCH = Path("experiments/emergent/s19_listening_again/1_bench")
WORLD = {"THING": "1", "TOSS": "1", "SENT_BACK": "1", "NEEDS_MET": "96", "PYTHONIOENCODING": "utf-8"}
CELLS = {"again": ("again sure", "ee240cbd6e28"), "deaf": ("deaf sure", "f0b85077f648")}
FIRST, LAST = 340, 352
MINUTES = {"again": 34, "deaf": 52}   # a batch of two lives, as on the tuning seeds

say = lambda *words: print(f"{datetime.now():%H:%M:%S}", *words, flush=True)
value = lambda name, other: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else other
CODE = Path(value("--code", ROOT)).resolve()
DRY = "--dry" in sys.argv


def circuit(cell: str) -> str | None:
    """What is wrong with the cell's circuit, None if it is the one written here."""
    condition, known = CELLS[cell]
    told = subprocess.run([sys.executable, "-m", "proto.lif.lang", str(CODE / BENCH), "--condition", condition], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, **WORLD, "PYTHONPATH": str(CODE / "src")})
    found = re.search(r"fingerprint (\w+)", told.stdout)
    return None if found and found[1] == known else f"`{condition}`: the circuit is {found[1] if found else told.stderr[-300:] or 'not built'}, not {known}"


def ended(job: str) -> dict | None:
    """The job's state once it has ended (a job whose process is gone has)."""
    from proto.jobs import state_of
    state = state_of(job)
    return None if state["status"] in ("starting", "queued", "running") else state


def whole(out: Path, condition: str, seeds: range) -> bool:
    return out.exists() and {r["seed"] for r in json.loads(out.read_text(encoding="utf8"))["rows"].get(condition, [])} >= set(seeds)


def play(cell: str, seeds: range, ram: str, lives: int) -> bool:
    condition, name = CELLS[cell][0], f"s19_r_{cell}_{seeds[0]}"
    out = ROOT / "results" / f"{name}_gpu.json"
    if whole(out, condition, seeds):
        say(f"{name}: its rows are there")
        return True
    env = {**WORLD, "PYTHONPATH": str(CODE / "src"), "S19_SEEDS": f"report:{seeds[0]}:{seeds[-1] + 1}"}
    command = [sys.executable, "-m", "proto.jobs", "start", name, "--ram", ram, "--out", f"results/{name}_gpu.txt", *(x for k, v in env.items() for x in ("--env", f"{k}={v}")),
               "--", sys.executable, "-m", "proto.lif.lang", "run", str(CODE / BENCH), "--gpu", str(lives), "--only", condition, "--report", "--save", str(out)]
    say(" ".join(command[3:]))
    if DRY:
        return True
    subprocess.run(command, cwd=ROOT, check=True)
    while not (state := ended(name)):
        time.sleep(20)
    say(name, state["status"], f"peak {state.get('peak_gb')} GB")
    return state["status"] == "done" and whole(out, condition, seeds)


def main() -> int:
    faults = [f for f in map(circuit, CELLS) if f]
    if faults:
        say("FAULT, and no report seed was read:\n  " + "\n  ".join(faults))
        return 3
    say("the circuits are those of the page")
    after, lives, ram = value("--after", None), int(value("--lives", 2)), value("--ram", "8")
    free = None
    if "--free" in sys.argv:
        free = datetime.combine(datetime.now(), datetime.strptime(value("--free", ""), "%H:%M").time())
        free += timedelta(days=free < datetime.now())
    left = []
    for first in range(FIRST, LAST, lives):
        for cell in CELLS:
            seeds = range(first, min(first + lives, LAST))
            if after and not DRY and not (free and datetime.now() + timedelta(minutes=MINUTES[cell] * lives / 2 + 10) < free):
                say("waiting for", after)
                while not ended(after):
                    time.sleep(60)
                after = None
            if not play(cell, seeds, ram, lives) and not play(cell, seeds, ram, 1):
                left.append((cell, seeds))
    if left:
        say("NOT PLAYED TO THE END:", "; ".join(f"{cell} {s[0]} to {s[-1]}" for cell, s in left))
    return 4 if left else 0


if __name__ == "__main__":
    sys.exit(main())
