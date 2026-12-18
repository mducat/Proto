"""The pages of every experiment written as text, rendered one by one on the GPU when no other process uses it, and an
index of them by family.

    .venv\\Scripts\\python -m proto.lif.lang pages                 # every experiment without a page yet, newest first
    .venv\\Scripts\\python -m proto.lif.lang pages L118 L119 --fresh
    .venv\\Scripts\\python -m proto.lif.lang pages --index         # only the index, from the pages already written
    .venv\\Scripts\\python -m proto.lif.lang pages --redraw        # the pages written drawn again from the cache (no GPU)
    .venv\\Scripts\\python -m proto.jobs start pages -- .venv\\Scripts\\python -m proto.lif.lang pages

Before each experiment it waits until no other Python process has been on the GPU for `--quiet` minutes in a row
(`nvidia-smi --query-compute-apps`; on Windows the list holds every process with a context on the GPU, so only Python
processes count: a game or the desktop does not hold the GPU back), then runs `view ID --gpu --seed 0` in a process of
its own (this one never touches the GPU), once the machine has `--free` GB of memory; a render that holds more
than `--max-gb` (12), or leaves the machine under 2 GB, is cut and put last: once the lighter pages are done, it
is made again on the main condition's first `--short` seconds, with twice `--free` (5 GB) at hand. An experiment that fails or passes `--timeout` minutes is written down and
skipped; one with a page is skipped unless `--fresh`. The pages go to `results/traces/lif/<family>/`
(`experiments.ids.pages_folder`), the log of each run beside it (`.log`), and `results/traces/index.html` lists them.
A page asked again comes from the cache in seconds (`viewer.view`), so a run cut short loses only the experiment it
was on.
"""

from __future__ import annotations

import argparse
import html
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from ..experiments.ids import TRACES, index, label, pages_folder, short_marker, stem


def gpu_users() -> list[str]:
    """The Python processes with a context on the GPU, as `pid name`; [] when nvidia-smi cannot be asked (then the
    GPU is taken to be free)."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=60).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    users = []
    for line in out.splitlines():
        pid, _, name = line.partition(",")
        if "python" in name.lower() and pid.strip() != str(os.getpid()):
            users.append(f"{pid.strip()} {Path(name.strip()).name}")
    return users


def wait_for_gpu(quiet: float, every: float = 30.0) -> None:
    """Returns once no other Python process has been on the GPU for `quiet` minutes in a row (a queue of jobs leaves
    gaps of a few seconds between two runs: they are not taken for a free GPU)."""
    free_since, said = None, None
    while True:
        users = gpu_users()
        now = time.monotonic()
        if users:
            free_since = None
            if said != users:
                print(f"{datetime.now():%H:%M} GPU in use by {', '.join(users)}: waiting", flush=True)
                said = users
        else:
            free_since = free_since or now
            if now - free_since >= quiet * 60:
                return
        time.sleep(every)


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
    snap = k32.CreateToolhelp32Snapshot(2, 0)
    children: dict[int, list[int]] = {}
    entry = Entry()
    entry.size = ctypes.sizeof(Entry)
    more = k32.Process32First(snap, ctypes.byref(entry))
    while more:
        children.setdefault(entry.parent, []).append(entry.pid)
        more = k32.Process32Next(snap, ctypes.byref(entry))
    k32.CloseHandle(snap)
    total, todo, seen = 0, [pid], set()
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        todo += children.get(p, [])
        handle = k32.OpenProcess(0x1000 | 0x0010, False, p)  # query limited information, read
        if handle:
            counters = Counters()
            counters.cb = ctypes.sizeof(Counters)
            if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
                total += counters.private
            k32.CloseHandle(handle)
    return total / 2**30


def wait_for_memory(free: float, every: float = 30.0) -> None:
    """Returns once the machine has `free` GB of physical memory and twice that of commit available."""
    said = False
    while True:
        avail, commit = memory()
        if avail >= free and commit >= 2 * free:
            return
        if not said:
            print(f"{datetime.now():%H:%M} {avail:.0f} GB free, {commit:.0f} GB of commit: waiting for {free:.0f} GB",
                  flush=True)
            said = True
        time.sleep(every)


def order(ident: str) -> tuple:
    """L120 before L119 before L66.3 before L66.2: the newest first (the gate experiments, G.., before the L..)."""
    m = re.fullmatch(r"([LG])(\d+)([a-z]?)(.*)", ident)
    return (m.group(1), -int(m.group(2)), m.group(3), m.group(4)) if m else ("~", 0, ident, "")


def page_of(folder: Path, seed: int) -> Path:
    return pages_folder(folder) / f"{stem(folder)}_s{seed}.html"


def render(ident: str, folder: Path, args, short: bool = False) -> str:
    """One experiment's page, in a process of its own; what became of it, in a few words. The run keeps every spike
    (L113's whole protocol took 36 GB): the process is watched, and cut when it holds more than `--max-gb` or the
    machine falls under 2 GB free; cut so, the page is made again `short` (the main condition, its first
    `--short` seconds)."""
    out = page_of(folder, args.seed)
    log = out.with_suffix(".log")
    out.parent.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "proto.lif.lang", "view", ident, "--gpu", "--seed", str(args.seed)]
    command += ["--all"] if args.all and not short else []
    command += ["--until", str(args.short * 1000)] if short else []
    command += ["--fresh"] if args.fresh else []
    began = time.perf_counter()
    print(f"{datetime.now():%H:%M} {ident}: rendering" + (f" (main condition, first {args.short:.0f} s)" if short else ""),
          flush=True)
    code, peak = None, 0.0
    with open(log, "w", encoding="utf-8") as written:
        child = subprocess.Popen(command, stdout=written, stderr=subprocess.STDOUT,
                                 env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        while child.poll() is None:
            time.sleep(10)
            held, (avail, _) = tree_memory(child.pid), memory()
            peak = max(peak, held)
            if held > args.max_gb or avail < 2.0:
                code = f"memory: {held:.0f} GB held, {avail:.1f} GB left on the machine"
            elif time.perf_counter() - began > args.timeout * 60:
                code = "timeout"
            if code is not None:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)], capture_output=True)
                child.wait()
                break
        code = child.returncode if code is None else code
    minutes = (time.perf_counter() - began) / 60
    if code == 0 and out.is_file():
        what = f"page {out.stat().st_size / 1e6:.0f} MB in {minutes:.0f} min, {peak:.0f} GB at most" + \
               (f" (main condition, first {args.short:.0f} s)" if short else "")
    elif code == "timeout":
        what = f"cut after {args.timeout:.0f} min (log: {log.name})"
    elif isinstance(code, str):
        what = f"cut ({code}) after {minutes:.0f} min"
    else:
        what = f"failed ({code}) after {minutes:.0f} min (log: {log.name})"
    print(f"{datetime.now():%H:%M} {ident}: {what}", flush=True)
    if isinstance(code, str) and code.startswith("memory") and not short:
        return "memory"                                  # the loop puts it last, to be made short
    return what


def write_index(seed: int, notes: dict[str, str] | None = None) -> Path:
    """results/traces/index.html: every experiment by family, its page linked when there is one."""
    notes = notes or {}
    families: dict[str, list[tuple[str, Path]]] = {}
    for ident, folder in index().items():
        families.setdefault(pages_folder(folder).name, []).append((ident, folder))
    rows = []
    for family in sorted(families):
        rows.append(f"<h2>{html.escape(family)}</h2><ul>")
        for ident, folder in sorted(families[family], key=lambda p: order(p[0])):
            page = page_of(folder, seed)
            name = html.escape(label(folder))
            if page.is_file():
                link = page.relative_to(TRACES).as_posix()
                size = f"{page.stat().st_size / 1e6:.0f} MB"
                marker = short_marker(page)
                short = f' <b class="short">short: {html.escape(marker.read_text(encoding="utf-8"))}</b>' \
                    if marker.is_file() else ""
                rows.append(f'<li><a href="{link}">{name}</a>{short} <span>{size}</span></li>')
            else:
                note = notes.get(ident, "no page yet")
                rows.append(f"<li>{name} <span>{html.escape(note)}</span></li>")
        rows.append("</ul>")
    out = TRACES / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Pages of the experiments</title>
<style>
body {{ font:14px/1.5 system-ui, sans-serif; margin:24px 32px; max-width:960px; color:#1d1d1f; background:#fbfaf7; }}
@media (prefers-color-scheme: dark) {{ body {{ color:#ececec; background:#17181b; }} a {{ color:#6ea0ff; }} }}
h1 {{ font-size:19px; }} h2 {{ font-size:15px; margin:18px 0 4px; }} ul {{ margin:0; padding-left:20px; }}
span {{ color:#888; font-size:12px; margin-left:6px; }}
.short {{ color:#b26b00; font-size:12px; font-weight:600; margin-left:6px; }}
</style></head><body>
<h1>Pages of the experiments written as text (seed {seed})</h1>
<p>Written by <code>python -m proto.lif.lang pages</code>, {datetime.now():%Y-%m-%d %H:%M}. Newest first in each family.</p>
{"".join(rows)}
</body></html>
""", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m proto.lif.lang pages", description=__doc__.split("\n\n")[0])
    parser.add_argument("ids", nargs="*", help="experiments by id (all by default)")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--fresh", action="store_true", help="render again the pages already written")
    parser.add_argument("--all", action="store_true", help="every condition of each protocol (by default the main one)")
    parser.add_argument("--quiet", type=float, default=1.0, help="minutes the GPU must stay free before a run")
    parser.add_argument("--timeout", type=float, default=120.0, help="minutes after which a run is cut")
    parser.add_argument("--max-gb", type=float, default=12.0, help="GB a render may hold before it is cut")
    parser.add_argument("--free", type=float, default=5.0, help="GB free on the machine before a render starts")
    parser.add_argument("--short", type=float, default=300.0,
                        help="seconds of the main condition rendered when the whole run did not fit in memory")
    parser.add_argument("--index", action="store_true", help="write the index only")
    parser.add_argument("--redraw", action="store_true",
                        help="draw the pages already written again from the cache, with the page's code as it is now "
                             "(no GPU, no wait); a page whose run is not kept is left as it is")
    args = parser.parse_args(argv)
    known = {i: f for i, f in index().items() if (f / "circuit.protocol").is_file()}  # a page needs a protocol
    if args.index:
        print(write_index(args.seed))
        return
    wanted = {i.upper(): i for i in args.ids}
    chosen = [i for i in sorted(known, key=order) if not wanted or i.upper() in wanted]
    missing = set(wanted) - {i.upper() for i in chosen}
    if missing:
        raise SystemExit(f"no experiment {', '.join(sorted(missing))}")
    notes: dict[str, str] = {}
    if args.redraw:
        for ident in chosen:
            page = page_of(known[ident], args.seed)
            if page.is_file():
                short = short_marker(page).read_text(encoding="utf-8") if short_marker(page).is_file() else ""
                first = re.search(r"first (\d+) s", short)    # a short page is drawn again as short as it was
                def again(every: bool):  # a page made before 2026-12-17 holds every condition: drawn so if kept
                    return subprocess.run([sys.executable, "-m", "proto.lif.lang", "view", ident, "--gpu", "--seed",
                                           str(args.seed), "--cached-only"] + (["--all"] if every else [])
                                          + (["--until", str(int(first.group(1)) * 1000)] if first else []),
                                          capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                done = again(not ("main condition" in short or first))
                if done.returncode == 3 and not args.all:
                    done = again(False)
                print(f"{ident}: {'redrawn' if done.returncode == 0 else 'left as it was (no run kept)' if done.returncode == 3 else f'failed ({done.returncode})'}",
                      flush=True)
        print(f"index: {write_index(args.seed)}")
        return
    todo = [i for i in chosen if args.fresh or not page_of(known[i], args.seed).is_file()]
    print(f"{len(todo)} pages to render of {len(chosen)}: {', '.join(todo)}", flush=True)
    later: list[str] = []                                # cut for memory: made short once the others are done
    for ident in todo:
        wait_for_gpu(args.quiet)
        wait_for_memory(args.free)
        what = render(ident, known[ident], args)
        if what == "memory":
            later.append(ident)
            print(f"{datetime.now():%H:%M} {ident}: put last, to be made short when the lighter pages are done",
                  flush=True)
            what = "cut for memory: to be made short"
        notes[ident] = what
        write_index(args.seed, notes)
    for ident in later:
        wait_for_gpu(args.quiet)
        wait_for_memory(2 * args.free)
        notes[ident] = render(ident, known[ident], args, short=True)
        write_index(args.seed, notes)
    print(f"index: {write_index(args.seed, notes)}", flush=True)


if __name__ == "__main__":
    main()
