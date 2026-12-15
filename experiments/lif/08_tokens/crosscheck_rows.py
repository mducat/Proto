"""The statistical check of the GPU against Brian2 from two files of rows already saved (`run ... --save`), one run
on each simulator: for each condition and measure, the means over the seeds both hold, the difference Brian2 - GPU
paired by seed, and, for each condition after the first, its gain over the first on each simulator and the
difference of the two gains. A measure that is empty on some seeds (a round never reached, `null`) is compared on
the seeds where both simulators have it, and says how many.

Unlike `crosscheck.py`, nothing is run here: the GPU's rows are the report's own, and the Brian2 run is an ordinary
`run` without `--gpu`, on as many report seeds (`LNN_N=8`).

    .venv\\Scripts\\python experiments/lif/08_tokens/crosscheck_rows.py results/l104_signs_agreed_brian2.json results/l104_signs_agreed_gpu.json
"""

import json
import sys

import numpy as np


def rows(path: str) -> tuple[dict, dict]:
    data = json.load(open(path))
    by = {}
    for condition, runs in data["rows"].items():
        by[condition] = {r["seed"]: r["measures"] for r in runs}
    return data, by


def mean_se(x: np.ndarray, digits: int = 2) -> str:
    if not len(x):
        return "-"
    se = x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else 0.0
    return f"{x.mean():.{digits}f} ± {se:.{digits}f}"


def paired(a: dict, b: dict, key: str, seeds: list) -> tuple[np.ndarray, np.ndarray]:
    kept = [s for s in seeds if a[s].get(key) is not None and b[s].get(key) is not None]
    return np.array([a[s][key] for s in kept], float), np.array([b[s][key] for s in kept], float)


def main() -> None:
    brian_data, brian = rows(sys.argv[1])
    gpu_data, gpu = rows(sys.argv[2])
    conditions = [c for c in brian if c in gpu]
    first = conditions[0]
    seeds = sorted(set(brian[first]) & set(gpu[first]))
    keys = [k for k in brian_data["measures"] if k in gpu_data["measures"]]
    print(f"{brian_data['experiment']}: Brian2 ({brian_data.get('commit', '?')}) against the GPU "
          f"({gpu_data.get('commit', '?')}), seeds {seeds[0]} to {seeds[-1]} ({len(seeds)})\n")
    flags = []
    for c in conditions:
        both = [s for s in seeds if s in brian[c] and s in gpu[c]]
        print(f"  {c}")
        for k in keys:
            b, g = paired(brian[c], gpu[c], k, both)
            if not len(b):
                continue
            d = b - g
            n = f" ({len(b)} seeds)" if len(b) != len(both) else ""
            se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else 0.0
            z = abs(d.mean()) / se if se > 0 else (0.0 if d.mean() == 0 else np.inf)
            mark = "  <- over 2 SE" if z > 2 else ""
            if z > 2:
                flags.append(f"{c} {k}")
            print(f"    {k:<12} Brian2 {mean_se(b):<16} GPU {mean_se(g):<16} Brian2 - GPU {mean_se(d, 3)}{n}{mark}")
        if c != first:
            for k in keys:
                bb, bf = paired(brian[c], brian[first], k, both)
                gb, gf = paired(gpu[c], gpu[first], k, both)
                if len(bb) != len(both) or len(gb) != len(both) or not len(bb):
                    continue
                gain_b, gain_g = bf - bb, gf - gb
                print(f"    {first} over {c}, {k}: Brian2 {mean_se(gain_b, 3)}, GPU {mean_se(gain_g, 3)}, "
                      f"difference {mean_se(gain_b - gain_g, 3)}")
    print(f"\n  differences over two standard errors: {', '.join(flags) if flags else 'none'}")


if __name__ == "__main__":
    main()
