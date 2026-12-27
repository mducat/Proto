"""How far each value of the part that finds the situations can move, on the bench (`1_bench`), on the GPU: S07's `moves.py`, for this bench.

    python moves.py run OUT.json [--seeds 0:2] [--batch 48] [--only HELD,PUSH]    lives already in OUT.json are not run again; a value given in the environment (GO_BURST=5) is the one moved
    python moves.py read OUT.json                                                   a line per move: lives learned, the right want first, less `unpaid`"""
import gc
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent / "1_bench"
SIGNAL = ["HELD", "PUSH", "CALL_IN", "ANSWER_IN", "ANSWER_SELF", "STRANGE"]     # with `VETO`, `ONE` and `ONCE` at 1 in the environment
CHOICE = []
STEPS = {}


def cells(only):
    written = {name: float(os.environ.get(name, value)) for value, name in re.findall(r"([\d.]+) \?(\w+)", (HERE / "circuit.params").read_text(encoding="utf8"))}
    out = [({}, "recruited"), ({}, "unpaid")]
    for name in SIGNAL + CHOICE:
        for step in STEPS.get(name, (.8, 1.2)) if written[name] else ():   # 0: a part turned off
            if not only or name in only:
                out += [({name: f"{written[name] * step:.6g}"}, c) for c in (("recruited", "unpaid") if name in SIGNAL else ("recruited",))]
    return [(st, c) for st, c in out if c in os.environ.get("S08_CONDITIONS", c)]     # S08_CONDITIONS=recruited: those alone


def run(out, seeds, batch, only):
    from proto.lif.lang.runner import protocol
    from proto.lif.live import play_live
    from proto.lif.sim.gpu import GpuBatch, listen

    done = json.loads(Path(out).read_text(encoding="utf8")) if Path(out).exists() else []
    had = {(json.dumps(r["setting"]), r["condition"], r["seed"]) for r in done}
    todo = [(st, c, s) for s in seeds for st, c in cells(only) if (json.dumps(st), c, s) not in had]
    print(len(todo), "lives to run", flush=True)
    for first in range(0, len(todo), batch):
        t, jobs = time.time(), []
        for st, c, s in todo[first:first + batch]:
            old = dict(os.environ)
            os.environ.update(st)
            protocol._loaded.clear()
            e = protocol.experiment(str(HERE))
            config, circuit = e.build(c)
            jobs.append((e, config, circuit, e.live((c, s))))
            os.environ.clear()
            os.environ.update(old)
        net = GpuBatch([(circuit, s) for (_, _, circuit, _), (_, _, s) in zip(jobs, todo[first:])], jobs[0][1])
        for copy, (e, *_) in zip(net.copies, jobs):
            copy.learning(False)
            copy.watch([n for n in e.reads if n in copy.sizes])
        advance, times = listen(net.net, net.copies)
        play_live([j[3] for j in jobs], net.copies, advance, times)
        net.net._flush(only_if_full=False)
        for copy, (e, _, _, life), (st, c, s) in zip(net.copies, jobs, todo[first:]):
            m = e.measure(copy, {"reads": life.run.reads})
            done.append(dict(setting=st, condition=c, seed=s, reads=[dict(kind=x[0], label=x[1], got=x[3]) for x in m["trace"]]))
        Path(out).write_text(json.dumps(done, default=float), encoding="utf8")
        del net, advance, times, jobs, copy, e, life, m, config, circuit     # any of them holds the batch while the next is built
        gc.collect()
        print(f"{min(first + batch, len(todo))} of {len(todo)}, {time.time() - t:.0f} s", flush=True)


def life(r):
    import numpy as np

    got = lambda kind: [x["got"] for x in r["reads"] if x["kind"] == kind]
    acts, met, was, first = got("acts"), got("met"), None, []
    for x in r["reads"]:
        if x["kind"] == "choice":
            n, a = map(int, x["label"].split())
            if (n, a) != was and n >= len(acts) - 6:
                first.append(x["got"] == a)
            was = (n, a)
    rises = got("rise act")
    known = {}
    for u, p in zip(got("case"), got("pattern")):
        if u is not None:
            known.setdefault(p, set()).add(u)
    return all(met[-6:]) and np.mean(acts[-6:]) <= 4.5, float(np.mean(first)), sum(met), np.mean(acts[-6:]), sum(1 for x in rises if x), len(rises), sum(len(v) > 1 for v in known.values()), max([sum(u in v for v in known.values()) for u in set().union(*known.values())] or [0])


def read(out):
    import numpy as np

    lives = {}
    for r in json.loads(Path(out).read_text(encoding="utf8")):
        lives.setdefault(json.dumps(r["setting"]), {}).setdefault(r["condition"], {})[r["seed"]] = life(r)
    for st, by in lives.items():
        value, unpaid = by.get("recruited", {}), by.get("unpaid", {})
        both = [value[s][1] - unpaid[s][1] for s in value if s in unpaid]
        print(f"{st:26s} recruited {sum(v[0] for v in value.values())} of {len(value)}, first {np.mean([v[1] for v in value.values()]):.2f}, acts {np.mean([v[3] for v in value.values()]):4.1f}, met "
              f"{np.mean([v[2] for v in value.values()]):4.1f}" + (f" | unpaid {sum(v[0] for v in unpaid.values())} of {len(unpaid)}, first {np.mean([v[1] for v in unpaid.values()]):.2f}" if unpaid else "")
              + (f", value less unpaid {np.mean(both):+.2f} (least {min(both):+.2f})" if both else "")
              + (f" | unpaid: bursts {sum(v[4] for v in unpaid.values())} in {sum(v[5] for v in unpaid.values())} acts" if unpaid else "")
              + f" | patterns with two units, value {[v[6] for v in value.values()]} unpaid {[v[6] for v in unpaid.values()]}; most patterns a unit has {max(v[7] for v in list(value.values()) + list(unpaid.values()))}")


if __name__ == "__main__":
    what, out, *rest = sys.argv[1:]
    option = dict(zip(rest[::2], rest[1::2]))
    if what == "read":
        read(out)
    else:
        a, b = map(int, option.get("--seeds", "0:2").split(":"))
        run(out, range(a, b), int(option.get("--batch", 48)), option.get("--only", "").split(",") if "--only" in option else None)
