"""S06's report cells again on Brian2, with shorter lives, and their comparison with the GPU's lives cut at the same length.

    python check_brian2.py run OUT.json [--hours H] [--workers N] [--cells 0,3] [--seeds 6]     from PowerShell; a life is written as it ends; stopped at H hours
    python check_brian2.py compare OUT.json                           a line per cell and measure: Brian2, GPU, their difference over its error"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SEEDS = range(112, 120)                  # the first eight of the report
EPISODES, ACTS = 25, 600                 # a life ends there (the report: 40 and 900)
RULE = {"MASKED": "1", "LATE": "0.064"}
CELLS = [("value 12", {**RULE, "REWARDED": "1"}), ("value 12", {**RULE, "REWARDED": "0"}), ("value 12", {**RULE, "ETA_V": "0", "REWARDED": "1"}),
         ("value door", {**RULE, "REWARDED": "0"}), ("value door", {**RULE, "REWARDED": "1"})]
GPU = [ROOT / "results/s06_1_bench_repaired_gpu.json", ROOT / "results/s06_1_bench_repaired_frozen_gpu.json"]


def one(out, cell, seed):
    condition, setting = CELLS[cell]
    os.environ.update(setting, EPISODES=str(EPISODES), BUDGET=str(ACTS))
    from proto.lif.lang.runner.protocol import experiment

    life = experiment(str(Path(__file__).parent / "1_bench")).run((condition, seed))
    reads = [dict(kind=x[0], label=x[1], got=x[3]) for x in life["trace"]]
    Path(f"{out}.{cell}.{seed}").write_text(json.dumps(dict(setting=setting, condition=condition, seed=seed, reads=reads), default=float), encoding="utf8")


def gather(out):
    parts = [Path(f"{out}.{cell}.{seed}") for cell in range(len(CELLS)) for seed in SEEDS]
    lives = [json.loads(p.read_text(encoding="utf8")) for p in parts if p.exists()]
    Path(out).write_text(json.dumps(lives), encoding="utf8")
    return parts, lives


def run(out, hours, workers, cells, seeds):
    os.environ.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")  # each life reserved 0.9 GB for its threads, 0.2 with one
    end, todo, going = time.time() + hours * 3600, [(c, s) for s in SEEDS[:seeds] for c in cells if not Path(f"{out}.{c}.{s}").exists()], []
    while (todo or going) and time.time() < end:
        going = [p for p in going if p.poll() is None]
        while todo and len(going) < workers:
            cell, seed = todo.pop(0)
            going.append(subprocess.Popen([sys.executable, __file__, "one", out, str(cell), str(seed)],
                                          creationflags=getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)))
        time.sleep(5)
    for p in going:                      # past the deadline: each life and its children, by process id
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        else:
            p.kill()
    parts, lives = gather(out)
    print(f"{len(lives)} lives of {len(parts)}, {'stopped at the deadline' if len(lives) < len(parts) else 'all ended'}")
    if len(lives) == len(parts):
        for p in parts:
            p.unlink()


def measures(life):
    import numpy as np

    got = lambda kind: [r["got"] for r in life["reads"] if r["kind"] == kind]
    acts, keep = got("acts"), 0
    while keep < min(len(acts), EPISODES) and sum(acts[:keep]) < ACTS:
        keep += 1
    acts, n = acts[:keep], got("length")[0]
    when = next((i + 1 for i in range(len(acts) - 9) if np.mean(acts[i:i + 10]) < n + .5), np.nan)
    return {"settles": float(when == when), "after, episodes": when, "acts, first five": np.mean(acts[:5]), "acts, last five": np.mean(acts[-5:]),
            "better at the reward, first three (Hz)": np.mean(got("rise reward")[:3]), "better at the start, last five (Hz)": np.mean(got("rise start")[:keep][-5:])}


def compare(out):
    import numpy as np

    brian, gpu = json.load(open(out, encoding="utf8")), [life for f in GPU for life in json.load(open(f, encoding="utf8"))]
    for condition, setting in CELLS:
        a, b = ([measures(life) for life in lives if life["condition"] == condition and life["setting"] == setting] for lives in (brian, gpu))
        print(f"\n{condition}, {setting}: {len(a)} lives on Brian2, {len(b)} on the GPU")
        for k in (a or b)[0]:
            x, y = (np.array([m[k] for m in lives if m[k] == m[k]], float) for lives in (a, b))
            if len(x) < 2 or len(y) < 2:
                continue
            ex, ey = x.std(ddof=1) / len(x) ** .5, y.std(ddof=1) / len(y) ** .5
            gap = f"{(x.mean() - y.mean()) / np.hypot(ex, ey):+.1f}" if ex + ey else "same" if x.mean() == y.mean() else "no spread"
            print(f"  {k:42s} {x.mean():8.2f} ± {ex:.2f}   {y.mean():8.2f} ± {ey:.2f}   {gap}")


if __name__ == "__main__":
    what, out, *rest = sys.argv[1:]
    option = dict(zip(rest[::2], rest[1::2])) if what == "run" else {}
    {"one": lambda: one(out, int(rest[0]), int(rest[1])), "run": lambda: run(out, float(option.get("--hours", 4.9)), int(option.get("--workers", 14)),
                        [int(c) for c in option.get("--cells", "0,1,2,3,4").split(",")], int(option.get("--seeds", len(SEEDS)))),
     "compare": lambda: compare(out)}[what]()
