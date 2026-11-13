"""A minimal sensory layer (essay §9.11): inputs drawn as noisy vectors from latent objects.

Until now an input named a concept: the experiment handed the mesh the concept's own vector. Here the
world holds a few latent objects, each the sum of a few parts, and the mesh only receives what a sense
makes of an observation. Each sense sees a random subspace of the latent space (`sense_dim` of `dim`
dimensions) with noise, and an input module encodes the observation back into the mesh's space.

The encoder is fixed and exact on its subspace: nothing here is learned, so two senses give two
different projections of the same object and the mesh must find that they are one. A view can be
restricted to one part, for attention later (§2, §3); a whole view is the normalised sum of the parts.

The world draws from its own generator, seeded apart from the system's, so adding senses to an
experiment leaves the system's draws unchanged.
"""

from dataclasses import dataclass

import numpy as np

from ..config import Config
from ..core.mesh import normalize


@dataclass(frozen=True)
class Sample:
    """One observation, encoded into the mesh's space, with what it was an observation of."""

    object: int
    sense: int
    part: int | None  # None for a whole view
    pattern: np.ndarray
    kind: int | None = None  # the subcategory, when objects have them


class Objects:
    """Latent objects made of parts drawn from a shared pool."""

    def __init__(self, config: Config, rng: np.random.Generator):
        c = config
        self.parts = np.array([normalize(v) for v in rng.normal(size=(c.part_pool, c.dim))])
        if c.part_pool >= c.objects * c.parts:  # enough parts for each object to have its own
            order = rng.permutation(c.part_pool)
            self.members = [order[k * c.parts:(k + 1) * c.parts] for k in range(c.objects)]
        else:
            self.members = [rng.choice(c.part_pool, c.parts, replace=False) for _ in range(c.objects)]
        self.latents = np.array([normalize(self.parts[m].sum(axis=0)) for m in self.members])
        # Kinds (subcategories): an offset orthogonal to the object, drawn only if there are any.
        self.kinds = np.zeros((c.objects, c.subcategories, c.dim))
        for k in range(c.objects):
            for j in range(c.subcategories):
                offset = rng.normal(size=c.dim)
                offset = normalize(offset - (offset @ self.latents[k]) * self.latents[k])
                self.kinds[k, j] = normalize(self.latents[k] + c.sub_spread * offset)

    def view(self, k: int, part: int | None = None, kind: int | None = None) -> np.ndarray:
        """The latent vector of object k, whole or restricted to its part-th part, or of one of its kinds."""
        if kind is not None:
            return self.kinds[k, kind]
        return self.latents[k] if part is None else self.parts[self.members[k][part]]


class Sense:
    """Sees a random subspace of the latent space, with noise, and encodes it back into that space."""

    def __init__(self, config: Config, rng: np.random.Generator):
        self.config = config
        self.basis, _ = np.linalg.qr(rng.normal(size=(config.dim, config.sense_dim)))

    def observe(self, latent: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        signal = self.basis.T @ latent
        noise = rng.normal(size=signal.size) / np.sqrt(signal.size)
        return signal + self.config.sense_noise * np.linalg.norm(signal) * noise

    def encode(self, observation: np.ndarray) -> np.ndarray:
        """The input module: an observation as a vector in the mesh's space."""
        return normalize(self.basis @ observation)


class SensoryWorld:
    def __init__(self, config: Config, seed: int):
        self.config = config
        self.rng = np.random.default_rng((seed, 9_11))
        self.objects = Objects(config, self.rng)
        self.senses = [Sense(config, self.rng) for _ in range(config.senses)]

    def sample(self, k: int | None = None, sense: int | None = None, part: int | None = None,
               kind: int | None = None) -> Sample:
        """An observation of object k through a sense, both drawn at random when not given.

        When objects have kinds, a whole view is of one kind, drawn at random when not given.
        """
        k = int(self.rng.integers(self.config.objects)) if k is None else k
        sense = int(self.rng.integers(len(self.senses))) if sense is None else sense
        if self.config.subcategories and part is None and kind is None:
            kind = int(self.rng.integers(self.config.subcategories))
        observation = self.senses[sense].observe(self.objects.view(k, part, kind), self.rng)
        return Sample(k, sense, part, self.senses[sense].encode(observation), kind)
