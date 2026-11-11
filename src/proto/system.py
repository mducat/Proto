"""The whole automaton: one step of the loop between all components (essay §5.5).

No component is in charge. The order of calls below is simulation bookkeeping;
which content wins is settled by the dynamics (§4, the orchestrator question).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

import numpy as np

from . import channels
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
    restricted: bool = False  # a view attention restricts to one region (§3)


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
        self.residual = 0.0
        self._surprise = 0.0  # the most surprise since the last state ignited
        self._state_surprise = 0.0  # what led to the state held now
        self.surprise_trace = 0.0  # a surprise, held and fading, that keeps symmetric links plastic
        self.history: list[StepRecord] = []
        # Called with each step's record, after the step. They must only observe (see viewer.py).
        self.observers: list[Callable[[StepRecord], None]] = []

    def step(self, stimuli: Sequence[Stimulus] = (), learn: bool = True) -> StepRecord:
        if learn:
            for stimulus in stimuli:
                if stimulus.restricted:
                    self.mesh.imprint(stimulus.pattern, restricted=True)
                else:
                    self.mesh.imprint(stimulus.pattern)
        if not stimuli:
            self.mesh.presentation_over()

        external = (
            self.workspace.broadcast(self.mesh)
            + self.recorder.feedback(self.mesh)
            - self.inhibition(self.mesh.activation)
        )
        # The size of the input's residual this step (§5.2), 0 with no input.
        self.residual = channels.add_drive(self.config, self.mesh, stimuli, external) if stimuli else 0.0
        self.mesh.update(external)
        residual_plasticity = self.config.plasticity == "residual"
        if residual_plasticity:
            surprise = channels.surprise(self.config, self.residual)
            self._surprise = max(self._surprise, surprise)
            tau = self.config.surprise_tau
            self.surprise_trace = max(surprise, self.surprise_trace * np.exp(-1 / tau) if tau > 0 else 0.0)
        rate = self.plasticity()
        if learn and rate > 0:
            if rate == 1.0:
                self.mesh.reinforce()
            else:
                self.mesh.reinforce(rate)

        was_ignited = self.workspace.ignited
        ended = self.workspace.update(self.t, self.mesh)
        if ended is not None:
            if residual_plasticity:
                ended = replace(ended, surprise=self._state_surprise)
            self.recorder.record(ended)
        if self.workspace.ignited and not was_ignited:
            if residual_plasticity:
                self._state_surprise, self._surprise = self._surprise, 0.0
            if learn:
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
        if self.t - previous.offset > self.config.successor_window:
            return
        if not self.config.successor_repeats and set(previous.units) & set(self.workspace.units):
            return  # the same content ignited again: not a succession
        if self.config.plasticity == "residual":
            rate = min(previous.surprise, self._state_surprise)
            if rate > 0:
                self.mesh.link_successors(previous.units, self.workspace.units, rate)
        else:
            self.mesh.link_successors(previous.units, self.workspace.units)

    def plasticity(self) -> float:
        """How fast links may change now: 0 or 1 under the gate, the input's surprise under residual plasticity."""
        c = self.config
        if c.plasticity == "residual":
            return c.plasticity_gain * self.surprise_trace
        if c.plasticity != "gate":
            raise ValueError(f"unknown plasticity: {c.plasticity}")
        return 1.0 if self.plasticity_open() else 0.0

    def plasticity_open(self) -> bool:
        """Whether links may change now, so that only selected content gets bound.

        This is a placeholder for a real mechanism that opens and closes plasticity.
        """
        return self.workspace.ignited or not self.config.gate_plasticity

    def run(self, steps: int, stimuli: Sequence[Stimulus] = (), learn: bool = True) -> None:
        for _ in range(steps):
            self.step(stimuli, learn)
