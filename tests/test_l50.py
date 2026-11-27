"""L50's questions and measures, without running the network."""

import numpy as np

from proto.experiments import on_path

on_path()
import l39_lif_path_search as l39  # noqa: E402
import l42_lif_recruited_wave as l42  # noqa: E402
import l50_lif_repeated_step as l50  # noqa: E402

FACTS = [(0, 0, 1), (0, 1, 2), (0, 2, 0), (1, 0, 2), (1, 2, 1), (1, 1, 0)]  # r0: 0->1->2->0, r1: 0->2->1->0


def test_walks_first_reach_the_goal_at_their_last_step():
    walks = l50.walks_of(FACTS, 0, 2, cycles=3)
    assert (0, 0) in walks and (1,) in walks
    assert all(l50.walk(FACTS, 0, w)[-1] == 2 and 2 not in l50.walk(FACTS, 0, w)[:-1] for w in walks)
    assert (1, 0, 0) not in walks  # 0 -> 2 already: it reached the goal at its first step


def test_distances():
    assert l50.distances_from(FACTS, 0) == {0: 0, 1: 1, 2: 1}


def test_paths_of_two_steps_are_l39_s_questions_on_the_same_draws():
    for seed in range(100, 105):
        facts, _, questions = l50.phases_of(seed)
        _, _, theirs = l42.phases_of(seed)
        assert [(a, c) for a, c, _ in questions] == [(a, c) for a, c, *_ in theirs]
        for (a, c, walks), (_, _, programs) in zip(questions, theirs):
            if programs:  # L39's linked questions: the shortest walks are its programs
                assert {l39.PROGRAMS[p] for p in programs} == {w for w in walks if len(w) == 2}


def test_three_steps_asks_pairs_at_a_distance_of_three():
    rng = np.random.default_rng(0)
    for seed in range(100, 110):
        facts = l50.l30.draw(np.random.default_rng((seed, 39)))
        for a, c, walks in l50.questions_of(facts, rng, steps=3):
            if walks:
                assert l50.distances_from(facts, a)[c] == 3 == min(map(len, walks))


class FakeBench:
    def __init__(self, rates):
        self.rates = rates

    def rate(self, name, t0, t1):
        return self.rates.get((name, t0), 0.0)


def test_measure_reads_the_walk_and_where_it_stopped(monkeypatch):
    monkeypatch.setattr(l42, "wave_map", lambda bench, facts: (1.0, 0.0))
    monkeypatch.setattr(l42, "extra_pointers", lambda bench, info: 0.0)
    facts = [(0, x, (x + 1) % 4) for x in range(4)] + [(1, x, (x - 1) % 4) for x in range(4)]  # a ring both ways
    questions = [(0, 2, l50.walks_of(facts, 0, 2, 2)), (1, 3, l50.walks_of(facts, 1, 3, 2))]
    reads = []
    rates = {}
    t = 0
    for n, (relations, stop) in enumerate((((0, 0), 2), ((1, 1), None))):  # found at step 2; never found
        for k in range(1, 3):
            reads.append(("ask", n, k, t, t + 1))
            rates[("ask_pa", t)] = 50
            rates[(f"rel_{relations[k - 1]}", t)] = 100
            if stop == k:
                rates[("found", t)] = 40
            t += 1
        reads.append(("end", n, 2, t, t + 1))
        t += 1
    out = l50.measure(FakeBench(rates), (facts, questions, reads))
    _, trace = out["trace"]
    assert trace[0][-1] == (0, 0) and trace[1][-1] is None
    assert out["linked"] == 0.5 and out["wrong"] == 0.0 and out["steps"] == 0.0
