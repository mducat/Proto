"""Computational experiments for 'On the Computability of Consciousness'."""

from .config import Config
from .parallel import parallel_map, prefer_fast_cores
from .core.system import CognitiveSystem, Stimulus

__all__ = ["CognitiveSystem", "Config", "Stimulus", "parallel_map"]

prefer_fast_cores()  # here so that it also covers every worker process, which imports this
