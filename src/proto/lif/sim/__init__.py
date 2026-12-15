"""What runs a circuit of motifs: Brian2 (`brian`), an NVIDIA GPU (`gpu`, with CuPy; its profiler `profile_gpu`),
or as logic with no neurons (`lite`). Here, what they share: an input's drive and its rate, and the event that puts
an agent at rest."""

import numpy as np

REST = "rest "  # an event named `rest <prefix>`: the populations whose names start so are at rest (on) or roused (off)
INPUT_DRIVE = 25.0  # mV of steady drive to an input that is on: about 47 Hz (20 neurons)
# an input's rate against its drive (mV, Hz): 20 neurons of LIFConfig(), the mean of 4 seeds over 2 s on the GPU
INPUT_RATES = ((12, 4.0), (14, 8.5), (16, 13.9), (18, 21.0), (20, 27.8), (22, 36.1), (25, 47.5), (28, 58.2),
               (32, 72.8), (36, 87.0), (40, 100.1), (45, 114.6), (50, 128.8), (60, 154.5), (70, 177.5), (80, 197.3),
               (100, 230.9))


def drive_for(hz: float) -> float:
    """The drive (mV) that makes an input fire at `hz`, from `INPUT_RATES` (4 to 231 Hz)."""
    mv, rates = zip(*INPUT_RATES)
    if not rates[0] <= hz <= rates[-1]:
        raise ValueError(f"an input's rate is {rates[0]:g} to {rates[-1]:g} Hz (INPUT_RATES), not {hz:g}")
    return float(np.interp(hz, rates, mv))


def _on(on, strength: float) -> tuple[bool, float]:
    """`set`'s `on`: True or False (or 1 and 0), or a drive in mV as a float (on, at that drive)."""
    if isinstance(on, float) and on:
        return True, on
    return bool(on), strength
