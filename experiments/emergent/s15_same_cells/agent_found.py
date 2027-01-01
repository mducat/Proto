"""S15.4's lives in one rental: a short look first (seed 0, ten needs), then the eight tuning lives of 24 needs a condition.

    python -m proto.remote run --hours 2 --ram 60 -- python experiments/emergent/s15_same_cells/agent_found.py

Stopped before the lives (3) if the short look fails, or if no fact is written again under the hush."""
import glob, json, os, subprocess, sys

FOLDER = "experiments/emergent/s15_same_cells/4_agent_found_again"


def play(seeds, needs, batch):
    before = set(glob.glob("results/rows/S15D_*.json"))
    code = subprocess.run([sys.executable, "-m", "proto.lif.lang", "run", FOLDER, "--gpu", str(batch)],
                          env={**os.environ, "S15_SEEDS": seeds, "NEEDS_MET": str(needs)}).returncode
    return code, sorted(set(glob.glob("results/rows/S15D_*.json")) - before)


code, new = play("0", 10, 3)
if code or not new:
    print(f"FAULT: the short look ended with code {code}, rows {new}", flush=True)
    sys.exit(3)
rows = json.load(open(new[-1], encoding="utf-8"))["rows"]
for condition, lives in rows.items():
    notes = [t[:4] for t in lives[0]["trace"] if t[0] in ("note new", "note heard", "hushed")]
    print(condition, notes, flush=True)
    if "hushed" in condition and not any(t[0] == "note new" and int(str(t[1]).split()[0]) > 1 for t in notes):
        print("FAULT: no fact is written again under the hush", flush=True)
        sys.exit(3)
sys.exit(4 if play("0,1,2,3,16,17,18,19", 24, 12)[0] else 0)
