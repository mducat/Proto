"""S14.2's tuning lives in one rental: a short look first (seed 0, five needs), then eight lives of 48 needs for each of the two conditions.

    python -m proto.remote run --hours 5 --ram 60 -- python experiments/emergent/s14_one_agent/next_lives.py

Not to run before S18's report is read (the coordinator's word). Stopped before the lives (3) if the short look fails, if a circuit is not the one
written in the doc, or if what the acts ask to hear could not be read. The world without the two senses is S14's and S15.4's kept lives."""
import glob, json, os, subprocess, sys

FOLDER = "experiments/emergent/s14_one_agent/2_needed_senses"
FINGERPRINTS = {"as S11 listens needed": "789d0bd84828", "as S11 listens all": "0587447d0cc9"}


def play(seeds, needs, batch):
    before = set(glob.glob("results/rows/S14B_*.json"))
    code = subprocess.run([sys.executable, "-m", "proto.lif.lang", "run", FOLDER, "--gpu", str(batch), "--only", ",".join(FINGERPRINTS)],
                          env={**os.environ, "S14_SEEDS": seeds, "NEEDS_MET": str(needs)}).returncode
    return code, sorted(set(glob.glob("results/rows/S14B_*.json")) - before)


code, new = play("0", 5, 2)
faults = [f"the short look ended with code {code}, rows {new}"] if code or not new else []
if not faults:
    rows = json.load(open(new[-1], encoding="utf-8"))
    for condition, mark in FINGERPRINTS.items():
        if f"{condition} {mark}" not in rows.get("circuits", ""):
            faults.append(f"{condition}: the circuit is not {mark} ({rows.get('circuits')})")
        life = rows["rows"][condition][0]
        read = life["measures"]
        units = {t[3] for t in life["trace"] if t[0] == "unit"}
        print(condition, "needs met", read.get("met_all"), "units", sorted(units), "useless senses heard", read.get("needless"), "from need", read.get("deaf"), flush=True)
        if not units - {-1, None}:
            faults.append(f"{condition}: no unit ever stands for a situation")
        if "needed" in condition and read.get("needed") is None:
            faults.append(f"{condition}: what the acts ask to hear was not read")
if faults:
    print("FAULT in the short look:\n  " + "\n  ".join(faults), flush=True)
    sys.exit(3)
sys.exit(4 if play("0,1,2,3,16,17,18,19", 48, int(os.environ.get("BATCH", 8)))[0] else 0)
