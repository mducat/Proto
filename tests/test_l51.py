"""L51's circuit, questions and clock, without running the network."""

from proto.experiments import on_path

on_path()
import l51_lif_selection as l51  # noqa: E402


def test_every_condition_builds_and_the_lesions_cut_what_they_say():
    names = {}
    for condition in l51.CONDITIONS:
        _, circuit = l51.build(condition)
        names[condition] = {p.name for p in circuit.projections}
    chosen = "sel_0_excites_ch_clear"
    assert chosen in names["selection"] and chosen not in names["clock"]
    assert "sel_4_excites_ch_stop" in names["clock"]  # the hit still stops the clock
    assert "timer_ask_excites_done_ask" not in names["selection"]  # a stall is a failure
    assert "timer_ask_excites_done_ask" in names["no completion"]
    assert "seen_ask_excites_done_ask" not in names["no completion"]
    assert not any(n.startswith("sel_") and n.endswith("_inhibited") for n in names["no competition"])


def test_questions():
    for seed in range(5):
        qs = l51.questions_of(seed)
        assert len(qs) == 6 and sum(linked for _, _, linked in qs) == 4
        for a, c, linked in qs:
            assert linked == (a < c <= a + l51.DEPTH + 1)


def test_the_clock_gives_a_first_step_and_depth_more():
    events = l51.ticks_of(0.0)
    on = [name for _, name, state in events if state]
    assert on.count("tick_restore") == 1 and on.count("tick_copy") == l51.DEPTH
    assert on.count("tick_ask") == l51.DEPTH + 1
