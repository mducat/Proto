"""The recording loop: history of states, fed back into every unit (essay §5.3)."""

import numpy as np

from ..config import Config
from .mesh import Mesh
from .workspace import CoherentState


class Recorder:
    def __init__(self, config: Config):
        self.config = config
        self.states: list[CoherentState] = []
        self.trace = np.zeros(config.dim)

    def record(self, state: CoherentState) -> None:
        self.states.append(state)
        self.trace += state.content

    def step(self) -> None:
        self.trace *= self.config.trace_decay

    def feedback(self, mesh: Mesh) -> np.ndarray:
        """Bias every unit toward what has recently been coherent."""
        return self.config.feedback_gain * np.clip(mesh.patterns @ self.trace, 0, None)
