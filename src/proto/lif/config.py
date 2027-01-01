"""Parameters of the spiking core, in ms, mV and Hz. Experiments vary them with `dataclasses.replace`."""

from dataclasses import dataclass, replace

# From L46, settings are tuned on some seeds and results reported on others, never used for tuning.
TUNING_SEEDS = range(20)
REPORT_SEEDS = range(100, 140)
# A second set, for a circuit whose line of experiments has read the first (S08 after S07: docs/methodology.md). Never a
# default: it is named by a slice, `S08_SEEDS=report:140:152`. A set of its own, so that no other report changes.
MORE_REPORT_SEEDS = range(140, 352)  # 140 to 179 read by S07 to S09; 180 on opened 2026-12-29 (S09.2's report after its fix: 180 to 191; S10: 192 to 215, 220 to 255); 260 on opened 2026-12-30 (S12.2: 260 to 271; 272 on opened 2026-12-31 (S13's bench: 272 to 283); 284 to 295 set aside for S13's agent); 300 on opened 2026-12-31 (S11.3: 300 to 311; S14: 312 to 323; S18: 324 to 335); 340 on opened 2027-01-01 (S19: 340 to 351)
# From L66, the tuning seeds are split (`proto.lif.lang.runner.tune`, docs/design/tuning.md): values are searched on the
# first twelve, and a value kept only if its gain holds on the last eight, which no search has seen.
SEARCH_SEEDS = TUNING_SEEDS[:12]
VALIDATION_SEEDS = TUNING_SEEDS[12:]


@dataclass(frozen=True)
class LIFConfig:
    # Size. A concept is an assembly of excitatory neurons, as a replicated unit is in the rate model.
    concepts: int = 2
    per_concept: int = 40
    inhibitory: int = 40
    dt: float = 0.1  # ms

    # Excitatory neurons: leaky integrate-and-fire with spike-frequency adaptation.
    tau_m: float = 20.0
    rest: float = -70.0
    threshold: float = -50.0
    reset: float = -60.0
    refractory: float = 2.0
    noise: float = 4.0  # mV, standard deviation of the membrane noise: the mesh is "always buzzing" (§3)
    tau_adaptation: float = 300.0
    adaptation: float = 1.2  # mV added per spike; it ends a state, as adaptation does in the rate model

    # Inhibitory neurons: faster, no adaptation.
    tau_m_inh: float = 10.0

    # Synapses: current-based, exponential. The weights were picked on seeds 0 to 3 and 100 to 102,
    # first for experiment L01, then again with links for L02, which needed stronger inhibition.
    # Excitation is slow, like NMDA, so reverberation is stable.
    tau_exc: float = 20.0
    tau_inh: float = 10.0
    w_within: float = 0.85  # mV per spike, between neurons of one assembly: what holds a concept together
    w_exc_inh: float = 1.0  # excitatory to inhibitory
    w_inh_exc: float = 1.8  # inhibitory to excitatory, scaled by each assembly's inhibitory weight (§3)
    # Links between assemblies, learned by pair-based STDP. Each pairing moves a link by a share of its maximum.
    tau_stdp: float = 25.0  # ms
    tau_link: float = 100.0  # ms: input through links outlasts the state that sent it, while inhibition is fast
    link_max: float = 0.65  # mV
    stdp_plus: float = 0.03  # share of link_max added when a spike follows another
    stdp_minus_ratio: float = 1.05  # depression against potentiation, slightly stronger as usual

    # Saturating recurrence: within an assembly, each spike opens a share `saturation` of its neuron's
    # free synapses, which close with tau_saturation. Recurrent input then tops out at within_max (mV, every
    # synapse open) instead of growing with rate. False: each spike adds w_within, as before.
    saturating: bool = False
    saturation: float = 0.3
    within_max: float = 40.0
    tau_saturation: float = 100.0  # ms, like NMDA
    # "current" or "conductance". With conductances a weight still means mV at threshold, but excitation
    # fades toward E_exc and inhibition grows with depolarisation (circuit.FACTORS).
    synapses: str = "current"
    E_exc: float = 0.0  # mV, reversal potential of excitatory synapses
    E_inh: float = -80.0  # mV, of inhibitory synapses
    # True: adaptation acts in proportion to the distance from E_adaptation, as a potassium current does, and
    # scaled so that its value still means mV at threshold. False: it is subtracted whatever the voltage,
    # so it can push the potential down without limit.
    bounded_adaptation: bool = False
    E_adaptation: float = -85.0  # mV

    # Motifs (proto.lif.motifs): small circuits built from neurons of their own, with fast (AMPA-like) and slow
    # (NMDA-like) excitatory synapses. A slow synapse is blocked by magnesium at rest and opens with
    # depolarisation (Jahr and Stevens 1990), scaled so that a weight still means mV at threshold; `mg` 0 removes
    # the block (the lesion).
    tau_ampa: float = 5.0  # ms
    tau_nmda: float = 100.0  # ms
    mg: float = 1.0  # mM

    # Associations between the cores of different assemblies, learned by the triplet rule (core.py).
    # 0 means none. association_rate scales both terms of the rule, so it sets how fast, not where
    # potentiation turns to depression.
    association_max: float = 0.0  # mV per synapse
    association_rate: float = 1.0
    # Scales the depression term only, and so the postsynaptic rate above which co-activity potentiates
    # (about 19 Hz at 1.0, in proportion).
    association_depression: float = 1.0
    # mV: input through associations saturates toward this, as postsynaptic receptors do, so that bound
    # assemblies can't drive each other without limit.
    association_ceiling: float = 30.0
    # A group per concept: associations form only between concepts of different groups, and links only
    # within a group. Empty: all pairs.
    association_groups: tuple[int, ...] = ()

    p_exc_inh: float = 0.5
    p_inh_exc: float = 0.5

    # End cells: a small population per assembly that fires when its own state ends, and carries the
    # learned links to other assemblies. 0 means none: links then leave the assembly itself (L02).
    # The core excites its end cells through a slow synapse and inhibits them through a fast one
    # (standing for local interneurons), so they are silent while the core fires and burst once it stops.
    per_end: int = 0
    tau_end_slow: float = 100.0  # ms
    tau_end_fast: float = 10.0  # ms
    w_end_slow: float = 0.1  # mV per core spike, onto each end cell of the same assembly
    w_end_fast: float = 1.3  # mV per core spike, inhibitory
    end_adaptation: float = 0.0  # mV per end-cell spike: 0 lets end cells burst again and again
    tau_end_adaptation: float = 300.0  # ms
    end_fast_inhibits: bool = True  # False: a control in which end cells fire during the whole state

    # Onset of an input. Afferents answer a new input more than its steady part: at onset they excite
    # the assembly they drive and, through interneurons of their own, inhibit every excitatory neuron
    # (feedforward inhibition). Both are transients, in mV for an input that rises by 25 mV, scaled by
    # the rise. 0 means none: then a new input cannot displace a held state (L03).
    onset_inhibition: float = 0.0  # mV onto every excitatory neuron
    onset_excitation: float = 0.0  # mV onto each neuron of the assembly the input drives
    tau_onset: float = 30.0  # ms

    # Goal units (§4): for each entry, a population that reads the assembly of that index and sends
    # nothing back. Empty means none.
    goals: tuple[int, ...] = ()
    per_goal: int = 20
    w_goal: float = 0.6  # mV per spike of each neuron of the target assembly
    # Needs weighting goals (L17): each goal unit also receives the units of the need it serves (`goal_needs`,
    # the need's index for each goal, -1 for none), so that how loudly a goal speaks for a plan depends on the
    # need, in place of the agent multiplying voices by priorities. The reading of the target is then weaker
    # (`w_goal_weighted`), so that a goal with no need stays nearly silent. Empty means no such input.
    goal_needs: tuple[int, ...] = ()
    # The three values below were set offline, on plans recorded from 8 tuning agents (seeds 1790 to 1797). For a
    # plan that reaches the goal's resource, the share whose voice passes ACCEPT (0.8) is 0.04 at need 0, 0.45 at
    # 0.3, 0.82 at 0.4, 0.94 at 0.5 and 0.98 at 0.6; for a plan that doesn't, at most 0.02 up to a need of 0.9.
    # A first calibration (0.3 and 0.25 mV the other way round) passed only 0.88 at 0.55 and cost life (L17).
    w_need_goal: float = 0.25  # mV per spike of each need unit onto each goal unit of its resource
    w_goal_weighted: float = 0.3  # replaces w_goal when goal_needs is set
    goal_spread: float = 4.0  # mV: the goal units' own biases when goal_needs is set, so that their voice is graded
    # Needs compete before reaching the goals (L18): a relay group per need, excited by its need, inhibited by
    # the other relays, and exciting the goal units of its resource in place of the need. Off by default.
    # Set offline on plans recorded from L17's tuning agents: a goal for the strongest need passes ACCEPT in 0.96
    # of plans that reach its resource, for a need clearly below another (under 0.8 of it) in none, and a plan
    # that doesn't reach the resource passes at no need up to 0.9.
    need_relay: bool = False
    w_need_relay: float = 1.5  # mV per spike of each need unit onto each relay neuron of its need
    w_relay_rivalry: float = 1.0  # mV per spike of each relay neuron onto each relay neuron of another need
    w_relay_goal: float = 2.0  # mV per spike of each relay neuron onto each goal unit, before depression
    relay_use: float = 0.5  # share of the synapse's resource a relay spike uses
    relay_recovery: float = 50.0  # ms for the resource to recover

    # Needs (L16): a population per need, driven in proportion to it like an input from the body, and a gate
    # that their spikes excite. Neither has noise, so they draw nothing from the generator and the rest of
    # the network runs exactly as without them. 0 means none.
    needs: int = 0
    per_need: int = 20
    need_bias: float = 15.0  # mV of drive at need 0; a unit fires above 20 mV (threshold less rest)
    need_gain: float = 25.0  # mV more at need 1
    per_gate: int = 20
    w_need_gate: float = 0.85  # mV per spike of each need unit onto each gate neuron: one need fires the gate
    # from about 0.6, as DECIDE_AT does (probed on needs alone, which are deterministic); two from about 0.35 each
    gate_spread: float = 4.0  # mV: the gate neurons' own biases, spread evenly over this and centred on 0
    # "summed": one gate excited by every need, so two moderate needs open it (L16's first run). "per_need":
    # a group of the gate per need, excited by that need alone, so it opens when one need is high, as
    # DECIDE_AT does: each group thresholds its need before anything is added up.
    gate: str = "per_need"

    arousal: float = 0.0  # mV of steady drive to every excitatory neuron, with no onset transient

    # Reading the activity (an observer only; it doesn't act on the network).
    rate_bin: float = 5.0  # ms
    rate_smooth: float = 20.0  # ms, width of the smoothing window
    active_rate: float = 20.0  # Hz, above which an assembly counts as active
    min_state: float = 20.0  # ms an assembly set must hold to count as a state


def end_cell_config() -> LIFConfig:
    """Assemblies that hold a state and pass it on through their end cells (experiment L03).

    Picked on seeds 0 to 3. With end cells carrying the links, the core no longer has to choose
    between holding a state and letting the next one in, so it goes back to the weaker inhibition
    and stronger recurrence of the first tuning, which held a state well after its input.
    """
    return replace(
        LIFConfig(),
        w_within=1.0,
        w_inh_exc=0.8,
        per_end=20,
        w_end_slow=0.13,
        link_max=0.8,
    )


def interrupt_config() -> LIFConfig:
    """End-cell assemblies in which a new input displaces a held state (experiment L04).

    Picked on seeds 0 to 7. The transients are large because a state that is being driven fires near
    300 Hz, and its recurrent input, current-based, is far beyond the 20 mV between rest and threshold.
    """
    return replace(end_cell_config(), onset_inhibition=120.0, onset_excitation=240.0, tau_onset=30.0)


def saturating_config() -> LIFConfig:
    """End-cell assemblies with saturating recurrence, which hold states at low rates (experiment L05).

    Picked on seeds 0 and 1 (8 replicas each). Recurrent input tops out at 55 mV, so a held state fires
    near 35 Hz, adaptation ends it, and onset transients three times smaller than in L04 displace it.
    End cells were tuned again for the lower rates: a shorter slow synapse, so that their burst doesn't
    outlast the next step, and adaptation, so that they burst once.
    """
    return replace(
        end_cell_config(),
        saturating=True,
        within_max=55.0,
        saturation=0.6,
        adaptation=3.0,
        onset_inhibition=40.0,
        onset_excitation=80.0,
        tau_end_slow=70.0,
        w_end_slow=1.8,
        w_end_fast=16.2,
        end_adaptation=3.0,
        link_max=0.2,
    )


def competitive_config() -> LIFConfig:
    """Saturating assemblies that compete again (experiment L06).

    In L05 an open share of 0.6 per spike saturated recurrence by about 12 Hz, so a losing assembly got
    almost as much recurrent input as the winner and two driven assemblies stayed on together. A smaller
    share with a higher ceiling keeps recurrence sensitive to rate where states live, and stronger shared
    inhibition and adaptation keep states short. Picked on one network of 8 replicas (seed 0).
    """
    return replace(saturating_config(), w_inh_exc=1.8, within_max=200.0, saturation=0.15, adaptation=7.0)


def binding_config() -> LIFConfig:
    """Competitive assemblies with associations between cores learned by the triplet rule (experiment L07).

    Picked on one network of 8 replicas (seed 0). Associations reach at most 8 mV per synapse, learn four
    times faster than the rule's fitted rates, and their input to a neuron saturates toward 80 mV. Below
    a ceiling of about 40 mV two bound assemblies still compete; without one they drive each other to the
    refractory limit.
    """
    return replace(competitive_config(), association_max=8.0, association_rate=4.0, association_ceiling=80.0)
