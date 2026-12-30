"""`tune.gather` on the GPU: the settings nothing is known of go in the same batches, and each row is kept as its
setting's (`run_together` itself was checked on S10.1: 60 rows of 5 settings, the same as a run a setting)."""

import json

from proto.lif.lang.runner import tune


def test_settings_run_together_are_kept_each_as_its_own(tmp_path, monkeypatch):
    asked = []

    def together(folder, settings, conditions, seeds, gpu):
        asked.append(settings)
        yield [(n, c, s, {"m": 10.0 * n + s}) for n in range(len(settings)) for c in conditions for s in seeds]

    monkeypatch.setattr(tune, "STORE", tmp_path)
    monkeypatch.setattr(tune, "_call_together", together)
    monkeypatch.setattr(tune, "_call", lambda *args: [{"condition": "a", "seed": s, "measures": {"m": -1.0}} for s in args[3]])
    settings, described = [{}, {"X": "1"}, {"X": "2"}], [{"prints": {"a": name}} for name in "pqr"]
    store, known = tmp_path / "f.jsonl", {}
    half = {**tune.record_of({}, described[0], "a", 0, "P", "gpu"), "measures": {"m": 7.0}}
    known[tune._key(half)] = half  # the values as written: one seed of two known, so run apart
    rows = tune.gather(tmp_path, settings, described, ["a"], [0, 1], "48", "P", store, known)
    assert asked == [settings[1:]]
    assert rows == [{("a", 0): {"m": 7.0}, ("a", 1): {"m": -1.0}}, {("a", 0): {"m": 0.0}, ("a", 1): {"m": 1.0}},
                    {("a", 0): {"m": 10.0}, ("a", 1): {"m": 11.0}}]
    kept = [json.loads(line) for line in store.read_text(encoding="utf-8").splitlines()]
    assert [(r["circuit"], r["knobs"].get("X"), r["seed"]) for r in kept] == [("q", "1", 0), ("q", "1", 1), ("r", "2", 0), ("r", "2", 1), ("p", None, 1)]


def test_a_knob_only_the_protocol_reads_stays_with_its_setting(monkeypatch):
    from proto.lif.lang.runner import protocol

    folder, made = "experiments/emergent/s09_recruited_memory/2_paced", []
    for needs in ("0", "3"):
        monkeypatch.setenv("NEEDS_MET", needs)
        protocol._loaded.clear()
        made.append(tune.own_protocol(protocol.experiment(folder)))
    monkeypatch.delenv("NEEDS_MET")
    protocol._loaded.clear()
    assert [e.live.__self__.scope["NEEDS_MET"] for e in made] == [0, 3]
    assert [e.live(("recruited", 0)).run.scope["NEEDS_MET"] for e in made] == [0, 3]
