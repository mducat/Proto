"""An agent in a world of places whose mind is a spiking core (experiments L11 on).

Each place is an assembly, and so is each kind of resource. Walking shows the new place for a while,
with its resource if it has one, so successor links learned by STDP come to follow the paths walked,
and a resource's assembly is associated with its place's (L07). A goal unit reads each resource's
assembly (L10). Deciding cues the current place, lets a plan unroll along learned links, and lets the
goals vote, with the hand-written loop of L10. Following a plan walks the places it reached, as long
as each is a neighbour of the last.

Each agent is its own network, since agents walk different paths and replicas share their inputs.
"""

from dataclasses import dataclass, replace

import numpy as np

from ..worlds.places import PlaceWorld
from .circuit import describe
from .config import LIFConfig
from .core import LIFCore, Stimulus

STRENGTH = 25.0
SHOW = 100.0  # ms a place is shown when the agent arrives
REST = 1500.0  # ms before each plan, for adaptation to fade (L07)
UNROLL = 2500.0  # ms a plan may run after its cue
CUE = 30.0
FULL_VOICE = 30.0  # Hz
ACCEPT = 0.8
ATTEMPTS = 6
DANGER_HARM = 0.3  # added to every need on entering a dangerous place (experiment 10)
SUPPRESSED, PROTECTED = 6.0, 0.5  # inhibitory weights after a rejected plan (L10: 3 and 0)


@dataclass(frozen=True)
class Decision:
    accepted: bool
    plans: tuple[tuple[int, ...], ...]  # the places of each plan unrolled, in order
    route: tuple[int, ...]  # the walkable part of the accepted plan, from the start
    target: str | None = None  # the resource the accepted plan was read back from


class LIFAgent:
    def __init__(self, config: LIFConfig, world: PlaceWorld, seed: int, has_goals: bool = True,
                 pause: float = 50.0, gated_links: bool = False, stops_at_verdict: bool = False,
                 cue: float = CUE, after_verdict: float = 300.0, reads_map: bool = False,
                 feels_needs: bool = False, initiation: str = "hand", weighting: str = "hand",
                 lesions: tuple[str, ...] = ()):
        """`feels_needs` gives each need a population and adds the gate (L16); with `initiation` "gate" the
        agent deliberates when the gate fires, and with "hand" when a need reaches DECIDE_AT. With
        `weighting` "network" the needs excite the goal units of their resources (L17) and the vote counts
        every goal for a need equally; with "hand" it multiplies each voice by the need's priority, and with
        "equal" (a control) it counts every goal for a need equally with no input from the needs. `lesions`
        removes projections from the network (`Circuit.without`)."""
        for name, value in (("initiation", initiation), ("weighting", weighting)):
            if value not in (("hand", "gate") if name == "initiation" else ("hand", "network", "equal")):
                raise ValueError(f"unknown {name} {value!r}")
            if value in ("gate", "network") and not feels_needs:
                raise ValueError(f"{name} {value!r} needs feels_needs")
        self.world = world
        self.feels_needs, self.initiation, self.weighting = feels_needs, initiation, weighting
        self.cue, self.after_verdict = cue, after_verdict  # longer in the larger world (L14)
        self.danger_aversion, self.dangers_entered, self.forgotten = 0.0, 0, 0
        # L11 to L13 read routes against the true paths, which an agent shouldn't know once the world
        # can change. With `reads_map`, a step is possible if the agent has learned a link for it (L14).
        self.reads_map, self._map = reads_map, {}
        self.resources = sorted(set(world.resources.values()))
        self.need_names = [r for r in self.resources if r != "danger"]
        self.n_places = max(world.places) + 1
        concepts = self.n_places + len(self.resources)
        goals = tuple(self.n_places + k for k in range(len(self.resources))) if has_goals else ()
        groups = (0,) * self.n_places + (1,) * len(self.resources)  # places and resources are separate areas
        goal_needs = tuple(self.need_names.index(r) if r in self.need_names else -1 for r in self.resources)
        config = replace(config, concepts=concepts, goals=goals, association_groups=groups,
                         needs=len(self.need_names) if feels_needs else 0,
                         goal_needs=goal_needs if weighting == "network" and has_goals else ())
        self.core = LIFCore(config, seed, circuit=describe(config).without(*lesions) if lesions else None)
        # With `gated_links`, links transmit only while a plan unrolls (`set_link_gain`), a hand switch like
        # the rate model's `Mesh.recalling`. It was meant to stop activity replaying the map without end,
        # but on 20 agents it did worse than links that always transmit (L11): without their input the
        # next place displaces the last more slowly, and a resource binds to the place before its own.
        self.gated_links = gated_links
        self.stops_at_verdict = stops_at_verdict  # off in L11, on in L12
        self.core.set_link_gain(0.0 if gated_links else 1.0)
        self.rng = np.random.default_rng(seed)
        self.pause = pause
        self.place = world.places[0]

    def resource_concept(self, resource: str) -> int:
        return self.n_places + self.resources.index(resource)

    def show(self, place: int) -> None:
        stimuli = [Stimulus(place, STRENGTH)]
        if place in self.world.resources:
            stimuli.append(Stimulus(self.resource_concept(self.world.resources[place]), STRENGTH))
        self.core.run(SHOW, tuple(stimuli))
        self.core.run(self.pause)

    def explore(self, moves: int) -> None:
        """Wander at random with learning on."""
        self.core.set_learning(True)
        self.show(self.place)
        for _ in range(moves):
            self.place = int(self.rng.choice(self.world.neighbours(self.place)))
            self.show(self.place)

    def order(self, start: float, end: float) -> list[tuple[int, float]]:
        """The places in the order they become the most active place, with the time each does. Resource
        assemblies are left out, since a bound resource can be more active than its place."""
        bins, rates = self.core.rates(start, end)
        rates = rates[:self.n_places]
        sequence: list[tuple[int, float]] = []
        for t, column in zip(bins, rates.T):
            if column.max() >= self.core.config.active_rate:
                k = int(column.argmax())
                if not sequence or sequence[-1][0] != k:
                    sequence.append((k, float(t)))
        return sequence

    def unroll(self, weights: np.ndarray | None = None) -> tuple[list[tuple[int, float]], np.ndarray, np.ndarray]:
        """Cue the current place and let a plan run. Returns the places in order with their times, the
        bin times, and each goal's voice in each bin (0 to 1).

        With `weights`, the plan stops 300 ms after its support reaches the threshold (the reading of an
        accepted plan goes that far), as the rate model's `plan_stops_at_verdict` does; any plan stops
        once no place has been active for 300 ms. Thinking costs time that needs keep rising through."""
        self.core.run(REST)
        start = self.core.t
        self.core.set_link_gain(1.0)
        self.core.run(self.cue, (Stimulus(self.place, STRENGTH),))
        verdict = None
        if not self.stops_at_verdict:
            self.core.run(UNROLL)
        while self.stops_at_verdict and self.core.t - start < self.cue + UNROLL:
            self.core.run(100)
            if verdict is None and weights is not None and self.core.config.goals:
                _, trace = self.core.voice_trace(start, self.core.t)
                if (np.minimum(1.0, trace.max(axis=1) / FULL_VOICE) @ weights) >= ACCEPT:
                    verdict = self.core.t
            if verdict is not None and self.core.t - verdict >= self.after_verdict:
                break
            _, recent = self.core.rates(self.core.t - 300, self.core.t)
            if self.core.t - start > 400 and recent[:self.n_places].max() < self.core.config.active_rate:
                break
        self.core.set_link_gain(0.0 if self.gated_links else 1.0)
        sequence = self.order(start, self.core.t)
        if not self.core.config.goals:
            return sequence, np.zeros(0), np.zeros((len(self.resources), 0))
        bins, trace = self.core.voice_trace(start, self.core.t)
        return sequence, bins, np.minimum(1.0, trace / FULL_VOICE)

    def steps_from(self, place: int) -> set[int] | list[int]:
        """Where a plan may go from a place: the learned map with `reads_map`, otherwise the true paths."""
        return self._map[place] if self.reads_map else self.world.neighbours(place)

    def route(self, plan: tuple[int, ...]) -> tuple[int, ...]:
        """The places of a plan walked forward: each state that is a neighbour of the last place is the
        next move, and other states are passed over. Used to blame a rejected plan."""
        route = [self.place]
        for place in plan:
            if place != route[-1] and place in self.steps_from(route[-1]):
                route.append(place)
        return tuple(route)

    def route_to_goal(self, plan: tuple[int, ...]) -> tuple[int, ...]:
        """The way an accepted plan reached its goal, read backward from the place held when the goal
        spoke: each earlier state that neighbours the last place found is the step before it. At a
        branch the successors take turns for a while (`0 1 4 1 4 5 6`) before one wins, so reading
        forward would often follow the arm that lost. Returns the start alone if no way back is found.
        Like the rate model's `Agent.follow`, this reading is written by hand."""
        if not plan:
            return (self.place,)
        back = [plan[-1]]
        for place in reversed(plan[:-1]):
            if back[-1] == self.place:
                break
            if place not in back and back[-1] in self.steps_from(place):
                back.append(place)
        if back[-1] != self.place and back[-1] in self.steps_from(self.place):
            back.append(self.place)
        return tuple(reversed(back)) if back[-1] == self.place else (self.place,)

    def successors(self, place: int) -> set[int]:
        """Places this one has a learned link to, at least half the strongest possible."""
        half = self.core.config.link_max / 2
        return {k for k in range(self.n_places) if k != place and self.core.link_strength(place, k) >= half}

    def bound_places(self, resource: str) -> list[int]:
        """Places the agent associates with a resource, at least half as strongly as the place it
        associates with it most, strongest first."""
        concept = self.resource_concept(resource)
        strengths = np.array([self.core.association(k, concept) for k in range(self.n_places)])
        if strengths.max() <= 0:
            return []
        return [int(k) for k in np.argsort(-strengths) if strengths[k] >= strengths.max() / 2]

    def blamed(self, route: tuple[int, ...]) -> set[int]:
        """The places of a rejected plan to suppress: those after its last open branch, a place with a
        learned successor other than the one the plan took and the one it came from (the rate model's
        branch blame, experiment 09). Blaming every place would suppress the corridor every plan needs."""
        last = 0
        for i in range(1, len(route) - 1):
            if self.successors(route[i]) - {route[i - 1], route[i + 1]}:
                last = i
        return set(route[last + 1:])

    @staticmethod
    def judged_window(sequence: list[tuple[int, float]], bins: np.ndarray, evaluation: str) -> np.ndarray:
        """Which bins of a plan its goals are judged on: all of them ("peak"), or those from the plan's
        last new state on ("last", experiment 09's rule, where the plan stops advancing)."""
        if evaluation == "peak":
            return np.ones(len(bins), dtype=bool)
        if evaluation != "last":
            raise ValueError(f"unknown evaluation {evaluation!r}")
        return bins >= sequence[-1][1] if sequence else np.zeros(len(bins), dtype=bool)

    def blamed_by(self, route: tuple[int, ...], blame: str) -> set[int]:
        """The places of a rejected plan to suppress: those after its last open branch ("branch"), every
        place ("all"), or only the last ("last", so repeated rejection backs up along the plan)."""
        if blame == "branch":
            chosen = self.blamed(route)
        elif blame == "all":
            chosen = set(route)
        elif blame == "last":
            chosen = {route[-1]}
        else:
            raise ValueError(f"unknown blame {blame!r}")
        return chosen - {self.place}

    def decide(self, priorities: dict[str, float], listen: bool = True, blame: str = "branch",
               evaluation: str = "peak", attempts: int = ATTEMPTS) -> Decision:
        """Unroll plans and let the goals vote, for at most `attempts` plans (the loop of L10).

        Controls: with `listen` False the goals are ignored and the first plan stands. `blame` and
        `evaluation` are the rules compared in L13 (`blamed_by`, `judged_window`). A plan judged on its
        last state can't stop at its verdict, since a later state may be the one that counts."""
        self.core.set_learning(False)
        if self.reads_map:
            self._map = {place: self.successors(place) for place in self.world.places}
        weights = np.array([priorities.get(r, 0.0) for r in self.resources])
        if self.weighting != "hand":  # with "network" the needs already speak through the goal units (L17)
            weights = np.array([1.0 if r in self.need_names else weights[k] for k, r in enumerate(self.resources)])
        plans: list[tuple[int, ...]] = []
        accepted, route, target = False, (self.place,), None
        for _ in range(attempts):
            sequence, bins, trace = self.unroll(weights if listen and evaluation == "peak" else None)
            places = tuple(k for k, _ in sequence)
            plans.append(places)
            if not self.core.config.goals or not listen:  # no goals: the first plan stands, read forward
                accepted, route = True, self.route(places)
                break
            judged = self.judged_window(sequence, bins, evaluation)
            if (weights < 0).any() and len(sequence) > 1:  # where a plan starts isn't what it proposes (e10)
                judged &= bins >= sequence[1][1]
            if (weights < 0).any() and self.stops_at_verdict:  # what comes after the verdict can't undo it (e10)
                crossed = np.flatnonzero(weights @ np.maximum.accumulate(trace * judged, axis=1) >= ACCEPT)
                if crossed.size:
                    judged &= bins <= bins[crossed[0]]
            voices = trace[:, judged].max(axis=1) if judged.any() else np.zeros(len(self.resources))
            support = voices @ weights
            if support >= ACCEPT:
                # The plan up to 300 ms after its goal spoke loudest, read back from the last place in it
                # that the agent associates with what the goal wants. A goal can speak a step early, since
                # a place held while the next one comes on is associated a little with what is found there
                # (L07), so the reading goes a little past, and anchors on the strong association.
                goal = int(np.argmax(voices * weights))
                target = self.resources[goal]
                spoke = float(bins[judged][int(np.argmax(trace[goal][judged]))])
                accepted = True
                prefix = [k for k, t in sequence if t <= spoke + self.after_verdict]
                anchor = None
                for place in self.bound_places(self.resources[goal]):  # the most strongly bound first
                    anchor = max((i for i, k in enumerate(prefix) if k == place), default=None)
                    if anchor is not None:
                        break
                if anchor is not None:
                    route = self.route_to_goal(tuple(prefix[:anchor + 1]))
                break
            walked = self.route(places)
            blamed = self.blamed_by(walked, blame)
            for k in range(self.n_places):
                if k != self.place:
                    self.core.set_inhibitory_weight(k, SUPPRESSED if k in blamed else PROTECTED)
        for k in range(self.core.config.concepts):
            self.core.set_inhibitory_weight(k, 1.0)
        # Walking stops where the agent finds what it needs, as the rate model's `Agent.follow` does.
        wanted = {r for r, w in priorities.items() if w > 0}
        found = next((i for i, place in enumerate(route) if self.world.resources.get(place) in wanted), None)
        if found is not None:
            route = route[:found + 1]
        return Decision(accepted, tuple(plans), route, target)

    def reaches(self, decision: Decision, resource: str) -> bool:
        """Whether walking the accepted plan gets to a place with the resource."""
        return decision.accepted and self.world.resources.get(decision.route[-1]) == resource

    # A life with needs (experiment L12), as the rate model's `Agent.live`.

    DECIDE_AT = 0.6  # the need at which the agent stops wandering and decides
    RETHINK_MOVES = 5  # moves of wandering after a decision that led nowhere

    def forget_path(self, first: int, second: int) -> None:
        """A path found missing is unlearned, both ways (the rate model's `forget_successors`)."""
        self.core.scale_link(first, second, 0.0)
        self.core.scale_link(second, first, 0.0)

    def forget_resource(self, place: int, resource: str) -> None:
        """A resource found missing is no longer associated with the place."""
        self.core.scale_association(place, self.resource_concept(resource), 0.0)

    def follow(self, decision: Decision, learns: bool = True) -> int:
        """Walk an accepted route until it ends or a path turns out to be missing, forgetting what
        failed if `learns`. Returns the moves made. Needs and danger apply on the way when alive."""
        moves = 0
        for place in decision.route[1:]:
            if not self.alive:
                return moves
            if place not in self.world.neighbours(self.place):
                if learns:
                    self.forget_path(self.place, place)
                    self.forgotten += 1
                return moves
            self.move(place)
            moves += 1
        if learns and self.alive and moves and decision.target and self.world.resources.get(self.place) != decision.target:
            self.forget_resource(self.place, decision.target)
            self.forgotten += 1
        return moves

    def priorities(self) -> dict[str, float]:
        """Each need relative to the strongest, and the danger voted against."""
        strongest = max(self.needs.values())
        out = {r: n / strongest for r, n in self.needs.items()}
        if self.danger_aversion and "danger" in self.resources:
            out["danger"] = -self.danger_aversion
        return out

    def snapshot(self) -> None:
        """Keep the agent as it is, network included, so that several lives can start from it."""
        self.core.network.store("snapshot")
        self._kept = (self.place, self.rng.bit_generator.state, self.core.drive.copy())

    def rollback(self) -> None:
        self.core.network.restore("snapshot", restore_random_state=True)
        self.place, state, self.core.drive = self._kept[0], self._kept[1], self._kept[2].copy()
        self.rng.bit_generator.state = state

    def tick(self) -> None:
        """Raise every need by the time since the last tick; a need at 1 is fatal."""
        now = self.core.t
        for resource in self.needs:
            self.needs[resource] = min(1.0, self.needs[resource] + self.need_rate * (now - self.last_tick))
        self.last_tick = now
        if max(self.needs.values()) >= 1.0:
            self.alive = False
        self.feel()

    def feel(self) -> None:
        """Pass the needs to their populations, if the agent has them."""
        if self.feels_needs:
            self.core.set_needs([self.needs[r] for r in self.need_names])

    def wants_to_think(self) -> bool:
        """Whether to deliberate now: the gate fired during the last move (L16), or a need is past DECIDE_AT."""
        if self.initiation == "gate":
            now = self.core.t
            return self.core.gate_rate(now - SHOW - self.pause, now) >= self.core.config.active_rate
        return max(self.needs.values()) >= self.DECIDE_AT

    def move(self, place: int) -> None:
        """Walk to a neighbouring place and perceive it; what it holds satisfies that need."""
        self.place = place
        self.show(place)
        self.tick()
        found = self.world.resources.get(place)
        if found == "danger":
            self.dangers_entered += 1
            self.needs = {r: min(1.0, n + DANGER_HARM) for r, n in self.needs.items()}
            self.alive = self.alive and max(self.needs.values()) < 1.0
        elif self.alive and found in self.needs:
            self.needs[found] = 0.0
        self.feel()

    def begin_needs(self) -> None:
        self.needs = {r: 0.0 for r in self.need_names}
        self.alive = True
        self.thought_at: list[dict[str, float]] = []  # the needs each time a deliberation began
        self.decided: list[Decision] = []  # and what it decided
        self.feel()

    def live(self, duration: float, fatal: float, mode: str = "deliberates", learns: bool = True,
             **rules) -> tuple[float, bool]:
        """Live for `duration` ms of simulated time, with needs fatal after `fatal` ms. Modes:
        "deliberates" (the vote), "first" (the first plan stands) and "wanders" (never decides).
        `rules` go to `decide`. Learning stays on. Returns the time lived and whether the agent survived."""
        self.begin_needs()
        self.need_rate = 1.0 / fatal
        start = self.core.t
        self.last_tick, patience = start, 0
        self.core.set_learning(True)
        while self.alive and self.core.t - start < duration:
            moved = False
            if patience > 0:
                patience -= 1
            elif mode != "wanders" and self.wants_to_think():
                self.thought_at.append(dict(self.needs))
                decision = self.decide(self.priorities(), listen=mode == "deliberates", **rules)
                self.decided.append(decision)
                self.core.set_learning(True)
                self.tick()
                moved = self.follow(decision, learns) > 0
                patience = 0 if moved else self.RETHINK_MOVES
            if self.alive and not moved:
                self.move(int(self.rng.choice(self.world.neighbours(self.place))))
        return min(self.core.t - start, duration), self.alive
