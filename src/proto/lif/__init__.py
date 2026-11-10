"""A spiking (LIF) version of the core, built with Brian2. See core.py."""

from .config import LIFConfig, binding_config, competitive_config, end_cell_config, interrupt_config, saturating_config
from .circuit import Circuit, Population, Projection, describe
from .core import LIFCore, State, Stimulus

__all__ = ["Circuit", "Population", "Projection", "describe", "binding_config", "competitive_config", "end_cell_config", "interrupt_config", "LIFConfig", "saturating_config", "LIFCore", "State", "Stimulus"]
