"""The synapses of a projection of motifs, as every simulator draws them: which neurons are joined (`draw`, from a
generator of the projection's own), at which weights (`weights_of`; a matrix kept by its key, `matrix`), and, for
synapses bound by a third signal, the neuron of the gate and of the clear each listens to (`third`)."""

import hashlib
import zlib
from pathlib import Path

import numpy as np


def key(name: str) -> int:
    """A stable 32-bit key for a population or projection, from its name."""
    return zlib.crc32(name.encode())


MATRICES: dict[str, np.ndarray] = {}
MATRIX_FOLDER = Path(__file__).resolve().parents[3] / ".matrices"  # each matrix kept by its key, for other processes


def matrix(values: np.ndarray) -> str:
    """The key of a weight matrix (source neurons x target neurons, mV per spike, 0 for no synapse), kept for
    `draw` and `weights_of`: a hash of its values, so that a circuit's fingerprint says which weights it has."""
    values = np.ascontiguousarray(values, dtype=np.float32)
    k = hashlib.sha256(repr(values.shape).encode() + values.tobytes()).hexdigest()[:16]
    if k not in MATRICES:
        MATRICES[k] = values
        MATRIX_FOLDER.mkdir(exist_ok=True)
        path = MATRIX_FOLDER / f"{k}.npy"
        if not path.exists():
            np.save(path, values)
    return k


def matrix_of(k: str) -> np.ndarray:
    if k not in MATRICES:
        MATRICES[k] = np.load(MATRIX_FOLDER / f"{k}.npy")
    return MATRICES[k]


def weights_of(p, pre: np.ndarray, post: np.ndarray):
    """The initial weights of a projection's synapses: its matrix's at (pre, post), else its one weight."""
    if p.connect == "matrix":
        return matrix_of(p.matrix)[pre, post].astype(float)
    return p.weight if p.weight is not None else 0.0


def draw(p, seed: int, n_pre: int, n_post: int) -> tuple[np.ndarray, np.ndarray]:
    """A projection's synapses (pre, post), drawn from a generator of its own, keyed by the seed and its name, so
    that adding or removing other projections leaves its synapses as they were (from L46; before, one generator
    for the whole circuit drew the projections in order, and any change to the circuit redrew those after it).
    A projection by a matrix has its nonzero entries, whatever the seed."""
    if p.connect == "matrix":
        m = matrix_of(p.matrix)
        if m.shape != (n_pre, n_post):
            raise ValueError(f"{p.name}: a matrix of {m.shape} between {n_pre} and {n_post} neurons")
        return np.nonzero(m)
    if p.connect == "all":
        return np.nonzero(np.ones((n_pre, n_post), bool))
    rng = np.random.default_rng((seed, 1, key(p.name)))
    if p.connect == "even":  # each target neuron has the same number of synapses, from sources drawn: none is left
        k = min(n_pre, max(1, round(p.p * n_pre)))  # with 0 or 3 of the 10 it has on average (`wiring even`)
        scores = rng.random((n_pre, n_post))
        return np.nonzero(scores <= np.partition(scores, k - 1, axis=0)[k - 1])
    return np.nonzero(rng.random((n_pre, n_post)) < p.p)


def third(p, pre: np.ndarray, post: np.ndarray, slices: dict) -> tuple[np.ndarray, np.ndarray]:
    """For a bound projection's synapses (`pre`, `post`, numbered within their populations): the neuron of its gate
    and the neuron of its clear (-1 with no clear) that each synapse listens to, numbered within the circuit. One
    neuron each, by the synapse's ends, so that both simulators give a synapse the same ones."""
    gate = slices[p.gate]
    listens = gate.start + (pre + post) % (gate.stop - gate.start)
    if not p.clear:
        return listens, np.full(len(pre), -1, np.int64)
    clear = slices[p.clear]
    return listens, clear.start + (pre + 2 * post) % (clear.stop - clear.start)


def scaler(p, pre: np.ndarray, post: np.ndarray, slices: dict) -> np.ndarray:
    """The neuron that scales what each bound synapse transmits (`Projection.scaler`), or -1, as `third`."""
    if not p.scaler:
        return np.full(len(pre), -1, np.int64)
    s = slices[p.scaler]
    return s.start + (2 * pre + post) % (s.stop - s.start)


def ender(p, pre: np.ndarray, post: np.ndarray, slices: dict) -> np.ndarray:
    """The neuron that ends the marks of each synapse learned from a reward (`Projection.ender`), or -1, as `third`."""
    if not p.ender:
        return np.full(len(pre), -1, np.int64)
    s = slices[p.ender]
    return s.start + (pre + 3 * post) % (s.stop - s.start)
