"""How far each value of the learned part can move, on the bench (`1_bench`), on the GPU.

    python moves.py run OUT.json [--seeds 0:2] [--batch 48] [--only BEFORE,LATE]    lives already in OUT.json are not run again; a value given in the environment (GO_BURST=5) is the one moved
    python moves.py read OUT.json                                                   a line per move: lives learned, the right want first, less `unpaid`
    --set BEFORE=10.8,LATE=0.0512    these values and no others, one at a time, `value` alone, after the life as written (NEEDS_MET in the environment for longer lives)"""
import gc
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent / "1_bench"
CHOICE = ["GO_IN", "GO_SELF", "GO_EI", "GO_IE", "W_START", "ETA", "COST", "W_MAX", "TRACE", "DIP", "GO_BURST"]            # `value` alone
SIGNAL = ["BEFORE", "LATE", "STAY", "WORTH_ON", "LATELY_ON", "BEFORE_ON", "RISE", "PAID", "FALL", "FALL_HOLD",     # with `unpaid`
          "V0", "ETA_V", "V_MAX", "V_TRACE", "V_RIPEN", "SIGHT_USE", "SIGHT_BACK"]
STEPS = {"BEFORE": (.8, .9, 1.1, 1.2)}


def cells(only):
    written = {name: float(os.environ.get(name, value)) for value, name in re.findall(r"([\d.]+) \?(\w+)", (HERE / "circuit.params").read_text(encoding="utf8"))}
    out = [({}, "value"), ({}, "unpaid")]
    for name in SIGNAL + CHOICE:
        for step in STEPS.get(name, (.8, 1.2)) if written[name] else ():   # 0: a part turned off
            if not only or name in only:
                out += [({name: f"{written[name] * step:.6g}"}, c) for c in (("value", "unpaid") if name in SIGNAL else ("value",))]
    return out


def run(out, seeds, batch, only, given=None):
    from proto.lif.lang.runner import protocol
    from proto.lif.live import play_live
    from proto.lif.sim.gpu import GpuBatch, listen

    done = json.loads(Path(out).read_text(encoding="utf8")) if Path(out).exists() else []
    had = {(json.dumps(r["setting"]), r["condition"], r["seed"]) for r in done}
    todo = [(st, c, s) for s in seeds for st, c in (given or cells(only)) if (json.dumps(st), c, s) not in had]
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
    return all(met[-6:]) and np.mean(acts[-6:]) <= 4.5, float(np.mean(first)), sum(met), np.mean(acts[-6:])


def read(out):
    import numpy as np

    lives = {}
    for r in json.loads(Path(out).read_text(encoding="utf8")):
        lives.setdefault(json.dumps(r["setting"]), {}).setdefault(r["condition"], {})[r["seed"]] = life(r)
    for st, by in lives.items():
        value, unpaid = by.get("value", {}), by.get("unpaid", {})
        both = [value[s][1] - unpaid[s][1] for s in value if s in unpaid]
        print(f"{st:26s} value {sum(v[0] for v in value.values())} of {len(value)}, first {np.mean([v[1] for v in value.values()]):.2f}, acts {np.mean([v[3] for v in value.values()]):4.1f}, met "
              f"{np.mean([v[2] for v in value.values()]):4.1f}" + (f" | unpaid {sum(v[0] for v in unpaid.values())} of {len(unpaid)}, first {np.mean([v[1] for v in unpaid.values()]):.2f}" if unpaid else "")
              + (f", value less unpaid {np.mean(both):+.2f} (least {min(both):+.2f})" if both else ""))


if __name__ == "__main__":
    what, out, *rest = sys.argv[1:]
    option = dict(zip(rest[::2], rest[1::2]))
    if what == "read":
        read(out)
    else:
        a, b = map(int, option.get("--seeds", "0:2").split(":"))
        given = [({}, "value")] + [(dict([x.split("=")]), "value") for x in option["--set"].split(",")] if "--set" in option else None
        run(out, range(a, b), int(option.get("--batch", 48)), option.get("--only", "").split(",") if "--only" in option else None, given)
