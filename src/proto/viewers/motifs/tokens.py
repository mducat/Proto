"""L53 on: replicated modules, objects held as tokens."""

from .common import _experiment, make_bench, packed_rates, record, scene


def _label(on: set[str], ms: float) -> str:
    """A phase's label from the inputs on."""
    objs = sorted(n[4:] for n in on if n.startswith("obj_"))
    rels = sorted(n[4:] for n in on if n.startswith("rel_"))
    ctx = sorted(n[4:] for n in on if n.startswith("ctx_"))
    if "clear_prog" in on:
        return "clear: a new trial"
    if any(n.startswith("forget_") for n in on):
        return "forget context " + next(n[7:] for n in on if n.startswith("forget_")) + ": its modules wiped"
    if objs:
        return (f"write o{objs[0]}" + (f" (r{rels[0]} from the last)" if rels else " (first, no link)")
                + (f", context {ctx[0]}" if ctx else ""))
    if any(n.startswith("orig_") for n in on):
        return "origin o" + next(n[5:] for n in on if n.startswith("orig_")) + " into the agent"
    if any(n.startswith("ask_") for n in on):
        return "ask r" + next(n[4:] for n in on if n.startswith("ask_"))
    if "copy" in on:
        return "copy: the token reached becomes current"
    if "clear_x" in on and "clear_ans" in on:
        return "clear the agent and the answer"
    if "clear_x" in on:
        return "clear the agent"
    if "clear_ans" in on:
        return "clear the token reached and the answer"
    return "gap" if ms <= 300 else "rest"


@scene(57, gpu=True)
def scenario_freed_tokens(seed: int, bin_ms: float, gpu: bool = False) -> list[dict]:
    """L57: S1 (three tokens, context 0) in modules 0 to 2, S2 (context 1) in 3 to 5, S1 forgotten, then L55's path
    X r1 A r2 B r3 A r2 C written into the modules left free (0, 1, 2, then 6, 7, its links jumping over S2) and
    walked by the token step on L50's clock; the lesion, no free (the forget wipes nothing). The first trial."""
    e = _experiment("l57_lif_freed_tokens")
    mods, objs, rels = e.MODULES, e.OBJECTS, e.RELATIONS
    out = []
    for condition in ("freed", "no free"):
        c, net = e.net_of(condition)
        circuit = net.circuit(condition)
        events, end, info = e.schedule((condition, seed))
        n_q = len(e.trial_of(seed, 0)[3])
        cut = info["reads"][n_q - 1][1] + 100.0  # the first trial: its writing and its questions
        events = sorted((t, name, state) for t, name, state in events if t < cut and name != "recording")
        changes = sorted({t for t, _, _ in events} | {0.0, cut})
        on, schedule, pending = set(), [], list(events)
        for t, t_next in zip(changes, changes[1:]):
            while pending and pending[0][0] <= t:
                _, name, state = pending.pop(0)
                (on.add if state else on.discard)(name)
            schedule.append((_label(on - {"tonic"}, t_next - t), {name: 25.0 for name in on}, t_next - t))
        inputs = ([f"obj_{i}" for i in range(objs)] + [f"rel_{r}" for r in range(rels)] + ["ctx_0", "ctx_1", "forget_0"]
                  + [f"orig_{i}" for i in range(objs)] + [f"ask_{r}" for r in range(rels)] + ["clear_x", "copy", "clear_ans"])
        names = (inputs + [f"rec_{k}" for k in range(mods)] + [f"taken_{k}" for k in range(mods)]
                 + [f"tag_{e_}_{k}" for e_ in range(2) for k in range(mods)] + [f"wipe_{k}" for k in range(mods)]
                 + [f"m{k}_{i}" for k in range(mods) for i in range(objs)]
                 + [f"link_{r}_{j}_{k}" for r in range(rels) for j in range(mods) for k in range(mods) if j != k]
                 + [f"x_{i}" for i in range(objs)] + [f"match_{k}" for k in range(mods)]
                 + [f"res_{k}" for k in range(mods)] + [f"cur_{k}" for k in range(mods)] + [f"ans_{i}" for i in range(objs)])
        bench = make_bench(circuit, c, seed, gpu)
        bench.learning(False)
        since = bench.t
        data = record(bench, names, schedule, bin_ms)
        data["rates"] = {n: r for n, r in data["rates"].items() if max(r, default=0) > 5 or n in inputs}
        data["activity"] = packed_rates(bench, [p.name for p in circuit.populations], since, data["end"])
        data["kinds"] = {n: net.kinds.get(n, "?") for n in data["rates"]}
        data["blueprint"], data["blueprint_lesion"] = net.graph(), condition
        s1, s2, s3, questions = e.trial_of(seed, 0)
        answers = []
        for (origin, rs, answer, kind), (t0, t1) in zip(info["plan"][:n_q], info["reads"][:n_q]):
            rates = [bench.rate(f"ans_{i}", t0, t1) for i in range(objs)]
            got = max(range(objs), key=lambda i: rates[i]) if max(rates) > 20 else None
            answers.append(f"{kind} from o{origin} asked {'-'.join('r' + str(r) for r in rs)}: o{answer} expected, "
                           + ("none" if got is None else f"o{got}") + " answered")
        path = " ".join(f"o{o}" if r is None else f"r{r} o{o}" for o, r in s3)
        expect = (f"S1 = {' '.join(f'o{o}' for o, _ in s1)} in modules 0 to 2, S2 = {' '.join(f'o{o}' for o, _ in s2)}"
                  f" in 3 to 5; S1 forgotten; S3 = {path} written into 0, 1, 2, 6, 7 (freed) or into 6, 7 only "
                  f"(no free). Each question's answer is read over the last 100 ms of its last ask. "
                  + "; ".join(answers))
        out.append({"name": "freed tokens" + ("" if condition == "freed" else ", no free (lesion)"),
                    "group": "L57 freed tokens", "summary": circuit.summary(), "inputs": inputs,
                    "expect": expect, **data})
    return out
