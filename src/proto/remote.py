"""A run on a rented GPU (Lium.io), from the renting of the machine to its removal.

    python -m proto.remote machines                                    # the machines that would do, the cheapest first
    python -m proto.remote run --hours 2 --env S10_SEEDS=0:4 -- python -m proto.lif.lang run FOLDER --gpu
    python -m proto.remote pods                                        # what is rented now, and what is left to spend
    python -m proto.jobs start NAME --ram 1 --out FILE -- python -m proto.remote run --hours 2 -- python -m ...

`run` rents a machine, sends the working tree's `src/` and `experiments/` (what git tracks or would track; no history,
no docs, no results, no key), installs, runs the command, prints what it prints, brings back `results/`, and removes the
machine, whether the command ended well or not. No machine is rented that could bring
the day over `DAILY`, counting every thread's, or that the balance would not pay to its `--hours`. **`--hours` is given to Lium at the renting**: the machine is removed
then even if this PC is off, and what was not brought back is lost (`results/` comes back every 5 minutes).

Needs the `lium` command in a venv of its own, `.venv-lium` (or its path in `LIUM`), and the login `lium init` keeps in
the home folder. See `docs/tools.md`, "A rented GPU"."""

from __future__ import annotations

import argparse
import io
import json
import os
import shlex
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DAILY = 2.0  # $ a day (of Lium's, UTC) for all the project's threads together (Mathias, 2026-12-30)
LOW, MARGIN = 3.0, 0.10  # $: under LOW left for new machines, Mathias is told to top up; MARGIN for what Lium has yet to
# take (it takes every 5 minutes). At 0 the machines are stopped 2 minutes later and what they ran is lost
GPU, RAM_GB = "RTX3090", 30  # Lium gives a machine of 32 GB as 30 or 31
BATCH_NEURONS = 1_000_000  # in a batch of `--gpu` there: an RTX 3090 goes on gaining where the 4070 Laptop stops (`docs/tools.md`)
SENT = ("src", "experiments", "pyproject.toml", "README.md")
PACKAGES = ("numpy", "brian2", "cython", "cupy-cuda12x", "pytest", "setuptools")  # at the versions installed here
KEY = Path.home() / ".ssh" / "lium_ed25519"  # made for the rented machines only
REFUSED = ROOT / "results" / "scratch" / "remote_refused.txt"  # the machines that shut us out, one a line: its id, when; a line taken out lets it in again
FETCH_EVERY = 300.0  # seconds
PATIENCE, PAUSE = 600.0, 30.0  # seconds: how long a machine that refuses the connection is asked again, and how often
INSTALL = """set -e
cd /root/proto; export UV_CACHE_DIR=$PWD/.uvcache UV_PYTHON_INSTALL_DIR=$PWD/.uvpython
python3 -m venv .uv; .uv/bin/pip install -q uv; .uv/bin/uv venv -q --python {python} .venv
.uv/bin/uv pip install -q --python .venv/bin/python {packages}
.uv/bin/uv pip install -q --python .venv/bin/python --no-deps -e .
.venv/bin/python -c 'import cupy; cupy.zeros(1).sum()'"""


def lium(*args: str) -> str:
    exe = os.environ.get("LIUM") or str(ROOT / ".venv-lium" / ("Scripts/lium.exe" if sys.platform == "win32" else "bin/lium"))
    done = subprocess.run([exe, *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUTF8": "1"})
    if done.returncode:
        raise SystemExit(f"lium {args[0]} failed ({done.returncode}): {done.stderr.strip()[-1500:]}")
    return done.stdout


def machines(gpu: str = GPU, ram: float = RAM_GB) -> list[dict]:
    """Whole machines with one such GPU and enough memory, the cheapest first; at one price the most memory."""
    nodes = json.loads(lium("ls", "--gpu", gpu, "--json"))
    nodes = [n for n in nodes if n["gpu_count"] == 1 and (n["ram_gb"] or 0) >= ram and n["gpu_type"] == gpu]
    return sorted(nodes, key=lambda n: (n["price_per_hour"], -n["ram_gb"]))


def faults() -> dict[str, str]:
    """Our machines, past and present, whose GPU Lium said had stopped responding: its pod's id, and when (UTC)."""
    told = json.loads(lium("audit", "--json", "--limit", "1000"))
    told = told if isinstance(told, list) else next(v for v in told.values() if isinstance(v, list))
    return {e["pod_id"]: e["created_at"][:16] for e in told if "pod-gpu-drop" in (e.get("sub_event_type") or "")}


def faulty() -> set[str]:
    """The machines themselves, which another pod may be offered (Lium's `executor_id`, a node's `id` in `ls`)."""
    said = faults()
    return {p["executor_id"] for p in json.loads(lium("billing", "history", "--format", "json"))["pods"] if p["pod_id"] in said}


def refused() -> set[str]:
    """The machines (`executor_id`) where a run of ours was given up because the connection was refused or failed."""
    return {line.split()[0] for line in REFUSED.read_text("utf-8").splitlines() if line.strip()} if REFUSED.exists() else set()


def refuse(pod: Pod) -> None:
    """Lium's ledger does not say it, so it is kept here."""
    pods = json.loads(lium("billing", "history", "--format", "json"))["pods"]
    node = next((p["executor_id"] for p in pods if p["pod_id"] == pod.id), None)
    if node and node not in refused():
        REFUSED.parent.mkdir(parents=True, exist_ok=True)
        with REFUSED.open("a", encoding="utf-8") as f:
            f.write(f"{node} {datetime.now(timezone.utc):%Y-%m-%dT%H:%M}Z pod {pod.id} at {pod.at}\n")
        print(f"REFUSED: machine {node} is not rented again ({REFUSED.relative_to(ROOT).as_posix()})", file=sys.stderr, flush=True)


def archive() -> bytes:
    """The working tree's code, with the commit it stands on (`COMMIT.json`, read by the rows of a run)."""
    from .lif.lang.runner.rows import code

    names = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "-co", "--exclude-standard", "--", *SENT],
                           capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:gz") as tar:
        for name in sorted({n for n in names if n}):
            if (ROOT / name).is_file():
                info = tar.gettarinfo(ROOT / name, name)
                info.uid = info.gid = 0
                info.uname = info.gname = ""
                with open(ROOT / name, "rb") as f:
                    tar.addfile(info, f)
        about = json.dumps(code()).encode()
        info = tarfile.TarInfo("COMMIT.json")
        info.size = len(about)
        tar.addfile(info, io.BytesIO(about))
    return out.getvalue()


class Unreachable(RuntimeError):
    """The connection failed or was refused: nothing is known of the run, which goes on alone on its machine."""


def patiently(ask, *args):
    """`ask(*args)`, asked again while the machine can't be reached, for `PATIENCE` at most. The machine's own end,
    given to Lium at the renting, does not move: waiting costs nothing past `--hours`."""
    since = time.monotonic()
    while True:
        try:
            return ask(*args)
        except Unreachable as e:
            if time.monotonic() - since > PATIENCE:
                raise
            print(f"{datetime.now():%H:%M:%S} not reached, asked again in {PAUSE:g} s: {e}", file=sys.stderr, flush=True)
            time.sleep(PAUSE)


class Pod:
    def __init__(self, about: dict):
        self.id, self.price = about["id"], about["price_per_hour"]
        self.at, self.port = about["ip"], str(about["ports"]["22"])

    def ssh(self, script: str, data: bytes = b"", tries: int = 4) -> subprocess.CompletedProcess:
        """A script run by bash on the machine; tried again when the connection fails (ssh's own code, 255)."""
        known = KEY.with_name(f"known_hosts_{KEY.name}")
        for k in range(tries):
            done = subprocess.run(["ssh", "-i", str(KEY), "-p", self.port, "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes",
                                   "-o", "ConnectTimeout=20", "-o", "ServerAliveInterval=15", "-o", "ForwardAgent=no",
                                   "-o", "StrictHostKeyChecking=accept-new", "-o", f"UserKnownHostsFile={known.as_posix()}",
                                   "-o", f"HostKeyAlias={self.id}", f"root@{self.at}", "bash -c " + shlex.quote(script)],
                                  input=data, capture_output=True)
            if done.returncode != 255:
                break
            time.sleep(5 * 2 ** k)
        return done

    def do(self, script: str, data: bytes = b"") -> bytes:
        done = self.ssh(script, data)
        if done.returncode:
            raise (Unreachable if done.returncode == 255 else RuntimeError)(f"on the machine ({done.returncode}): {done.stderr.decode('utf-8', 'replace')[-1500:]}")
        return done.stdout


def day() -> tuple[float, float]:
    """What the account has paid today by Lium's own ledger, and what the machines rented now may still cost before
    their removal: every thread's, since all rent on the one account."""
    now = datetime.now(timezone.utc)
    ledger = json.loads(lium("billing", "history", "--format", "json"))
    paid = sum(d["amount"] for pod in ledger["pods"] for d in pod["days"] if d["billing_day"] == f"{now:%Y-%m-%d}")
    open_, ahead = json.loads(lium("ps", "--format", "json")), 0.0
    for pod in open_:
        end = pod.get("removal_scheduled_at")
        left = (datetime.fromisoformat(end).replace(tzinfo=timezone.utc) - now).total_seconds() / 3600 if end else 24.0
        ahead += max(left, 0.0) * pod["price_per_hour"]
    return paid, ahead


def free(ahead: float) -> float:
    """What the balance leaves for a new machine, those rented now paid to their removal; says so when it is low."""
    left = json.loads(lium("balance", "--json"))["balance_usd"] - ahead - MARGIN
    if left < LOW:
        print(f"LOW BALANCE: ${left:.2f} left at Lium for new machines, under ${LOW:g}. Tell Mathias to top it up "
              "(lium.io, account menu, Billing, Top up)", file=sys.stderr, flush=True)
    return left


def rent(gpu: str, hours: float, ram: float, avoid: tuple[str, ...] = ()) -> Pod:
    bad = faulty() | refused()
    found = [n for n in machines(gpu, ram) if n["id"] not in bad and not n["id"].startswith(tuple(avoid))]
    if not found:
        raise SystemExit(f"no machine free with one {gpu} and {ram:g} GB of memory, but for those left out (a faulty GPU, a refused connection, --avoid)")
    node = found[0]
    (paid, ahead), asked = day(), hours * node["price_per_hour"]
    if paid + ahead + asked > DAILY:
        raise SystemExit(f"not rented: ${paid:.2f} paid today, up to ${ahead:.2f} for the machines rented now, up to "
                         f"${asked:.2f} for this one: over ${DAILY:g} a day. Ask for fewer --hours, or wait")
    left = free(ahead)
    if asked > left:
        raise SystemExit(f"not rented: up to ${asked:.2f} for this machine, and the balance leaves ${left:.2f} once those "
                         "rented now are paid to their end. Ask for fewer --hours, or have the account topped up")
    told = json.loads(lium("up", node["id"], "--name", "proto", "--ttl", f"{max(1, round(hours * 60))}m", "--no-backup",
                           "-y", "--json", "--timeout", "600"))
    pod = Pod(told["pod"])
    print(f"rented: {node['gpu_type']}, {node['ram_gb']} GB, {node['cpu_count']} threads, {node['country_code']}, "
          f"${pod.price:g} an hour, removed at {told['termination_time']} at the latest", file=sys.stderr, flush=True)
    return pod


def install(pod: Pod) -> None:
    from importlib.metadata import version

    pod.do("mkdir -p /root/proto && tar xz --no-same-owner -C /root/proto", archive())
    wanted = " ".join(f"'{p}{'[ctk]' if p.startswith('cupy') else ''}=={version(p)}'" for p in PACKAGES)
    pod.do(INSTALL.format(packages=wanted, python=f"{sys.version_info[0]}.{sys.version_info[1]}"))


def fetch(pod: Pod) -> None:
    """`results/` of the machine over this one's: new files there, and those the run writes again."""
    data = pod.do("cd /root/proto && mkdir -p results && tar cz --exclude=results/scratch --exclude=results/traces results")
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        rows = [m for m in tar if m.isfile() and m.name.startswith("results/tuning/") and m.name.endswith(".jsonl")]
        names = {m.name for m in rows}
        tar.extractall(ROOT, members=[m for m in tar if m.name not in names], filter="data")  # nothing outside this folder, no links out of it
        for m in rows:  # rows are added to at both ends: those of there that are not here yet, none of here's lost
            here = ROOT / m.name
            have = here.read_bytes().splitlines() if here.exists() else []
            new = [line for line in tar.extractfile(m).read().splitlines() if line not in set(have)]
            if ".." not in m.name and new:
                here.parent.mkdir(parents=True, exist_ok=True)
                with here.open("ab") as f:
                    f.write(b"".join(line + b"\n" for line in new))


def follow(pod: Pod, command: list[str], env: dict) -> int:
    """The command run on the machine, apart from the connection; what it prints printed here; its exit code."""
    line = " ".join(map(shlex.quote, [".venv/bin/python" if command[0] == "python" else command[0], *command[1:]]))
    sets = " ".join(shlex.quote(f"{k}={v}") for k, v in {"PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1",
                                                                   "PROTO_BATCH_NEURONS": str(BATCH_NEURONS), **env}.items())
    script = f"cd /root/proto; env {sets} {line} >/root/out 2>/root/err </dev/null; echo $? >/root/code"
    pod.do("rm -f /root/code; setsid nohup bash -c " + shlex.quote(script) + " >/dev/null 2>&1 </dev/null &")
    return watch(pod)


def watch(pod: Pod, every: float = 10.0) -> int:
    read, fetched = 0, time.monotonic()
    while True:
        ended = patiently(pod.do, "cat /root/code 2>/dev/null || true").strip()  # before the output, so that none is missed
        new = patiently(pod.do, f"tail -c +{read + 1} /root/out 2>/dev/null || true")
        read += len(new)
        sys.stdout.buffer.write(new)
        sys.stdout.flush()
        if ended:
            sys.stderr.write(patiently(pod.do, "tail -c 20000 /root/err").decode("utf-8", "replace"))
            return int(ended)
        if time.monotonic() - fetched > FETCH_EVERY:
            patiently(fetch, pod)
            fetched = time.monotonic()
        time.sleep(every)


def run(command: list[str], env: dict, gpu: str, hours: float, ram: float, avoid: tuple[str, ...] = ()) -> int:
    if any("KEY" in k.upper() or "TOKEN" in k.upper() or "SECRET" in k.upper() for k in env):
        raise SystemExit("no key goes to a rented machine")
    start, pod = time.monotonic(), rent(gpu, hours, ram, avoid)

    def played() -> int:
        install(pod)
        print(f"installed after {time.monotonic() - start:.0f} s", file=sys.stderr, flush=True)
        return follow(pod, command, env)

    return to_the_end(pod, played, start)


def attach(name: str) -> int:
    """A run whose follower was stopped here goes on alone on its machine: followed again, to the same end."""
    pod = next((p for p in json.loads(lium("ps", "--json")) if p["id"].startswith(name)), None)
    if pod is None:
        raise SystemExit(f"no machine rented now has an id that starts with {name}")
    return to_the_end(pod := Pod(pod), lambda: watch(pod), time.monotonic())


def to_the_end(pod: Pod, played, start: float) -> int:
    """`played` (its exit code), the results brought back, the machine removed whatever happened."""
    shut = False
    try:
        began = time.monotonic()
        code = played()
        print(f"ran {time.monotonic() - began:.0f} s, exit code {code}", file=sys.stderr, flush=True)
        patiently(fetch, pod)
        return code
    except Unreachable:
        shut = True
        raise
    finally:
        print(lium("rm", pod.id, "--name-only", "-y").strip(), file=sys.stderr)
        spent = (time.monotonic() - start) / 3600 * pod.price
        print(f"about ${spent:.3f}", file=sys.stderr, flush=True)
        try:
            if shut:
                refuse(pod)
            free(day()[1])  # tells when the balance has become low
            if when := faults().get(pod.id):
                print(f"GPU FAULT: Lium says this machine's GPU stopped responding at {when} UTC. Play a few of the run's "
                      "seeds again elsewhere before its numbers are used", file=sys.stderr, flush=True)
        except SystemExit as e:  # Lium not answering: the run's own end is what counts
            print(e, file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    command = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser(prog="python -m proto.remote", description=__doc__.split("\n")[0])
    p.add_argument("do", choices=("machines", "run", "pods", "attach"))
    p.add_argument("pod", nargs="?", help="attach: the start of its id at Lium")
    p.add_argument("--gpu", default=GPU, help=f"its name at Lium ({GPU})")
    p.add_argument("--ram", type=float, default=RAM_GB, help=f"GB of memory at least ({RAM_GB})")
    p.add_argument("--hours", type=float, help="the machine is removed then, whatever happens here")
    p.add_argument("--avoid", action="append", default=[], metavar="ID", help="run: not this machine (its id, or the start of it, as `machines` gives it)")
    p.add_argument("--env", action="append", default=[], metavar="K=V")
    a = p.parse_args(argv[:argv.index("--")] if "--" in argv else argv)
    if any(not x for x in a.avoid):
        p.error("--avoid needs a machine's id")
    if a.do == "machines":
        out = faulty() | refused()
        for n in machines(a.gpu, a.ram):
            print(f"${n['price_per_hour']:.2f} an hour  {n['gpu_type']}  {n['ram_gb']} GB  {n['cpu_count']} threads  "
                  f"{n['country_code']}  {n['tier']}  {n['id'][:8]}  {n['huid']}{'  LEFT OUT' if n['id'] in out or n['id'].startswith(tuple(a.avoid)) else ''}")
        return 0
    if a.do == "pods":
        paid, ahead = day()
        print(lium("ps"), lium("balance"), sep="\n")
        print(f"today: ${paid:.2f} paid, up to ${ahead:.2f} more for the machines rented now, of ${DAILY:g} a day; "
              f"${free(ahead):.2f} left for new machines")
        return 0
    if a.do == "attach":
        return attach(a.pod or p.error("attach needs the machine's id"))
    if not command or not a.hours:
        p.error("run needs --hours, and the command after --")
    return run(command, dict(e.split("=", 1) for e in a.env), a.gpu, a.hours, a.ram, tuple(a.avoid))


if __name__ == "__main__":
    sys.exit(main())
