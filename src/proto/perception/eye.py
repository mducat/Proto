"""The spiking eye of L82, trained as rates (`docs/design/perception.md`).

The eye is pixels -> hidden -> traits: one input population of `PIXEL_SIZE` neurons per pixel, firing at
`ON_RATE` times the pixel's intensity; a hidden layer of single neurons; one population of 20 neurons per trait.
It is trained as a network of rates whose units are the simulator's neurons: a neuron's rate is `rate(D)`, the
rate of a motif neuron at a steady drive D (mV, `motifs.INPUT_RATES` with its noise, extended below 12 mV), and the
drive a projection gives is the mean of its synaptic variable: a fast excitatory synapse of w mV from a source at
r Hz adds w r tau_ampa, an inhibitory one subtracts w r tau_inh. So a trained matrix A (mV of drive per Hz of the
source) is turned into weights per spike: A / (n tau_ampa) onto the fast excitation where A > 0, |A| / (n tau_inh)
onto the inhibition where A < 0, n the neurons of a source population (Hunsberger and Eliasmith 2015 train their
spiking networks the same way, on the neuron's rate curve). The eye keeps no Dale's law: a neuron excites some
targets and inhibits others (`docs/modelling-choices.md`).

    .venv\\Scripts\\python -m proto.perception.eye OUT.npz      # trains, prints the accuracy, saves the weights
"""

from __future__ import annotations

import sys

import numpy as np

from ..lif.config import LIFConfig
from ..lif.motifs import INPUT_RATES
from . import glyphs

PIXEL_SIZE = 4  # neurons per pixel
ON_RATE = 100.0  # Hz of a pixel at intensity 1
MIN_RATE = 4.0  # an input fires at 4 Hz at the least (INPUT_RATES): a pixel below is off
HIDDEN = 300
LEAK = 0.3  # Hz per mV: the slope of the surrogate under the curve
BIAS_RATE = 100.0  # Hz of the eye's own input while it looks (`looking`): the biases
BIAS_SIZE = 20
TRAIT_RATE = 100.0  # Hz of a trait seen, as L81's inputs
QUIET_RATE = 2.0  # Hz: a trait not seen
# traits never seen together in training, three at a time: the kinds of the test of unseen combinations
HELD_OUT = {(0, 2, 5), (1, 4, 7), (3, 5, 6)}

_D = np.array([0.0, 6.0, 9.0] + [d for d, _ in INPUT_RATES] + [140.0])
_R = np.array([0.0, 0.2, 1.2] + [r for _, r in INPUT_RATES] + [290.0])


def rate(d: np.ndarray) -> np.ndarray:
    """A motif neuron's rate (Hz) at a steady drive d (mV)."""
    return np.interp(d, _D, _R)


def slope(d: np.ndarray) -> np.ndarray:
    """d rate / d drive, segment by segment, never under LEAK (so that a silent unit still learns: a surrogate)."""
    k = np.clip(np.searchsorted(_D, d, side="right") - 1, 0, len(_D) - 2)
    s = (_R[k + 1] - _R[k]) / (_D[k + 1] - _D[k])
    return np.maximum(s, LEAK)


def pixel_rates(images: np.ndarray) -> np.ndarray:
    """The rate of each pixel's input population (Hz), 0 where it would be under MIN_RATE."""
    r = ON_RATE * images
    return np.where(r >= MIN_RATE, r, 0.0)


def forward(x, a1, a2, b1, b2):
    d1 = x @ a1 + BIAS_RATE * b1
    h = rate(d1)
    d2 = h @ a2 + BIAS_RATE * b2
    return d1, h, d2, rate(d2)


def train(seed: int = 0, n: int = 20000, epochs: int = 80, batch: int = 100, lr: float = 1e-3,
          decay: float = 1e-4, log=print) -> dict:
    """The eye's matrices (mV of drive per Hz), trained by Adam on images of `glyphs`, the triples of HELD_OUT
    never shown together."""
    rng = np.random.default_rng(seed)
    images, labels = glyphs.sample(n, rng, HELD_OUT)
    x, y = pixel_rates(images), labels * TRAIT_RATE
    p = glyphs.SIDE * glyphs.SIDE
    params = {"a1": rng.normal(0, 1.0, (p, HIDDEN)) * 0.25 / np.sqrt(p) + 0.02,
              "a2": rng.normal(0, 1.0, (HIDDEN, glyphs.TRAITS)) * 2.0 / np.sqrt(HIDDEN),
              "b1": np.zeros((1, HIDDEN)), "b2": np.zeros((1, glyphs.TRAITS))}
    m = {k: np.zeros_like(v) for k, v in params.items()}
    v = {k: np.zeros_like(v) for k, v in params.items()}
    step, total = 0, epochs * ((n + batch - 1) // batch)
    for epoch in range(epochs):
        order = rng.permutation(n)
        for start in range(0, n, batch):
            idx = order[start:start + batch]
            xb, yb = x[idx], y[idx]
            d1, h, d2, o = forward(xb, **params)
            # a hinge on each side: a trait seen at TRAIT_RATE or more, one not seen under QUIET_RATE (no target
            # inside the saturation of the rate curve to fight)
            e = np.where(yb > 0, np.minimum(o - TRAIT_RATE, 0), np.maximum(o - QUIET_RATE, 0)) / TRAIT_RATE ** 2 / len(idx)
            g2 = e * slope(d2)
            grads = {"a2": h.T @ g2, "b2": BIAS_RATE * g2.sum(0, keepdims=True)}
            g1 = (g2 @ params["a2"].T) * slope(d1)
            grads["a1"] = xb.T @ g1
            grads["b1"] = BIAS_RATE * g1.sum(0, keepdims=True)
            step += 1
            now = lr * 0.5 * (1 + np.cos(np.pi * step / total))  # cosine decay of the step
            for k in params:
                g = grads[k] + decay * params[k]
                m[k] = 0.9 * m[k] + 0.1 * g
                v[k] = 0.999 * v[k] + 0.001 * g * g
                params[k] -= now * (m[k] / (1 - 0.9 ** step)) / (np.sqrt(v[k] / (1 - 0.999 ** step)) + 1e-8)
        if epoch % 10 == 9 or epoch == epochs - 1:
            log(f"epoch {epoch + 1}: " + summary(params, np.random.default_rng(seed + 1000)))
    return params


def accuracy(params, images, labels, threshold: float = TRAIT_RATE / 2) -> tuple[float, float, float]:
    """Hits, false alarms (per trait) and things with every trait right, at a threshold on the rate."""
    o = forward(pixel_rates(images), **params)[3]
    seen = o > threshold
    hits = (seen & (labels > 0)).sum() / max(1, (labels > 0).sum())
    alarms = (seen & (labels == 0)).sum() / max(1, (labels == 0).sum())
    whole = np.mean(np.all(seen == (labels > 0), axis=1))
    return float(hits), float(alarms), float(whole)


def summary(params, rng) -> str:
    seen, lab = glyphs.sample(2000, rng, HELD_OUT)
    held, hlab = _held_out_sample(1000, rng)
    h1, f1, w1 = accuracy(params, seen, lab)
    h2, f2, w2 = accuracy(params, held, hlab)
    return (f"combinations trained: hits {h1:.3f}, false alarms {f1:.3f}, whole {w1:.3f}; "
            f"held out: hits {h2:.3f}, false alarms {f2:.3f}, whole {w2:.3f}")


def _held_out_sample(n, rng):
    images, labels = np.zeros((n, glyphs.SIDE ** 2)), np.zeros((n, glyphs.TRAITS))
    triples = sorted(HELD_OUT)
    for k in range(n):
        t = list(triples[k % len(triples)])
        images[k] = glyphs.draw(t, rng, rng.uniform(0.6, 1.0), rng.uniform(0, 0.08), rng.uniform(0, 0.1)).ravel()
        labels[k, t] = 1
    return images, labels


def synapses(params, c: LIFConfig = LIFConfig()) -> dict:
    """The weights per spike (mV): `in_exc`, `in_inh` (pixel x hidden), `out_exc`, `out_inh` (hidden x trait),
    `bias_in_*`, `bias_out_*` (from a neuron of `looking`); and each pair as one signed matrix (`in`, `out`,
    `bias_in`, `bias_out`: positive onto the excitation, negative onto the inhibition), as `weights(xs, M)` reads it."""
    out = {}
    for name, a, n in (("in", params["a1"], PIXEL_SIZE), ("out", params["a2"], 1), ("bias_in", params["b1"], BIAS_SIZE),
                       ("bias_out", params["b2"], BIAS_SIZE)):
        out[f"{name}_exc"] = np.where(a > 0, a, 0.0) / (n * c.tau_ampa * 1e-3)
        out[f"{name}_inh"] = np.where(a < 0, -a, 0.0) / (n * c.tau_inh * 1e-3)
        out[name] = out[f"{name}_exc"] - out[f"{name}_inh"]
    return out


def main(argv: list[str]) -> None:
    path = argv[0] if argv else "eye.npz"
    params = train()
    w = synapses(params)
    for k, v in w.items():
        if k in ("in", "out", "bias_in", "bias_out"):
            continue
        print(f"{k}: max {v.max():.2f} mV, mean of the nonzero {v[v > 0].mean():.3f} mV, {np.mean(v > 0):.2f} nonzero")
    np.savez(path, **params, **w)
    print("saved", path)


if __name__ == "__main__":
    main(sys.argv[1:])
