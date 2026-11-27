"""Keep the computer from sleeping while a run is going, and only then.

On Windows, `awake()` asks the system not to sleep (`SetThreadExecutionState`, ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
for as long as the block runs, and gives back the state it found when the block ends, by error too. The request
belongs to the process: if the run is killed, Windows drops it, so no power setting is ever changed. The screen may
still turn off. Elsewhere it does nothing."""

from __future__ import annotations

import sys
from contextlib import contextmanager

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


@contextmanager
def awake():
    """The system kept awake while the block runs (Windows only)."""
    if sys.platform != "win32":
        yield
        return
    import ctypes

    set_state = ctypes.windll.kernel32.SetThreadExecutionState
    set_state.restype = ctypes.c_uint32
    set_state.argtypes = [ctypes.c_uint32]
    before = set_state(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
    try:
        yield
    finally:
        set_state(before if before else ES_CONTINUOUS)
