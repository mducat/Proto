"""The inhibitory layer over the mesh (essay §3)."""

import numpy as np

from ..config import Config


class InhibitoryLayer:
    """Global feedback inhibition with a weight on each unit's inhibitory synapse.

    A weight near 0 protects a unit (the system "trusts" it). A large weight
    silences it. Only deliberation updates the weights so far (`goals/deliberation.py`); the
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

    def __call__(self, activation: np.ndarray, areas: np.ndarray | None = None, across: float = 0.0) -> np.ndarray:
        """Inhibition of each unit by the others. With `areas` (a label per unit), each area is inhibited
        only by its own units and a share `across` of the others, and units of area -1 by all (§9.7)."""
        weights = self._weights[: activation.size]
        if areas is None:
            return self.strength * weights * (activation.sum() - activation)
        totals = np.full_like(activation, activation.sum())  # area -1: inhibited by every unit
        for area in np.unique(areas):
            if area != -1:
                inside = areas == area
                totals[inside] = activation[inside].sum()
        totals = totals + across * (activation.sum() - totals)  # a share of the other areas' activity
        return self.strength * weights * (totals - activation)
