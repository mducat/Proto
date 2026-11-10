"""The whole automaton: one step of the loop between all components (essay §5.5).

No component is in charge. The order of calls below is simulation bookkeeping;
which content wins is settled by the dynamics (§4, the orchestrator question).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

from .config import Config
from .goals import GoalUnits
from .inhibition import InhibitoryLayer
from .mesh import Mesh
from .recorder import Recorder
from .workspace import Workspace


@dataclass(frozen=True)
class Stimulus:
    pattern: np.ndarray
    strength: float = 1.0


@dataclass(frozen=True)
class StepRecord:
    """What happened in one step. This is the raw material for §8 explainability."""

    t: int
    coherence: float
    ignited: bool
    activation: np.ndarray
    voices: np.ndarray


class CognitiveSystem:
    def __init__(self, config: Config | None = None, seed: int = 0):
        self.config = config or Config()
        self.rng = np.random.default_rng(seed)
        self.mesh = Mesh(self.config, self.rng)
        self.inhibition = InhibitoryLayer(self.config)
        self.workspace = Workspace(self.config)
        self.recorder = Recorder(self.config)
        self.goals = GoalUnits(self.config)
        self.t = 0
        self.history: list[StepRecord] = []
        # Called with each step's record, after the step. They must only observe (see viewer.py).
        self.observers: list[Callable[[StepRecord], None]] = []

    def step(self, stimuli: Sequence[Stimulus] = (), learn: bool = True) -> StepRecord:
        if learn:
            for stimulus in stimuli:
                self.mesh.imprint(stimulus.pattern)

        external = (
            self.workspace.broadcast(self.mesh)
            + self.recorder.feedback(self.mesh)
            - self.inhibition(self.mesh.activation)
        )
        for stimulus in stimuli:
            external += self.mesh.input_drive(stimulus.pattern, stimulus.strength)
        self.mesh.update(external)
        if learn and self.plasticity_open():
            self.mesh.reinforce()

        was_ignited = self.workspace.ignited
        ended = self.workspace.update(self.t, self.mesh)
        if ended is not None:
            self.recorder.record(ended)
        if learn and self.workspace.ignited and not was_ignited:
            self._link_to_previous_state()
        self.recorder.step()
        self.goals.update(self.workspace.content)

        record = StepRecord(
            self.t,
            self.workspace.coherence,
            self.workspace.ignited,
            self.mesh.activation.copy(),
            self.goals.voices.copy(),
        )
        self.history.append(record)
        for observer in self.observers:
            observer(record)
        self.t += 1
        return record

    def _link_to_previous_state(self) -> None:
        """A state just ignited: if another ended shortly before, record the succession (§5.3)."""
        if not self.recorder.states:
            return
        previous = self.recorder.states[-1]
        if self.t - previous.offset <= self.config.successor_window:
            self.mesh.link_successors(previous.units, self.workspace.units)

    def plasticity_open(self) -> bool:
        """Whether links may change now, so that only selected content gets bound.

        This is a placeholder for a real mechanism that opens and closes plasticity.
        """
        return self.workspace.ignited or not self.config.gate_plasticity

    def run(self, steps: int, stimuli: Sequence[Stimulus] = (), learn: bool = True) -> None:
        for _ in range(steps):
            self.step(stimuli, learn)
