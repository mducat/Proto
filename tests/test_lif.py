from dataclasses import replace

import brian2 as b2
import numpy as np
import pytest

from proto.lif.agent import LIFAgent
from proto.lif.circuit import describe
from proto.lif import (LIFConfig, LIFCore, Stimulus, binding_config, competitive_config, end_cell_config, interrupt_config,
                       saturating_config)


def pulsed(config: LIFConfig, seed: int = 0, strength: float = 30.0) -> LIFCore:
    core = LIFCore(config, seed)
    core.run(50)
    core.run(30, (Stimulus(0, strength),))
    core.run(100)
    return core


def test_a_seed_gives_the_same_spikes():
    a, b = pulsed(LIFConfig(), seed=3), pulsed(LIFConfig(), seed=3)
    assert np.array_equal(np.asarray(a.spikes.i), np.asarray(b.spikes.i))


def test_a_strong_pulse_ignites_one_assembly_only():
    core = pulsed(LIFConfig())
    _, rates = core.rates(50, 80)
    assert rates[0].max() > 20 and rates[1].max() < 1
    assert [state.concepts for state in core.states()] == [(0,)]


def test_without_recurrence_activity_stops_with_the_pulse():
    core = pulsed(replace(LIFConfig(), w_within=0.0))
    _, rates = core.rates(90, 130)
    assert rates[0].mean() < 1


def test_no_input_no_state():
    core = LIFCore(LIFConfig(), 0)
    core.run(200)
    assert core.states() == []


def trained_pair(config: LIFConfig, trials: int = 3) -> LIFCore:
    core = LIFCore(replace(config, concepts=3), 0)
    for _ in range(trials):
        core.run(100, (Stimulus(0, 25.0),))
        core.run(100, (Stimulus(1, 25.0),))
        core.run(300)
    return core


def test_stdp_learns_the_order_shown_and_not_the_reverse():
    core = trained_pair(LIFConfig())
    assert core.link_strength(0, 1) > 0.02
    assert core.link_strength(1, 0) < 0.01 and core.link_strength(0, 2) < 0.01


def test_no_link_changes_while_learning_is_off():
    core = LIFCore(replace(LIFConfig(), concepts=3), 0)
    core.set_learning(False)
    core.run(100, (Stimulus(0, 25.0),))
    core.run(100, (Stimulus(1, 25.0),))
    assert core.link_strength(0, 1) == 0


def end_cell_rates(config: LIFConfig) -> tuple[float, float, float]:
    """How long the core holds after a pulse, and its end cells' rate during and after the state."""
    core = pulsed(config, strength=25.0)
    core.run(400)
    offset = [s for s in core.states() if 0 in s.concepts][-1].offset
    return offset - 80, float(core.end_rates(90, offset - 10)[0]), float(core.end_rates(offset, offset + 60)[0])


def test_end_cells_are_silent_while_the_core_holds_and_burst_when_it_stops():
    held, during, after = end_cell_rates(end_cell_config())
    assert held > 100 and during < 2 and after > 20


def test_without_fast_inhibition_end_cells_fire_during_the_state():
    _, during, _ = end_cell_rates(replace(end_cell_config(), end_fast_inhibits=False))
    assert during > 20


def test_with_end_cells_links_leave_only_the_end_cells():
    core = LIFCore(replace(end_cell_config(), concepts=3), 0)
    assert len(core.links) == 3 * 20 * 2 * 40


def test_inhibitory_weight_is_set_per_assembly():
    core = LIFCore(LIFConfig(), 0)
    core.set_inhibitory_weight(1, 0.0)
    weights = np.asarray(core.exc.inh_weight[:])
    concepts = np.asarray(core.exc.concept[:])
    assert np.all(weights[concepts == 1] == 0) and np.all(weights[concepts == 0] == 1)


def held_then_new_input(config: LIFConfig) -> list[tuple[int, ...]]:
    """A is driven 100 ms, then B at once. Returns the sets of assemblies that held a state."""
    core = LIFCore(replace(config, concepts=3), 0)
    core.set_learning(False)
    core.run(100)
    core.run(100, (Stimulus(0, 25.0),))
    core.run(100, (Stimulus(1, 25.0),))
    core.run(300)
    return [state.concepts for state in core.states()]


def test_a_new_input_displaces_a_held_state_with_the_onset_transient():
    assert held_then_new_input(interrupt_config()) == [(0,), (1,)]


def test_without_the_onset_transient_the_held_state_keeps_out_a_new_input():
    assert held_then_new_input(end_cell_config()) == [(0,)]


def test_a_short_cue_still_ignites_with_the_onset_transient():
    core = pulsed(interrupt_config(), strength=25.0)
    core.run(100)
    assert any(s.concepts == (0,) and s.offset > 230 for s in core.states())


def test_an_input_kept_on_gives_no_new_onset():
    core = LIFCore(interrupt_config(), 0)
    core.run(10, (Stimulus(0, 25.0),))
    first = float(np.asarray(core.exc.ff[:]).max())
    core.run(50, (Stimulus(0, 25.0),))
    assert first > 0 and float(np.asarray(core.exc.ff[:]).max()) < first / 3


def test_replicas_are_independent_copies_that_receive_the_same_input():
    core = LIFCore(replace(LIFConfig(), concepts=3), 0, replicas=3)
    assert len(core.links) == 3 * (3 * 40 * 2 * 40)  # no link joins two replicas
    core.run(50)
    core.run(30, (Stimulus(0, 30.0),))
    core.run(100)
    states = [[s.concepts for s in core.states(replica=r)] for r in range(3)]
    assert states == [[(0,)]] * 3
    spikes = [np.asarray(core.spikes.t)[core._replica[np.asarray(core.spikes.i)] == r] for r in range(3)]
    assert not np.array_equal(spikes[0], spikes[1])  # each draws its own noise


def test_with_one_replica_a_core_is_unchanged():
    a, b = pulsed(LIFConfig(), seed=3), LIFCore(LIFConfig(), 3, replicas=1)
    b.run(50)
    b.run(30, (Stimulus(0, 30.0),))
    b.run(100)
    assert np.array_equal(np.asarray(a.spikes.i), np.asarray(b.spikes.i))


def test_saturating_recurrence_holds_a_state_at_a_low_rate():
    core = pulsed(saturating_config(), strength=25.0)
    core.run(100)
    assert max(s.offset for s in core.states() if s.concepts == (0,)) > 180  # 100 ms after the pulse
    _, rates = core.rates(100, 200)
    assert 15 < rates[0].mean() < 80


def test_saturating_recurrence_tops_out():
    """Recurrent input never exceeds within_max, however fast the assembly fires."""
    config = saturating_config()
    core = LIFCore(replace(config, concepts=2), 0)
    core.run(100, (Stimulus(0, 60.0),))
    assert float(np.asarray(core.exc.gr[:]).max()) <= config.within_max * 1e-3 + 1e-12


def test_adapting_end_cells_burst_less_when_driven_again():
    held, during, after = end_cell_rates(saturating_config())
    assert during < 2 and after > 20


def both_active(config: LIFConfig) -> float:
    """Share of active time with both of two equally driven assemblies active, over 4 replicas."""
    core = LIFCore(replace(config, concepts=2), 0, replicas=4)
    core.run(100)
    core.run(300, (Stimulus(0, 25.0), Stimulus(1, 25.0)))
    shares = []
    for r in range(4):
        active = core.rates(150, 400, r)[1] >= config.active_rate
        shares.append((active.sum(0) == 2).sum() / max(1, active.any(0).sum()))
    return float(np.mean(shares))


def test_the_competitive_core_selects_where_the_l05_core_does_not():
    assert both_active(competitive_config()) < 0.35 and both_active(saturating_config()) > 0.8


def test_associations_form_only_between_assemblies_active_together():
    config = replace(competitive_config(), concepts=4, association_max=2.0, association_rate=4.0)
    core = LIFCore(config, 0)
    for _ in range(5):
        core.run(150, (Stimulus(0, 25.0), Stimulus(1, 25.0)))
        core.run(400)
    assert core.association(0, 1) > 0.1 and core.association(1, 0) > 0.1
    assert core.association(0, 2) == 0 and core.association(2, 3) == 0
    core.set_learning(False)
    before = core.association(0, 1)
    core.run(150, (Stimulus(0, 25.0), Stimulus(1, 25.0)))
    assert core.association(0, 1) == before


def test_input_through_associations_saturates_at_its_ceiling():
    config = replace(competitive_config(), concepts=2, association_max=8.0, association_rate=4.0, association_ceiling=20.0)
    core = LIFCore(config, 0)
    for _ in range(5):
        core.run(150, (Stimulus(0, 25.0), Stimulus(1, 25.0)))
        assert float(np.asarray(core.exc.ga[:]).max()) <= 20e-3 + 1e-9
        core.run(300)
    assert core.association(0, 1) > 1.0


def test_arousal_and_noise_give_states_with_no_input():
    quiet = LIFCore(replace(competitive_config(), concepts=4), 0)
    quiet.run(1500)
    aroused = LIFCore(replace(competitive_config(), concepts=4, arousal=14.0), 0)
    aroused.run(1500)
    assert quiet.states() == []
    assert len({s.concepts for s in aroused.states() if len(s.concepts) == 1}) >= 2


def test_goal_units_read_their_assembly_and_change_nothing():
    config = replace(competitive_config(), concepts=3, goals=(0, 1))
    core = LIFCore(config, 0)
    core.run(200)
    core.run(30, (Stimulus(0, 25.0),))
    core.run(300)
    plain = LIFCore(replace(config, goals=()), 0)  # built after the first has run: they share a generator
    plain.run(200)
    plain.run(30, (Stimulus(0, 25.0),))
    plain.run(300)
    voices = core.voices(200, 400)
    assert voices[0] > 10 and voices[1] == 0
    assert np.array_equal(np.asarray(core.spikes.i), np.asarray(plain.spikes.i))


def chain_cue(gain: float) -> str:
    """Train A B C twice on the competitive core, then cue A with the links' gain set."""
    core = LIFCore(replace(competitive_config(), concepts=3), 0)
    for _ in range(2):
        for k in range(3):
            core.run(100, (Stimulus(k, 25.0),))
            core.run(50)
        core.run(800)
    core.set_learning(False)
    core.set_link_gain(gain)
    core.run(600)
    start = core.t
    core.run(30, (Stimulus(0, 25.0),))
    core.run(800)
    read = "".join("ABC"[s.concepts[0]] for s in core.states(start) if len(s.concepts) == 1)
    return "".join(c for i, c in enumerate(read) if i == 0 or read[i - 1] != c)  # a dip splits a state


def test_links_transmit_only_with_gain():
    assert chain_cue(1.0).startswith("AB") and chain_cue(0.0) == "A"


def test_groups_keep_associations_between_and_links_within():
    config = replace(binding_config(), concepts=3, association_groups=(0, 0, 1))
    core = LIFCore(config, 0)
    concept = core._concept
    pre, post = concept[np.asarray(core.associations.i)], concept[np.asarray(core.associations.j)]
    assert set(zip(pre.tolist(), post.tolist())) == {(0, 2), (1, 2), (2, 0), (2, 1)}
    source = core._end_concept[np.asarray(core.links.i)]
    target = concept[np.asarray(core.links.j)]
    assert set(zip(source.tolist(), target.tolist())) == {(0, 1), (1, 0)}


def test_an_accepted_plan_is_read_back_from_its_goal():
    from proto.lif.agent import LIFAgent
    from proto.worlds.places import hub_world
    agent = LIFAgent(competitive_config(), hub_world(), 0)
    agent.place = 0
    assert agent.route_to_goal((0, 1, 4, 1, 4, 5, 6)) == (0, 4, 5, 6)
    assert agent.route_to_goal((0, 7, 8)) == (0, 7, 8)
    assert agent.route_to_goal((0, 2, 3)) == (0,)  # no way back to the start
    assert agent.route((0, 1, 4, 1, 2, 3)) == (0, 1, 2, 3)


def test_a_rolled_back_agent_lives_the_same_life_again():
    from proto.lif.agent import LIFAgent
    from proto.worlds.places import hub_world
    agent = LIFAgent(binding_config(), hub_world(), 0)
    agent.explore(15)
    agent.snapshot()
    runs = []
    for _ in range(2):
        agent.rollback()
        start = agent.core.t
        agent.live(3000.0, 4000.0, "wanders")
        index, times = np.asarray(agent.core.spikes.i), np.asarray(agent.core.spikes.t)
        runs.append((agent.place, index[times * 1000 >= start].tolist()))
    assert runs[0] == runs[1]


def test_plan_judged_on_its_last_state_ignores_earlier_bins():
    bins = np.array([0.0, 10.0, 20.0, 30.0])
    sequence = [(0, 0.0), (1, 20.0)]
    assert LIFAgent.judged_window(sequence, bins, "peak").all()
    assert LIFAgent.judged_window(sequence, bins, "last").tolist() == [False, False, True, True]
    assert not LIFAgent.judged_window([], bins, "last").any()
    with pytest.raises(ValueError):
        LIFAgent.judged_window(sequence, bins, "best")


def test_forgetting_a_path_and_a_resource_zeroes_them():
    from proto.worlds.places import branching_world
    agent = LIFAgent(binding_config(), branching_world(), 0)
    core = agent.core
    core.links.w = 0.1 * b2.mV
    core.associations.w = 2.0 * b2.mV
    agent.forget_path(5, 6)
    assert core.link_strength(5, 6) == 0 and core.link_strength(6, 5) == 0
    assert core.link_strength(4, 5) == pytest.approx(0.1)
    agent.forget_resource(7, "food")
    assert core.association(7, agent.resource_concept("food")) == 0
    assert core.association(10, agent.resource_concept("water")) == pytest.approx(2.0)


def test_routes_are_read_from_the_learned_map_not_the_world():
    from proto.worlds.places import hub_world
    agent = LIFAgent(binding_config(), hub_world(), 0, reads_map=True)
    agent.place = 0
    agent._map = {0: {1}, 1: {2}, 2: set(), 3: set()}  # the agent believes in 0-1-2 and doesn't know 2-3
    assert agent.route((1, 2, 3)) == (0, 1, 2)
    assert agent.route_to_goal((1, 2)) == (0, 1, 2)
    assert agent.route_to_goal((1, 2, 3)) == (0,)


def _short_life(agent_class, record):
    from proto.worlds.places import hub_world
    agent = agent_class(binding_config(), hub_world(), 3, stops_at_verdict=True)
    agent.explore(20)
    if record:
        from proto.lif.view.viewer import Monitors
        Monitors(agent.core)
        agent.log, agent.zero = [], agent.core.t
    return agent, agent.live(4000.0, 1500.0)


def test_recording_does_not_change_a_spiking_life():
    from proto.lif.view.viewer import RecordingLIFAgent
    plain, lived = _short_life(LIFAgent, False)
    recorded, recorded_lived = _short_life(RecordingLIFAgent, True)
    assert lived == recorded_lived and plain.place == recorded.place and plain.needs == recorded.needs
    assert np.array_equal(np.asarray(plain.core.spikes.i), np.asarray(recorded.core.spikes.i))
    assert any(event["kind"] == "move" for event in recorded.log)
    assert np.allclose(plain.core.link_matrix()[1, 2], plain.core.link_strength(1, 2))


def _names(circuit):
    return {p.name for p in circuit.populations}, {p.name for p in circuit.projections}


def test_a_circuit_has_the_parts_its_configuration_asks_for():
    populations, projections = _names(describe(LIFConfig()))
    assert populations == {"exc", "inh"} and projections == {"exc_exc", "links", "exc_inh", "inh_exc"}
    populations, projections = _names(describe(replace(binding_config(), concepts=4, goals=(2, 3))))
    assert {"ends", "pools", "goal_units"} <= populations and {"associations", "goal_reading", "inh_end"} <= projections


def test_projections_keep_the_order_of_their_random_draws():
    random = [p.name for p in describe(binding_config()).projections if p.connect == "random"]
    assert random == ["inh_end", "exc_inh", "inh_exc"]


def test_a_lesion_names_an_existing_projection():
    circuit = describe(LIFConfig())
    assert "links" not in _names(circuit.without("links"))[1] and "links" in _names(circuit)[1]
    with pytest.raises(ValueError):
        circuit.without("no_such_projection")


def test_lesioning_the_reading_of_a_goal_silences_it_and_changes_nothing_else():
    config = replace(binding_config(), concepts=3, goals=(1,))
    runs = []
    for circuit in (describe(config), describe(config).without("goal_reading")):
        core = LIFCore(config, seed=2, circuit=circuit)
        core.run(150, (Stimulus(1, 25.0),))
        runs.append((core.voices(0, 150)[0], np.asarray(core.spikes.i), np.asarray(core.spikes.t)))
    assert runs[0][0] > 0 and runs[1][0] == 0
    assert np.array_equal(runs[0][1], runs[1][1]) and np.array_equal(runs[0][2], runs[1][2])


def test_conductances_and_bounded_adaptation_keep_the_potential_near_its_reversals():
    config = replace(binding_config(), concepts=3, synapses="conductance", bounded_adaptation=True)
    core = LIFCore(config, seed=4)
    potential = b2.StateMonitor(core.exc, "v", record=range(0, 120, 10), name="test_v")
    core.network.add(potential)
    core.run(300, (Stimulus(0, 25.0),))
    core.run(300, (Stimulus(1, 25.0),))
    assert np.asarray(potential.v / b2.mV).min() > config.E_adaptation - 20  # less the membrane noise
    assert np.asarray(core.spikes.i).size > 0



def _hub_life(**options):
    from proto.worlds.places import hub_world
    agent = LIFAgent(binding_config(), hub_world(), 3, stops_at_verdict=True, **options)
    agent.explore(15)
    lived = agent.live(3000.0, 1200.0)
    return agent, lived


def test_needs_and_the_gate_change_nothing_else_in_the_network():
    plain, lived = _hub_life()
    feeling, feeling_lived = _hub_life(feels_needs=True)
    assert lived == feeling_lived and plain.thought_at == feeling.thought_at
    assert np.array_equal(np.asarray(plain.core.spikes.t), np.asarray(feeling.core.spikes.t))
    assert np.asarray(feeling.core.need_spikes.i).size > 0


def test_the_gate_fires_from_a_need_of_about_06():
    core = LIFCore(replace(LIFConfig(), needs=2), seed=0)
    rates = []
    for level in (0.55, 0.65):
        core.set_needs([level, 0.0])
        core.run(300)
        rates.append(core.gate_rate(core.t - 150, core.t))
    assert rates[0] < core.config.active_rate <= rates[1]


def test_a_gate_per_need_opens_for_one_high_need_not_for_two_moderate_ones():
    rates = {}
    for gate in ("summed", "per_need"):
        core = LIFCore(replace(LIFConfig(), needs=2, gate=gate), seed=0)
        for needs in ([0.4, 0.4], [0.0, 0.65]):
            core.set_needs([0.0, 0.0])
            core.run(300)
            core.set_needs(needs)
            core.run(300)
            rates[gate, needs[0]] = core.gate_rate(core.t - 150, core.t)
    active = LIFConfig().active_rate
    assert rates["summed", 0.4] >= active and rates["per_need", 0.4] < active <= rates["per_need", 0.0]


def _goal_voice(goal_needs, need, lesions=()):
    """Voice of a goal for assembly 1 while it is held, with one need felt at `need`, and the exc spikes."""
    config = replace(binding_config(), concepts=3, goals=(1,), needs=1, goal_needs=goal_needs)
    core = LIFCore(config, seed=0, circuit=describe(config).without(*lesions) if lesions else None)
    core.set_needs([need])
    core.run(300)
    core.run(200, (Stimulus(1, 25.0),))
    return core.voices(core.t - 200, core.t)[0], np.asarray(core.spikes.t)


def test_a_need_weights_its_goal_and_changes_nothing_else():
    hand, hand_spikes = _goal_voice((), 0.0)
    quiet, spikes = _goal_voice((0,), 0.0)
    loud, _ = _goal_voice((0,), 0.6)
    lesioned, _ = _goal_voice((0,), 0.6, lesions=("need_goal",))
    assert np.array_equal(hand_spikes, spikes)
    full = 30.0  # FULL_VOICE in proto.lif.agent, Hz
    assert hand > 0 and quiet < full / 2 and loud >= full and lesioned == quiet


def _relayed_voice(own, rival, lesions=()):
    """Voice of a goal for assembly 1 served by need 0 through relays, with need 1 felt at `rival`."""
    config = replace(binding_config(), concepts=3, goals=(1,), needs=2, goal_needs=(0,), need_relay=True)
    core = LIFCore(config, seed=0, circuit=describe(config).without(*lesions) if lesions else None)
    core.set_needs([own, rival])
    core.run(300)
    core.run(200, (Stimulus(1, 25.0),))
    return core.voices(core.t - 200, core.t)[0], np.asarray(core.spikes.t)


def test_a_stronger_rival_need_silences_a_goal_and_changes_nothing_else():
    _, plain = _goal_voice((0,), 0.6)
    alone, spikes = _relayed_voice(0.6, 0.0)
    rivalled, _ = _relayed_voice(0.6, 0.9)
    lesioned, _ = _relayed_voice(0.6, 0.9, lesions=("relay_rivalry",))
    assert np.array_equal(plain, spikes)
    assert rivalled < alone / 2 and lesioned >= alone


def test_without_its_input_the_gate_never_starts_a_deliberation():
    agent, _ = _hub_life(feels_needs=True, initiation="gate", lesions=("need_gate",))
    assert agent.thought_at == [] and np.asarray(agent.core.gate_spikes.i).size == 0
    with pytest.raises(ValueError):
        LIFAgent(LIFConfig(), agent.world, 0, initiation="gate")
