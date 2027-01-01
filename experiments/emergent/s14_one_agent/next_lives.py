"""S14.2's tuning lives in one rental: a short look first (seed 0, five needs), then eight lives of 48 needs for each of the two conditions, four and four.

    python -m proto.remote run --hours 4 --ram 50 -- python experiments/emergent/s14_one_agent/next_lives.py

Stopped after the first four by the page's stop rule (5), and before the lives (3) if the short look fails, if a circuit is not the one
written in the doc, or if what the acts ask to hear could not be read. The world without the two senses is S14's and S15.4's kept lives."""
import glob, json, os, subprocess, sys

FOLDER = "experiments/emergent/s14_one_agent/2_needed_senses"
FINGERPRINTS = {"as S11 listens needed": "9b06a20e15e6", "as S11 listens all": "cf8a62e121da"}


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
code, new = play("0,1,2,3", 48, 8)
if code or not new:
    sys.exit(4)
lives = [row["measures"] for row in json.load(open(new[-1], encoding="utf-8"))["rows"]["as S11 listens needed"]]
held = sum(m.get("after") is not None for m in lives)
unheard = sum(m.get("needed") != 3 for m in lives)
print(f"the first {len(lives)} lives with the rule: the order held in {held}, a needed sense unheard in {unheard}", flush=True)
if held < 2 or unheard >= 2:
    print("STOP RULE: the last lives are not played", flush=True)
    sys.exit(5)
sys.exit(4 if play("16,17,18,19", 48, 8)[0] else 0)
