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
MOVES = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}  # the moves of the grid world
SOURCE, TARGET, RELATION = 0, 1, 2
CONCEPT = -1  # the area label of a concept group, seen through the identity pathway (`concept_area`)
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


# The conditions of experiment 19 (§9.7, hierarchy): changes to `hierarchy_config()`. All use areas.
HIERARCHY = {
    "flat": {},
    "concepts": {"concept_area": True},
    "nodes": {"conjunction_nodes": True},
    "concepts and nodes": {"concept_area": True, "conjunction_nodes": True},
    "both, area inhibition": {"concept_area": True, "conjunction_nodes": True, "node_gain": 1.0,
                              "area_inhibition": True, "inhibition_across": 0.5},
}


# The conditions of experiment 20 (§9.7, releasing a fact): changes to `hierarchy_config()`, all with concepts
# and nodes. "settled" makes recall settle into states: coherence measured on the content (copies and nodes)
# and a sharper competition among concepts.
SETTLED = {"content_coherence": True, "concept_inhibition": 4.0}
RELEASE = {
    "e19": {},
    "content coherence": {"content_coherence": True},
    "concept competition": {"concept_inhibition": 4.0},
    "settled": SETTLED,
    "settled, tiring nodes": {**SETTLED, "node_adaptation": 3.0},
    "settled, recall area": {**SETTLED, "recall_area": True, "recall_inhibition": 4.0},
    "settled, recall area, undirected": {**SETTLED, "recall_area": True, "recall_inhibition": 4.0,
                                         "recall_directed": False},
}


# The conditions of experiment 21 (§9.7, a place scene through attention): changes to `release_condition("settled")`.
SCAN = {
    "at once": {},
    "scanned from the left": {"role_scan": True, "scan_origin": 1.0},
    "scanned from anywhere": {"role_scan": True},
    "scanned from anywhere, recall area": {"role_scan": True, "recall_area": True, "recall_inhibition": 4.0},
    "scanned from anywhere, recall area, undirected": {"role_scan": True, "recall_area": True,
                                                       "recall_inhibition": 4.0, "recall_directed": False},
}


# The conditions of experiment 22 (planning on a grid): changes to `planning_config()`; `trust` is the
# inhibitory weight of the goal while thinking (1: the goal is not held).
PLANNING = {
    "concepts and nodes": {},
    "goal not held": {"trust": 1.0},
    "no nodes": {"conjunction_nodes": False},
    "no concepts": {"concept_area": False},
}
GRID = (2, 3)
GOAL_TRUST = 0.5


def planning_config() -> Config:
    """Experiment 22's settings: experiment 20's settled recall, with concepts and nodes, on a grid of six
    places and four moves (a third area for the moves), a node over the three states of a transition, and
    room in the mesh for them."""
    rows, cols = GRID
    return replace(release_condition("settled"), role_areas=3, objects=rows * cols + len(MOVES),
                   part_pool=3 * (rows * cols + len(MOVES)), capacity=192, conjunction_states=4)


def planning_condition(name: str) -> tuple[Config, float]:
    changes = dict(PLANNING[name])
    trust = changes.pop("trust", GOAL_TRUST)
    return replace(planning_config(), **changes), trust


def scan_condition(name: str) -> Config:
    return replace(release_condition("settled"), **SCAN[name])


def release_condition(name: str) -> Config:
    return replace(hierarchy_config(), concept_area=True, conjunction_nodes=True, **RELEASE[name])


def hierarchy_config(crossed: bool = False) -> Config:
    """Experiment 19's settings: experiment 18's with areas, room in the workspace for five groups (two
    copies, two concepts and a node), and a node that doubles its drive in thought. The crossed world has
    eight objects, two of them relations, and a third area for the relation."""
    config = replace(role_config(), role_areas=2, workspace_capacity=15, node_gain=2.0)
    if crossed:
        config = replace(config, role_areas=3, objects=8, part_pool=24)
    return config


def hierarchy_condition(name: str, crossed: bool = False) -> Config:
    return replace(hierarchy_config(crossed), **HIERARCHY[name])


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


class RoleLearner:
    """A system, its attention over two regions, and the reading of its units as objects in areas."""

    def __init__(self, config: Config, world: RoleWorld, seed: int, design: str):
        if design not in ("order", "areas"):
            raise ValueError(f"unknown design: {design}")
        self.config = config
        self.world = world
        self.design = design
        self.seed = seed
        self.system = CognitiveSystem(config, seed)
        self.system.mesh.recalling = False  # successor links drive activity only while recalling (`ask`)
        self.attention = Attention(config, 2, seed)
        self.first_looks: list[int] = []  # the region of the first fixation of each place scene
        self.perceived: list[list[tuple[int, ...]]] = []  # the states held during each presentation
        self.presented: list[Fact] = []  # the fact of each presentation, in order

    def learn_concepts(self, views: int, rounds: int = 2, gap: int = 400) -> None:
        """Each object alone, as `views` noisy observations imprinted on the mesh, in the area of each role.

        With areas, a region is an area, and the world's novel object is seen alone only where targets
        are seen: it has no units in the source's area before the facts. Without areas it is seen as
        often as the others, since nothing tells the regions apart. With `concept_area` each object is
        also imprinted through the identity pathway, then seen alone in each area for `rounds`
        presentations with learning, so that its concept and its copies get linked.
        """
        w = self.world
        for _ in range(views):
            for k in range(self.config.objects):
                for role in w.roles_of(k):
                    area = w.area(TARGET) if role == SOURCE and k == w.novel and len(w.areas) > 1 else w.area(role)
                    units = self.system.mesh.imprint(w.view(k, area))
                    if area:
                        self.system.mesh.mark_area(units, area)
                if w.invariant is not None:
                    self.system.mesh.mark_concept(self.system.mesh.imprint(w.stimuli(k, 0)[1].pattern))
        if w.invariant is None:
            return
        rng = np.random.default_rng((self.seed, 19))
        shown = [(k, role) for k in range(self.config.objects) for role in w.roles_of(k)
                 if not (role == SOURCE and k == w.novel and len(w.areas) > 1)]
        for _ in range(rounds):
            for i in rng.permutation(len(shown)):
                k, role = shown[i]
                self.system.mesh.presentation_over()
                self.system.run(self.config.fixation_steps, w.stimuli(k, w.area(role), self.config.role_strength))
                self.system.run(gap, learn=False)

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
        self.presented.append(fact)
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
        elif fact.format == "place" and c.role_scan and fact.relation is None:
            self._scan(fact)
        else:
            alone = fact.format != "place"
            source = w.stimuli(fact.source, w.area(SOURCE), c.role_strength, alone)
            target = w.stimuli(fact.target, w.area(TARGET), c.role_strength, alone)
            relation = ([] if fact.relation is None
                        else w.stimuli(fact.relation, w.area(RELATION), c.role_strength, alone))
            system.mesh.presentation_over()
            if fact.format == "place":
                system.run(2 * steps + c.role_blank, source + relation + target)
            elif relation:  # a transition lived in turn: where one is, the move, where it leads
                system.run(steps, source)
                system.run(c.role_blank, learn=True)
                system.mesh.presentation_over()
                system.run(steps, relation)
                system.run(c.role_blank, learn=True)
                system.mesh.presentation_over()
                system.run(steps, target)
            else:
                system.run(steps, source)
                system.run(c.role_blank, learn=True)
                system.run(steps, target)
        held = [system.workspace.units] if system.workspace.ignited else []
        self.perceived.append([state.units for state in system.recorder.states[start:]] + held)
        system.run(gap, learn=False)  # a rest without recall, so that the stream dies out

    def _scan(self, fact: Fact) -> None:
        """A place scene seen through attention, in the areas design (`role_scan`, experiment 21).

        Two fixations with a blank between them, as in the order design, but what is fixated enters the area
        of its region: the left region the source's, the right one the target's. Attention chooses where to
        look (from the left with `scan_origin`), and a fixation leaves a faint view of the other region
        (attention's gains). With `concept_area` the identity pathway sees the object fixated.
        """
        c, w, system, attention = self.config, self.world, self.system, self.attention
        senses = [w.senses.sample(k, 0).pattern for k in (fact.source, fact.target)]
        scene = np.array([normalize(w.areas[w.area(role)] @ p) for role, p in zip((SOURCE, TARGET), senses)])
        attention.reset()
        for look in range(2):
            attention._notice(system, scene)
            focus = attention.choose()
            if look == 0:
                self.first_looks.append(focus)
            pattern, _ = attention.view(scene)
            stimuli = [Stimulus(pattern, c.role_strength, area=w.area(focus))]
            if w.invariant is not None:
                stimuli.append(Stimulus(normalize(w.invariant @ senses[focus]), c.role_strength, concept=True))
            system.mesh.presentation_over()  # a new fixation is a new presentation
            system.run(c.fixation_steps, stimuli)
            attention._after(system, focus)
            if look == 0:
                system.run(c.role_blank, learn=True)

    def labels(self) -> list[tuple[int, int] | None]:
        """Each group of units read as (object, area), by its best match among the prototypes."""
        w = self.world
        areas = list(range(len(w.areas))) + ([CONCEPT] if w.invariant is not None else [])
        keys = [(k, a) for a in areas for k in range(self.config.objects)]
        prototypes = np.array([w.prototype(k, a) for k, a in keys])
        out = []
        for g in range(len(self.system.mesh.groups)):
            match = prototypes @ self.system.mesh.group_pattern(g)
            out.append(keys[int(match.argmax())] if match.max() >= 0.5 else None)
        return out

    def ask(self, cue: int, role: int, cue_steps: int, free_steps: int, gap: int,
            also: tuple[tuple[int, int], ...] = ()) -> list[tuple[int, int]]:
        """Show an object alone as a cue, in the area of its role, then let the stream run.

        `also` adds more objects to the cue, as (object, role), shown at the same time. Returns the objects
        that came up, as (object, area), in the order they first joined a state, without the cued objects.
        Nothing is learned.
        """
        system, w = self.system, self.world
        unit_label = self.unit_labels()
        start = len(system.recorder.states)
        cues = [(cue, role), *also]
        stimuli = [s for k, r in cues for s in w.stimuli(k, w.area(r), alone=len(cues) == 1)]
        system.mesh.presentation_over()
        system.mesh.recalling = True
        system.run(cue_steps, stimuli, learn=False)
        system.run(free_steps, learn=False)
        system.mesh.recalling = False
        states = [s.units for s in system.recorder.states[start:]]
        if system.workspace.ignited:
            states.append(system.workspace.units)
        cued = {k for k, _ in cues}
        came = [label for label in self.read(states, unit_label) if label[0] not in cued]
        system.run(gap, learn=False)
        return came

    def plan(self, start: int, goal: int | None, cue_steps: int, free_steps: int, gap: int,
             trust: float = 1.0) -> list[list[tuple[int, int]]]:
        """Think from a place toward a goal: the start is shown as a source for a moment, then the stream runs.

        The goal is held as trust (§3): the inhibitory weight of its copy in the target's area and of its
        concept is `trust` while the stream runs (1: not held). Returns, for each state after the cue, the
        objects it holds, as (object, area). Nothing is learned.
        """
        system, w = self.system, self.world
        unit_label = self.unit_labels()
        held = []
        if goal is not None and trust != 1.0:
            for u, label in unit_label.items():
                if label is not None and label[0] == goal and label[1] in (w.area(TARGET), CONCEPT):
                    held.append(u)
            system.inhibition.set_weight(np.array(held, dtype=int), trust)
        start_state = len(system.recorder.states)
        system.mesh.presentation_over()
        system.mesh.recalling = True
        system.run(cue_steps, w.stimuli(start, w.area(SOURCE)), learn=False)
        system.run(free_steps, learn=False)
        system.mesh.recalling = False
        states = [s.units for s in system.recorder.states[start_state:]]
        if system.workspace.ignited:
            states.append(system.workspace.units)
        if held:
            system.inhibition.set_weight(np.array(held, dtype=int), 1.0)
        system.run(gap, learn=False)
        out = []
        for units in states:
            labels = []
            for u in units:
                label = unit_label.get(int(u))
                if label is not None and label not in labels:
                    labels.append(label)
            out.append(labels)
        return out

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
