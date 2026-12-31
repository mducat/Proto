"""A rate-level sketch of S13's bench with two useless senses, to choose a design before any life is run. NOT the circuit.

    python sketch.py            the tables below (16 sketch lives a line, some minutes)
    python sketch.py --sweep    the retained design against the sketch's uncertain values
    python sketch.py --fitted   step 2's tables: four values fitted on S13's kept lives as written, then the pools one by one and the fixed step

What it holds: the world of `1_bench` (go, take, back, use; the dead end at the store empty-handed; a side redrawn at each arrival,
a thing fixed within a need), found situations as table rows, and the rule's main terms as numbers: a want is worn by each choice
(0.03 mV, 0.2 for a walk: the unpaid lives), paid by `better` (a ratio of two worths over a floor, closed at a first sight), charged
by `worse`, paid 3.7 mV by a reward, 0.4 of a quick pay reaching the act before (S16's readings); a worth is credited to the
situation before a rise, worn by the time spent, raised by a reward. The choice is a softmax of the summed drive.
What it does not hold: spikes, timings, the handover between units, the choice's own dynamics. Its values are set by hand on S13's
kept lives (the course of the worths and wants by 8 needs), not fitted. It reproduces, as written: the locks (1.7 a life for 2.9,
at the store and at the thing), their move to the thing when the marks end (S16), the leak's help in the plain world (3.8 needs for 5.3).
It is too kind to the early life (1,491 acts a life for 2,491) and to the order at the end (9 lives of 16 for 1 of 8).

Grains of sharing (`grain`), beside the unit of the full pattern: "single" each sense alone; "pairs" each pair of senses;
"loo" the pattern less one sense (one coarser situation for each sense left out)."""
import sys
from dataclasses import dataclass, replace

import numpy as np


@dataclass
class P:
    needs: int = 192
    thing: bool = True          # the two senses that say nothing of what to do
    toss: bool = True
    beta: float = 1.5           # sharpness of the choice, per mV
    w0: float = 2.0
    w_max: float = 7.0
    cost_stay: float = 0.03     # mV a choice
    cost_walk: float = 0.2
    a_w: float = 0.03           # mV per Hz of `better`
    r_w: float = 3.7            # mV a reward
    leak: float = 0.4           # share of a quick pay that reaches the act before (0: S16's marks ended)
    v0: float = 0.7
    v_max: float = 6.0
    a_v: float = 0.006
    r_v: float = 0.4
    c_v: float = 0.003          # mV a second spent in a situation
    k: float = 72.0             # Hz per unit of ratio
    r0: float = 1.02
    cap: float = 100.0
    floor: float = 1.25
    t_stay: float = 1.3
    t_walk: float = 3.0
    t_need: float = 90.0
    dip: float = 1.0            # a fall takes from a want what a rise gives
    paid: bool = True
    grain: str = "loo"
    share_wants: bool = False   # the wants also read the coarser grain
    share_worth: bool = False   # the worth too
    unit_scale: float = 1.0     # the weight of the full pattern's unit in the wants' sum
    unit_worth_scale: float = -1.0   # and in the worth's (under 0: the same)
    wants_scale: float = 1.0    # of each coarser one, for the wants
    worth_scale: float = 1.0    # and for the worth
    unit_wants: bool = True
    unit_worth: bool = True
    # step 2 (nothing of it in the tables above)
    habit: float = 0.0          # mV: the want of the act before comes back more easily, within a need (S07's habit)
    step: float = 0.0           # mV an act with nothing felt takes from its want, on synapses of the full pattern's own (S11.3's fixed step)
    spare: float = 2.0          # mV: what those synapses hold at first
    spare_wears: bool = False   # they wear with each choice as the paid ones do (S11.3's `whole`, the form its agent carries)
    skip: tuple = ()            # pools left out, by the sense they miss (0 at the thing, 1 at the store, 2 the hand, 3 which thing, 4 which side)


RIGHT = {0: 0, 1: 1, 2: 0, 3: 2, 4: 2, 5: 3}     # body code -> the want that serves: go, take, back, use
_ids = {}


def _id(key):
    return _ids.setdefault(key, len(_ids))


def coarse(code, i, j, p):
    """The coarser situations that are on with a pattern (body code, thing, side)."""
    senses = [("at thing", code in (1, 4)), ("at store", code in (2, 5)), ("holding", code >= 3)]
    if p.thing: senses.append(("thing", i))
    if p.toss: senses.append(("side", j))
    n = range(len(senses))
    if p.grain == "single":
        return [_id(s) for s in senses]
    if p.grain == "pairs":
        return [_id((senses[x], senses[y])) for x in n for y in n if x < y]
    if p.grain == "loo":
        return [_id(tuple(s for k, s in enumerate(senses) if k != x)) for x in n if x not in p.skip]
    raise ValueError(p.grain)


def life(seed, p):
    rng = np.random.default_rng(seed)
    units, wu, vu = {}, [], []                       # the full patterns' units: wants (4) and worth
    wc = np.full((600, 4), p.w0)                     # the coarser ones'
    vc = np.full(600, p.v0)
    spare, last = [], None                           # the step's own synapses, by full pattern; the last want taken
    log, per_need = [], []

    def unit(code, i, j):
        key = (code, i if p.thing else 0, j if p.toss else 0)
        new = key not in units
        if new:
            units[key] = len(wu); wu.append(np.full(4, p.w0)); vu.append(p.v0); spare.append(np.full(4, p.spare if p.step else 0.0))
        return units[key], new

    def worth(u, cs):
        us = p.unit_scale if p.unit_worth_scale < 0 else p.unit_worth_scale
        return (us * vu[u] if p.unit_worth else 0.0) + (p.worth_scale * vc[cs].sum() if p.share_worth else 0.0)

    def add_worth(u, cs, dv):
        if p.unit_worth:
            vu[u] = min(p.v_max, max(0.0, vu[u] + (dv * (1 - vu[u] / p.v_max) if dv > 0 else dv)))
        if p.share_worth:
            for c in cs:
                vc[c] = min(p.v_max, max(0.0, vc[c] + (dv * (1 - vc[c] / p.v_max) if dv > 0 else dv)))

    def add_want(u, cs, k, dw):
        if p.unit_wants:
            wu[u][k] = min(p.w_max, max(0.0, wu[u][k] + dw))
        if p.share_wants:
            for c in cs:
                wc[c, k] = min(p.w_max, max(0.0, wc[c, k] + dw))

    for n in range(p.needs):
        i, code, j = n % 3, 0, int(rng.integers(2))
        t, acts, met, prev = 0.0, 0, False, None
        u, _ = unit(code, i, j)
        while t < p.t_need:
            cs = coarse(code, i, j, p)
            drive = (p.unit_scale * wu[u] if p.unit_wants else np.zeros(4)) + (p.wants_scale * wc[cs].sum(0) if p.share_wants else 0.0)
            drive = drive + spare[u]
            if p.habit and acts:
                drive = drive + p.habit * (np.arange(4) == last)
            pr = np.exp(p.beta * (drive - drive.max())); pr /= pr.sum()
            k = int(rng.choice(4, p=pr)); acts += 1
            last = k
            # what the act does: the situations that come, in order, and whether each comes at once
            changes, dt, kind, reward = [], p.t_stay, "none", False
            if k in (0, 2):
                there = (1, 4) if k == 0 else (2, 5)
                to = (4 if code >= 3 else 1) if k == 0 else (5 if code >= 3 else 2)
                j2 = int(rng.integers(2)) if p.toss else j
                if code in there:                    # aimed where the body is: the side is drawn again
                    kind = "redraw"
                    if j2 != j: changes.append(((code, i, j2), True))
                else:
                    kind, dt = "walk", p.t_walk
                    way = 3 if code >= 3 else 0      # on the way the body is nowhere
                    if way != code: changes.append(((way, i, j), True))
                    changes.append(((to, i, j2), False))
            elif k == 1 and code == 1:
                kind = "take"; changes.append(((4, i, j), True))
            elif k == 3 and code == 5:
                kind, reward = "use", True
            add_want(u, cs, k, -(p.cost_walk if kind == "walk" else p.cost_stay))
            if p.spare_wears:
                spare[u][k] = max(0.0, spare[u][k] - (p.cost_walk if kind == "walk" else p.cost_stay))
            if p.step and kind == "none":
                spare[u][k] = max(0.0, spare[u][k] - p.step)
            xu, xcs = u, cs
            share = dt / (len(changes) + 1)
            add_worth(xu, xcs, -p.c_v * share)
            for (ycode, yi, yj), quick in changes:
                yu, new = unit(ycode, yi, yj)
                ycs = coarse(ycode, yi, yj, p)
                vx, vy = worth(xu, xcs), worth(yu, ycs)
                b = w = 0.0
                if not new:                          # a first sight is closed
                    if vy >= p.floor: b = min(p.cap, p.k * max(0.0, vy / max(vx, 1e-6) - p.r0))
                    if vx >= p.floor: w = min(p.cap, p.k * max(0.0, vx / max(vy, 1e-6) - p.r0))
                if not p.paid: b = 0.0
                if b or w:
                    add_want(u, cs, k, p.a_w * b - p.dip * p.a_w * w)
                    if quick and prev is not None and p.leak and b:
                        add_want(*prev, p.leak * p.a_w * b)
                    add_worth(xu, xcs, p.a_v * b - p.a_v * w)
                add_worth(yu, ycs, -p.c_v * share)
                xu, xcs = yu, ycs
            if reward and p.paid:
                add_want(u, cs, k, p.r_w)
                if prev is not None and p.leak: add_want(*prev, p.leak * p.r_w)
                add_worth(u, cs, p.r_v)
            log.append((n, code, i, j, k, kind))
            t += dt
            if reward:
                met = True; break
            prev = (u, cs, k)
            if changes:
                (code, _, j), _ = changes[-1]
                u = xu
        per_need.append((met, acts, t))
    return dict(log=log, needs=per_need)


def measures(r, p):
    met = np.array([m for m, _, _ in r["needs"]]); acts = np.array([a for _, a, _ in r["needs"]])
    good = [i for i in range(len(acts) - 5) if met[i:i + 6].all() and acts[i:i + 6].mean() <= 4.5]
    kept = next((i for i in good if all(q in good for q in range(i, len(acts) - 5))), None)
    by = {}                                          # held: one wrong want in 90 % of the choices of the second half, 4 at least
    for n, code, i, j, k, kind in r["log"]:
        if n >= p.needs // 2: by.setdefault((code, i, j), []).append(k)
    held = [(key[0], max(set(v), key=v.count)) for key, v in by.items()
            if len(v) >= 4 and max(v.count(x) for x in set(v)) >= 0.9 * len(v) and max(set(v), key=v.count) != RIGHT[key[0]]]
    return dict(learned=float(bool(good) and good[-1] == len(acts) - 6), first=good[0] if good else None, kept=kept,
                four=float(((acts[-24:] == 4) & met[-24:]).sum()), held=held, acts=int(acts.sum()), met=int(met.sum()),
                dead=sum(1 for n, code, *_ in r["log"] if code == 2))


def table(name, p, seeds=range(16)):
    ms = [measures(life(s, p), p) for s in seeds]
    se = lambda v: f"{np.mean(v):.1f} ± {np.std(v, ddof=1) / len(v) ** .5:.1f}" if len(v) > 1 else "-"
    where = {}
    for m in ms:
        for code, k in m["held"]: where[(code, "go take back use".split()[k])] = where.get((code, "go take back use".split()[k]), 0) + 1
    print(f"{name:44s} order at the end {int(sum(m['learned'] for m in ms)):2d}/{len(ms)} | six in a row first at {se([m['first'] for m in ms if m['first'] is not None]):>12s}"
          f" | last 24 in four acts {se([m['four'] for m in ms]):>10s} | held {se([float(len(m['held'])) for m in ms]):>9s} a life"
          f" | acts {se([m['acts'] for m in ms]):>13s} | met {se([m['met'] for m in ms]):>11s} | choices at the dead end {se([m['dead'] for m in ms]):>13s}  {where if where else ''}")


SIX = dict(grain="loo", share_wants=True, share_worth=True, unit_scale=1 / 6, wants_scale=1 / 6, worth_scale=1 / 6)   # six pools alike: the sums stay a unit's

if __name__ == "__main__":
    two, plain = P(), P(needs=96, thing=False, toss=False)
    if "--fitted" in sys.argv:
        print("-- step 2, 96 needs: the choice's sharpness, a walk's cost, the habit and a want's step fitted on the course of S13's 8 kept lives as written (choices, dead end and needs lost by period)")
        fitted = replace(two, needs=96, beta=2.5, cost_walk=0.3, habit=0.8, a_w=0.015)
        six = replace(fitted, **SIX)
        less = lambda *skip, **kw: replace(six, skip=skip, unit_scale=1 / (6 - len(skip)), wants_scale=1 / (6 - len(skip)), worth_scale=1 / (6 - len(skip)), **kw)
        for name, p in (("as written (what is fitted)", fitted), ("shared", six), ("  without the pool that misses the hand", less(2)), ("  without the one that misses the thing's place", less(0)),
                        ("  without the one that misses the store", less(1)), ("  a third of the say to the full pattern", replace(six, unit_scale=1 / 3, wants_scale=2 / 15, worth_scale=2 / 15)),
                        ("shared, a step of 0.1 mV", replace(six, step=0.1)), ("shared, a step of 0.2 mV", replace(six, step=0.2)), ("shared, a step of 0.4 mV", replace(six, step=0.4)),
                        ("shared, 0.2 mV, half the room", replace(six, step=0.2, spare=1.0)), ("shared, 0.2 mV, a room that wears", replace(six, step=0.2, spare_wears=True)), ("as written, a step of 0.2 mV", replace(fitted, step=0.2))):
            table(name, p)
        sys.exit()
    if "--sweep" in sys.argv:
        for name, kw in (("as set", {}), ("marks ended", dict(leak=0.0)), ("wants' step halved", dict(a_w=0.015)), ("wants' step doubled", dict(a_w=0.06)),
                         ("worths' step halved", dict(a_v=0.003)), ("worths' step doubled", dict(a_v=0.012)), ("signal half as strong", dict(k=36)),
                         ("signal blind under 1.15", dict(r0=1.15)), ("walks cost half", dict(cost_walk=0.1)), ("walks cost twice", dict(cost_walk=0.4)),
                         ("worth worn a third", dict(c_v=0.001)), ("worth worn twice", dict(c_v=0.006)), ("reward pays half", dict(r_w=1.8)),
                         ("floor 1.0", dict(floor=1.0)), ("floor 1.5", dict(floor=1.5)), ("softer choice", dict(beta=1.0)), ("sharper choice", dict(beta=2.5))):
            table(f"as written, {name}", replace(two, **kw), range(8))
            table(f"  one sense less, {name}", replace(two, **SIX, **kw), range(8))
        sys.exit()
    print("-- the sketch against the lives (S13 as written; S16 marks ended)")
    table("plain world, as written", plain)
    table("plain world, marks ended", replace(plain, leak=0.0))
    table("two senses, as written", two)
    table("two senses, marks ended", replace(two, leak=0.0))
    print("-- sharing: the pattern less one sense, six pools alike (retained)")
    table("one sense less", replace(two, **SIX))
    table("  the wants alone share", replace(two, **{**SIX, "share_worth": False, "unit_worth_scale": 1.0}))
    table("  the worth alone shares", replace(two, **{**SIX, "share_wants": False, "unit_scale": 1.0, "unit_worth_scale": 1 / 6}))
    table("  unpaid", replace(two, **SIX, paid=False), range(4))
    table("  marks ended", replace(two, **SIX, leak=0.0))
    table("  coarser pools twice as strong", replace(two, **{**SIX, "unit_scale": 1 / 3, "wants_scale": 1 / 3, "worth_scale": 1 / 3, "floor": 2.5}))
    table("  plain world", replace(plain, **{**SIX, "unit_scale": 1 / 4, "wants_scale": 1 / 4, "worth_scale": 1 / 4}))
    print("-- the side alone as useless sense, 96 needs (the cheap first cell): five pools alike")
    side = P(needs=96, thing=False)
    FIVE = {**SIX, "unit_scale": 1 / 5, "wants_scale": 1 / 5, "worth_scale": 1 / 5}
    table("side alone, as written", side)
    table("side alone, one sense less", replace(side, **FIVE))
    table("  the wants alone share", replace(side, **{**FIVE, "share_worth": False, "unit_worth_scale": 1.0}))
    table("  the worth alone shares", replace(side, **{**FIVE, "share_wants": False, "unit_scale": 1.0, "unit_worth_scale": 1 / 5}))
    print("-- two senses cut at 96 needs")
    table("two senses, 96 needs, as written", replace(two, needs=96))
    table("two senses, 96 needs, one sense less", replace(two, needs=96, **SIX))
    print("-- other grains, same weights")
    table("each sense alone", replace(two, **{**SIX, "grain": "single"}))
    table("each pair of senses", replace(two, **{**SIX, "grain": "pairs", "unit_scale": 1 / 11, "wants_scale": 1 / 11, "worth_scale": 1 / 11}))
