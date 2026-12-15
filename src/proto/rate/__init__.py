"""The rate model (essay §2 to §5, §9.7): the loop (the mesh, inhibition, the workspace, the recorder, the input
channels, and the step that joins them), its parameters (`config`), goals, senses and attention, role binding, the
agent that lives in a world of places, and the pages that replay a run (`viewers`)."""

from .config import Config
from .system import CognitiveSystem, Stimulus

__all__ = ["CognitiveSystem", "Config", "Stimulus"]
