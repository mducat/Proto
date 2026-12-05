"""Checkpoints: one seed's run saved at a time T, so that a tool run again on it (`rates`, `timeline`, `diff`, with
`--checkpoint T`) simulates only from T on. On the GPU only: its noise is keyed by the step, so a run resumed from
its state goes on to the bit as the unsplit run (tests/test_lang_protocol.py checks it).

The state is kept in `.checkpoints/` (not committed), keyed by the circuit's fingerprint, the seed, T and the events
the protocol gives before T: a change to the protocol after T (a read, an expectation, a question) keeps it, a change
to the circuit or to what happens before T makes a new one. It holds no spikes (L65's first 38 s gave 223 million,
0.9 GB; the state alone is 10 MB): the tools read the run from T on, the first run too, so that both give the same.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

FOLDER = Path(".checkpoints")
EVERY = 50.0  # ms: the benches' tick; T is rounded up to it


def tick(t: float) -> float:
    return float(np.ceil((t - 1e-6) / EVERY) * EVERY)


def key(circuit, config, seed: int, at: float, before: list) -> str:
    from ...circuit import fingerprint

    data = [fingerprint(circuit, config), int(seed), at, sorted((round(t, 6), n, repr(on)) for t, n, on in before)]
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()[:16]


def play(bench, circuit, config, seed: int, events: list, end: float, at: float, name: str) -> tuple[float, bool]:
    """`bench.play(events, end)` split at `at` (rounded up to a tick), the state at `at` saved under `name` and the
    key, or loaded if saved before: (the time the run went on from, whether it was loaded)."""
    if not hasattr(bench, "net") or not hasattr(bench.net, "state"):
        raise ValueError("checkpoints are on the GPU only (--gpu)")
    at = min(tick(at), end)
    before = [e for e in events if tick(e[0]) < at]
    after = [(max(t - at, 0.0), n, on) for t, n, on in events if tick(t) >= at]
    path = FOLDER / f"{name}_{key(circuit, config, seed, at, before)}.npz"
    loaded = path.is_file()
    if loaded:
        with np.load(path) as saved:
            bench.net.load_state(dict(saved))
    else:
        bench.play(before, at)
        FOLDER.mkdir(exist_ok=True)
        np.savez(path, **bench.net.state(spikes=False))
    bench.play(after, end - at)
    return at, loaded
