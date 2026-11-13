"""A system that learns facts and is asked about them: the designs, the presentations and the questions."""

import numpy as np

from ..config import Config
from ..core.mesh import normalize
from ..core.system import CognitiveSystem, Stimulus
from ..perception.attention import Attention
from .world import CONCEPT, RELATION, SOURCE, TARGET, Fact, RoleWorld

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
        hold = self.config.position_hold > 0 and role == SOURCE
        stimuli = [s for k, r in cues for s in w.stimuli(k, w.area(r), alone=len(cues) == 1)]
        system.mesh.presentation_over()
        system.mesh.recalling = True
        system.run(cue_steps, stimuli, learn=False)
        if hold:  # the cue is where one is: the position register holds it (experiment 23)
            self._hold(cue, unit_label)
        system.run(free_steps, learn=False)
        system.held = None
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
        if self.config.position_hold > 0:
            self._think_from(start, free_steps, unit_label)
        else:
            system.run(free_steps, learn=False)
        system.held = None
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

    def _hold(self, place: int, unit_label: dict) -> None:
        """The position register: a drive of `position_hold` on the source's copy of a place, nothing else."""
        system = self.system
        held = np.zeros(self.config.capacity)
        units = [u for u, label in unit_label.items() if label == (place, self.world.area(SOURCE))]
        held[units] = self.config.position_hold
        system.held = held

    def _think_from(self, start: int, steps: int, unit_label: dict) -> None:
        """Let the stream run with the position held: each state that ignites with a place in the target's area
        other than the one held moves the register there (with `position_update`): a place reached is now
        where one is."""
        system, w = self.system, self.world
        position = start
        self._hold(position, unit_label)
        for _ in range(steps):
            was = system.workspace.ignited
            system.step(learn=False)
            if not self.config.position_update or was or not system.workspace.ignited:
                continue
            reached = [label[0] for label in (unit_label.get(int(u)) for u in system.workspace.units)
                       if label is not None and label[1] == w.area(TARGET) and label[0] not in w.relations]
            if reached and reached[0] != position:
                position = reached[0]
                self._hold(position, unit_label)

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
