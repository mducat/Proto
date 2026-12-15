"""The whole automaton: one step of the loop between all components (essay §5.5).

No component is in charge. The order of calls below is simulation bookkeeping;
which content wins is settled by the dynamics (§4, the orchestrator question).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

import numpy as np

from . import channels
from .config import Config
from .goals.units import GoalUnits
from .inhibition import InhibitoryLayer
from .mesh import Mesh
from .recorder import Recorder
from .workspace import Workspace


@dataclass(frozen=True)
class Stimulus:
    pattern: np.ndarray
    strength: float = 1.0
    restricted: bool = False  # a view attention restricts to one region (§3)
    concept: bool = False  # through the identity pathway (`concept_area`): its groups are concepts (§9.7)
    area: int = 0  # the area of input it comes through (§9.7, `area_inhibition`)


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
        self.concept_residual = 0.0  # the residual of the identity pathway, when there is one (§9.7)
        self.concept_trace = 0.0  # its surprise, held and fading: links that touch a concept follow it
        self.held: np.ndarray | None = None  # a drive held on some units, a working memory (§2); set from outside
        self.history: list[StepRecord] = []
        # Called with each step's record, after the step. They must only observe (see `viewers/agent.py`).
        self.observers: list[Callable[[StepRecord], None]] = []

    def step(self, stimuli: Sequence[Stimulus] = (), learn: bool = True) -> StepRecord:
        if learn:
            for stimulus in stimuli:
                if stimulus.restricted:
                    self.mesh.imprint(stimulus.pattern, restricted=True)
                elif stimulus.concept:
                    self.mesh.mark_concept(self.mesh.imprint(stimulus.pattern))
                elif stimulus.area:
                    self.mesh.mark_area(self.mesh.imprint(stimulus.pattern), stimulus.area)
                else:
                    self.mesh.imprint(stimulus.pattern)
        if not stimuli:
            self.mesh.presentation_over()
        self.mesh.perceiving = bool(stimuli)

        external = (
            self.workspace.broadcast(self.mesh)
            + self.recorder.feedback(self.mesh)
            - self.inhibition(self.mesh.activation, self.mesh.areas(), self.config.inhibition_across)
        )
        if self.held is not None:
            external += self.held[: self.mesh.n_units]
        for gain, area in ((self.config.recall_inhibition, self.mesh.recall_units),
                           (self.config.concept_inhibition, self.mesh.concept_units)):
            if gain != 1.0 and self.mesh.concepts:  # a sharper competition within an area (§9.7)
                mask = area()
                a = self.mesh.activation
                external -= (gain - 1.0) * self.config.inhibition * mask * ((a * mask).sum() - a)
        # The size of the input's residual this step (§5.2), 0 with no input.
        self.concept_residual = 0.0
        if self.mesh.concepts and stimuli:  # concepts predict only the identity pathway's input
            self.residual, self.concept_residual = channels.add_drive_modules(self.config, self.mesh, stimuli, external)
        else:
            self.residual = channels.add_drive(self.config, self.mesh, stimuli, external) if stimuli else 0.0
        self.mesh.update(external)
        residual_plasticity = self.config.plasticity == "residual"
        if residual_plasticity:
            surprise = channels.surprise(self.config, self.residual)
            self._surprise = max(self._surprise, surprise)
            tau = self.config.surprise_tau
            self.surprise_trace = max(surprise, self.surprise_trace * np.exp(-1 / tau) if tau > 0 else 0.0)
            if self.mesh.concepts:
                concept = channels.surprise(self.config, self.concept_residual)
                self.concept_trace = max(concept, self.concept_trace * np.exp(-1 / tau) if tau > 0 else 0.0)
        rate = self.plasticity()
        if self.mesh.concepts and residual_plasticity:
            # each area learns at its own surprise: a link that touches a concept follows the identity pathway
            concept_rate = self.config.plasticity_gain * self.concept_trace
            if learn and (rate > 0 or concept_rate > 0):
                self.mesh.reinforce(rate, concept_rate)
        elif learn and rate > 0:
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
                if self.config.conjunction_nodes:
                    self._bind_conjunction()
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

    def _bind_conjunction(self) -> None:
        """A state just ignited under input: bind its groups, with those of the states just before, by a node.

        The conjunction spans `conjunction_states` states, each ending within `successor_window` of the next.
        Nothing happens if a node already binds them all (the conjunction is known). A node that binds part of
        them and nothing else, made within `successor_window` steps (or, above 2 states, made or extended
        since the conjunction's oldest state ignited), is extended to the rest: the conjunction is still
        being perceived. Otherwise a new node is allocated. Nodes and concepts are not bound: a node binds the
        copies of objects in their areas, which carry the roles.
        """
        c, mesh = self.config, self.mesh
        if c.plasticity == "residual" and self._state_surprise <= c.node_min_surprise:
            return
        group_of = {int(u): g for g, units in enumerate(mesh.groups) for u in units}
        groups = {group_of[u] for u in self.workspace.units}
        later = self.t
        earliest = None
        for previous in reversed(self.recorder.states[-(c.conjunction_states - 1):] if c.conjunction_states > 1 else []):
            recent = later - previous.offset <= c.successor_window
            if not recent or (c.plasticity == "residual" and previous.surprise <= c.node_min_surprise):
                break
            groups |= {group_of[int(u)] for u in previous.units}
            earliest = previous.onset  # the onset of the oldest state in the conjunction
            later = previous.onset
        recall = set(mesh.recall.values())
        groups = sorted(g for g in groups if g not in mesh.nodes and g not in mesh.concepts and g not in recall)
        if len(groups) < 2:
            return
        if c.recall_area:
            self._link_recall(groups)
        for node in mesh.nodes:
            if all(mesh.bound(node, g) for g in groups):
                return
        for node, born in mesh.nodes.items():
            if c.conjunction_states > 2:
                # still being perceived: made or extended since the oldest state of this conjunction ignited
                if earliest is None or born < earliest:
                    continue
            elif self.t - born > c.successor_window:
                continue
            binds = {g for g in range(len(mesh.groups)) if g not in mesh.nodes and g not in mesh.concepts
                     and mesh.bound(node, g)}
            if len(binds) >= 2 and binds <= set(groups):  # it binds part of this conjunction, and nothing else
                mesh.extend(node, sorted(set(groups) - binds))
                if c.conjunction_states > 2:
                    mesh.nodes[node] = self.t
                return
        mesh.bind(groups, self.t)

    def _link_recall(self, groups: list[int]) -> None:
        """Copies bound together, one in the source's area (0) and one in the target's (1): set the successor
        link from the first object's recall group to the second's (both ways without `recall_directed`). An
        object is read from its copy by the concept it is most linked to."""
        mesh = self.mesh

        def recall_of(g: int) -> int | None:
            concepts = list(mesh.recall)
            if not concepts:
                return None
            weights = [float(mesh.links[np.ix_(mesh.groups[g], mesh.groups[k])].mean()) for k in concepts]
            best = int(np.argmax(weights))
            return mesh.recall[concepts[best]] if weights[best] >= 0.3 else None

        sources = [g for g in groups if mesh.group_area.get(g, 0) == 0]
        targets = [g for g in groups if mesh.group_area.get(g, 0) == 1]
        for s in sources:
            for t in targets:
                rs, rt = recall_of(s), recall_of(t)
                if rs is None or rt is None or rs == rt:
                    continue
                mesh.link_recall(rs, rt)
                if not self.config.recall_directed:
                    mesh.link_recall(rt, rs)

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
