"""S18's report, its seven cells one after the other ("## The report" on its page), on one machine.

    python experiments/emergent/s18_what_acts_need/report.py                       on the machine that plays it
    python experiments/emergent/s18_what_acts_need/report.py --rent [--hours 6]    here: rents a machine and runs the line above there
    --cells A,B     only these              --batch 4     lives at a time (else 12 where the machine has 44 GB, 6 below)
    --dry           the circuits checked, the commands printed, nothing played

No report seed is read if something is not as on the tuning lives: a circuit with another fingerprint, or a need of the two
short lives (seeds 0 and 1, `SHORT_NEEDS` needs of cell A) that is not the kept life's (`KEPT`: met or not, the number of acts).
A cell that fails is played again with half the lives at a time, then left; the others go on. Its rows: results/s18_r_<cell>_gpu.json,
read by `report_bars.py`. A batch lasts as long as its longest life: 12 lives at a time, about 3 hours of an RTX 3090 for all."""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FOLDER = "experiments/emergent/s18_what_acts_need/1_bench"
WORLD = {"THING": "1", "TOSS": "1", "SENT_BACK": "1"}   # which thing and one side, both useless; after a lost need the body starts again from nowhere
TWELVE, SIX = "report:324:336", "report:324:330"
CELLS = {   # condition, needs, seeds, what changes in the world, the circuit's fingerprint
    "A": ("heard curious patient fee", 96, TWELVE, {}, "9f7be4f79d7d"),
    "B": ("recruited fee", 96, TWELVE, {}, "cfd28d46bc5d"),
    "C": ("heard curious patient fee coincidence", 36, TWELVE, {}, "9f7be4f79d7d"),
    "D": ("heard patient fee coincidence", 36, TWELVE, {}, "bbcaaa6bde72"),
    "E": ("heard curious patient fee unpaid", 24, TWELVE, {}, "9f7be4f79d7d"),
    "F": ("heard curious patient fee", 48, SIX, {"TOSS": "4", "UNITS_HEARD": "160"}, "6ec04031e668"),
    "G": ("heard curious patient fee", 48, SIX, {"THING": "0", "TOSS": "0"}, "a451fabdded8"),
}
SHORT_NEEDS = 3
# seed: the acts of its first needs and whether they were met, in step 4's kept lives (results/s18_4_fee_a_gpu.json)
KEPT: dict[int, tuple[list[int], list[bool]]] = {0: ([31, 9, 8], [True, True, True]), 1: ([25, 6, 19], [True, True, True])}

say = lambda *words: print(f"{datetime.now(timezone.utc):%H:%M:%S}", *words, flush=True)


def play(condition: str, needs: int, seeds: str, world: dict, batch: int, out: str) -> int:
    env = {**WORLD, **world, "S18_SEEDS": seeds, "NEEDS_MET": str(needs)}
    args = ["run", FOLDER, "--gpu", str(batch), "--only", condition, "--save", out] + (["--report"] if seeds.startswith("report") else [])
    say("#", " ".join(f"{k}={v}" for k, v in env.items()), "proto.lif.lang", " ".join(f'"{a}"' if " " in a else a for a in args))
    return 0 if "--dry" in sys.argv else subprocess.run([sys.executable, "-m", "proto.lif.lang", *args], cwd=ROOT, env={**os.environ, **env}).returncode


def circuit(cell: str) -> str | None:
    """What is wrong with the cell's circuit, None if it is the one written here."""
    condition, _, _, world, known = CELLS[cell]
    told = subprocess.run([sys.executable, "-m", "proto.lif.lang", FOLDER, "--condition", condition], cwd=ROOT, env={**os.environ, **WORLD, **world},
                          capture_output=True, text=True)
    found = re.search(r"fingerprint (\w+)", told.stdout)
    if found and found[1] == known:
        return None
    return f"{cell}, `{condition}`: the circuit is {found[1] if found else told.stderr.strip()[-300:] or 'not built'}, not {known}"


def short(path: Path) -> list[str]:
    """What the short lives do otherwise than the kept ones."""
    lives = {row["seed"]: row["trace"] for row in json.loads(path.read_text(encoding="utf8"))["rows"][CELLS["A"][0]]}
    faults = []
    for seed, (acts, met) in KEPT.items():
        of = lambda kind: [e[3] for e in lives.get(seed, []) if e[0] == kind]
        if of("acts") != acts or [bool(m) for m in of("met")] != met:
            faults.append(f"seed {seed}: acts {of('acts')}, met {of('met')}; the kept life has {acts}, {met}")
    return faults


def here(cells: list[str], batch: int | None) -> int:
    with ThreadPoolExecutor(4) as pool:
        faults = [f for f in pool.map(circuit, cells) if f]
    if not faults and not KEPT:
        faults = ["no kept life to compare the short ones with (`KEPT`)"]
    if not faults:
        say("the circuits are those of the page")
        code = play(CELLS["A"][0], SHORT_NEEDS, ",".join(map(str, KEPT)), {}, len(KEPT), "results/s18_r_short_gpu.json")
        faults = [f"the short lives ended with code {code}"] if code else [] if "--dry" in sys.argv else short(ROOT / "results/s18_r_short_gpu.json")
    if faults:
        say("FAULT, and no report seed was read:\n  " + "\n  ".join(faults))
        return 3
    say("the short lives are the kept ones: the cells follow")
    if batch is None:
        memory = next(int(line.split()[1]) for line in open("/proc/meminfo") if line.startswith("MemTotal")) / 2 ** 20 if Path("/proc/meminfo").exists() else 0
        batch = 12 if memory >= 44 else 6 if memory else 4
        say(f"{memory:.0f} GB of memory: {batch} lives at a time")
    left = []
    for cell in cells:
        condition, needs, seeds, world, _ = CELLS[cell]
        for lives in (batch, max(1, batch // 2)):
            code = play(condition, needs, seeds, world, lives, f"results/s18_r_{cell}_gpu.json")
            say(f"cell {cell} ended with code {code}, {lives} lives at a time")
            if not code:
                break
        else:
            left.append(cell)
    if left:
        say("FAULT: not played to the end:", ", ".join(left))
    return 4 if left else 0


def main() -> int:
    value = lambda name, other=None: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else other
    cells, batch = value("--cells", ",".join(CELLS)).split(","), value("--batch")
    if "--rent" in sys.argv:
        return subprocess.run([sys.executable, "-m", "proto.remote", "run", "--hours", value("--hours", "6"), "--ram", value("--ram", "60"), "--",
                               "python", "experiments/emergent/s18_what_acts_need/report.py", "--cells", ",".join(cells),
                               *(["--batch", batch] if batch else [])], cwd=ROOT).returncode
    return here(cells, int(batch) if batch else None)


if __name__ == "__main__":
    sys.exit(main())
