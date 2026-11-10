"""The inhibitory layer over the mesh (essay §3)."""

import numpy as np

from .config import Config


class InhibitoryLayer:
    """Global feedback inhibition with a weight on each unit's inhibitory synapse.

    A weight near 0 protects a unit (the system "trusts" it). A large weight
    silences it. Only deliberation updates the weights so far (`deliberation.py`); the
    meta-order is another intended caller.
    """

    def __init__(self, config: Config):
        self.strength = config.inhibition
        self._weights = np.ones(config.capacity)

    def set_weight(self, units: np.ndarray, weight: float) -> None:
        self._weights[units] = weight

    def add_weight(self, units: np.ndarray, amount: float) -> None:
        self._weights[units] += amount

    def scale_weight(self, units: np.ndarray, factor: float) -> None:
        self._weights[units] *= factor

    def __call__(self, activation: np.ndarray) -> np.ndarray:
        weights = self._weights[: activation.size]
        return self.strength * weights * (activation.sum() - activation)
