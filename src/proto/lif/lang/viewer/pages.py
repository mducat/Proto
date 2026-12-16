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
its own (this one never touches the GPU). An experiment that fails or passes `--timeout` minutes is written down and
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

from ..experiments.ids import TRACES, index, label, pages_folder, stem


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


def order(ident: str) -> tuple:
    """L120 before L119 before L66.3 before L66.2: the newest first."""
    m = re.fullmatch(r"L(\d+)([a-z]?)(.*)", ident)
    return (-int(m.group(1)), m.group(2), m.group(3)) if m else (0, ident, "")


def page_of(folder: Path, seed: int) -> Path:
    return pages_folder(folder) / f"{stem(folder)}_s{seed}.html"


def render(ident: str, folder: Path, args) -> str:
    """One experiment's page, in a process of its own; what became of it, in a few words."""
    out = page_of(folder, args.seed)
    log = out.with_suffix(".log")
    out.parent.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "proto.lif.lang", "view", ident, "--gpu", "--seed", str(args.seed)]
    command += ["--main"] if args.main else []
    command += ["--fresh"] if args.fresh else []
    began = time.perf_counter()
    print(f"{datetime.now():%H:%M} {ident}: rendering", flush=True)
    with open(log, "w", encoding="utf-8") as written:
        try:
            done = subprocess.run(command, stdout=written, stderr=subprocess.STDOUT, timeout=args.timeout * 60,
                                  env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            code = done.returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    minutes = (time.perf_counter() - began) / 60
    if code == 0 and out.is_file():
        what = f"page {out.stat().st_size / 1e6:.0f} MB in {minutes:.0f} min"
    elif code == "timeout":
        what = f"cut after {args.timeout:.0f} min (log: {log.name})"
    else:
        what = f"failed ({code}) after {minutes:.0f} min (log: {log.name})"
    print(f"{datetime.now():%H:%M} {ident}: {what}", flush=True)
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
                rows.append(f'<li><a href="{link}">{name}</a> <span>{size}</span></li>')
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
    parser.add_argument("--main", action="store_true", help="the main condition only (a lighter page)")
    parser.add_argument("--quiet", type=float, default=3.0, help="minutes the GPU must stay free before a run")
    parser.add_argument("--timeout", type=float, default=120.0, help="minutes after which a run is cut")
    parser.add_argument("--index", action="store_true", help="write the index only")
    parser.add_argument("--redraw", action="store_true",
                        help="draw the pages already written again from the cache, with the page's code as it is now "
                             "(no GPU, no wait); a page whose run is not kept is left as it is")
    args = parser.parse_args(argv)
    known = index()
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
            if page_of(known[ident], args.seed).is_file():
                done = subprocess.run([sys.executable, "-m", "proto.lif.lang", "view", ident, "--gpu", "--seed",
                                       str(args.seed), "--cached-only"] + (["--main"] if args.main else []),
                                      capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                print(f"{ident}: {'redrawn' if done.returncode == 0 else 'left as it was (no run kept)' if done.returncode == 3 else f'failed ({done.returncode})'}",
                      flush=True)
        print(f"index: {write_index(args.seed)}")
        return
    todo = [i for i in chosen if args.fresh or not page_of(known[i], args.seed).is_file()]
    print(f"{len(todo)} pages to render of {len(chosen)}: {', '.join(todo)}", flush=True)
    for ident in todo:
        wait_for_gpu(args.quiet)
        notes[ident] = render(ident, known[ident], args)
        write_index(args.seed, notes)
    print(f"index: {write_index(args.seed, notes)}", flush=True)


if __name__ == "__main__":
    main()
