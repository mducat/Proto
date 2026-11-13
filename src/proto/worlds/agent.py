"""An agent: a cognitive system living in a world, with needs that give its goals their priority.

Needs are the source of goals here: a goal for each resource, weighted by how much it is needed.
Acting is a placeholder rule: walk along the plan that the goals accepted.
"""

import copy
from dataclasses import dataclass, replace

import numpy as np

from ..config import Config
from ..goals.deliberation import Deliberation, deliberate
from ..goals.units import GoalUnits
from ..core.system import CognitiveSystem, Stimulus
from .places import PlaceWorld

RESOURCES = ("food", "water")
PLACE_STEPS = 100
ARRIVE_STEPS = 30  # how long a resource's place is seen alone before the resource is noticed
TRAVEL_STEPS = 200  # steps with no input between two places, so that one state ends before the next
PERCEIVE_STRENGTH = 1.5
DECIDE_AT = 0.6  # the need at which the agent stops wandering and deliberates
DANGER_HARM = 0.3  # added to every need on entering a dangerous place


def world_config() -> Config:
    """Parameters for a map walked both ways, found by probing on seeds 0 to 11.

    A place can have several successors with very unequal learned shares, and walking back along
    a path creates reciprocal links, so a plan needs inhibition of return and rare successors
    need to keep more of the drive than in a trained chain.
    """
    return replace(
        Config(),
        goal_accept=0.4,  # a resource bound to a place gives a voice of about 0.7
        successor_window=400,  # longer than a state plus the travel between places
        return_inhibition=5.0,
        plan_trust=1.0,
        plan_blame="branch",  # the best of the rules compared in experiment 09
        plan_quiet_steps=200,  # thinking takes time, so a plan that has ended stops costing any
        successor_share_power=0.25,
    )


def large_world_config() -> Config:
    """`world_config` with the rules added for experiment 10's larger, changing world."""
    return replace(
        world_config(),
        plan_steps=3000,  # a plan here can cross most of the world
        plan_stops_at_verdict=True,
        plan_judges_start=False,  # or an agent standing on danger votes against every plan at once
        rethink_moves=10,
        link_decay=2e-6,  # a place at the end of a branch is visited rarely, so links must last between visits
    )


@dataclass(frozen=True)
class Decision:
    deliberation: Deliberation
    plan: tuple[int, ...]  # the walk the accepted plan describes, starting after the current place
    target: str  # the resource most needed when deciding


class Agent:
    def __init__(self, config: Config, world: PlaceWorld, seed: int, has_goals: bool = True):
        self.config = config
        self.world = world
        self.system = CognitiveSystem(config, seed=seed)
        self.system.mesh.recalling = False  # only deliberation lets successor links drive activity
        self.rng = self.system.rng
        self.place = world.places[0]
        self.needs = {resource: 0.0 for resource in RESOURCES}
        self.need_rate = 0.0  # rise of every need per step
        self.alive = True
        self.danger_aversion = 1.0  # how strongly the danger goal votes against a plan
        self.dangers_entered = 0
        self.learns_from_failure = True  # a plan's surprises erase what it wrongly relied on
        self.failed_plans = 0  # plans walked that were cut short or didn't end at the target
        self._last_tick = 0

        known = RESOURCES + (("danger",) if "danger" in world.resources.values() else ())
        count = len(world.places) + len(known)
        basis, _ = np.linalg.qr(np.random.default_rng(1000 + seed).normal(size=(config.dim, count)))
        self.place_patterns = {place: basis[:, i] for i, place in enumerate(world.places)}
        self.resource_patterns = {r: basis[:, len(world.places) + i] for i, r in enumerate(known)}
        self.names = [str(place) for place in world.places] + list(known)
        for pattern in basis.T:
            self.system.mesh.imprint(pattern)
        if has_goals:
            for resource in known:
                self.system.goals.add(self.resource_patterns[resource], 0.0)

    def reconfigured(self, config: Config, has_goals: bool = True) -> "Agent":
        """A copy of this agent with other rules for thinking, on the map it has already built.

        Exploring never deliberates and goals only observe, so the map doesn't depend on rules for
        plans or on having goals. A parameter that shapes learning must not be changed this way.
        """
        agent = copy.deepcopy(self)
        system = agent.system
        agent.config = system.config = config
        system.mesh.config = system.inhibition.config = system.workspace.config = config
        system.recorder.config = system.goals.config = config
        if not has_goals:
            system.goals = GoalUnits(config)
        return agent

    def state_label(self, units: tuple[int, ...]) -> str:
        concepts = {u // self.config.replication for u in units}
        return "+".join(sorted(self.names[c] for c in concepts))

    def tick(self) -> None:
        """Needs rise with the time that has passed, thinking included. A full need is fatal."""
        elapsed = self.system.t - self._last_tick
        self._last_tick = self.system.t
        for resource in RESOURCES:
            self.needs[resource] = min(1.0, self.needs[resource] + self.need_rate * elapsed)
        if max(self.needs.values()) >= 1.0 and self.need_rate > 0:
            self.alive = False

    def perceive(self) -> None:
        """Spend time at the current place, with learning on. A resource there is noticed after a moment."""
        here = Stimulus(self.place_patterns[self.place], PERCEIVE_STRENGTH)
        resource = self.world.resources.get(self.place)
        if resource is None:
            self.system.run(PLACE_STEPS, [here])
        else:
            self.system.run(ARRIVE_STEPS, [here])
            found = Stimulus(self.resource_patterns[resource], PERCEIVE_STRENGTH)
            self.system.run(PLACE_STEPS - ARRIVE_STEPS, [here, found])
        self.system.history.clear()

    def move_to(self, place: int) -> bool:
        """Walk to a place if a path leads there, and take in what is there."""
        if place not in self.world.neighbours(self.place):
            return False
        self.system.run(TRAVEL_STEPS)
        self.world.enter(self.place, place)
        self.place = place
        self.perceive()
        self.tick()
        resource = self.world.resources.get(place)
        if resource == "danger":
            self.dangers_entered += 1
            if self.need_rate > 0:  # no harm while needs are off, as during exploration
                for need in RESOURCES:
                    self.needs[need] = min(1.0, self.needs[need] + DANGER_HARM)
                self.alive = self.alive and max(self.needs.values()) < 1.0
        elif resource is not None and self.alive:
            self.needs[resource] = 0.0
        return True

    def units_of(self, place: int) -> np.ndarray:
        n = self.config.replication
        index = self.world.places.index(place)
        return np.arange(index * n, (index + 1) * n)

    def forget_path(self, first: int, second: int) -> None:
        """A planned step turned out to be impossible, so the map loses it in both directions."""
        mesh = self.system.mesh
        mesh.forget_successors(self.units_of(first), self.units_of(second))
        mesh.forget_successors(self.units_of(second), self.units_of(first))

    def forget_resource(self, place: int, resource: str) -> None:
        """A plan expected a resource that isn't here, so the place loses its link to it."""
        n = self.config.replication
        index = len(self.world.places) + list(self.resource_patterns).index(resource)
        units = np.arange(index * n, (index + 1) * n)
        links = self.system.mesh.links
        links[np.ix_(self.units_of(place), units)] = 0.0
        links[np.ix_(units, self.units_of(place))] = 0.0

    def wander(self) -> None:
        self.move_to(int(self.rng.choice(self.world.neighbours(self.place))))

    def explore(self, moves: int) -> None:
        """Wander at random, which is how the agent builds its map."""
        self.perceive()
        for _ in range(moves):
            self.wander()

    def decide(self) -> Decision:
        """Deliberate from here, with goal priorities set by current needs, and return the plan."""
        goals = self.system.goals
        if goals.voices.size:
            # Relative to the strongest need, or a plan's support would depend on how long the
            # agent has waited, and a plan that serves a need just past DECIDE_AT could fail the vote.
            needs = np.array([self.needs[resource] for resource in RESOURCES])
            goals.priorities[: needs.size] = needs / max(needs.max(), 1e-9)
            goals.priorities[needs.size :] = -self.danger_aversion
        all_units = np.arange(self.system.mesh.n_units)
        result = deliberate(self.system, self.place_patterns[self.place])
        self.system.inhibition.set_weight(all_units, 1.0)
        self.system.history.clear()
        self.system.recorder.states.clear()  # what comes next follows the world, not the last thought
        self.tick()
        plan = self.plan_places(result.attempts[-1].states) if result.outcome == "accepted" else ()
        return Decision(result, plan, max(RESOURCES, key=lambda resource: self.needs[resource]))

    def plan_places(self, states: tuple[tuple[int, ...], ...]) -> tuple[int, ...]:
        """The walk a plan describes after the current place. It may turn back at a dead end."""
        n_places = len(self.world.places)
        walk = [self.place]
        for units in states:
            for concept in sorted({u // self.config.replication for u in units}):
                if concept < n_places and self.world.places[concept] != walk[-1]:
                    walk.append(self.world.places[concept])
        return tuple(walk[1:])

    def follow(self, plan: tuple[int, ...], target: str | None = None) -> int:
        """Walk along a plan until it ends, a path is missing, or the target is reached.

        With no target, any resource ends the walk. Return the moves.
        """
        moves = 0
        for place in plan:
            if not self.alive:
                return moves
            here = self.place
            if not self.move_to(place):
                if self.learns_from_failure:
                    self.forget_path(here, place)
                break
            moves += 1
            resource = self.world.resources.get(place)
            if resource is not None and target in (None, resource):
                return moves
            if target is not None and self.learns_from_failure:
                self.forget_resource(place, target)
        if plan:
            self.failed_plans += 1
        return moves

    def live(self, steps: int, need_rate: float, deliberates: bool = True) -> int:
        """Live for a number of steps, or until a need is fatal. Return the steps lived."""
        self.need_rate = need_rate
        self.tick()
        start = self.system.t
        patience = 0
        while self.alive and self.system.t - start < steps:
            moved = 0
            if patience > 0:
                patience -= 1
            elif deliberates and max(self.needs.values()) >= DECIDE_AT:
                decision = self.decide()
                moved = self.follow(decision.plan, decision.target)
                patience = 0 if moved else self.config.rethink_moves
            if self.alive and not moved:
                self.wander()
        return self.system.t - start
