"""The world of facts: objects from the sensory layer, facts that link them, and the areas of input.

The facts form a cycle (experiments 18 to 21), a crossed set with relations (experiment 19), or the
transitions of a grid (experiment 22). See the package's docstring for the roles they carry.
"""

from dataclasses import dataclass

import numpy as np

from ..config import Config
from ..core.mesh import normalize
from ..core.system import Stimulus
from ..perception.senses import SensoryWorld

FORMATS = ("place", "time")
MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}  # the moves of the grid world
SOURCE, TARGET, RELATION = 0, 1, 2
CONCEPT = -1  # the area label of a concept group, seen through the identity pathway (`concept_area`)
WORLDS = {"mixed": FORMATS, "place": ("place",), "time": ("time",)}


@dataclass(frozen=True)
class Fact:
    source: int
    target: int
    format: str
    relation: int | None = None  # in the crossed world, the object that names the relation


class RoleWorld:
    """Objects from the sensory layer, facts that link them in one cycle, and the areas of input."""

    def __init__(self, config: Config, seed: int, formats: tuple[str, ...] = FORMATS, crossed: bool = False,
                 grid: tuple[int, int] | None = None):
        """With `crossed`, the last two objects name two relations, and six others are three sources and
        three targets: source i under relation j acts on target (i + j) mod 3, by place only. Given a source
        and a relation, the source alone points to two targets and the relation to all three: only the two
        together tell the target (experiment 19). Otherwise the facts form one cycle.
        """
        self.config = config
        self.senses = SensoryWorld(config, seed)
        rng = np.random.default_rng((seed, 9_7))
        self.crossed = crossed
        self.grid = grid
        if grid is not None:  # places on a grid, and four moves between them (experiment 22)
            rows, cols = grid
            places = rows * cols
            self.relations = list(range(places, places + len(MOVES)))
            self.facts = []
            for p in range(places):
                for m, (dr, dc) in enumerate(MOVES.values()):
                    r, c_ = divmod(p, cols)
                    if 0 <= r + dr < rows and 0 <= c_ + dc < cols:
                        self.facts.append(Fact(p, (r + dr) * cols + c_ + dc, "time", self.relations[m]))
        elif crossed:
            k = config.objects - 2
            order = [int(i) for i in rng.permutation(k)]
            sources, targets = order[:3], order[3:6]
            self.relations = [k, k + 1]
            self.facts = [Fact(sources[i], targets[(i + j) % 3], formats[0], self.relations[j])
                          for i in range(3) for j in range(2)]
        else:
            k = config.objects
            order = [int(i) for i in rng.permutation(k)]
            kinds = [formats[i % len(formats)] for i in rng.permutation(k)]
            self.relations = []
            self.facts = [Fact(order[i], order[(i + 1) % k], kinds[i]) for i in range(k)]
        # never seen alone where a source is seen, before the facts; none in the grid world
        self.novel = None if grid is not None else self.facts[0].source
        self.areas = [np.eye(config.dim)]
        for _ in range(config.role_areas - 1):
            rotation, _ = np.linalg.qr(rng.normal(size=(config.dim, config.dim)))
            self.areas.append(rotation)
        self.invariant = None
        if config.concept_area:  # the identity pathway: one more rotation, the same whatever the role
            self.invariant, _ = np.linalg.qr(rng.normal(size=(config.dim, config.dim)))

    def area(self, role: int) -> int:
        return role if self.config.role_areas > 1 else 0

    def view(self, k: int, area: int = 0) -> np.ndarray:
        """A noisy observation of object k, through the first sense, in an area of input."""
        return normalize(self.areas[area] @ self.senses.sample(k, 0).pattern)

    def stimuli(self, k: int, area: int, strength: float = 1.0, alone: bool = True) -> list[Stimulus]:
        """Object k seen in an area: one observation, and with `concept_area` the same one through the
        identity pathway too, if the object is `alone` in view. The identity pathway sees one object at a
        time: with two in view, which identity goes with which area would be ambiguous."""
        if self.invariant is None or not alone:
            return [Stimulus(self.view(k, area), strength, area=area)]
        pattern = self.senses.sample(k, 0).pattern
        return [Stimulus(normalize(self.areas[area] @ pattern), strength, area=area),
                Stimulus(normalize(self.invariant @ pattern), strength, concept=True)]

    def prototype(self, k: int, area: int = 0) -> np.ndarray:
        """Object k as the sense sees it without noise, in an area (CONCEPT: through the identity pathway)."""
        sense = self.senses.senses[0]
        latent = self.senses.objects.latents[k]
        rotation = self.invariant if area == CONCEPT else self.areas[area]
        return normalize(rotation @ sense.encode(sense.basis.T @ latent))

    def move(self, place: int, move: int) -> int | None:
        """Where a move leads from a place in the grid world, or None if it leads off the grid."""
        return next((f.target for f in self.facts if f.source == place and f.relation == move), None)

    def roles_of(self, k: int) -> list[int]:
        """The roles object k takes in facts: the relation, or source and target."""
        return [RELATION] if k in self.relations else [SOURCE, TARGET]

    def after(self, k: int) -> int:
        """The target of the fact whose source is k."""
        return next(f.target for f in self.facts if f.source == k)

    def before(self, k: int) -> int:
        """The source of the fact whose target is k."""
        return next(f.source for f in self.facts if f.target == k)
