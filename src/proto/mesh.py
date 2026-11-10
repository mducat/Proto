"""The mesh: units holding latent patterns, joined by links (essay §2).

This is a rate model, so of the "frequency and amplitude coupling" in §2 only
amplitude is represented. Spiking and oscillation belong to the LIF prototype.
"""

import numpy as np

from .config import Config


def normalize(x: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(x)
    return x / norm if norm > 0 else x


class Mesh:
    def __init__(self, config: Config, rng: np.random.Generator):
        self.config = config
        self.rng = rng
        self.n_units = 0
        self.recalling = True  # False: successor links don't drive anyone, as while perceiving a world
        self._patterns = np.zeros((config.capacity, config.dim))
        self._links = np.zeros((config.capacity, config.capacity))
        self._successors = np.zeros((config.capacity, config.capacity))
        self._activation = np.zeros(config.capacity)
        self._adaptation = np.zeros(config.capacity)

    # The public views cover allocated units only, so an empty mesh is size 0.
    @property
    def patterns(self) -> np.ndarray:
        return self._patterns[: self.n_units]

    @property
    def links(self) -> np.ndarray:
        return self._links[: self.n_units, : self.n_units]

    @property
    def successors(self) -> np.ndarray:
        """Directed links: entry [i, j] says how much unit i leads to unit j."""
        return self._successors[: self.n_units, : self.n_units]

    @property
    def activation(self) -> np.ndarray:
        return self._activation[: self.n_units]

    @property
    def adaptation(self) -> np.ndarray:
        return self._adaptation[: self.n_units]

    def imprint(self, stimulus: np.ndarray) -> np.ndarray:
        """Let a stimulus shape the mesh, and return the units that hold it.

        Units that match drift toward the stimulus. If none match, new replicas
        are allocated. When the mesh is full, an unmatched stimulus is dropped.
        """
        x = normalize(stimulus)
        matched = np.flatnonzero(self.patterns @ x >= self.config.novelty_threshold)
        if matched.size == 0:
            return self._allocate(x)
        moved = self.patterns[matched] + self.config.pattern_lr * x
        self._patterns[matched] = moved / np.linalg.norm(moved, axis=1, keepdims=True)
        return matched

    def _allocate(self, x: np.ndarray) -> np.ndarray:
        c = self.config
        count = min(c.replication, c.capacity - self.n_units)
        units = np.arange(self.n_units, self.n_units + count)
        for unit in units:
            jitter = self.rng.normal(0, c.replica_noise / np.sqrt(c.dim), c.dim)
            self._patterns[unit] = normalize(x + jitter)
        self.n_units += count
        self._links[np.ix_(units, units)] = c.replica_link
        self._links[units, units] = 0.0
        return units

    def input_drive(self, stimulus: np.ndarray, strength: float) -> np.ndarray:
        """Input to each unit: thresholded similarity to the stimulus."""
        floor = self.config.tuning_floor
        similarity = self.patterns @ normalize(stimulus)
        return strength * np.clip((similarity - floor) / (1 - floor), 0, 1)

    def update(self, external: np.ndarray) -> None:
        """Advance activation and adaptation by one step."""
        c = self.config
        a = self.activation
        drive = (
            external
            + c.arousal
            + c.link_gain * (self.links @ a)
            + (c.successor_gain * (self.adaptation @ self._successor_weights()) if self.recalling else 0.0)
            - c.adaptation_strength * self.adaptation
            + self.rng.normal(0, c.noise, self.n_units)
        )
        target = 1 / (1 + np.exp(-c.gain * (drive - c.threshold)))
        self.activation[:] = a + (target - a) / c.tau
        self.adaptation[:] += (a - self.adaptation) / c.tau_adaptation

    def _successor_weights(self) -> np.ndarray:
        """How strongly each unit drives each of its successors.

        The most frequent successor gets the unit's whole learned drive, and the
        others get a share in proportion to how often they followed. So a branch
        point doesn't split its drive, and inhibition settles which branch wins.
        """
        successors = self.successors
        if not self.config.relative_successors:
            return successors
        learned = successors.sum(axis=1, keepdims=True)
        strongest = successors.max(axis=1, keepdims=True, initial=0)
        share = np.divide(successors, strongest, out=np.zeros_like(successors), where=strongest > 0)
        return share ** self.config.successor_share_power * learned / self.config.replication

    def reinforce(self, rate: float = 1.0) -> None:
        """Units active together strengthen their link (§2, step 2), and units out of step weaken it.

        `rate` scales the whole change (residual plasticity, §2).
        """
        c = self.config
        a = self.activation
        links = self.links
        mismatch = np.abs(a[:, None] - a[None, :])
        links += rate * (c.hebbian_lr * np.outer(a, a) - c.link_depression * mismatch - c.link_decay * links)
        np.clip(links, 0, 1, out=links)
        np.fill_diagonal(links, 0)

    def link_successors(self, earlier: tuple[int, ...], later: tuple[int, ...], rate: float = 1.0) -> None:
        """One state followed another, so strengthen the directed link between them.

        A unit's outgoing links share a budget of 1, so what follows it most often
        takes most of its influence.
        """
        successors = self.successors
        successors[np.ix_(earlier, later)] += rate * self.config.successor_lr
        np.fill_diagonal(successors, 0)
        outgoing = successors.sum(axis=1, keepdims=True)
        successors /= np.maximum(outgoing, 1.0)

    def forget_successors(self, earlier: np.ndarray, later: np.ndarray) -> None:
        """Erase a directed link. What it held of the shared budget returns to the unit's other successors."""
        successors = self.successors
        before = successors[earlier].sum(axis=1, keepdims=True)
        successors[np.ix_(earlier, later)] = 0.0
        after = successors[earlier].sum(axis=1, keepdims=True)
        successors[earlier] *= np.divide(before, after, out=np.ones_like(after), where=after > 0)
