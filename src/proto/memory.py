"""The memory of the machine and of a process with its descendants (Windows): what `proto.jobs` and the page renderer watch."""

from __future__ import annotations


def memory() -> tuple[float, float]:
    """The machine's free memory, in GB: (physical available, commit available)."""
    import ctypes

    class Status(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                    ("avail", ctypes.c_ulonglong), ("total_commit", ctypes.c_ulonglong),
                    ("avail_commit", ctypes.c_ulonglong), ("total_virtual", ctypes.c_ulonglong),
                    ("avail_virtual", ctypes.c_ulonglong), ("avail_extended", ctypes.c_ulonglong)]

    status = Status()
    status.length = ctypes.sizeof(Status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return float("inf"), float("inf")
    return status.avail / 2**30, status.avail_commit / 2**30


def tree_memory(pid: int) -> float:
    """The private memory (GB) of a process and all its descendants (a venv's python.exe starts another)."""
    import ctypes
    from ctypes import wintypes

    class Entry(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("usage", wintypes.DWORD), ("pid", wintypes.DWORD),
                    ("heap", ctypes.c_void_p), ("module", wintypes.DWORD), ("threads", wintypes.DWORD),
                    ("parent", wintypes.DWORD), ("priority", ctypes.c_long), ("flags", wintypes.DWORD),
                    ("exe", ctypes.c_char * 260)]

    class Counters(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + \
                   [(n, ctypes.c_size_t) for n in ("peak_ws", "ws", "qpp", "qp", "qnpp", "qnp", "pagefile",
                                                    "peak_pagefile", "private")]

    k32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
    k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    k32.OpenProcess.restype = wintypes.HANDLE
    k32.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(ctypes.c_ulonglong)] * 4
    snap = k32.CreateToolhelp32Snapshot(2, 0)
    children: dict[int, list[int]] = {}
    entry = Entry()
    entry.size = ctypes.sizeof(Entry)
    more = k32.Process32First(snap, ctypes.byref(entry))
    while more:
        children.setdefault(entry.parent, []).append(entry.pid)
        more = k32.Process32Next(snap, ctypes.byref(entry))
    k32.CloseHandle(snap)
    total, todo, seen = 0, [(pid, 0)], set()
    while todo:
        p, parent_born = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        handle = k32.OpenProcess(0x1000 | 0x0010, False, p)  # query limited information, read
        if not handle:
            continue
        times = [ctypes.c_ulonglong() for _ in range(4)]
        k32.GetProcessTimes(handle, *map(ctypes.byref, times))
        born = times[0].value
        # Windows gives a dead process's id to a new one, and an orphan keeps its dead parent's: a process older than
        # its parent is an orphan of another, not ours.
        if born >= parent_born:
            counters = Counters()
            counters.cb = ctypes.sizeof(Counters)
            if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                total += counters.private
            todo += [(c, born) for c in children.get(p, [])]
        k32.CloseHandle(handle)
    return total / 2**30
