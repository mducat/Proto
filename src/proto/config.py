"""All tunable parameters of the model, in one place."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    # Mesh size. The mesh starts empty; capacity only bounds how far it can grow.
    capacity: int = 128
    dim: int = 64

    # Unit allocation (placeholder rule for essay §9.5, the open problem).
    novelty_threshold: float = 0.7  # below this similarity, a stimulus makes new units
    replication: int = 3  # copies made of each new pattern (§2: replicated by default)
    replica_noise: float = 0.05
    pattern_lr: float = 0.02  # how fast matching units drift toward a stimulus

    # Rate dynamics, in steps. One step can be read as roughly 1 ms.
    tau: float = 10.0
    tau_adaptation: float = 150.0
    gain: float = 12.0  # steepness of the activation function
    threshold: float = 0.5  # midpoint of the activation function
    noise: float = 0.05  # the mesh is "always buzzing" (§3)
    tuning_floor: float = 0.3  # similarity below this gives a unit no input
    adaptation_strength: float = 1.0  # must outweigh broadcast, or a state never ends
    arousal: float = 0.0  # tonic drive to every unit

    # Link strengths and Hebbian learning (§2: LTP analogue, amplitude only).
    link_gain: float = 0.45  # above inhibition, or a link can't carry activity at all
    replica_link: float = 1.0
    hebbian_lr: float = 1e-3
    link_decay: float = 1e-5
    link_depression: float = 1e-4  # weakening when one unit is active without the other
    gate_plasticity: bool = True  # False: links change at any time, not only when ignited

    # Successor links: directed, leading from one coherent state to the next.
    successor_gain: float = 2.0  # below 2 a branch can't be redirected, far above it steps merge
    successor_lr: float = 0.05  # added per unit pair each time one state follows another
    successor_window: int = 100  # steps after a state ends in which the next counts as following
    relative_successors: bool = True  # False: branches split a unit's drive between them
    successor_share_power: float = 1.0  # below 1, a rare successor keeps more of the drive

    # Inhibition (§3: subtractive control).
    inhibition: float = 0.25

    # Workspace (§5.1).
    active_threshold: float = 0.5  # a unit above this can join the coalition
    workspace_capacity: int = 9  # in units: three concepts at the default replication
    bind_by_links: bool = True  # False: only shared patterns count toward coherence
    join_link: float = 0.5  # mean link to the coalition that lets an active unit join it
    ignite_at: float = 0.85  # coherence needed to ignite
    release_at: float = 0.6  # coherence below which a state ends
    dwell: int = 5  # steps coherence must hold before ignition
    broadcast_gain: float = 0.9
    broadcast_tau: float = 100.0  # broadcast fatigues, or sustained input pins one state

    # Goal units (§4).
    goal_tau: float = 10.0  # steps for a voice to follow the held content
    goal_reads_state: bool = True  # False: goals receive nothing from the workspace
    goal_accept: float = 0.8  # support a plan needs from the goals' vote
    plan_distrust: float = 2.0  # added to the inhibitory weight of units in a rejected plan
    plan_trust: float = 0.0  # multiplies the inhibitory weight of units outside a rejected plan
    return_inhibition: float = 0.0  # added to the weight of a plan's past states while it unrolls
    plan_evaluation: str = "peak"  # "peak": best voice during the plan. "last": voice at its last new state
    plan_blame: str = "all"  # which states a rejected plan blames: "all", "last" or "branch"
    plan_attempts: int = 6
    plan_steps: int = 1500  # the most a single plan can unroll for
    plan_quiet_steps: int = 10_000  # a plan is over after this long with no state held
    plan_stops_at_verdict: bool = False  # a plan ends once accepted, or at a state the goals vote against
    plan_veto: float = 0.1  # how negative a state's vote must be for a plan to end there
    plan_judges_start: bool = True  # False: goals only hear what follows the state the query starts
    rethink_moves: int = 0  # moves to wander after a decision that led nowhere, before thinking again

    # Recorder (§5.3).
    feedback_gain: float = 0.05
    trace_decay: float = 0.999
