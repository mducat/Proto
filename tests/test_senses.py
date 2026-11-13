from dataclasses import replace

import numpy as np

from proto import CognitiveSystem, Config
from proto.perception.senses import SensoryWorld


def test_a_noiseless_full_sense_gives_the_object_itself():
    config = replace(Config(), senses=1, sense_dim=Config().dim, sense_noise=0.0)
    world = SensoryWorld(config, 0)
    sample = world.sample(2)
    assert np.allclose(sample.pattern, world.objects.latents[2])


def test_a_sense_sees_only_its_subspace():
    config = replace(Config(), sense_noise=0.0)
    world = SensoryWorld(config, 0)
    first, second = world.sample(0, 0), world.sample(0, 1)
    latent = world.objects.latents[0]
    expected = np.sqrt(config.sense_dim / config.dim)
    assert abs(first.pattern @ latent - expected) < 0.15
    assert first.pattern @ second.pattern < 0.95


def test_objects_have_their_own_parts_unless_the_pool_is_small():
    assert len({p for m in SensoryWorld(Config(), 0).objects.members for p in m}) == 12
    shared = SensoryWorld(replace(Config(), part_pool=4), 0).objects.members
    assert len({p for m in shared for p in m}) <= 4


def test_a_part_view_is_the_part():
    config = replace(Config(), senses=1, sense_dim=Config().dim, sense_noise=0.0)
    world = SensoryWorld(config, 0)
    sample = world.sample(1, part=2)
    assert np.allclose(sample.pattern, world.objects.parts[world.objects.members[1][2]])


def test_the_world_is_seeded_and_leaves_the_system_alone():
    a, b = SensoryWorld(Config(), 3), SensoryWorld(Config(), 3)
    assert np.allclose(a.sample().pattern, b.sample().pattern)
    system = CognitiveSystem(Config(), seed=3)
    before = system.rng.bit_generator.state
    SensoryWorld(Config(), 3).sample()
    assert system.rng.bit_generator.state == before
