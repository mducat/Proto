"""L52b's circuit and schedule, without running the network."""

from proto.experiments import on_path

on_path()
import l52b_lif_selected_storage_walk as l52b  # noqa: E402


def test_both_loops_build_and_the_storage_is_disarmed_while_asking():
    for condition in l52b.CONDITIONS:
        _, circuit = l52b.build(condition)
        pops = {p.name for p in circuit.populations}
        names = {p.name for p in circuit.projections}
        assert {"ssel_0", "sel_0", "asking", "storing", "ch_recruit", "ch_ask"} <= pops
        assert "asking_inhibits_storing" in names
        assert ("storing_set" in names) == (condition == "selection")
        assert "timer_clear_res_excites_dead" not in names  # L51b's selection lesions kept in every condition


def test_the_storage_windows_then_the_walks():
    events, end, (facts, questions, reads) = l52b.schedule(("selection", 0))
    kinds = [r[0] for r in reads]
    assert kinds.count("fact") == len(facts) == 12
    assert kinds.count("walk") == len(questions)
    assert max(i for i, k in enumerate(kinds) if k == "fact") < min(i for i, k in enumerate(kinds) if k == "walk")
