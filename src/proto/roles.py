"""Role binding (essay §9.7, roadmap step 8): "A acts on B" as a source and a target.

A fact says that one object acts on another: the source and the target. The world gives it to the
system in one of two formats, and each format carries the roles in its own way:

- place: both objects at once, the source in the left region and the target in the right one;
- time: the source alone, a blank (`role_blank`, a saccade), then the target alone.

The concepts (the objects) are learned alone first, so every fact is a combination the system has
never seen. Two designs for where the roles live, and a control:

- order: the roles are the order of states. A scene of two regions is scanned by attention, which starts
  on the left (`scan_origin`, a convention given by hand, like a direction of reading), so the source is
  held first and the target next, as in the time format. The fact is the successor link between the two
  states. With `scan_origin` at 0 attention starts wherever its other sources take it: the lesion.
- areas: the roles are areas of input (`role_areas` = 2). The input module encodes what is in the left
  region or seen first through one fixed rotation, what is in the right region or seen second through
  another (a routing given by hand), so an object has a group of units per area. Seen at once, the fact
  is the symmetric link between the source's units in one area and the target's in the other; seen in
  turn, a successor link between them.
- one area: the same without the rotations (`role_areas` = 1). Seen at once, both objects are linked
  with nothing that says which is which: the control. Seen in turn, it is the order design.

Successor links drive activity only while a question is asked (`mesh.recalling`), so that perceiving a
fact doesn't replay others. A question is a cue, an object alone shown for a moment (through the area of
the role it holds in the question, for the areas design), then the stream is left to run; the answer is
what comes up (`answer`). Experiment 18 asks forward (the source as cue, the target should come),
backward (the target in its area, the source should come in the source's area), reversed (the target as
a source: the source should not come), and chain (the facts form one cycle; after the target, the target
of the target's own fact should come, which needs an object to be the same in both roles).
"""

from dataclasses import dataclass, replace

import numpy as np

from .attention import Attention
from .config import Config
from .mesh import normalize
from .senses import SensoryWorld
from .system import CognitiveSystem, Stimulus

FORMATS = ("place", "time")
SOURCE, TARGET = 0, 1
WORLDS = {"mixed": FORMATS, "place": ("place",), "time": ("time",)}
# The conditions of experiment 18: changes to `role_config()`, and the design.
CONDITIONS = {
    "order": ({"scan_origin": 1.0}, "order"),
    "order, no origin": ({}, "order"),
    "areas": ({"role_areas": 2}, "areas"),
    "one area": ({}, "areas"),
}


def role_config() -> Config:
    """Experiment 18's settings, shared by its tests and the viewer.

    One sense seeing all 64 dimensions with noise 0.3, six objects with no shared parts, two input
    channels and residual plasticity. Under residual plasticity a successor link stops growing once its
    target is half predicted; at the default rate that is too weak to recall it, hence `successor_lr`.
    And a state that ignites the content of the one before (a re-ignition during one fixation) would
    otherwise succeed itself and pull attention back to it, hence `successor_repeats`.
    """
    return replace(
        Config(), senses=1, sense_dim=64, sense_noise=0.3, pattern_lr=0.02 / 300, objects=6, part_pool=18,
        input_channels="two", plasticity="residual", successor_lr=0.15, successor_repeats=False,
    )


def condition(name: str) -> tuple[Config, str]:
    changes, design = CONDITIONS[name]
    return replace(role_config(), **changes), design


@dataclass(frozen=True)
class Fact:
    source: int
    target: int
    format: str


class RoleWorld:
    """Objects from the sensory layer, facts that link them in one cycle, and the areas of input."""

    def __init__(self, config: Config, seed: int, formats: tuple[str, ...] = FORMATS):
        self.config = config
        self.senses = SensoryWorld(config, seed)
        rng = np.random.default_rng((seed, 9_7))
        k = config.objects
        order = [int(i) for i in rng.permutation(k)]
        kinds = [formats[i % len(formats)] for i in rng.permutation(k)]
        self.facts = [Fact(order[i], order[(i + 1) % k], kinds[i]) for i in range(k)]
        self.novel = self.facts[0].source  # never seen alone where a source is seen, before the facts
        self.areas = [np.eye(config.dim)]
        for _ in range(config.role_areas - 1):
            rotation, _ = np.linalg.qr(rng.normal(size=(config.dim, config.dim)))
            self.areas.append(rotation)

    def area(self, role: int) -> int:
        return role if self.config.role_areas > 1 else 0

    def view(self, k: int, area: int = 0) -> np.ndarray:
        """A noisy observation of object k, through the first sense, in an area of input."""
        return normalize(self.areas[area] @ self.senses.sample(k, 0).pattern)

    def prototype(self, k: int, area: int = 0) -> np.ndarray:
        """Object k as the sense sees it without noise, in an area."""
        sense = self.senses.senses[0]
        latent = self.senses.objects.latents[k]
        return normalize(self.areas[area] @ sense.encode(sense.basis.T @ latent))

    def after(self, k: int) -> int:
        """The target of the fact whose source is k."""
        return next(f.target for f in self.facts if f.source == k)

    def before(self, k: int) -> int:
        """The source of the fact whose target is k."""
        return next(f.source for f in self.facts if f.target == k)


class RoleLearner:
    """A system, its attention over two regions, and the reading of its units as objects in areas."""

    def __init__(self, config: Config, world: RoleWorld, seed: int, design: str):
        if design not in ("order", "areas"):
            raise ValueError(f"unknown design: {design}")
        self.config = config
        self.world = world
        self.design = design
        self.system = CognitiveSystem(config, seed)
        self.system.mesh.recalling = False  # successor links drive activity only while recalling (`ask`)
        self.attention = Attention(config, 2, seed)
        self.first_looks: list[int] = []  # the region of the first fixation of each place scene
        self.perceived: list[list[tuple[int, ...]]] = []  # the states held during each presentation

    def learn_concepts(self, views: int) -> None:
        """Each object alone, as `views` noisy observations imprinted on the mesh, in both regions.

        With areas, a region is an area, and the world's novel object is seen alone only where targets
        are seen: it has no units in the source's area before the facts. Without areas it is seen as
        often as the others, since nothing tells the regions apart.
        """
        w = self.world
        for _ in range(views):
            for k in range(self.config.objects):
                for role in (SOURCE, TARGET):
                    if role == SOURCE and k == w.novel and len(w.areas) > 1:
                        self.system.mesh.imprint(w.view(k, w.area(TARGET)))
                    else:
                        self.system.mesh.imprint(w.view(k, w.area(role)))

    def learn_facts(self, repeats: int, gap: int, seed: int, after_round=None) -> None:
        """Present every fact `repeats` times, shuffled in each round; `after_round(r)` is called after each."""
        rng = np.random.default_rng((seed, 18))
        for r in range(repeats):
            for i in rng.permutation(len(self.world.facts)):
                self.present(self.world.facts[i], gap)
            if after_round is not None:
                after_round(r)

    def present(self, fact: Fact, gap: int) -> None:
        """One presentation of a fact, with learning, then a gap without input or learning."""
        c, w, system = self.config, self.world, self.system
        steps = c.fixation_steps
        start = len(system.recorder.states)
        if self.design == "order":
            if fact.format == "place":
                self.attention.reset()
                scene = np.array([w.view(fact.source), w.view(fact.target)])
                self.first_looks.append(self.attention.fixate(system, scene, strength=c.role_strength))
                system.run(c.role_blank, learn=True)
                self.attention.fixate(system, scene, strength=c.role_strength)
            else:
                system.mesh.presentation_over()
                system.run(steps, [Stimulus(w.view(fact.source), c.role_strength)])
                system.run(c.role_blank, learn=True)
                system.run(steps, [Stimulus(w.view(fact.target), c.role_strength)])
        else:
            source = Stimulus(w.view(fact.source, w.area(SOURCE)), c.role_strength)
            target = Stimulus(w.view(fact.target, w.area(TARGET)), c.role_strength)
            system.mesh.presentation_over()
            if fact.format == "place":
                system.run(2 * steps + c.role_blank, [source, target])
            else:
                system.run(steps, [source])
                system.run(c.role_blank, learn=True)
                system.run(steps, [target])
        held = [system.workspace.units] if system.workspace.ignited else []
        self.perceived.append([state.units for state in system.recorder.states[start:]] + held)
        system.run(gap, learn=False)  # a rest without recall, so that the stream dies out

    def labels(self) -> list[tuple[int, int] | None]:
        """Each group of units read as (object, area), by its best match among the prototypes."""
        w = self.world
        keys = [(k, a) for a in range(len(w.areas)) for k in range(self.config.objects)]
        prototypes = np.array([w.prototype(k, a) for k, a in keys])
        out = []
        for g in range(len(self.system.mesh.groups)):
            match = prototypes @ self.system.mesh.group_pattern(g)
            out.append(keys[int(match.argmax())] if match.max() >= 0.5 else None)
        return out

    def ask(self, cue: int, role: int, cue_steps: int, free_steps: int, gap: int) -> list[tuple[int, int]]:
        """Show an object alone as a cue, in the area of its role, then let the stream run.

        Returns the objects that came up, as (object, area), in the order they first joined a state,
        without the cue itself. Nothing is learned.
        """
        system, w = self.system, self.world
        unit_label = self.unit_labels()
        start = len(system.recorder.states)
        system.mesh.presentation_over()
        system.mesh.recalling = True
        system.run(cue_steps, [Stimulus(w.view(cue, w.area(role)))], learn=False)
        system.run(free_steps, learn=False)
        system.mesh.recalling = False
        states = [s.units for s in system.recorder.states[start:]]
        if system.workspace.ignited:
            states.append(system.workspace.units)
        came = [label for label in self.read(states, unit_label) if label[0] != cue]
        system.run(gap, learn=False)
        return came

    def unit_labels(self) -> dict[int, tuple[int, int] | None]:
        labels = self.labels()
        return {int(u): labels[g] for g, units in enumerate(self.system.mesh.groups) for u in units}

    @staticmethod
    def read(states: list[tuple[int, ...]], unit_label: dict) -> list[tuple[int, int]]:
        """The (object, area) of a run of states, in the order they first joined one."""
        came = []
        for units in states:
            for u in units:
                label = unit_label.get(int(u))
                if label is not None and label not in came:
                    came.append(label)
        return came


def answer(came: list[tuple[int, int]], area: int, rank: int = 0) -> int | None:
    """The rank-th distinct object that came up in an area, or None."""
    objects = []
    for k, a in came:
        if a == area and k not in objects:
            objects.append(k)
    return objects[rank] if len(objects) > rank else None
