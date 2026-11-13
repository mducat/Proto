"""Goal units: participants with their own evaluative voice (essay §4)."""

import numpy as np

from ..config import Config
from ..core.mesh import normalize


class GoalUnits:
    """Each goal holds a pattern it aims for, and voices how well the held content matches it.

    They sit outside the mesh, so they neither compete in the workspace nor count toward
    coherence, as most goal competition is unconscious (§4). They read what the workspace
    broadcasts. While a run unrolls they act on nothing, so adding them leaves it unchanged.
    Goals and their priorities are given by hand for now. Where they come from is open.
    """

    def __init__(self, config: Config):
        self.config = config
        self.patterns = np.zeros((0, config.dim))
        self.voices = np.zeros(0)
        self.peaks = np.zeros(0)
        self.priorities = np.zeros(0)

    def add(self, pattern: np.ndarray, priority: float = 1.0) -> int:
        """Add a goal and return its index."""
        self.patterns = np.vstack([self.patterns, normalize(pattern)])
        self.voices = np.append(self.voices, 0.0)
        self.peaks = np.append(self.peaks, 0.0)
        self.priorities = np.append(self.priorities, priority)
        return self.voices.size - 1

    def reset_peaks(self) -> None:
        self.peaks[:] = 0.0

    def silence(self) -> None:
        """Forget what has been heard so far, voices included, so that only what comes next counts."""
        self.voices[:] = 0.0
        self.peaks[:] = 0.0

    def support(self) -> float:
        """The vote on what has unrolled since the last reset: each goal's best voice, by priority."""
        return float(self.priorities @ self.peaks)

    def update(self, content: np.ndarray | None) -> None:
        """Move each voice toward its match with the held content, or toward 0 if none is held."""
        if self.voices.size == 0:
            return
        if content is None or not self.config.goal_reads_state:
            match = 0.0
        else:
            match = self.patterns @ content
        self.voices += (match - self.voices) / self.config.goal_tau
        self.peaks = np.maximum(self.peaks, self.voices)
