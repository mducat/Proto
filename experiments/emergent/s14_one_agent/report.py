"""S14's report in one rental: a short tuning life first, then the report seeds, and none of them if the first shows a fault.

    python experiments/emergent/s14_one_agent/report.py            on the rented machine: the short lives, their check, the report
    python experiments/emergent/s14_one_agent/report.py --rent [--hours 5]
                                                                   here: rents a machine and runs the line above there
    python experiments/emergent/s14_one_agent/report.py --later 2027-01-01T00:10 [--hours 5]
                                                                   here: at that time (UTC), starts the job `s14_report` (`--rent`)
    python experiments/emergent/s14_one_agent/report.py --pulse 2027-01-01T00:12
                                                                   for a session: ends at that time (0), or 40 minutes from now (3)
    python experiments/emergent/s14_one_agent/report.py --check ROWS.json [...] [--kept]
                                                                   the check alone (`--kept`: on whole kept lives, their first needs)

The short lives are two tuning lives (seeds 0 and 3) of three needs under each signal. They are stopped on as a fault when
- the run fails, or a circuit is not the one read on the tuning lives (its fingerprint);
- a need differs from the kept tuning lives (met or not, the number of acts): the protocol's four reads moved on 2026-12-31
  (after their event, with its length) must change no pulse or wait of a life;
- a moved read is missing: `paid ms` over 0 at each need met, `no ms` over 0 where a key was refused.
The report is then the twelve seeds 312 to 323 (never read), `as S11` then `one agent`, lives of 48 needs, in batches of six
(of twelve on a machine of 44 GB or more). About 3 hours; the hours asked for are a ceiling, for a batch waits for its longest life.

`--later` waits in a detached process of its own, not as a job of `proto.jobs`: a job that sleeps there holds its room of
memory among the day's jobs all the while (two that fill the 12 GB kept it queued, and once in it would have kept the next out).
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FOLDER = "experiments/emergent/s14_one_agent/1_agent"
SHORT_SEEDS, SHORT_NEEDS = "0,3", 3
REPORT_SEEDS = "report:312:324"
FINGERPRINTS = {"as S11": "aad63d10afa5", "one agent": "163054bc8efb"}
# the first three needs of the kept tuning lives (rows S14A_2026-12-31_074146 and _082434): acts of each, all met; keys refused in each
KEPT = {("as S11", 0): ([24, 31, 20], [0, 0, 1]), ("as S11", 3): ([64, 31, 13], [1, 2, 0]),
        ("one agent", 0): ([24, 27, 26], [0, 0, 1]), ("one agent", 3): ([64, 37, 10], [1, 2, 0])}


def check(paths: list[str], kept: bool = False) -> list[str]:
    """The faults of the short lives, as lines; none when they are the kept lives with their moved reads."""
    faults, seen = [], set()
    for path in paths:
        rows = json.load(open(path, encoding="utf-8"))
        for cond, lives in rows["rows"].items():
            if cond not in FINGERPRINTS:
                continue
            if f"{cond} {FINGERPRINTS[cond]}" not in rows.get("circuits", ""):
                faults.append(f"{cond}: the circuit is not {FINGERPRINTS[cond]} ({rows.get('circuits')})")
            for row in lives:
                if (cond, row["seed"]) not in KEPT:
                    continue
                seen.add((cond, row["seed"]))
                trace = [t[:4] for t in row["trace"]]
                of = lambda kind: [t[3] for t in trace if t[0] == kind]
                acts, refused = KEPT[cond, row["seed"]]
                n = len(acts)
                if not kept and len(of("acts")) != n:
                    faults.append(f"{cond}, seed {row['seed']}: {len(of('acts'))} needs, not {n}")
                if of("acts")[:n] != acts or of("met")[:n] != [True] * n or of("refusals")[:n] != refused:
                    faults.append(f"{cond}, seed {row['seed']}: needs 1 to {n} are not the kept life's: acts {of('acts')[:n]} for {acts}, "
                                  f"met {of('met')[:n]}, keys refused {of('refusals')[:n]} for {refused}")
                paid_ms = [t[3] for t in trace if t[0] == "paid ms" and int(t[1]) < n]
                no_ms = [t[3] for t in trace if t[0] == "no ms" and int(t[1]) < n]
                if len(paid_ms) != n or min(paid_ms, default=0) <= 0:
                    faults.append(f"{cond}, seed {row['seed']}: `paid ms` {paid_ms}, where {n} needs are met")
                if not no_ms or min(no_ms) <= 0:
                    faults.append(f"{cond}, seed {row['seed']}: `no ms` {no_ms}, where {sum(refused)} keys are refused")
                rate = lambda kind: [round(t[3] or 0.0, 2) for t in trace if t[0] == kind and int(t[1]) < n]
                print(f"  {cond}, seed {row['seed']}: paid {rate('paid')} Hz over {paid_ms} ms, end worse {rate('end worse')}; "
                      f"no worse {rate('no worse')}, no better {rate('no better')} Hz over {no_ms} ms", flush=True)
    faults += [f"{cond}, seed {seed}: no life" for cond, seed in sorted(set(KEPT) - seen)]
    return faults


def play(args: list[str], env: dict) -> int:
    print(f"# run {FOLDER} {' '.join(args)} {env}", flush=True)
    return subprocess.run([sys.executable, "-m", "proto.lif.lang", "run", FOLDER, *args], cwd=ROOT, env={**os.environ, **env}).returncode


def there() -> int:
    """On the rented machine: the short lives, their check, then the report seeds."""
    before = set((ROOT / "results" / "rows").glob("S14A_*.json"))
    code = play(["--gpu", "4"], {"S14_SEEDS": SHORT_SEEDS, "NEEDS_MET": str(SHORT_NEEDS)})
    new = sorted(set((ROOT / "results" / "rows").glob("S14A_*.json")) - before)
    faults = [f"the short lives ended with code {code}"] if code else check([str(p) for p in new]) if new else ["the short lives kept no rows"]
    if faults:
        print("FAULT in the short lives; no report seed was touched:\n  " + "\n  ".join(faults), flush=True)
        return 3
    print("the short lives are the kept ones, with their moved reads: the report seeds follow", flush=True)
    memory = next(int(line.split()[1]) for line in open("/proc/meminfo") if line.startswith("MemTotal")) / 2**20
    batch = 12 if memory >= 44 else 6   # a life of 48 needs is foretold at 1.6 to 2 GB of the machine's memory
    print(f"{memory:.0f} GB of memory: batches of {batch} lives", flush=True)
    for cond in ("as S11", "one agent"):
        code = play(["--gpu", str(batch), "--report", "--only", cond], {"S14_SEEDS": REPORT_SEEDS})
        if code:
            print(f"FAULT: `{cond}` on the report seeds ended with code {code}", flush=True)
            return 4
    return 0


def until(at: str, at_most: float = float("inf")) -> bool:
    """Sleeps to that time (UTC), or for `at_most` seconds: whether the time has come."""
    end, began = datetime.fromisoformat(at).replace(tzinfo=timezone.utc), time.monotonic()
    while (left := (end - datetime.now(timezone.utc)).total_seconds()) > 0 and time.monotonic() - began < at_most:
        time.sleep(min(left, 30.0, max(at_most - (time.monotonic() - began), 0.1)))
    return left <= 0


LOG = ROOT / "results" / "scratch" / "s14_later.log"


def later(at: str, hours: float, detached: bool) -> int:
    """Here: a process of its own that waits for the hour (UTC), then starts the rental as the job `s14_report`."""
    quiet = {"stdin": subprocess.DEVNULL, "cwd": ROOT}
    if sys.platform == "win32":
        quiet["creationflags"] = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    if not detached:
        with open(LOG, "ab") as log:
            child = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--later", at, "--hours", f"{hours:g}", "--detached"],
                                     stdout=log, stderr=log, **quiet)
        print(f"process {child.pid} waits for {at} UTC, then starts the job s14_report; it writes to {LOG}")
        return 0
    print(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC: waiting for {at}", flush=True)
    until(at)
    print(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC: starting the job", flush=True)
    return subprocess.run([sys.executable, "-m", "proto.jobs", "start", "s14_report", "--ram", "1.5", "--out", "results/s14_report.txt",
                           "--env", "PYTHONIOENCODING=utf-8", "--", sys.executable, "experiments/emergent/s14_one_agent/report.py",
                           "--rent", "--hours", f"{hours:g}"], stdout=sys.stdout, stderr=sys.stderr, **quiet).returncode


def rent(hours: float) -> int:
    """Here: rents a machine and runs this file there."""
    for attempt in range(5):   # a machine not had (none free, the day's limit) is asked for again, 20 minutes later; a run that began is not
        print(f"# renting at {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC", flush=True)
        began = time.monotonic()
        code = subprocess.run([sys.executable, "-m", "proto.remote", "run", "--hours", f"{hours:g}", "--",
                               "python", "experiments/emergent/s14_one_agent/report.py"], cwd=ROOT).returncode
        if code != 1 or time.monotonic() - began > 240:   # 1: `proto.remote` itself gave up (what ran there ends with 0, 3 or 4)
            break
        time.sleep(1200)
    return code


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] == "--check":
        faults = check([a for a in args[1:] if a != "--kept"], kept="--kept" in args)
        print("\n".join(["FAULT:"] + ["  " + f for f in faults]) if faults else "no fault")
        return 3 if faults else 0
    value = lambda name, default: args[args.index(name) + 1] if name in args else default
    if args and args[0] == "--rent":
        return rent(float(value("--hours", 5)))
    if args and args[0] == "--later":
        return later(args[1], float(value("--hours", 5)), "--detached" in args)
    if args and args[0] == "--pulse":
        come = until(args[1], 40 * 60.0)
        print("IT IS TIME" if come else "NOT YET: start the same pulse again", flush=True)
        return 0 if come else 3
    try:
        return there()
    except Exception as fault:   # not 1, which is read here as a machine not had
        print(f"FAULT of the report's own script: {fault!r}", flush=True)
        return 4


if __name__ == "__main__":
    sys.exit(main())
