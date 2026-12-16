"""Running experiments faster without changing what they compute."""

import ctypes
import os
import sys
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor
from typing import Any

_pool: ProcessPoolExecutor | None = None


def prefer_fast_cores() -> bool:
    """Ask Windows not to treat this process as low-priority background work.

    Otherwise, after about 3 s, it moves a process that isn't in the foreground to the
    efficiency cores, and a step takes 2.5 times as long on an i9-14900HX. Returns whether
    the request was accepted. Elsewhere it does nothing.
    """
    if sys.platform != "win32":
        return False

    class PowerThrottlingState(ctypes.Structure):
        _fields_ = [
            ("version", ctypes.c_ulong),
            ("control_mask", ctypes.c_ulong),
            ("state_mask", ctypes.c_ulong),
        ]

    process_power_throttling = 4
    execution_speed = 1
    state = PowerThrottlingState(1, execution_speed, 0)  # controlled, and turned off
    kernel32 = ctypes.WinDLL("kernel32")
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.SetProcessInformation.argtypes = [
        ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_ulong,
    ]
    return bool(kernel32.SetProcessInformation(
        kernel32.GetCurrentProcess(), process_power_throttling, ctypes.byref(state), ctypes.sizeof(state),
    ))


def parallel_map(function: Callable[[Any], Any], items: Iterable[Any]) -> list[Any]:
    """Apply a function to each item in worker processes, and return results in item order.

    Each system has its own seeded generator, so a result doesn't depend on which worker
    ran it or when. The function must be defined at module level, or be a `partial` of one.
    """
    global _pool
    if _pool is None:
        # One process per seed already uses the cores. BLAS threads would only compete.
        os.environ["OPENBLAS_NUM_THREADS"] = "1"
        # PROTO_WORKERS caps the processes: a large circuit on Brian2 keeps its spikes and holds GBs a run.
        workers = int(os.environ.get("PROTO_WORKERS") or max(1, (os.cpu_count() or 1) * 3 // 4))
        _pool = ProcessPoolExecutor(max_workers=workers)
    return list(_pool.map(function, items))
