"""Images of things made of parts, for the spiking eye (`docs/design/perception.md`, L82).

A thing is a 16 x 16 image: a 3 x 3 grid of cells of 5 pixels (one pixel of border), and in 3 or 4 of its cells,
drawn at random, one part each among 8 (a ring, a plus, a cross, two bars, two posts, a block, a corner, a step).
Trait f of a thing is "part f is in it": any set of traits can be drawn, as L81 draws them. Each part is placed with
a jitter of up to JITTER pixels in its cell (0: a part has 9 places); the image is then degraded by a contrast (the intensity of a part's pixels)
and noise (pixels lit at random, pixels of a part dropped). Seeded: the same generator gives the same images.
"""

from __future__ import annotations

import numpy as np

SIDE = 16
CELL = 5
TRAITS = 8
JITTER = 0  # pixels a part may move in its cell, each way

# 4 x 4 patterns, each in a 5 x 5 cell (with a jitter of 1 pixel the eye of L82 sees too few things whole)
PARTS = [
    ["####", "#..#", "#..#", "####"],  # 0 a ring
    [".#..", "####", ".#..", ".#.."],  # 1 a plus
    ["#..#", ".##.", ".##.", "#..#"],  # 2 a cross
    ["####", "....", "....", "####"],  # 3 two bars
    ["#..#", "#..#", "#..#", "#..#"],  # 4 two posts
    ["....", ".##.", ".##.", "...."],  # 5 a block
    ["#...", "#...", "#...", "####"],  # 6 a corner
    ["#...", "##..", ".##.", "..##"],  # 7 a step
]
NAMES = ["ring", "plus", "cross", "bars", "posts", "block", "corner", "step"]
MASKS = [np.array([[c == "#" for c in row] for row in part], float) for part in PARTS]


def draw(traits, rng: np.random.Generator, contrast: float = 1.0, noise: float = 0.0,
         drop: float = 0.0) -> np.ndarray:
    """One image (SIDE x SIDE, values 0 to 1) of a thing with these traits, its parts in cells drawn at random.
    `noise`: the share of the background lit (at a random intensity up to `contrast`); `drop`: the share of a
    part's pixels left out."""
    image = np.zeros((SIDE, SIDE))
    cells = rng.permutation(9)[:len(traits)]
    for f, cell in zip(traits, cells):
        r, c = divmod(int(cell), 3)
        dr, dc = rng.integers(0, JITTER + 1, size=2)
        y, x = 1 + r * CELL + dr, 1 + c * CELL + dc
        image[y:y + 4, x:x + 4] = np.maximum(image[y:y + 4, x:x + 4], MASKS[f])
    if drop:
        image *= rng.random(image.shape) >= drop
    image *= contrast
    if noise:
        lit = (rng.random(image.shape) < noise) & (image == 0)
        image[lit] = rng.random(int(lit.sum())) * contrast
    return image


def sample(n: int, rng: np.random.Generator, held_out: set[tuple] = frozenset(), contrast=(0.6, 1.0),
           noise=(0.0, 0.08), drop=(0.0, 0.1)) -> tuple[np.ndarray, np.ndarray]:
    """n images (n x SIDE*SIDE) and their traits (n x TRAITS, 0 or 1): 3 or 4 traits each, never a set of
    three traits in `held_out` (sorted tuples) nor one that contains such a set, contrast, noise and drop drawn
    uniformly in their ranges."""
    images, labels = np.zeros((n, SIDE * SIDE)), np.zeros((n, TRAITS))
    k = 0
    while k < n:
        traits = sorted(rng.permutation(TRAITS)[:int(rng.integers(3, 5))].tolist())
        if any(tuple(t) in held_out for t in _triples(traits)):
            continue
        images[k] = draw(traits, rng, rng.uniform(*contrast), rng.uniform(*noise), rng.uniform(*drop)).ravel()
        labels[k, traits] = 1
        k += 1
    return images, labels


def _triples(traits):
    t = list(traits)
    return [(a, b, c) for i, a in enumerate(t) for j, b in enumerate(t[i + 1:], i + 1) for c in t[j + 1:]]


def text(image: np.ndarray) -> str:
    """An image as text, for a look in a terminal."""
    marks = " .:#"
    image = image.reshape(SIDE, SIDE)
    return "\n".join("".join(marks[min(3, int(v * 4))] for v in row) for row in image)
