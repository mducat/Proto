"""Print the circuit of the spiking agent (four concepts in two areas, two of them with goals)."""

from dataclasses import replace

from . import binding_config, describe

print(describe(replace(binding_config(), concepts=4, goals=(2, 3), association_groups=(0, 0, 1, 1))).summary())
