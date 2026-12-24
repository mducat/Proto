"""lib/surprise_write: what it adds to lib/rule_told is there, and nothing of lib/rule_told is changed. No simulation."""

from pathlib import Path

from proto.lif.lang import compile_net

EXPERIMENTS = Path(__file__).parents[1] / "experiments"
LIBRARY, BASE = EXPERIMENTS / "lib" / "kinds" / "surprise_write", EXPERIMENTS / "lib" / "kinds" / "rule_told"
STEP = EXPERIMENTS / "lif" / "15_essay" / "l111_surprise_writes" / "1_blocked"


def test_a_failed_prediction_wipes_the_rule_and_nothing_else():
    made = {p.name: p for p in compile_net(LIBRARY)[1].circuit().projections}
    base = {p.name: p for p in compile_net(BASE)[1].circuit().projections}
    rule = [p for p in made.values() if p.gate and "_binds_links_b_" in p.name]
    assert rule and all(p.clear != base[p.name].clear for p in rule)
    for p in rule:  # each token's rule hears the clear it had and its own `refuted`
        token = p.source.split("_")[-1]
        assert {q.source for q in made.values() if q.target == p.clear} == {base[p.name].clear, f"refuted_{token}"}
    changed = {name for name, p in base.items() if made[name] != p}
    assert changed == {p.name for p in rule}  # every other projection of lib/rule_told is as it was


def test_the_lesion_lets_a_predicted_opening_write():
    whole = {p.name for p in compile_net(STEP)[1].circuit("blocked").projections}
    cut = {p.name for p in compile_net(STEP)[1].circuit("written at every opening").projections}
    assert cut < whole and all("_inhibits_inducing_" in name for name in whole - cut)
