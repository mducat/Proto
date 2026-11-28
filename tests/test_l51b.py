"""L51b's circuit and schedule, without running the network."""

from proto.experiments import on_path

on_path()
import l51b_lif_selected_step as l51b  # noqa: E402


def test_every_condition_builds_and_the_channels_drive_the_ticks():
    names = {}
    for condition in l51b.CONDITIONS:
        _, circuit = l51b.build(condition)
        names[condition] = {p.name for p in circuit.projections}
    for x, ticks in l51b.TICKS_OF.items():
        for tick in ticks:
            assert f"cmd_{x}_excites_{tick}" in names["selection"]
    assert "timer_ask_excites_done_ask" not in names["selection"]
    assert "timer_clear_res_excites_done_clear_res" in names["selection"]  # its effect cannot be seen
    assert "seen_ask_excites_done_ask" not in names["no completion"]
    assert len(names["no teacher"]) < len(names["selection"])


def test_one_walk_window_per_question():
    _, _, (facts, questions, reads) = l51b.schedule(("selection", 0))
    walks = [r for r in reads if r[0] == "walk"]
    assert len(walks) == len(questions) and all(t1 - t0 == l51b.WALK_MS for *_, t0, t1 in walks)
