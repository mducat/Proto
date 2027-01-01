"""How often the pause that ends an act is undone by the first spikes of the stage it was lighting, and how far from it the others are.

    python undone.py "as it is" 1 OUT.npz       plays `pause_alone` on Brian2 (COPIES, ROUNDS, POSE_BY: a weaker slow stage), keeps its rates in bins of 10 ms, and reads them
    python undone.py --read FILE.npz ...        reads runs already kept, of this bench or of lives (`moment.py`)

A stage is read from 50 to 250 ms after its first spikes: under 20 Hz it never held. When `renewed` does not, the pause is undone: the act goes on, with what it had kept wiped in part.
When `lull` does not, the pause was lit in vain, and the wait begins again."""
import os
import sys
from pathlib import Path

import numpy as np

BIN, HOLDS = 10.0, 20.0                                            # ms, Hz


def play(condition, seed, out):
    from proto.lif.lang.compiler.compile import compile_net
    from proto.lif.lang.runner.protocol import protocol
    from proto.lif.live import AllRecorded, play_live
    from proto.lif.sim.brian import Bench

    os.environ["PAUSE_SEEDS"] = f"{seed}:{seed + 1}"
    folder = Path(__file__).resolve().parent / "pause_alone"
    spec = protocol(folder)
    config, net, _ = compile_net(folder, condition)
    bench = Bench(net.network(condition), config, seed=seed)
    bench.learning(False)
    kept = AllRecorded(bench)
    end = play_live([spec.live((condition, seed))], [kept], bench.run, lambda k, name, since: kept.heard(bench.spike_times(name)), stop=1e9)
    edges, names = np.arange(0, end + 1e-6, BIN), sorted(bench.sizes)
    rates = np.array([np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / BIN * 1000 for n in names])
    np.savez_compressed(out, names=np.array(names), rates=np.round(rates).astype(np.int16), edges=edges)


def lightings(rate):
    """The bins where a stage gives its first spikes after 300 ms of silence, and its mean rate from 50 to 250 ms after each."""
    on = np.flatnonzero(rate > 0)
    first = [i for k, i in enumerate(on) if i >= 30 and (k == 0 or i - on[k - 1] > 30) and i + 25 <= len(rate)]
    return first, [float(rate[i + 5:i + 25].mean()) for i in first]


def read(path):
    kept = np.load(path)
    at = {str(n): kept["rates"][k].astype(float) for k, n in enumerate(kept["names"])}
    copies = [n[len("renewed"):] for n in at if n == "renewed" or n.startswith("renewed_") and n[8:].isdigit()]
    level = {stage: [] for stage in ("lull", "renewed")}
    lasts = []
    for c in copies:
        for stage in level:
            first, rates = lightings(at[stage + c])
            level[stage] += rates
            if stage == "lull":
                for i, r in zip(first, rates):
                    over = np.flatnonzero(at["rehanded" + c][i + 30:i + 150] > 40) if r >= HOLDS else []
                    lasts += [(over[0] + 30) * BIN] if len(over) else []
    held, lull = np.array(level["renewed"]), np.array(level["lull"])
    print(f"{Path(path).name}: {len(held)} pauses, {(held < HOLDS).sum()} undone; the next stage at {held.mean():.0f} ± {held.std():.0f} Hz, its lowest {', '.join(f'{x:.0f}' for x in np.sort(held)[:4])}; "
          f"lit in vain {(lull < HOLDS).sum()}; from the pause to the next choice {np.mean(lasts):.0f} ± {np.std(lasts):.0f} ms")


if __name__ == "__main__":
    if sys.argv[1] == "--read":
        for path in sys.argv[2:]:
            read(path)
    else:
        play(sys.argv[1], int(sys.argv[2]), sys.argv[3])
        read(sys.argv[3])
