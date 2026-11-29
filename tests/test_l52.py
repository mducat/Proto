"""L52a's circuit and schedule, without running the network."""

from proto.experiments import on_path

on_path()
import l52_lif_selected_binding as l52  # noqa: E402


def test_every_condition_builds_and_the_lesions_cut_what_they_say():
    names = {}
    for condition in l52.CONDITIONS:
        _, circuit = l52.build(condition)
        names[condition] = {p.name for p in circuit.projections}
    for x, cues in l52.DRIVES.items():
        for cue in cues:
            assert f"cmd_{x}_excites_{cue}" in names["selection"]
    assert "storing_set" not in names["given times"]
    assert "seen_check_patient_excites_done_check_patient" not in names["no check"]
    assert "timer_check_patient_excites_done_check_patient" not in names["selection"]


def test_one_window_per_fact():
    facts, phases = l52.phases_of(0, "selection")
    _, _, (_, reads) = l52.schedule(("selection", 0))
    assert sum(kind == "fact" for kind, *_ in reads) == len(facts) == 12
