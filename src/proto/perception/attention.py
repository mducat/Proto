"""Attention: inhibitory weights over the regions of the input (essay §3, claim C14).

A scene is a set of regions, one per part of the object in view (`proto.perception.senses`). Attention holds one
inhibitory weight per region. The view the input module sends to the mesh is the sum of the regions,
each weighted by how far its inhibition is lifted relative to the least inhibited one:
exp(-sharpness * (w - min w)). Equal weights give the whole object; one region far less inhibited than
the others gives a view restricted to it.

Attention moves by fixations. Each fixation looks at the least inhibited region (with a little noise to
break ties) for `fixation_steps` steps. After it, the weights relax toward each other, the region just
looked at tires (inhibition of return), and three sources move the weights (§3):

- the residual lifts the inhibition on regions the mesh predicts poorly (what was not expected). The
  active units predict only the region looked at, so each region is matched against the unit that fits
  it best, as if regions were compared with the mesh before attention (a choice the essay leaves open);
- habit lifts it on the region whose content the learned successor links predict comes next;
- the vote raises it on the region just looked at when the goals' support for what was held falls short
  of `goal_accept`, and lowers it when it passes, in proportion to the gap relative to `goal_accept`.

The residual and habit act before each choice, on the scene as it is then; the vote acts after a
fixation, on what was held during it.

Goals act on nothing else: they reach attention only through the weight the vote moves (§4).
"""

import numpy as np

from ..config import Config
from ..core.mesh import normalize
from ..core.system import CognitiveSystem, Stimulus


class Attention:
    def __init__(self, config: Config, regions: int, seed: int):
        self.config = config
        self.weights = np.zeros(regions)
        self.rng = np.random.default_rng((seed, 3))
        self.focus: int | None = None

    def gains(self) -> np.ndarray:
        return np.exp(-self.config.attention_sharpness * (self.weights - self.weights.min()))

    def view(self, scene: np.ndarray) -> tuple[np.ndarray, bool]:
        """The input the mesh receives from a scene (regions x dim), and whether it is restricted."""
        g = self.gains()
        restricted = g.max() / g.sum() >= self.config.restricted_share
        return normalize(g @ scene), restricted

    def choose(self) -> int:
        noise = self.rng.normal(0, self.config.attention_noise, self.weights.size)
        self.focus = int(np.argmin(self.weights + noise))
        lifted = self.weights.min() - self.config.attention_lift
        self.weights[self.focus] = min(self.weights[self.focus], lifted)  # looking at it lifts its inhibition
        return self.focus

    def fixate(self, system: CognitiveSystem, scene: np.ndarray, steps: int | None = None,
               strength: float = 1.0, learn: bool = True, focus: int | None = None) -> int:
        """Look at one region for a fixation, then move the weights. Return the region looked at.

        `focus` forces the region (as when training a scan by hand); otherwise attention chooses, after
        the residual and habit have moved the weights on the scene as it is now.
        """
        c = self.config
        if focus is None:
            self._notice(system, scene)
            focus = self.choose()
        else:
            self.focus = focus
            self.weights[focus] = self.weights.min() - c.attention_lift
        system.mesh.presentation_over()  # a new fixation is a new presentation
        pattern, restricted = self.view(scene)
        system.goals.reset_peaks()
        system.run(steps or c.fixation_steps, [Stimulus(pattern, strength, restricted)], learn)
        self._after(system, focus)
        return focus

    def _notice(self, system: CognitiveSystem, scene: np.ndarray) -> None:
        """The residual and habit, read from the scene and the mesh before a choice."""
        c = self.config
        w = self.weights
        regions = np.array([normalize(r) for r in scene])
        mesh = system.mesh
        if not mesh.n_units:
            return
        predicted = np.clip(mesh.patterns @ regions.T, 0, 1).max(axis=0)
        w -= c.residual_attention * (1 - predicted)
        if mesh.successors.any():
            drive = mesh.adaptation @ mesh._successor_weights()
            if drive.any():
                expected = normalize(drive @ mesh.patterns)
                w -= c.habit_attention * np.clip(regions @ expected, 0, 1)

    def _after(self, system: CognitiveSystem, focus: int) -> None:
        """After a fixation: the weights relax, the region looked at tires, and the vote moves it."""
        c = self.config
        w = self.weights
        w -= w.min()
        w *= c.attention_decay
        w[focus] += c.attention_fatigue
        if system.goals.voices.size:
            vote = system.goals.support()
            w[focus] += c.vote_attention * (c.goal_accept - vote) / c.goal_accept

    def reset(self) -> None:
        """A new scene: equal weights, but for the lift of `scan_origin` on the first region."""
        self.weights[:] = 0.0
        self.weights[0] -= self.config.scan_origin
        self.focus = None
