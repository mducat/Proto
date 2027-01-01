"""S19's sketch: S18's (wants and worths as numbers, no spikes; `s18_what_acts_need/sketch.py`) in a world that changes, with the rule that has an act listen again.
Its choice is the one measured on spikes in S18 (12.8 a mV, and 0.04 mV left by the last one), not fitted; a walk's cost and a want's step are still from S17's fit.

    python sketch.py                          the page's tables (40 lives a line; some three minutes)
    python sketch.py give=4.5 turn=48 lives=20    one line

The world: S18's (which of three things is wanted, and a side drawn by lot at each arrival: neither says what to do), but for `turn`: from that need on the store opens with the light on one side only. What is then right there with the light
on the other is `back`, which draws the side again: 5 acts a need on average at the best, where it was 4.
What an act asks for is a number of mV for each sense (9 at first; over 3 it is heard). S18's rule: an act that works although a sense is not as it was the last time it worked gives up that sense.
give   mV that an act which fails where, by all it still asks for, it should have worked gives back to each sense that is not as it was the last time it worked (0: S18's network; 9: heard from the first such failure on; 4.5 and 2: from the second).
record "last": what an act remembers is the last time it worked, sense by sense.   "all": every time it did (S18's circuit as written): nothing is then ever to blame.
heard  "all": every sense is heard for good (S13's circuit), with S17's step as in the others.
slip   the share of the acts that would work and do not, by chance, all along the life.   fault: the share whose success is misjudged, as in S18's sketch.
back   from that need on the light no longer matters.   hold: mV that hold an act back where S18's push has found that it can't work (tried, and left out).
paid   0: no need met ever brings reward.
A unit answers again when what it was found on is back: a sense heard once more and given up again costs the units found meanwhile, not what had been learned."""
import sys

import numpy as np

PLACES = ("nowhere", "at the thing", "at the store", "nowhere, laden", "at the thing, laden", "at the store, laden")
RIGHT = (0, 1, 0, 2, 2, 3)                 # go, take, back, use: what is right in each place
KEEN = 3.0                                 # mV: what an act must ask with for a sense to be heard


def life(seed, give=0.0, hold=0.0, turn=10**9, back=10**9, record="last", heard="found", paid=1, slip=0.0, fault=0.0, m=1, step=.18, push=4.0, needs=96, beta=12.8, habit=.04, w0=2.0, spare0=2.0, w_max=7.0, cost_stay=.03, cost_walk=.3, a_w=.015, r_w=3.7, leak=.4,
         v0=.7, v_max=6.0, a_v=.006, r_v=.4, c_v=.003, k_sig=72.0, r0=1.02, cap=100.0, floor=1.25, t_stay=1.3, t_walk=3.0, t_need=90.0):
    """One life: (acts: need, place, side, want, what it did, whether nothing foretold that it would fail), (needs: met, acts, acts that were not the right one), the senses heard after each need, the units found."""
    rng, chance = np.random.default_rng(seed), np.random.default_rng(10_000 + seed)
    n_s = 4 + m
    asks, settled, seen = np.full((4, n_s), 9.0), np.zeros((4, n_s), bool), {}
    at, want, worth, spare = {}, [], [], []                            # a unit: what it was found on, its wants, its worth, the synapses the step takes from

    def senses(place, thing, sides):
        return (place in (1, 4), place in (2, 5), place >= 3, thing) + sides

    def hearing():
        return np.ones(n_s, bool) if heard == "all" else (asks > KEEN).any(0)

    def unit(r, on):
        key = tuple(r[s] if on[s] else None for s in range(n_s))
        first = key not in at
        if first:
            at[key] = len(want)
            want.append(np.full(4, w0)), worth.append(v0), spare.append(np.full(4, spare0 if step else 0.0))
        return at[key], first

    def differ(k, r):                                                  # the senses that are not as they were when it worked
        return np.array([(r[q] != seen[k][q][-1]) if record == "last" else (r[q] not in seen[k][q]) for q in range(n_s)])

    def pay_worth(u, dv):
        worth[u] = min(v_max, max(0.0, worth[u] + (dv * (1 - worth[u] / v_max) if dv > 0 else dv)))

    def pay_want(u, k, dw):
        want[u][k] = min(w_max, max(0.0, want[u][k] + dw))

    acts_log, need_log, heard_log, on = [], [], [], hearing()
    for n in range(needs):
        thing, place, sides = n % 3, 0, tuple(int(v) for v in rng.integers(2, size=m))
        t, acts, wrong, met, prev, last = 0.0, 0, 0, False, None, None
        u, _ = unit(senses(place, thing, sides), on)
        while t < t_need:
            on = hearing()
            r = senses(place, thing, sides)
            u, _ = unit(r, on)
            drive = want[u] + spare[u] + (habit * (np.arange(4) == last) if acts else 0)
            tempting = {}
            for a in seen if heard != "all" and push else ():
                odd = np.nonzero(differ(a, r) & (asks[a] > KEEN))[0]
                if len(odd) == 1 and not settled[a][odd[0]]:
                    tempting[a] = odd[0]
                    drive = drive + push * (np.arange(4) == a)
                if hold and settled[a][odd].any():
                    drive = drive - hold * (np.arange(4) == a)
            p = np.exp(beta * (drive - drive.max()))
            k = last = int(rng.choice(4, p=p / p.sum()))
            acts += 1
            opens = place == 5 and (n < turn or n >= back or sides[0] == 0)
            wrong += k != (2 if place == 5 and not opens else RIGHT[place])
            changes, dt, did, reward = [], t_stay, "none", False
            slipped = bool(slip) and chance.random() < slip            # the act comes to nothing, as a hand that slips
            if slipped:
                pass
            elif k in (0, 2):                                          # walk to the thing, or to the store
                to = (4 if place >= 3 else 1) if k == 0 else (5 if place >= 3 else 2)
                new = tuple(int(v) for v in rng.integers(2, size=m))
                if place in ((1, 4) if k == 0 else (2, 5)):
                    did = "redraw"
                    if new != sides:
                        changes.append(((place, new), True))
                else:
                    did, dt, way = "walk", t_walk, 3 if place >= 3 else 0
                    if way != place:
                        changes.append(((way, sides), True))
                    changes.append(((to, new), False))
            elif k == 1 and place == 1:
                did = "take"
                changes.append(((4, sides), True))
            elif k == 3 and opens:
                did, reward = "use", True
            pay_want(u, k, -(cost_walk if did == "walk" else cost_stay))
            if step and did == "none":
                spare[u][k] = max(0.0, spare[u][k] - step)
            x, share = u, dt / (len(changes) + 1)
            pay_worth(x, -c_v * share)
            for (place_, sides_), quick in changes:
                y, first = unit(senses(place_, thing, sides_), on)
                if y == x:                                             # what is heard has not changed: the same unit goes on
                    continue
                better = worse = 0.0
                if not first:
                    if worth[y] >= floor:
                        better = min(cap, k_sig * max(0.0, worth[y] / max(worth[x], 1e-6) - r0))
                    if worth[x] >= floor:
                        worse = min(cap, k_sig * max(0.0, worth[x] / max(worth[y], 1e-6) - r0))
                if better or worse:
                    pay_want(u, k, a_w * better - a_w * worse)
                    if quick and prev is not None and better:
                        pay_want(*prev, leak * a_w * better)
                    pay_worth(x, a_v * better - a_v * worse)
                pay_worth(y, -c_v * share)
                x = y
            if reward and paid:
                pay_want(u, k, r_w)
                if prev is not None:
                    pay_want(*prev, leak * r_w)
                pay_worth(u, r_v)
            works = (did != "none") != (bool(fault) and chance.random() < fault)
            if k in tempting and not works:
                settled[k][tempting[k]] = True
            surprised = False
            if works:
                if k in seen:
                    asks[k][differ(k, r)] = 0.0
                seen.setdefault(k, [[] for _ in range(n_s)])
                for q in range(n_s):
                    seen[k][q].append(r[q])
            elif k in seen and not (differ(k, r) & (asks[k] > KEEN)).any():
                surprised = True
                asks[k][differ(k, r)] = np.minimum(9.0, asks[k][differ(k, r)] + give)
            acts_log.append((n, place, sides[0], k, did, surprised))
            t += dt
            if reward:
                met = True
                break
            prev = (u, k)
            if changes:
                place, sides = changes[-1][0]
        on = hearing()
        need_log.append((met, acts, wrong)), heard_log.append(on)
    return acts_log, need_log, heard_log, len(want)


def first_six(per, start, stop):
    """The first need (1 is `start`) from which six in a row are met with three acts too many at most in all."""
    return next((i - start + 1 for i in range(start, stop - 5) if all(p[0] for p in per[i:i + 6]) and sum(p[2] for p in per[i:i + 6]) <= 3), np.nan)


def mean(v, d=1):
    v = np.array([x for x in v if x == x], float)
    return "never" if not len(v) else f"{v.mean():.{d}f}" + (f" ± {v.std(ddof=1) / len(v) ** .5:.{d}f}" if len(v) > 1 else "")


def row(name, lives=40, **how):
    """A line of the first table: before the change, and after it."""
    needs, turn = how.setdefault("needs", 96), how.get("turn", 10**9)
    got = [life(s, **how) for s in range(lives)]
    end = min(turn, needs)
    cells = [mean([first_six(per, 0, end) for _, per, _, _ in got]) + f" ({sum(first_six(per, 0, end) == first_six(per, 0, end) for _, per, _, _ in got)})", mean([sum(a[5] for a in log if a[0] < end) for log, *_ in got])]
    if turn < needs:
        again = [next((i - turn + 1 for i in range(turn, needs) if all(h[4] for h in hears[i:])), np.nan) for _, _, hears, _ in got]
        cells += [mean(again) + f" ({sum(x == x for x in again)})", mean([sum(a[3] == 3 and a[1] == 5 and a[2] == 1 for a in log if a[0] >= turn) for log, *_ in got]),
                  mean([sum(p[0] for p in per[turn:]) for _, per, _, _ in got]), mean([np.mean([p[2] for p in per[turn:turn + 24]]) for _, per, _, _ in got]), mean([np.mean([p[2] for p in per[-24:]]) for _, per, _, _ in got]),
                  mean([first_six(per, turn, needs) for _, per, _, _ in got]) + f" ({sum(first_six(per, turn, needs) == first_six(per, turn, needs) for _, per, _, _ in got)})"]
    right = [bool(h[-1][:3].all() and not h[-1][3] and (h[-1][4] == (turn < needs))) for _, _, h, _ in got]
    cells += [f"{np.mean(right):.2f}", f"{mean([u for *_, u in got], 0)} ({max(u for *_, u in got)})", mean([sum(p[1] for p in per) for _, per, _, _ in got], 0)]
    print(f"| {name} | " + " | ".join(cells) + " |", flush=True)


TURNED = "| | Six in a row from need (lives) | Failures nothing foretold, before the change | The side heard for good, from the need after it (lives) | `use` with the light on the wrong side | Needs met, of 48 | Acts too many a need, needs 1 to 24 after it | the last 24 | Six in a row again, from the need after it (lives) | Hears at the end the senses it needs and no other | Units found (most) | Acts |"
STILL = "| | Six in a row from need (lives) | Failures nothing foretold | Hears at the end the senses it needs and no other | Units found (most) | Acts |"

if __name__ == "__main__":
    how = {}
    for a in sys.argv[1:]:
        k, v = a.split("=")
        how[k] = v if k in ("record", "heard") else int(v) if k in ("turn", "back", "needs", "lives", "m", "paid") else float(v)
    if how:
        turned = how.get("turn", 10**9) < how.get("needs", 96)
        print((TURNED if turned else STILL) + "\n|" + "---|" * (12 if turned else 6))
        row(" ".join(sys.argv[1:]), **how)
        sys.exit()
    print("The side matters from the 49th need on (96 needs)\n" + TURNED + "\n|" + "---|" * 12)
    row("every sense heard", turn=48, heard="all")
    row("the senses its acts need (S18)", turn=48)
    row("the same, listening again: 9 mV a failure, heard from the first", turn=48, give=9)
    row("**4.5 mV, from the first; gone at the next success without it**", turn=48, give=4.5)
    row("2 mV, from the second", turn=48, give=2)
    row("the same, every success remembered", turn=48, give=9, record="all")
    print("\nNothing changes, and 1 act in 100 comes to nothing by chance (96 needs)\n" + STILL + "\n|" + "---|" * 6)
    for name, give in (("the senses its acts need (S18)", 0), ("heard again from the first failure", 9), ("from the second", 2)):
        row(name, slip=.01, give=give)
    print("\nNothing changes, and 1 act in 100 is misjudged, a success taken for a failure or a failure for a success\n" + STILL + "\n|" + "---|" * 6)
    for name, give in (("the senses its acts need (S18)", 0), ("heard again from the first failure", 9), ("from the second", 2)):
        row(name, fault=.01, give=give)
