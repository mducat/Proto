from dataclasses import replace

import numpy as np

from proto.rate import CognitiveSystem, Config, Stimulus
from proto.rate.attention import Attention
from proto.rate.roles import SOURCE, TARGET, RoleLearner, RoleWorld, answer

BASE = replace(
    Config(), senses=1, sense_dim=64, sense_noise=0.3, pattern_lr=0.02 / 300, objects=6, part_pool=18,
    input_channels="two", plasticity="residual", successor_lr=0.15, successor_repeats=False,
)


def test_facts_form_one_cycle_and_the_novel_object_is_a_source():
    world = RoleWorld(BASE, 0)
    sources = sorted(f.source for f in world.facts)
    targets = sorted(f.target for f in world.facts)
    assert sources == targets == list(range(BASE.objects))
    for f in world.facts:
        assert f.source != f.target and world.after(f.source) == f.target and world.before(f.target) == f.source
    assert world.novel in sources
    assert {f.format for f in RoleWorld(BASE, 0, ("place",)).facts} == {"place"}


def test_areas_give_an_object_a_different_input_in_each_role():
    world = RoleWorld(replace(BASE, role_areas=2), 0)
    assert abs(world.prototype(0, 0) @ world.prototype(0, 1)) < 0.5
    single = RoleWorld(BASE, 0)
    assert np.allclose(single.prototype(0, single.area(SOURCE)), single.prototype(0, single.area(TARGET)))


def test_a_scan_origin_makes_the_first_fixation_fall_on_the_left():
    attention = Attention(replace(Config(), scan_origin=1.0), 2, 0)
    for _ in range(10):
        attention.reset()
        assert attention.choose() == 0
    plain = Attention(Config(), 2, 0)
    looks = []
    for _ in range(40):
        plain.reset()
        looks.append(plain.choose())
    assert 0 < sum(looks) < 40


def self_successor(repeats: bool) -> float:
    config = replace(Config(), successor_repeats=repeats)
    system = CognitiveSystem(config, seed=0)
    concept = np.random.default_rng(0).normal(size=config.dim)
    units = system.mesh.imprint(concept)
    for _ in range(3):
        system.run(300, [Stimulus(concept, 1.5)])
        system.run(20)
    return float(system.mesh.successors[np.ix_(units, units)].sum())


def test_a_state_that_ignites_again_is_not_its_own_successor_without_repeats():
    assert self_successor(True) > 0
    assert self_successor(False) == 0


def learned(config: Config, design: str, formats=("place",), seed: int = 0) -> RoleLearner:
    world = RoleWorld(config, seed, formats)
    learner = RoleLearner(config, world, seed, design)
    learner.learn_concepts(5)
    rng = np.random.default_rng((seed, 18))  # shuffled, as in experiment 18
    for _ in range(10):
        for i in rng.permutation(len(world.facts)):
            learner.present(world.facts[i], 400)
    return learner


def test_order_tells_a_fact_from_its_reverse_and_chains_it():
    learner = learned(replace(BASE, scan_origin=1.0), "order")
    world = learner.world
    forward = chained = reversed_ = 0
    for fact in world.facts:
        came = learner.ask(fact.source, SOURCE, 100, 1500, 400)
        forward += answer(came, 0) == fact.target
        chained += answer(came, 0, 1) == world.after(fact.target)
        reversed_ += answer(learner.ask(fact.target, SOURCE, 100, 1500, 400), 0) == fact.source
    n = len(world.facts)
    assert forward == n and chained >= n - 1 and reversed_ == 0


def test_areas_answer_both_ways_but_do_not_chain():
    learner = learned(replace(BASE, role_areas=2), "areas")
    world = learner.world
    forward = backward = chained = 0
    for fact in world.facts:
        came = learner.ask(fact.source, SOURCE, 100, 1500, 400)
        forward += answer(came, world.area(TARGET)) == fact.target
        chained += answer(came, world.area(TARGET), 1) == world.after(fact.target)
        back = learner.ask(fact.target, TARGET, 100, 1500, 400)
        backward += answer(back, world.area(SOURCE)) == fact.source
    n = len(world.facts)
    assert forward >= n - 1 and backward >= n - 1 and chained == 0
