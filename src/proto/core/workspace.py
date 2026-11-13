"""The conscious workspace: competition, ignition and broadcast (essay §5.1, §5.2)."""

from dataclasses import dataclass

import numpy as np

from ..config import Config
from .mesh import Mesh, normalize


@dataclass(frozen=True)
class CoherentState:
    """One settled moment in the succession that §5.1 calls consciousness."""

    onset: int
    offset: int
    units: tuple[int, ...]
    content: np.ndarray  # compressed view of the coalition, not raw data (§5.2)
    coherence: float  # peak value during the state
    surprise: float = 1.0  # the input's surprise that led to it (residual plasticity); 0 for a thought


def binding(
    patterns: np.ndarray, links: np.ndarray | None, activation: np.ndarray
) -> float:
    """How much the active units belong together, from 0 to 1.

    Two units are related if they express the same pattern or share a learned
    link. Squared, this is the chance that two units drawn in proportion to their
    activity are related. It is 1 for one concept or for fully linked concepts,
    and about 0.71 for two unlinked concepts active equally.

    With `links=None` only patterns count, which is the mean resultant length of
    the patterns (the measure this replaced, kept as a control).
    """
    total = activation.sum()
    if total <= 0:
        return 0.0
    related = np.clip(patterns @ patterns.T, 0, 1)
    if links is not None:
        related = np.maximum(related, links)
    return float(np.sqrt(activation @ related @ activation) / total)


def stability(activation: np.ndarray, previous: np.ndarray) -> float:
    """Cosine similarity between successive activity vectors: has it settled?"""
    norm = np.linalg.norm(activation) * np.linalg.norm(previous)
    return float(activation @ previous / norm) if norm > 0 else 0.0


def coherence(
    patterns: np.ndarray,
    links: np.ndarray | None,
    activation: np.ndarray,
    previous: np.ndarray,
) -> float:
    """The operational definition of coherence: binding times stability."""
    return binding(patterns, links, activation) * stability(activation, previous)


class Workspace:
    """A two-state automaton (§5.5): idle, or holding one ignited state."""

    def __init__(self, config: Config):
        self.config = config
        self._previous = np.zeros(0)
        self._streak = 0
        self.onset: int | None = None
        self.age = 0
        self.units: tuple[int, ...] = ()
        self.content: np.ndarray | None = None
        self.peak = 0.0
        self.coherence = 0.0

    @property
    def ignited(self) -> bool:
        return self.onset is not None

    def broadcast(self, mesh: Mesh) -> np.ndarray:
        """Drive from the held content to every unit, in proportion to its match.

        The drive fatigues as the state ages, like synaptic depression.
        """
        if self.content is None:
            return np.zeros(mesh.n_units)
        c = self.config
        gain = c.broadcast_gain * np.exp(-self.age / c.broadcast_tau)
        return gain * np.clip(mesh.patterns @ self.content, 0, 1)

    def update(self, t: int, mesh: Mesh) -> CoherentState | None:
        """Observe the mesh after a step. Return a state if one just ended."""
        c = self.config
        a = mesh.activation
        previous = np.zeros_like(a)
        previous[: self._previous.size] = self._previous
        self._previous = a.copy()

        links = mesh.links if c.bind_by_links else None
        if c.content_coherence and mesh.concepts:
            # coherence of the content only: concepts and recall groups are areas that steer it (§9.7)
            content = (1.0 - mesh.concept_units() - mesh.recall_units()) > 0
            self.coherence = coherence(mesh.patterns[content], None if links is None else links[np.ix_(content, content)],
                                       a[content], previous[content])
        else:
            self.coherence = coherence(mesh.patterns, links, a, previous)
        active = a.size > 0 and a.max() >= c.active_threshold

        if not self.ignited:
            self._streak = self._streak + 1 if active and self.coherence >= c.ignite_at else 0
            if self._streak >= c.dwell:
                self._ignite(t, mesh)
            return None

        self.age = t - self.onset
        self.peak = max(self.peak, self.coherence)
        # A state also ends if activity has moved on to other content.
        on_topic = normalize(a @ mesh.patterns) @ self.content >= c.release_at
        if active and on_topic and self.coherence >= c.release_at:
            self._admit_linked(mesh)
            return None
        return self._release(t)

    def _admit_linked(self, mesh: Mesh) -> None:
        """Let active units linked to the coalition join it, such as a recalled partner.

        With concepts (§9.7) a unit's link is taken to the coalition's units of its own area, concepts or
        the others, so that a recalled partner isn't kept out by the concepts held with the cue. A unit with
        none of its area in the coalition is judged by all of it.
        """
        c = self.config
        a = mesh.activation
        coalition = list(self.units)
        pool = mesh.concept_units() if mesh.concepts else None
        for unit in np.flatnonzero(a >= c.active_threshold):
            if len(coalition) >= c.workspace_capacity:
                break
            if unit in self.units:
                continue
            members = list(self.units)
            if pool is not None:  # with concepts, a unit is judged by the coalition's concepts, or its other units
                members = [u for u in members if pool[u] == pool[unit]] or members
            if mesh.links[unit, members].mean() >= c.join_link:
                coalition.append(int(unit))
        if len(coalition) > len(self.units):
            self.units = tuple(coalition)
            self.content = normalize(a[coalition] @ mesh.patterns[coalition])

    def _ignite(self, t: int, mesh: Mesh) -> None:
        c = self.config
        a = mesh.activation
        ranked = np.argsort(a)[::-1][: c.workspace_capacity]
        coalition = ranked[a[ranked] >= c.active_threshold]
        self.onset = t
        self.age = 0
        self.units = tuple(int(u) for u in coalition)
        self.content = normalize(a[coalition] @ mesh.patterns[coalition])
        self.peak = self.coherence

    def _release(self, t: int) -> CoherentState:
        state = CoherentState(self.onset, t, self.units, self.content, self.peak)
        self.onset = None
        self.units = ()
        self.content = None
        self._streak = 0
        return state
