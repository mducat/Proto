"""Deliberation: draft a plan, let the goals vote on it, and try again if it is rejected (essay §4).

A plan is the sequence of states that a query unrolls with learning off. A rejected plan loses
trust through the inhibitory weights (§3), and units outside it gain trust, without anything
knowing which alternative is better.

Two parts are placeholders. Nothing inside the system re-presents the query, so this loop does.
And the rule for changing weights is written by hand here rather than learned.
"""

from dataclasses import dataclass

import numpy as np

from ..core.system import CognitiveSystem, Stimulus

CUE_STEPS = 30
SETTLE_STEPS = 1000


@dataclass(frozen=True)
class Attempt:
    states: tuple[tuple[int, ...], ...]
    support: float  # the vote on the best voice of each goal during the plan
    last_support: float = 0.0  # the vote on the voices at the end of the plan's last new state
    peaks: tuple[float, ...] = ()  # each goal's best voice during the plan
    state_votes: tuple[float, ...] = ()  # the vote on the voices at the end of each state


@dataclass(frozen=True)
class Deliberation:
    attempts: tuple[Attempt, ...]
    outcome: str  # "accepted", "stuck" (no plan left to reject), or "undecided" (out of attempts)


def draft_plan(system: CognitiveSystem, query: np.ndarray, strength: float = 0.8) -> Attempt:
    """Let the system settle, cue it with the query, and record what unrolls and how goals vote."""
    recalling = system.mesh.recalling
    system.mesh.recalling = False  # so that an ongoing stream of states dies out
    system.run(SETTLE_STEPS, learn=False)
    system.mesh.recalling = True
    system.recorder.states.clear()
    system.history.clear()
    system.goals.reset_peaks()
    system.run(CUE_STEPS, [Stimulus(query, strength)], learn=False)
    unroll(system)
    system.mesh.recalling = recalling
    recorded = [s for s in system.recorder.states if s.units]
    states = tuple(s.units for s in recorded)
    priorities = system.goals.priorities
    start = system.history[0].t
    votes = tuple(float(priorities @ system.history[max(s.offset - 1 - start, 0)].voices) for s in recorded)
    last_support = votes[last_new_state(states)] if recorded else 0.0
    peaks = tuple(float(p) for p in system.goals.peaks)
    return Attempt(states, system.goals.support(), last_support, peaks, votes)


def last_new_state(states: tuple[tuple[int, ...], ...]) -> int:
    """The index of the last state with a unit not seen before: where a plan stops advancing."""
    seen: set[int] = set()
    last = 0
    for index, units in enumerate(states):
        if set(units) - seen:
            last = index
        seen |= set(units)
    return last


def reached_verdict(system: CognitiveSystem) -> bool:
    """A state just ended: have the goals accepted the plan so far, or voted against this state?

    What a plan would do after reaching its goal, or after a state already voted against, says
    nothing about the plan, so it isn't thought through or counted.
    """
    goals = system.goals
    if goals.voices.size == 0:
        return False
    config = system.config
    return goals.support() >= config.goal_accept or float(goals.priorities @ goals.voices) <= -config.plan_veto


def unroll(system: CognitiveSystem) -> None:
    """Let a plan run. Its past states are inhibited until it ends, so it doesn't go back on itself."""
    config = system.config
    amount = config.return_inhibition
    states = system.recorder.states
    seen = len(states)
    # The first state is where the query starts, such as the place the agent stands on. It says
    # where the plan begins, not what it proposes, so with this rule goals start listening after it.
    start_heard = config.plan_judges_start
    if not start_heard and seen:  # it already ended during the cue
        system.goals.silence()
        start_heard = True
    quiet = 0
    for _ in range(config.plan_steps):
        system.step(learn=False)
        if len(states) > seen:
            seen = len(states)
            system.inhibition.add_weight(np.array(states[-1].units), amount)
            if not start_heard:
                system.goals.silence()
                start_heard = True
            elif config.plan_stops_at_verdict and reached_verdict(system):
                break
        quiet = 0 if system.workspace.ignited else quiet + 1
        if quiet >= system.config.plan_quiet_steps:
            break
    for state in states:
        system.inhibition.add_weight(np.array(state.units), -amount)


def blamed_states(system: CognitiveSystem, states: tuple[tuple[int, ...], ...]) -> tuple[tuple[int, ...], ...]:
    """Which states of a rejected plan lose trust, by `plan_blame`.

    "all": every state after the query. "last": only the last new state, so that repeated rejection
    backs up along a plan. "branch": the states after the last place where another path was open.
    """
    if len(states) < 2 or system.config.plan_blame == "all":
        return states[1:]
    last = last_new_state(states)
    if system.config.plan_blame == "last":
        return states[last:last + 1] if last > 0 else ()
    successors = system.mesh.successors
    for index in range(last - 1, -1, -1):
        known = set(np.flatnonzero(successors[list(states[index])].sum(axis=0) > 0).tolist())
        walked = set(states[index]) | set(states[index + 1]) | (set(states[index - 1]) if index else set())
        if known - walked:
            return states[index + 1 : last + 1]
    return states[1 : last + 1]


def reject_plan(system: CognitiveSystem, attempt: Attempt) -> bool:
    """Move trust away from part of a plan. Return False if it has nothing to blame."""
    blamed = blamed_states(system, attempt.states)
    if not blamed:
        return False
    query_units = np.array(attempt.states[0])
    plan_units = np.setdiff1d(np.concatenate(blamed), query_units)
    others = np.setdiff1d(np.arange(system.mesh.n_units), np.union1d(query_units, plan_units))
    system.inhibition.scale_weight(others, system.config.plan_trust)
    system.inhibition.add_weight(plan_units, system.config.plan_distrust)
    return True


def deliberate(system: CognitiveSystem, query: np.ndarray, max_attempts: int | None = None) -> Deliberation:
    """Draft plans until the goals accept one. With no goals, the first plan stands."""
    config = system.config
    attempts = []
    for _ in range(max_attempts or config.plan_attempts):
        attempt = draft_plan(system, query)
        attempts.append(attempt)
        vote = attempt.last_support if config.plan_evaluation == "last" else attempt.support
        if system.goals.voices.size == 0 or vote >= config.goal_accept:
            return Deliberation(tuple(attempts), "accepted")
        if not reject_plan(system, attempt):
            return Deliberation(tuple(attempts), "stuck")
    return Deliberation(tuple(attempts), "undecided")
