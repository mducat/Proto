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
    # "threshold": the placeholder above. "specialise" (§2, C12): only the best-matching group drifts,
    # and a residual against it that points the same way over `persistent_after` presentations becomes
    # a new group, the parent's pattern plus that residual (a subcategory).
    allocation: str = "threshold"
    residual_min: float = 0.2  # a residual smaller than this says nothing about a subcategory
    persistence: float = 0.5  # similarity to a candidate's mean residual for a residual to count toward it
    persistent_after: int = 5  # presentations a residual must persist for; 1 is the lesion of persistence
    candidates: int = 4  # residuals a group keeps track of at once
    view_threshold: float = 0.5  # under a restricted view, a whole this close is the view's parent (§2)
    reuse_parts: bool = True  # False: a view is matched only against its whole's own parts (the lesion)
    bias_share: float = 0.8  # a residual in this share of a group's presentations is its own error: it moves
    # the group instead of making a subcategory (a first observation is noisy, so the residual of every
    # later one points back toward the object)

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
    # "gate": links change while a state is held (the placeholder, `gate_plasticity`). "residual": every
    # change of a link is multiplied by the input's surprise (its residual beyond `reset_floor`, needs two
    # input channels), at any time. Symmetric links follow a trace of it that fades over `surprise_tau`;
    # a successor link takes the lesser surprise of its two states, and a state formed with no input has
    # none (§2, C16).
    plasticity: str = "gate"
    plasticity_gain: float = 10.0  # multiplies the rate of symmetric links under residual plasticity: a
    # surprise is brief, where the gate stays open for as long as a state is held (experiment 14)
    surprise_tau: float = 100.0  # steps for which a surprise keeps symmetric links plastic (0: only while it lasts)

    # Successor links: directed, leading from one coherent state to the next.
    successor_gain: float = 2.0  # below 2 a branch can't be redirected, far above it steps merge
    successor_lr: float = 0.05  # added per unit pair each time one state follows another
    successor_window: int = 100  # steps after a state ends in which the next counts as following
    relative_successors: bool = True  # False: branches split a unit's drive between them
    successor_share_power: float = 1.0  # below 1, a rare successor keeps more of the drive
    successor_repeats: bool = True  # False: a state that shares units with the one before isn't its successor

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

    # Input channels (§5.2). "one": an input excites units by resemblance (experiments 01 to 12). "two": the
    # input is split into a match with the mesh's prediction, which supports the units that predicted it,
    # and a residual, which excites other units and suppresses the active ones in proportion to its size.
    input_channels: str = "one"
    match_gain: float = 1.0  # 0 is the lesion of the match
    residual_gain: float = 1.0  # 0, with residual_reset 0, is the lesion of the residual
    residual_reset: float = 1.0  # suppression of active units per unit of residual beyond the floor
    reset_floor: float = 0.7  # residual below this resets nothing: what noise leaves of a familiar input
    prediction_full: float = 0.5  # activity at which a unit counts as predicting its pattern fully

    # Attention (§3): inhibitory weights over the regions of the input, moved by fixations
    # (proto.perception.attention).
    fixation_steps: int = 300
    attention_sharpness: float = 3.0  # how sharply a region's gain falls with its weight above the least
    restricted_share: float = 0.8  # share of the view from one region for it to count as restricted
    attention_lift: float = 1.0  # how far looking at a region lifts its inhibition below the others
    attention_decay: float = 0.5  # weights relax toward each other after each fixation
    attention_fatigue: float = 1.5  # inhibition of return on the region just looked at
    attention_noise: float = 0.05
    residual_attention: float = 1.0  # lift per unit of a region's unpredicted content
    habit_attention: float = 1.0  # lift per unit of match with what successor links predict next
    vote_attention: float = 10.0  # inhibition when the goals' support is 0; an accepted region can hold attention
    scan_origin: float = 0.0  # lift on the first region when a scene starts: a direction of reading (§9.7)

    # Recorder (§5.3).
    feedback_gain: float = 0.05
    trace_decay: float = 0.999

    # Senses (§9.11): latent objects made of parts, seen through senses that each see a subspace.
    objects: int = 4
    parts: int = 3  # parts per object; an object's whole view is the normalised sum of its parts
    part_pool: int = 12  # distinct parts; below objects x parts, objects share parts
    senses: int = 2
    sense_dim: int = 48  # dimensions of the latent space a sense sees, of `dim`
    sense_noise: float = 0.5  # noise of one observation, relative to its signal
    subcategories: int = 0  # kinds of each object: the object's latent plus an offset of its own
    sub_spread: float = 0.5  # size of a kind's offset; at 0.5 two kinds of one object are at about 0.8

    # Roles (§9.7, proto.roles): areas of input, each a fixed rotation of what the senses encode. With 2, what
    # is in the left region or seen first enters through one, what is in the right or seen second through
    # the other; with 1 the roles have no area.
    role_areas: int = 1
    role_strength: float = 1.5  # input strength of a fact's objects, as for binding in experiments 02 and 14
    role_blank: int = 80  # steps without input between the two objects of a fact, seen in turn (a saccade)
    position_hold: float = 0.0  # a position register (experiment 23): drive held on the source's copy of the
    # place one is at, while thinking (0: none)
    position_update: bool = True  # False: the register keeps the start; True: a place reached becomes it
    role_scan: bool = False  # areas design: a place scene is seen through two fixations, each region in its area
    concept_area: bool = False  # a pathway that encodes an object the same way whatever its role (its identity),
    # through a rotation of its own: an object then has a concept group linked to its copies in each area
    concept_feedback: float = 1.0  # share of a concept's drive that reaches its copies, in thought only
    area_inhibition: bool = False  # each area of input inhibits only itself, so each holds one object at once
    inhibition_across: float = 0.0  # share of inhibition one area takes from the others' activity

    # Conjunction nodes (§9.7, experiment 19): a state, with the one just before it, that binds groups no node
    # binds yet allocates a node, units with no pattern (no input reaches them) linked to those groups.
    conjunction_nodes: bool = False
    node_link: float = 1.0  # weight of a node's links to the units it binds, set at once and not learned
    node_min_surprise: float = 0.0  # a state needs more surprise than this to make or extend a node
    node_gain: float = 1.0  # multiplies a node's drive to the units it binds
    node_adaptation: float = 1.0  # multiplies a node's adaptation: above 1 a node tires faster than its copies
    conjunction_states: int = 2  # states a conjunction spans: the one igniting and those just before it (each
    # ending within `successor_window` of the next). Above 2, a node made or extended at the state just before
    # is extended rather than a new one made, so a fact seen in three steps gets one node (experiment 22)

    # A recall area (§9.7, experiment 20): with concepts, each concept gets a recall group, units with no pattern
    # and an area of their own, driven by the concept and feeding it back weakly. Whenever a state binds an
    # object's copy in the source's area with another's in the target's area, a successor link is set from the
    # first's recall group to the second's: recall can then run from object to object, one at a time.
    recall_area: bool = False
    recall_up: float = 1.0  # a concept's link to its recall group
    recall_down: float = 0.5  # a recall group's link back to its concept
    recall_link: float = 1.0  # the successor weight set from one recall group to the next
    recall_directed: bool = True  # False: the successor link is set both ways (the lesion of direction)
    recall_inhibition: float = 1.0  # multiplies inhibition within the recall area: above 1, one object at a time
    concept_inhibition: float = 1.0  # multiplies inhibition within the concepts' area
    content_coherence: bool = False  # with concepts, coherence is measured on the copies and nodes only
