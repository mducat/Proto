import sys
from functools import partial

import numpy as np
import pytest

from proto import parallel_map
from proto.rate import CognitiveSystem, Config, Stimulus
from proto.parallel import prefer_fast_cores


def final_activation(strength, seed):
    system = CognitiveSystem(Config(), seed=seed)
    pattern = np.random.default_rng(seed).normal(size=system.config.dim)
    system.run(50, [Stimulus(pattern, strength)])
    return system.mesh.activation.copy()


def test_parallel_runs_match_sequential_runs_in_seed_order():
    seeds = list(range(4))
    function = partial(final_activation, 0.8)
    sequential = [function(seed) for seed in seeds]
    parallel = parallel_map(function, seeds)
    for one, other in zip(sequential, parallel):
        assert np.array_equal(one, other)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows power throttling")
def test_windows_accepts_the_request_for_fast_cores():
    assert prefer_fast_cores()
