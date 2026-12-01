"""Experiment L53: tokens in a sequence, replicated modules on a bench (§2; roadmap item 7,
`docs/design/replicated_modules.md`).

The spiking core holds an object by a population per concept: a chain of types, which loses its place at the
second A of "A B A C" (A has two successors). Here K identical modules each can hold any of the OBJECTS objects;
a sequence is held as the modules it was written into and directed links between them, so the same object can sit
in two modules (two tokens of one type).

  the input      an object shown at a time (`obj_i`), with a detector of an input on (`in_on`) and of none
                 (`in_off`, tonic, silenced by every input)
  recruitment    `rec_k`, the input relayed while module k is free (`free_k`: tonic, silenced by `taken_k`), held
                 off by every free module before it (L34's recruitment: the first free module wins; a winner-take-all
                 of four equal candidates chose none in 150 ms); `rec_k` releases its module's writes; a module
                 holding an item when the input ends is taken (`taken_k`, a latch)
  a module       a register of OBJECTS items held by firing (L44's), written through a gate per item opened by
                 `rec_k`; `full_k` excited by every item
  the last       `last_k`, a latch set by `rec_k`: the module written last; dropped when the input ends if a link
                 out of it was set during that input (`leave_k`, slow, from the link's setter)
  the links      a latch per ordered pair `link_j_k`, set by `rec_k` relayed while `last_j` (the module written
                 before the one written now; the latch's onset burst, as the relayed source, leaked through the
                 gate's hold and set links backwards); the head, `head_k`, set by `rec_k` before the sequence has
                 started (`started`, set when an input ends with a head set)
  the run        `go` sets the head's `cur_k` (a register over the modules, one current, held off until `go` by
                 `idle`); the current module's item drives its object's effector (`eff_i`); a dwell (two slow
                 stages from `cur_k`, about 300 ms) sets its timer, a latch that ends `cur_k` for the run (a unit
                 is current once) and relays through its links onto `cur`: the linked module becomes current, and
                 its own timer later shuts the handovers into it; no link, the run ends

Conditions:
  tokens        as above
  no links      the handover reaches every module written (`full_j`), not the linked one: the order after the
                head is left to competition (the lesion of the directed links)
  one module    K = 1, no recruitment: each item overwrites the last (no replication)
  types         the reference, a chain of types: the same latches of last, links and head, between the objects
                themselves (`link_a_b` set by `obj_b` relayed while `last_a`), and the same run on a register
                over the objects, each driving its effector if it was shown in the trial (`seen_i`, as a module
                expresses only what it holds). A type has one successor link per object, so at the second A of
                A B A C both B and C follow A; and a unit is current once, so the run cannot come back to A

A trial: clear_prog (300 ms), the items shown SHOW ms each with GAP ms between, a pause, `go` (100 ms), then RUN ms
with nothing from outside. Eight sequences a seed, of 3 and 4 objects from OBJECTS: four without a repeat and four
with one (A B A, A B A C, A B C B).

Measures, per seed, over its trials (means over seeds with standard errors):
  plain, repeat        share of the sequences without and with a repeat run whole and in order (the effectors'
                       bursts above 30 Hz for 50 ms or more, in order, nothing else)
  pos plain, pos rep   share of the positions right (the k-th burst the k-th object)
  long, short          share of the runs with more bursts than the sequence (a loop or a stray), with fewer
and, below each row, repeat minus plain paired by seed. Functional markers only (§9.3, §9.4).

Run from the project root, in PowerShell:  .venv\\Scripts\\python experiments/lif/08_tokens/l53_lif_tokens.py
L53_SEEDS=tuning runs the tuning seeds (0 to 19); L53_N the first n seeds; L53_ONLY the conditions; L53_TRACE each
seed's trace; L53_GPU=n n copies at a time on the GPU (8 is best). Probes: L53_REGISTER, L53_CUR, L53_GATE,
L53_STRONG, L53_WRITE, L53_HAND, L53_LATCH, L53_HOLD, L53_DETECT, L53_TIMER, L53_WIRE.
"""

import os

import numpy as np

from proto.experiments import on_path

on_path()
import l28_lif_facts as l28  # noqa: E402  (settings from the environment)

from proto.lif.config import REPORT_SEEDS, TUNING_SEEDS, LIFConfig  # noqa: E402
from proto.lif.experiment import Experiment  # noqa: E402
from proto.lif.net import Net  # noqa: E402

SEEDS = TUNING_SEEDS if os.environ.get("L53_SEEDS") == "tuning" else REPORT_SEEDS
SEEDS = SEEDS[:int(os.environ["L53_N"])] if os.environ.get("L53_N") else SEEDS
OBJECTS, MODULES = 6, 4
SHOW, GAP, PAUSE, RUN = 150.0, 100.0, 200.0, 2500.0  # ms
CONDITIONS = ("tokens", "no links", "one module", "types")
KEYS = ("plain", "repeat", "pos plain", "pos rep", "long", "short")

REGISTER = {"w_write": 20.0, "w_self": 0.7, "w_ei": 4.0, "w_ie": 8.0} | l28.settings("L53_REGISTER")
CUR = REGISTER | {"w_self": 1.2} | l28.settings("L53_CUR")  # the current unit, held fast enough to drive its timer
GATE = {"w_relay": 8.0, "w_hold": 30.0} | l28.settings("L53_GATE")
STRONG = GATE | {"w_hold": 60.0, "w_release": 30.0} | l28.settings("L53_STRONG")  # a gate on a latch's onset burst
WRITE = GATE | {"w_relay": 20.0} | l28.settings("L53_WRITE")  # an input relayed into a module (inputs fire ~45 Hz)
HAND = STRONG | {"w_relay": 20.0, "use": 0.0, "recovery": 1000.0} | l28.settings("L53_HAND")  # a timer relayed by a link
# (a hold of 30 leaked); with `use` > 0 through depressing synapses, which pass the timer's onset most
LATCH = {"w_recurrent": 0.6, "w_set": 60.0, "w_reset": 150.0, "w_ei": 4.0, "w_ie": 16.0} | l28.settings("L53_LATCH")
HOLD = LATCH | {"w_recurrent": 1.0} | l28.settings("L53_HOLD")  # a latch that holds for the trial (at 0.6 it fades in 1 to 2 s)
DETECT = {"on": 8.0, "input": 20.0, "tonic": 12.0, "silence": 8.0} | l28.settings("L53_DETECT")
TIMER = {"dwell": 0.3,  # the current unit onto its dwell (slow)
         "ramp": 0.16,  # the dwell onto its timer, a latch (slow): two slow stages, about 300 ms a unit
         "leave": 1.0,  # a link's setter onto its source's `leave` (slow): outlasts the input into the gap
         } | l28.settings("L53_TIMER")
WIRE = {"write": 32.0,  # a write gate onto its item; a start or a handover onto `cur`
        "want": 10.0,  # onto a detector, a candidate or an effector
        "veto": 30.0,
        "done": 40.0,  # `in_off` onto the recruitment's winner; a timer onto its `cur`
        "set": 60.0,  # onto a latch's set
        "reset": 150.0,
        "prog": 150.0,  # clear_prog onto every register
        } | l28.settings("L53_WIRE")


def detector(net: Net, name: str, items, tonic=None, w: float | None = None):
    """`name` fires while any of `items` does; with `tonic`, while none does."""
    pop = net.population(name)
    if tonic is not None:
        tonic.excites(pop, DETECT["tonic"])
    for item in items:
        item.excites(pop, w or DETECT["on"]) if tonic is None else item.inhibits(pop, DETECT["silence"])
    return pop


def sequence_memory(net: Net, units, writes, in_off, prog, relay: dict):
    """The latches of last, links and head over `units` (modules or objects), each set while `writes[k]` is on:
    `last_k` set by it; `link_j_k` by `last_j` while `writes[k]`; `head_k` by it while no unit is last; `last_j`
    dropped when the input ends if a link out of it was set during the input. `relay`: the gates relaying `writes`.
    Returns (links, heads)."""
    n = len(units)
    last = [net.latch(f"last_{k}", set=writes[k], reset=prog, **LATCH) for k in range(n)]
    leave = [net.population(f"leave_{k}") for k in range(n)]
    links = {}
    for j in range(n):
        for k in range(n):
            if j != k:
                setter = net.gate(f"set_{j}_{k}", writes[k], by=last[j], **relay)
                links[j, k] = net.latch(f"link_{j}_{k}", set=setter, reset=prog, **HOLD)
                setter.excites(leave[j], TIMER["leave"], slow=True)
        drop = net.gate(f"drop_{j}", in_off, by=leave[j], **GATE)
        drop.inhibits(last[j], WIRE["reset"])
        prog.inhibits(leave[j], WIRE["prog"])
    # the head: written while the sequence has not started; started once an input ends with a head set
    started = net.latch("started", set=net.population("start_set"), reset=prog, **HOLD)
    unstarted = detector(net, "unstarted", [started], tonic=net["tonic"])
    heads = [net.latch(f"head_{k}", set=net.gate(f"first_{k}", writes[k], by=unstarted, **relay), reset=prog, **HOLD)
             for k in range(n)]
    net.gate("start_by", in_off, by=detector(net, "any_head", heads), **GATE).excites("start_set", WIRE["want"] * 2)
    return links, heads


def handover(net: Net, name: str, timer, by):
    """A handover: `timer` relayed while `by` holds (HAND)."""
    kw = {k: v for k, v in HAND.items() if k not in ("use", "recovery")}
    depress = (HAND["use"], HAND["recovery"]) if HAND["use"] else None
    return net.gate(name, timer, by=by, depress=depress, **kw)


def run(net: Net, n: int, heads, links, held, go, prog, condition: str, full=None):
    """`go` makes the head current (`cur`, one of `n`); the current unit drives its effectors (`held(k)` gives
    (population, effector) pairs); after a dwell its timer resets it and opens its links onto `cur`."""
    starts = [net.gate(f"start_{k}", go, by=heads[k], **WRITE) for k in range(n)] if heads else [go]
    cur = net.written_register("cur", starts, **(CUR | {"w_write": WIRE["write"]})).items
    eff = [net.population(f"eff_{i}") for i in range(OBJECTS)]
    running = net.latch("running", set=go, reset=prog, **HOLD)  # `cur` held off until the run
    idle = detector(net, "idle", [running], tonic=net["tonic"])
    handovers = []
    for k in range(n):
        prog.inhibits(cur[k], WIRE["prog"])
        idle.inhibits(cur[k], WIRE["veto"])
        # the dwell: a slow drive from `cur_k` sets a latch, which ends `cur_k` for the rest of the run (a unit is
        # current once) and holds its links open; the next unit's own timer shuts the handovers into it
        dwell = net.population(f"dwell_{k}")
        cur[k].excites(dwell, TIMER["dwell"], slow=True)
        timer = net.latch(f"timer_{k}", set=net.population(f"timer_set_{k}"), reset=prog, **HOLD)
        dwell.excites(timer, TIMER["ramp"], slow=True)  # two slow stages: the dwell, a few hundred ms
        timer.inhibits(cur[k], WIRE["done"])
        prog.inhibits(dwell, WIRE["prog"])
        for i, (pop, e) in enumerate(held(k, cur[k])):
            pop.excites(eff[e], WIRE["want"])
        for j in range(n):
            if j == k:
                continue
            hand_gate = handover(net, f"hand_{k}_{j}", timer, links[k, j])
            hand = hand_gate.excites(cur[j], WIRE["write"])
            handovers.append((j, hand_gate))
            if full is not None:  # the lesion's handover: to every module written
                any_gate = handover(net, f"any_{k}_{j}", timer, full[j])
                any_ = any_gate.excites(cur[j], WIRE["write"])
                handovers.append((j, any_gate))
                net.lesion("tokens", any_)
                net.lesion("no links", hand)
    for j, gate in handovers:  # a handover into j shut once j's own timer is set
        net[f"timer_{j}"].inhibits(gate, WIRE["veto"])
    return eff


def net_of(condition: str):
    c = LIFConfig()
    net = Net(c)
    with net.part("inputs: the objects shown, go, clear_prog, a tonic drive"):
        tonic, go, prog = net.source("tonic"), net.source("go"), net.source("clear_prog")
        obj = [net.source(f"obj_{i}") for i in range(OBJECTS)]
        in_on = detector(net, "in_on", obj, w=DETECT["input"])
        in_off = detector(net, "in_off", obj, tonic=tonic)

    if condition == "types":
        with net.part("a chain of types: last, links and head between the objects"):
            links, heads = sequence_memory(net, obj, obj, in_off, prog, WRITE)  # the inputs: ~45 Hz
        with net.part("the run: the current object drives its effector, if it was shown"):
            # as a module expresses only what it holds, an object expresses only if shown in the trial (`seen_i`):
            # a unit never shown, lit by the handovers' leak at the end of a run, drives nothing
            seen = [net.latch(f"seen_{i}", set=obj[i], reset=prog, **HOLD) for i in range(OBJECTS)]
            run(net, OBJECTS, heads, links, lambda k, cur: [(net.gate(f"out_{k}", cur, by=seen[k], **STRONG), k)], go,
                prog, condition)
        return c, net

    k_ = 1 if condition == "one module" else MODULES
    with net.part("recruitment: a free module chosen while an input is on"):
        if k_ == 1:
            rec = [in_on]
        else:
            taken = []
            for k in range(k_):
                taken.append(net.latch(f"taken_{k}", set=net.population(f"taken_set_{k}"), reset=prog, **LATCH))
            free = [detector(net, f"free_{k}", [taken[k]], tonic=tonic) for k in range(k_)]
            # the first free module wins (L34's recruitment: each free candidate holds the later ones off)
            rec = [net.gate(f"rec_{k}", in_on, by=free[k], **GATE) for k in range(k_)]
            for k in range(k_):
                for j in range(k):
                    free[j].inhibits(rec[k], WIRE["veto"])

    with net.part("the modules: a register of the objects each, written while recruited"):
        modules, full = [], []
        for k in range(k_):
            writes = [net.gate(f"w{k}_{i}", obj[i], by=rec[k], **WRITE) for i in range(OBJECTS)]
            items = net.written_register(f"m{k}", writes, **(REGISTER | {"w_write": WIRE["write"]})).items
            for item in items:
                prog.inhibits(item, WIRE["prog"])
            modules.append(items)
            full.append(detector(net, f"full_{k}", items))
        if k_ > 1:
            for k in range(k_):  # taken once its module holds an item and the input is off
                net.gate(f"taken_by_{k}", full[k], by=in_off, **GATE).excites(f"taken_set_{k}", WIRE["want"] * 2)

    with net.part("the sequence: last, links between modules, head"):
        links, heads = sequence_memory(net, modules, rec, in_off, prog, GATE) if k_ > 1 else ({}, None)

    with net.part("the run: the current module's item drives its object's effector"):
        def held(k, cur):
            return [(net.gate(f"out_{k}_{i}", modules[k][i], by=cur, **GATE), i) for i in range(OBJECTS)]
        run(net, k_, heads, links, held, go, prog, condition, full if k_ > 1 else None)
    return c, net


def build(condition: str):
    c, net = net_of(condition)
    return c, net.circuit(condition)


def sequences_of(seed: int) -> list[tuple[tuple[int, ...], bool]]:
    """Eight sequences: of 3 and 4 objects without a repeat (two each), A B A (two), A B A C and A B C B (one
    each), the objects drawn per sequence."""
    rng = np.random.default_rng((seed, 53))
    out = []
    for shape, rep in (("ABC", False), ("ABC", False), ("ABCD", False), ("ABCD", False),
                       ("ABA", True), ("ABA", True), ("ABAC", True), ("ABCB", True)):
        letters = sorted(set(shape))
        pick = rng.choice(OBJECTS, len(letters), replace=False)
        out.append((tuple(int(pick[letters.index(x)]) for x in shape), rep))
    return [out[i] for i in rng.permutation(len(out))]


def schedule(job):
    condition, seed = job
    events, t, starts = [(0.0, "tonic", True), (0.0, "recording", False)], 300.0, []
    for seq, _ in sequences_of(seed):
        events += [(t, "clear_prog", True), (t + 300, "clear_prog", False)]  # long enough for the latches' slow
        t += 400  # recurrence to die out
        for i in seq:
            events += [(t, f"obj_{i}", True), (t + SHOW, f"obj_{i}", False)]
            t += SHOW + GAP
        t += PAUSE
        events += [(t, "go", True), (t + 100, "go", False), (t, "recording", True), (t + RUN, "recording", False)]
        starts.append(t)
        t += RUN + 100
    return events, t, {"sequences": sequences_of(seed), "starts": starts}


def bursts_of(bench, t0: float, t1: float) -> list[int]:
    """The effectors' bursts in order: the strongest effector above 30 Hz per 10 ms bin, runs of 5 bins or more,
    the same object twice in a row merged."""
    edges = np.arange(t0, t1 + 10, 10.0)
    rates = np.array([np.histogram(bench.spike_times(f"eff_{i}"), edges)[0] / bench.sizes[f"eff_{i}"] / 0.01
                      for i in range(OBJECTS)])
    win = np.where(rates.max(0) > 30, rates.argmax(0), -1)
    runs, k = [], 0
    while k < len(win):
        j = k
        while j < len(win) and win[j] == win[k]:
            j += 1
        if win[k] >= 0 and j - k >= 5 and (not runs or runs[-1] != win[k]):
            runs.append(int(win[k]))
        k = j
    return runs


def measure(bench, info) -> dict:
    out = {k: [] for k in KEYS}
    trace = []
    for (seq, rep), t0 in zip(info["sequences"], info["starts"]):
        got = bursts_of(bench, t0, t0 + RUN)
        pos = np.mean([k < len(got) and got[k] == x for k, x in enumerate(seq)])
        out["repeat" if rep else "plain"].append(tuple(got) == seq)
        out["pos rep" if rep else "pos plain"].append(pos)
        out["long"].append(len(got) > len(seq))
        out["short"].append(len(got) < len(seq))
        trace.append(("".join(map(str, seq)), "".join(map(str, got))))
    return {k: float(np.mean(v)) if v else np.nan for k, v in out.items()} | {"trace": trace}


EXPERIMENT = Experiment("L53", build, schedule, measure, CONDITIONS, KEYS, SEEDS)


def paired(condition: str, rows: list[dict]) -> None:
    """Repeat minus plain, paired by seed."""
    from proto.report import mean_se

    print(f"     repeat - plain: {mean_se([r['repeat'] - r['plain'] for r in rows], 3)}")


def main() -> None:
    EXPERIMENT.main(f"{len(SEEDS)} {'tuning' if SEEDS.start < REPORT_SEEDS.start else 'report'} seeds ({SEEDS.start} to "
                    f"{SEEDS.stop - 1}), sequences of {OBJECTS} objects held as tokens in {MODULES} modules", width=14,
                    after=paired)


if __name__ == "__main__":
    main()
