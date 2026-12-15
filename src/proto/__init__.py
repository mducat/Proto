"""Computational experiments for 'On the Computability of Consciousness': the rate model (`rate`) and the spiking core (`lif`)."""

from .parallel import parallel_map, prefer_fast_cores

__all__ = ["parallel_map"]

prefer_fast_cores()  # here so that it also covers every worker process, which imports this
