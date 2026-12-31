"""What a step of worth pays when the worth is split over registers that do not hand over at the same moment (page of S17, "The last step, measured alone"). S13's signal alone, floor and closures included, worths given.

    python last_step.py run OUT.json [--registers 6] [--apart 10] [--changes 80]          (Brian2; some 6 minutes a core with six registers, 2 with one)
    python last_step.py read OUT.json ...

Six levels are played one after another: 1.5, 3, 4.5 and 6 mV, and a sibling of each of the last two. Each register holds an equal share of the level's worth and is told of the change `--apart` ms after the one before.
An input's change is applied on a grid of 50 ms: with 5 or 10 ms asked, the first register hands over and the five others follow together 45 to 50 ms later (the two runs are the same, bin for bin)."""
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

W = [1.5, 3.0, 4.5, 6.0, 4.5, 6.0]
SEQ = [0, 1, 2, 3, 5, 4, 2, 5, 3, 4]
DWELL, BIN = 1200, 5


def write(folder, K, apart):
    """The circuit's folder: `k` registers in place of the bench's pools, then the bench's lines for the signal, with its values."""
    each = lambda stem: ", ".join(f"{stem}{j}" for j in range(K))
    net = ['title "The signal alone, a worth split over registers that hand over apart"', "index s : LEVELS", 'part "the registers"', "    input tonic", "    input steady", "    input stop"]
    for j in range(K):
        net += [f"    input a{j} : LEVELS", f"    register h{j} : LEVELS cleared by stop", f"    h{j} <- a{j}", f"    bus sight{j} : LEVELS", f"    sight{j}[s] += h{j}[s]",
                f"    old{j}[s] = slow(any(h{j}[s]))", f"    new{j}[s] = h{j}[s] & !old{j}[s]", f"    out{j}[s] = any(new{j}[!=s])", f"    h{j}[s] until out{j}[s]", f"    sight{j}[s] until out{j}[s]"]
    net += [f"    just_changed = any({each('new')})", "    changed_lately = slow(any(just_changed))", "    at_rest = tonic & !changed_lately",
            'part "the signal"', "    bus worth, lately, better, worse", "    worth += steady", "    lately += steady", "    lately += worth", "    bus now", "    now += steady", "    now += worth"]
    for j in range(K):
        net += ["    for i in range(LEVELS):", f"        worth += sight{j}[i] : w=SHARE[{j}][i]"]
    net += ["    better += now : w=PULL", "    better until lately : w=PULL * EVEN_UP", "    better += steady : w=READY_UP",
            "    worse += lately : w=PULL", "    worse until now : w=PULL * EVEN_DOWN", "    worse += steady : w=READY_DOWN",
            "    bus enough, was_enough", "    enough += now", "    enough until steady", "    was_enough += lately", "    was_enough until steady",
            "    low = tonic & !enough", "    was_low = tonic & !was_enough", "    better until low : w=SHUT", "    worse until was_low : w=SHUT",
            "    better until at_rest : w=REST", "    worse until at_rest : w=REST", "    better until just_changed : w=BLIND", "    worse until just_changed : w=BLIND"]
    consts = f"""LEVELS = 6
SHARE = {[[w / K for w in W] for _ in range(K)]!r}
BLIND = 10
PULL = 20
EVEN_UP = 0.54
EVEN_DOWN = 0.50
READY_UP = 1.2
READY_DOWN = 3
REST = 20
SHUT = 40
SEQ = {SEQ!r}
"""
    params = f"""WIRING = "even"
AND = {{w: 10, veto: 250}}
tonic : rate=47
steady, stop, {each('a')} : rate=100
worth, now, lately, better, worse, enough, was_enough : size=100
worth.steady     : w=3
{each('h')} : w_write=40, w_self=0.7, w_ei=4, w_ie=8, relay=20, clear=100
{each('sight')} : w=4.2, depress=(0.5, 1)
{each('old')} : w=0.5
{each('new')}, at_rest, low, was_low : AND
changed_lately   : w=0.8
just_changed, {each('out')} : w=9
{", ".join(f"h{j}.until, sight{j}.until" for j in range(K))} : w=300
enough.now, was_enough.lately : w=12
enough.until, was_enough.until : w=16
now.steady, lately.steady : w=2.5
now.worth : w=1.0
lately.worth : w=0.064, slow=True
CHANGES = 80 ?CHANGES
"""
    pro = ["experiment SIGK", 'conditions "as is"', 'seeds "SIGK"', "schedule:", "    on tonic, steady", "    wait 300", "    was = -1", "    for n in range(int(CHANGES)):",
           "        k = SEQ[n % len(SEQ)]", '        score k as "to" expect None label n']
    for j in range(K):
        pro += ["        if was >= 0:", f"            off a{j}[was]", f"        on a{j}[k]"] + ([f"        wait {apart}"] if apart and j < K - 1 else [])
    pro += [f"        wait {DWELL - apart * (K - 1)}", "        was = k"]
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in (("circuit.net", "\n".join(net) + "\n"), ("circuit.consts", consts), ("circuit.params", params), ("circuit.protocol", "\n".join(pro) + "\n")):
        (folder / name).write_text(text, encoding="utf8")


def run(out, K, apart, changes):
    os.environ["CHANGES"] = str(changes)
    from proto.lif.lang.viewer.rates import run_one

    folder = Path(__file__).resolve().parents[3] / "results" / "scratch" / f"s17_last_step_{K}_{apart}"
    write(folder, K, apart)
    end, began = 300 + DWELL * changes, time.time()
    bench, *_ = run_one(str(folder), "as is", 0, False, end, [], {})
    edges = np.arange(0, end + 1, BIN)
    r = {n: np.histogram(bench.spike_times(n), edges)[0] / bench.sizes[n] / (BIN / 1000) for n in ("better", "worse", "just_changed", "worth")}
    rows = []
    for n in range(1, changes):
        t = (300 + DWELL * n) // BIN
        rows.append(dict(before=SEQ[(n - 1) % len(SEQ)], after=SEQ[n % len(SEQ)], better=float(r["better"][t:t + 100].sum() * BIN / 300), worse=float(r["worse"][t:t + 100].sum() * BIN / 300),
                         closed=[int(x) for x in r["just_changed"][t:t + 40]], worth=float(r["worth"][t + 140:t + 200].mean())))
    Path(out).write_text(json.dumps(dict(registers=K, apart=apart, changes=changes, neurons=int(sum(bench.sizes.values())), took=round(time.time() - began), rows=rows)), encoding="utf8")
    read(out)


def read(out):
    d = json.loads(Path(out).read_text(encoding="utf8"))
    print(f"== {d['registers']} register(s), {d['apart']} ms asked between them; {d['neurons']} neurons, {d['changes']} changes (Brian2, {d['took']} s)")
    kinds = defaultdict(list)
    for r in d["rows"][10:]:                                       # the first round of the levels left out
        a, b = W[r["before"]], W[r["after"]]
        kinds[f"up {a} to {b}" if b > a else f"down {a} to {b}" if b < a else f"a sibling, worth {a}"].append(r)
    for k, v in sorted(kinds.items()):
        e = lambda x: f"{np.mean(x):5.1f} ± {np.std(x, ddof=1) / len(x) ** .5:.1f}"
        b = [r["better"] for r in v]
        print(f"   {k:20s} {len(v):3d}: better {e(b)} (from {min(b):.0f} to {max(b):.0f}), worse {e([r['worse'] for r in v])}; closed {np.mean([sum(x > 20 for x in r['closed']) * BIN for r in v]):.0f} ms")
    c = np.mean([r["closed"] for r in d["rows"][10:]], 0)
    print("   `just_changed`, Hz by 5 ms from the change:", [int(x) for x in c[:32]])


if __name__ == "__main__":
    option = lambda name, other: int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else other
    if sys.argv[1] == "read":
        for f in sys.argv[2:]:
            read(f)
    else:
        run(sys.argv[2], option("--registers", 6), option("--apart", 10), option("--changes", 80))
