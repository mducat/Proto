"""The errand of eight acts: a take that leads to a place worth less is paid all the same, one time in five. Why?
The circuit of `3_longer` is led through its errand by the protocol (the body goes where the protocol says, whatever is chosen); every situation is worth the same (4 mV) and nothing is learned, so any pay is false. A take
changes two senses, what is in hand some 10 ms before the place. Read at 5 ms, change by change: what `better` pays and what `worse` charges, for how long no situation is held, and what the unit of the situation in between
does (at the place still, with one thing more).
Two repairs, in no life: `--gate`, the closure that hears that nothing is held made faster (`nowhere` at w 40 and veto 2 for 20 and 250, `from_nowhere` at 3 for 1.2); `--write W`, a situation let into the register more slowly
(`w_write`, 40 as written), so that one that passes does not get in.
    python two_at_once.py run OUT.json --seed 0 [--rounds 6] [--gate] [--write 40]          Brian2, some 11 min of a core
    python two_at_once.py read OUT.json ..."""
import argparse
import json
import os
import re
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
THINGS, BIN, BACK, SPAN = 3, 5, 20, 400                          # things to bring; ms: a bin, read from before the change, to after it
ON, HOLE = 60, 30                                                # Hz: a situation is held; ms: from when it is a hole
ROUND = 700 + 900 + THINGS * (300 + 900 + 900) + 300 + 900 + 1200   # ms: the question, the walks and the takes, the way back, the need met
REGISTER = "held_in          : w_write=40,"
SLOW, FAST = ("nowhere          : w=20, veto=250", "from_nowhere, from_strange : w=(1.2 ?NOWHERE)"), ("nowhere : w=40, veto=2", "from_nowhere : w=3\nfrom_strange : w=1.2")
KINDS = ("case", "answer", "held_in", "sit_new")
PROTOCOL = """experiment LED
conditions "recruited"
seeds "LED"
schedule:
    on tonic, steady
    wait 300
    pulse clear_prog for 300
    pulse clear_units for 300
    wait 400
    for n in range(int(ROUNDS)):
        pulse new_question for 400
        wait 700
        pulse ended_on for 100
        wait 900
        for k in range(FETCH):
            on moving
            wait 300
            off moving
            pulse arrived, to_thing for 200
            wait 900
            pulse gained[k] for 400
            wait 900
        on moving
        wait 300
        off moving
        pulse arrived, to_store for 200
        wait 900
        pulse met_any for 200
        wait 1200
"""


def swap(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def folder(gate, write):
    """A copy of `3_longer` whose body is led by the protocol."""
    src, f = HERE / "3_longer", Path(tempfile.mkdtemp()) / "led"
    f.mkdir()
    net, params = (src / "circuit.net").read_text(encoding="utf8"), (src / "circuit.params").read_text(encoding="utf8")
    net = swap(net, "    came_to_thing = arrived & aims[TO_THING]\n", "    input to_thing, to_store\n    came_to_thing = arrived & to_thing\n")
    net = swap(net, "came_to_store = arrived & aims[TO_STORE]", "came_to_store = arrived & to_store")
    if gate:
        for old, new in zip(SLOW, FAST):
            params = swap(params, old, new)
    params = swap(params, REGISTER, REGISTER.replace("40", f"{write:g}"))
    for name, text in (("net", net), ("params", params + "\nto_thing, to_store : rate=100\nROUNDS = 6 ?ROUNDS\n"), ("consts", (src / "circuit.consts").read_text(encoding="utf8")), ("protocol", PROTOCOL)):
        (f / f"circuit.{name}").write_text(text, encoding="utf8")
    return f


def run(a):
    still = "1e-9"
    os.environ.update(FETCH=str(THINGS), V0="4", ETA=still, ETA_V=still, COST=still, COST_V="0", DIP=still, ROUNDS=str(a.rounds))
    from proto.lif.lang.viewer.rates import run_one
    end, began = 700 + ROUND * a.rounds, time.time()
    b, *_ = run_one(str(folder(a.gate, a.write)), "recruited", a.seed, False, end, [], {})
    edges = np.arange(0, end + 1, BIN)

    def rate(n):
        return np.histogram(b.spike_times(n), edges)[0] / b.sizes[n] / (BIN / 1000)

    def each(kind):
        names = [n for n in b.sizes if re.fullmatch(kind + r"_\d+", n)]
        return np.array([rate(n) for n in sorted(names, key=lambda n: int(n.rsplit("_", 1)[1]))])
    units, one = {k: each(k) for k in KINDS}, {n: rate(n) for n in ("better", "worse", "worth", "nowhere", "from_nowhere", "at_thing")}
    has, rows = each("has"), []
    for c in range(a.rounds):
        start = 700 + ROUND * c + 1600
        for stage in range(2 * THINGS + 1):
            t = start + 2100 * (stage // 2) + (1200 if stage % 2 else 300)
            i = t // BIN
            before, after = slice(i - 40, i - 4), slice(i + 100, i + 160)
            w = slice(i - BACK // BIN, i + SPAN // BIN)
            rows.append(dict(round=c, stage=stage, left=int(units["held_in"][:, before].mean(1).argmax()), reached=int(units["held_in"][:, after].mean(1).argmax()),
                             pay=float(one["better"][i:i + 100].sum() * BIN / 300), charge=float(one["worse"][i:i + 100].sum() * BIN / 300), gate_after=float(one["nowhere"][after].mean()),
                             **{k: [[round(float(v)) for v in x] for x in u[:, w]] for k, u in units.items()}, **{n: [round(float(v)) for v in x[w]] for n, x in one.items()},
                             has=[round(float(v)) for v in has[min(stage // 2, THINGS - 1)][w]]))
    a.out.write_text(json.dumps(dict(seed=a.seed, gate=a.gate, write=a.write, seconds=round(time.time() - began), neurons=int(sum(b.sizes.values())), rows=slim(rows))), encoding="utf8")


def slim(rows):
    """Of the twenty units, the three that matter to a change: of the situation left, of the one reached, and for a take of the one in between, which is the place of the next take (none with everything in hand: never met)."""
    place = {s: Counter(r["left"] for r in rows if r["stage"] == s and r["round"]).most_common(1)[0][0] for s in range(2 * THINGS + 1)}
    for r in rows:
        r["between"] = place[r["stage"] + 2] if r["stage"] % 2 and r["stage"] < 2 * THINGS - 1 else None
        r["held"] = np.max(r["held_in"], axis=0).tolist()          # by bin, the strongest unit's
        r["peak"] = {k: max(r[k][r["between"]]) if r["between"] is not None else 0 for k in KINDS}
        r["units"] = {n: r["held_in"][r[n]] for n in ("left", "between", "reached") if r[n] is not None}
        for k in KINDS:
            del r[k]
    return [short(r) for r in rows]


def short(r):
    """The two times that are read, and the courses by 5 ms of the changes with a hole alone."""
    held, new = np.array(r["held"][BACK // BIN:]), np.array(r["units"]["reached"][BACK // BIN:])
    r["hole"], r["comes"] = int((held[:60] < ON).sum() * BIN), int(np.argmax(new > ON) * BIN) if (new > ON).any() else None   # ms: no situation held in the first 300; when the new one is
    r["closed"] = max(r["from_nowhere"])
    return r if r["hole"] >= HOLE else {k: v for k, v in r.items() if not isinstance(v, list) and k != "units"}


def read(a):
    runs = []                                                      # a file holds a run, or a list of them
    for f in a.outs:
        d = json.loads(f.read_text(encoding="utf8"))
        runs += d if isinstance(d, list) else [d]
    print(f"{len(runs)} runs of {runs[0]['neurons']} neurons, {min(r['seconds'] for r in runs)} to {max(r['seconds'] for r in runs)} s each")
    for gate, write in sorted({(r["gate"], r["write"]) for r in runs}):
        by = defaultdict(list)
        for r in runs:
            if (r["gate"], r["write"]) == (gate, write):
                for x in r["rows"]:
                    if x["round"]:                                 # in the first round the patterns find their units
                        by[x["stage"]].append(x)
        print(f"\n{'the faster closure' if gate else 'as written' if write == 40 else f'the register written at {write:g}'}, seeds {[r['seed'] for r in runs if (r['gate'], r['write']) == (gate, write)]}: changes that bring nothing, all situations at 4 mV")
        for s, v in sorted(by.items()):
            p, h, late = np.array([x["pay"] for x in v]), np.array([x["hole"] for x in v]), [x["comes"] for x in v if x["comes"] is not None]
            print(f"  {'take' if s % 2 else 'walk'} {s // 2 + 1}: {len(v)} changes, `better` {p.mean():5.1f} ± {p.std(ddof=1) / len(p) ** .5:.1f} Hz, over 20 Hz in {(p > 20).sum()}; `worse` {np.mean([x['charge'] for x in v]):.1f}; none held for {HOLE} ms or more in {(h >= HOLE).sum()}; "
                  + (f"the new one is held {np.mean(late):.0f} ms after ({min(late)} to {max(late)}; never in {len(v) - len(late)})" if late else "the new one is never held") + f"; the closure once settled {np.mean([x['gate_after'] for x in v]):.2f} Hz")
        p = np.array([x["pay"] for s in range(0, 2 * THINGS + 1, 2) for x in by[s]])
        print(f"  the walks together: {len(p)}, `better` {p.mean():.1f} ± {p.std(ddof=1) / len(p) ** .5:.1f} Hz, over 20 Hz in {(p > 20).sum()}, a hole in {sum(x['hole'] >= HOLE for s in range(0, 2 * THINGS + 1, 2) for x in by[s])}")
        for name, some in ((f"{HOLE} ms or more", [x for s in (1, 3) for x in by[s] if x["hole"] >= HOLE]), ("less", [x for s in (1, 3) for x in by[s] if x["hole"] < HOLE])):
            if some:
                m = {k: np.array([x[k] for x in some]) for k in ("pay", "charge", "hole")}
                e = {k: x.std(ddof=1) / len(x) ** .5 if len(x) > 1 else float("nan") for k, x in m.items()}
                print(f"  takes 1 and 2, none held for {name} ({len(some)}): {m['hole'].min()} to {m['hole'].max()} ms; `better` {m['pay'].mean():.1f} ± {e['pay']:.1f} Hz ({m['pay'].min():.0f} to {m['pay'].max():.0f}), `worse` {m['charge'].mean():.1f} ± {e['charge']:.1f}; "
                      "the one in between at its peak, Hz: " + ", ".join(f"`{k}` {np.mean([x['peak'][k] for x in some]):.0f}" for k in KINDS) + f"; `from_nowhere` {np.mean([x['closed'] for x in some]):.0f}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="do", required=True)
    q = s.add_parser("run")
    q.add_argument("out", type=Path)
    q.add_argument("--seed", type=int, default=0)
    q.add_argument("--rounds", type=int, default=6)
    q.add_argument("--gate", action="store_true")
    q.add_argument("--write", type=float, default=40)
    q = s.add_parser("read")
    q.add_argument("outs", type=Path, nargs="+")
    a = p.parse_args()
    {"run": run, "read": read}[a.do](a)
