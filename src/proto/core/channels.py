"""The two channels from an input module to the mesh: match and residual (essay §5.2, claim C11).

The mesh's prediction of the input is the sum of the patterns of the active units, weighted by their
activity. The input is split against it:

- the match is the part of the input along the prediction, at most as much as is predicted (the
  prediction's size in concepts: `replication` units at `prediction_full` activity are one);
- the residual is the rest of the input.

The match supports the units whose patterns it resembles, so it holds a state that accounts for the
input. The residual excites the units it resembles and suppresses every active unit in proportion to
its size beyond `reset_floor`, so a large one destabilises the held state, as a mismatch resets a state in
adaptive resonance. The floor is there because noise leaves a residual too: at a sense noise of 0.5 a
familiar object leaves about 0.6 of the input.

Several stimuli at once are one input, split once. With `input_channels="one"`, the default, an input excites units by resemblance alone, as before.
"""

from dataclasses import dataclass

import numpy as np

from ..config import Config
from .mesh import Mesh, normalize


@dataclass(frozen=True)
class Split:
    match: np.ndarray
    residual: np.ndarray


def split(config: Config, mesh: Mesh, stimulus: np.ndarray, units: np.ndarray | None = None) -> Split:
    """The input against the mesh's prediction of it (made by `units` only, a mask, if given)."""
    x = normalize(stimulus)
    activation = mesh.activation if units is None else mesh.activation * units
    prediction = activation @ mesh.patterns if mesh.n_units else np.zeros_like(x)
    size = np.linalg.norm(prediction)
    if size == 0:
        return Split(np.zeros_like(x), x)
    direction = prediction / size
    amount = min(max(float(x @ direction), 0.0), size / (config.replication * config.prediction_full))
    match = amount * direction
    return Split(match, x - match)


def surprise(config: Config, residual: float) -> float:
    """How much of a residual is beyond what noise leaves, from 0 to 1."""
    return max(0.0, residual - config.reset_floor) / (1 - config.reset_floor)


def add_drive(config: Config, mesh: Mesh, stimuli, external: np.ndarray, units: np.ndarray | None = None) -> float:
    """Add the input of the stimuli to each unit's drive, and return the size of the residual.

    With one channel each stimulus is added by itself, as before, and the residual is 1. With two, the
    stimuli are one input, the sum of their patterns weighted by strength, split against the prediction
    once: two familiar concepts seen together are predicted together. With `units` (a mask) only those
    units predict the input and are reset by its residual.
    """
    c = config
    if c.input_channels == "one":
        for stimulus in stimuli:
            external += mesh.input_drive(stimulus.pattern, stimulus.strength)
        return 1.0
    if c.input_channels != "two":
        raise ValueError(f"unknown input channels: {c.input_channels}")
    x = sum(s.strength * normalize(s.pattern) for s in stimuli)
    strength = float(np.linalg.norm(x))
    if strength == 0:
        return 0.0
    parts = split(c, mesh, x, units)
    matched = np.linalg.norm(parts.match)
    residual = float(np.linalg.norm(parts.residual))
    if matched > 0:
        external += c.match_gain * mesh.input_drive(parts.match, strength * matched)
    if residual > 0:
        external += c.residual_gain * mesh.input_drive(parts.residual, strength * residual)
        active = mesh.activation if units is None else mesh.activation * units
        external -= c.residual_reset * strength * surprise(c, residual) * active
    return residual


def add_drive_modules(config: Config, mesh: Mesh, stimuli, external: np.ndarray) -> tuple[float, float]:
    """Two input modules (§9.7): the stimuli of the identity pathway (`Stimulus.concept`) and the others.

    Each module's input is split against the prediction of its own units, concepts or the others, and its
    residual resets only them. Returns the residual of the others and that of the identity pathway.
    """
    mask = mesh.concept_units()
    roles = [s for s in stimuli if not s.concept]
    concepts = [s for s in stimuli if s.concept]
    residual = add_drive(config, mesh, roles, external, 1.0 - mask) if roles else 0.0
    concept = add_drive(config, mesh, concepts, external, mask) if concepts else 0.0
    return residual, concept


def drive(config: Config, mesh: Mesh, stimulus: np.ndarray, strength: float) -> tuple[np.ndarray, float]:
    """Input to each unit from one stimulus, and the size of its residual."""
    from .system import Stimulus

    external = np.zeros(mesh.n_units)
    residual = add_drive(config, mesh, [Stimulus(stimulus, strength)], external)
    return external, residual
