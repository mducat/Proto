"""Step 5: each value of the rule a fifth less and a fifth more, one at a time, in the circuit that step 4 keeps.

    python experiments/emergent/s18_what_acts_need/moves.py            the table of the moves played so far
    python experiments/emergent/s18_what_acts_need/moves.py --run      plays those that are not (4 lives of 36 needs each, one batch a move), then the table

A move holds if six needs in a row come by need 36 and no useless sense is asked for from need 12 on, each in 3 lives of 4 or more, and the three needed senses
are still heard in all four. Bar: 11 of the 12 hold."""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report_bars import err, life  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
FOLDER, CONDITION = "experiments/emergent/s18_what_acts_need/1_bench", "heard curious patient fee"
WORLD = {"THING": "1", "TOSS": "1", "SENT_BACK": "1", "NEEDS_MET": "36", "S18_SEEDS": "0:4"}
MOVES = [(knob, value) for knob, *values in (("GIVE_UP", "0.0024", "0.0036"), ("COMPARE", "0.64", "0.96"), ("DEMAND", "7.2", "10.8"), ("PUSH_TO_TRY", "3.2", "4.8"),
                                            ("STRANGE", "0.4", "0.6"), ("WAIT", "0.8", "1.2")) for value in values]


def rows(knob, value) -> Path:
    return ROOT / "results" / f"s18_5_{knob.lower()}_{value}_gpu.json"


def play() -> int:
    for knob, value in MOVES:
        if not rows(knob, value).exists():
            print(f"# {knob}={value}", flush=True)
            code = subprocess.run([sys.executable, "-m", "proto.lif.lang", "run", FOLDER, "--gpu", "4", "--only", CONDITION, "--save", str(rows(knob, value))],
                                  cwd=ROOT, env={**os.environ, **WORLD, knob: value}).returncode
            if code:
                print(f"FAULT: {knob}={value} ended with code {code}", flush=True)
                return code
    return 0


def table() -> None:
    print("| Value moved | Six in a row by need 36 | from need | No useless sense asked for from need 12 | from need | The three needed heard at the end | Acts | |\n" + "|---" * 8 + "|")
    hold, read = 0, 0
    for knob, value in MOVES:
        if not rows(knob, value).exists():
            continue
        lives = [life(r) for r in json.loads(rows(knob, value).read_text(encoding="utf8"))["rows"][CONDITION]]
        n, six, gone = len(lives), [x["six"] for x in lives if x["six"]], [x["gone"] for x in lives if x["gone"] is not None]
        soon, whole = sum(g <= 12 for g in gone), sum(x["needed"] == 3 for x in lives)
        ok = len(six) >= 3 and soon >= 3 and whole == n
        hold, read = hold + ok, read + 1
        print(f"| {knob} {value} | {len(six)} of {n} | {err(six)} | {soon} of {n} | {err(gone)} | {whole} of {n} | {err([x['acts'] for x in lives], 0)} | {'holds' if ok else '**does not**'} |")
    print(f"\n{hold} of {read} hold (bar: 11 of 12)")


if __name__ == "__main__":
    ended = play() if "--run" in sys.argv else 0
    table()
    sys.exit(ended)
