"""S15C's first look, on a rented machine: the three conditions on seeds 0 and 1, kept cell by cell (S11's cells.py), side by side.

    python -m proto.remote run --hours 1 -- python experiments/emergent/s15_same_cells/found_first.py

Kept in results/s15c_first/ (it comes back, where results/scratch does not); read with found_cells.py and the .json files' measures."""
import subprocess, sys, time

CONDITIONS = {"listens": "listens", "deaf": "deaf", "as before": "before"}
runs = {}
for condition, name in CONDITIONS.items():
    runs[condition] = subprocess.Popen([sys.executable, "experiments/emergent/s11_ready_to_choose/cells.py",
                                        "experiments/emergent/s15_same_cells/3_found_again", condition, "0,1", f"results/s15c_first/{name}"])
    time.sleep(5)
codes = {condition: run.wait() for condition, run in runs.items()}
print("ended:", codes, flush=True)
sys.exit(4 if any(codes.values()) else 0)
