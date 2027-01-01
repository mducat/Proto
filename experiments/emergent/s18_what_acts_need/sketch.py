"""The sketch S18's design comes from: S17's fitted one (wants and worths as numbers, S13's rule, no spikes; `s17_one_sense_less/sketch.py --fitted`)
with any number of useless senses, and the rule that finds which senses to hear.

    python sketch.py                      the three tables of the page (160 lives a line, 96 paid needs; five minutes)
    python sketch.py m=1 play=8 step=.2   one line

The world: which of three things is wanted (fixed within a need) and `m` sides drawn by lot at each arrival; none says anything of what to do.
rule  "none"   every sense is heard for good (S13).
      "agree"  all are heard at first; an act that works again although a sense has changed gives up that sense; a sense no act asks for is no longer heard.
      "both"   none is heard at first; an act that fails where it worked asks for the senses that differ, and gives them up as above (Mill's difference and agreement).
who   "anew"   a situation found while other senses were heard is never used again.
      "lot"    it still answers when what is heard fits it; one of those that fit, drawn at each visit.
step  what an act with nothing felt costs, on synapses never paid (S17's step 2).      slip  the share of acts whose success is misjudged.
play  as many needs more, before the 96, that bring no reward when met.
push  (step 2) mV that favour an act where one sense only, of those it still asks for, is not as when it worked, until it has been tried so: it either gives up the sense or is known to need it.
late  (step 2) the push comes 60 ms after the choice has begun, as in the circuit first run: it is worth its mV as often as a small bench says, by how far another want is ahead (`LATE`).
same  (step 2) the first needs in which the sides at the store are always the same: a coincidence.
turn  (the next question) the need from which the side matters: `use` then works with the light on one side only.
again (the next question) an act that fails where, by all it still asks for, it has worked asks again for the senses that are not as when it last did (Mill's difference); 2: at the second such failure since it last worked.
alone the thing wanted is always the same one: with m=0, no useless sense at all."""
import sys

import numpy as np

SENSES = ("at the thing", "at the store", "in hand", "which thing")
LATE = (0, .5, 1, 2), (.99, .92, .2, 0)     # mV another want is ahead; how often a push of 4 mV that comes 60 ms late wins all the same (`push_alone`, 50 to 75 choices each; 2 mV: taken to be lost)


def life(seed, m=1, rule="agree", who="anew", step=0.0, slip=0.0, play=0, push=0.0, late=0, same=0, turn=10**9, again=0, alone=0, needs=96, pool=10**6, spare0=2.0, beta=2.5, w0=2.0, w_max=7.0, cost_stay=.03, cost_walk=.3, a_w=.015, r_w=3.7, leak=.4,
         v0=.7, v_max=6.0, a_v=.006, r_v=.4, c_v=.003, k_sig=72.0, r0=1.02, cap=100.0, floor=1.25, t_stay=1.3, t_walk=3.0, t_need=90.0, habit=.8):
    """One life: (acts: need, place, want, what it did, whether one sense only told something then), (needs: met, acts), units found by need, senses heard by need, the senses each act still asks for at the end."""
    rng, extra = np.random.default_rng(seed), np.random.default_rng(10_000 + seed)
    n_s = 4 + m
    asks, given_up, settled, worked = np.zeros((4, n_s), bool), np.zeros((4, n_s), bool), np.zeros((4, n_s), bool), {}
    notes, want, worth, spare = [], [], [], []                          # a unit: the senses it was found on, its wants, its worth, the synapses the step takes from

    def senses(place, thing, sides):
        return (place in (1, 4), place in (2, 5), place >= 3, thing) + sides

    def heard_now():
        return np.ones(n_s, bool) if rule == "none" else (~given_up).any(0) if rule == "agree" else (asks & ~given_up).any(0)

    def unit(r, heard):
        """The unit that answers, found or recruited now: (unit, first sight)."""
        on = {(s, r[s]) for s in range(n_s) if heard[s]}
        fit = [u for u, note in enumerate(notes) if note is not None and on <= note]
        if fit:
            return (fit[int(extra.integers(len(fit)))] if who == "lot" else fit[0]), False
        if sum(x is not None for x in notes) >= pool:
            return None, True
        notes.append(on), want.append(np.full(4, w0)), worth.append(v0), spare.append(np.full(4, spare0 if step else 0.0))
        return len(notes) - 1, True

    def pay_worth(u, dv):
        if u is not None:
            worth[u] = min(v_max, max(0.0, worth[u] + (dv * (1 - worth[u] / v_max) if dv > 0 else dv)))

    def pay_want(u, k, dw):
        if u is not None:
            want[u][k] = min(w_max, max(0.0, want[u][k] + dw))

    acts_log, need_log, units_log, heard_log, heard, failed = [], [], [], [], heard_now(), [0] * 4
    for n in range(play + needs):
        thing, place, sides = 0 if alone else n % 3, 0, tuple(int(v) for v in rng.integers(2, size=m))
        t, acts, met, prev, last = 0.0, 0, False, None, None
        u, _ = unit(senses(place, thing, sides), heard)
        while t < t_need:
            now = heard_now()
            if (now != heard).any():
                heard = now
                if who == "anew":
                    notes[:] = [None] * len(notes)
                u, _ = unit(senses(place, thing, sides), heard)
            r = senses(place, thing, sides)
            drive = want[u] + spare[u] if u is not None else np.full(4, w0)
            if acts:
                drive = drive + habit * (np.arange(4) == last)
            tempting, plain = {}, drive
            for a in worked if rule == "agree" else ():
                odd = [q for q in range(n_s) if r[q] != worked[a][q] and not given_up[a][q]]
                if len(odd) == 1 and not settled[a][odd[0]]:
                    tempting[a] = odd[0]
                    if not late or extra.random() < np.interp(max(plain[b] for b in range(4) if b != a) - plain[a], *LATE):
                        drive = drive + push * (np.arange(4) == a)
            p = np.exp(beta * (drive - drive.max()))
            k = last = int(rng.choice(4, p=p / p.sum()))
            acts += 1
            changes, dt, did, reward = [], t_stay, "none", False
            if k in (0, 2):                                              # walk to the thing, or to the store
                to = (4 if place >= 3 else 1) if k == 0 else (5 if place >= 3 else 2)
                new = tuple(int(v) for v in rng.integers(2, size=m))
                if n < same and k == 2:
                    new = (0,) * m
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
            elif k == 3 and place == 5 and (n < turn or sides[0] == 0):
                did, reward = "use", True
            pay_want(u, k, -(cost_walk if did == "walk" else cost_stay))
            if step and did == "none" and u is not None:
                spare[u][k] = max(0.0, spare[u][k] - step)
            x, share = u, dt / (len(changes) + 1)
            pay_worth(x, -c_v * share)
            for (place_, sides_), quick in changes:
                on = {(s, v) for s, v in enumerate(senses(place_, thing, sides_)) if heard[s]}
                if x is not None and on <= notes[x]:                      # what is heard has not changed: the same unit goes on
                    continue
                y, first = unit(senses(place_, thing, sides_), heard)
                if y is None:
                    x = None
                    continue
                better = worse = 0.0
                if not first and x is not None:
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
            if reward and n >= play:
                pay_want(u, k, r_w)
                if prev is not None:
                    pay_want(*prev, leak * r_w)
                pay_worth(u, r_v)
            works = (did != "none") != bool(slip and extra.random() < slip)
            if k in tempting and not works:
                settled[k][tempting[k]] = True
            if works:
                if k in worked:
                    given_up[k] |= np.array([a != b for a, b in zip(r, worked[k])])
                worked[k] = r
                failed[k] = 0
            elif k in worked and again and not any(r[q] != worked[k][q] and not given_up[k][q] for q in range(n_s)):
                failed[k] += 1
                if failed[k] >= again:
                    given_up[k] &= np.array([a == b for a, b in zip(r, worked[k])])
            elif k in worked and rule == "both":
                differs = np.array([a != b for a, b in zip(r, worked[k])])
                if not (differs & asks[k] & ~given_up[k]).any():
                    asks[k] |= differs
            acts_log.append((n, place, k, did, k in tempting))
            t += dt
            if reward:
                met = True
                break
            prev = (u, k)
            if changes:
                (place, sides), u = changes[-1][0], x
        need_log.append((met, acts)), heard_log.append(heard_now()), units_log.append(len(notes))
    return acts_log, need_log, units_log, heard_log, ~given_up if rule != "both" else asks & ~given_up


def row(name, lives=160, needs=96, play=0, step2=False, **how):
    order, first, soon, last, acts, met, units, clear, kept, tried, last_tried = [], [], 0, [], [], [], [], [], {}, [], []
    for seed in range(lives):
        log, per, found, heard, asks = life(seed, needs=needs, play=play, **how)
        ok, n = np.array([a for a, _ in per])[play:], np.array([b for _, b in per])[play:]                     # the paid needs
        good = [i + 1 for i in range(needs - 5) if ok[i:i + 6].all() and n[i:i + 6].mean() <= 4.5]
        order.append(bool(good) and good[-1] == needs - 5), first.append(good[0] if good else np.nan), last.append(((n[-24:] == 4) & ok[-24:]).sum())
        soon += bool(good) and good[0] <= 48
        tried.append([a[3] != "none" for a in log if a[4]]), last_tried.append(max((a[0] + 1 for a in log if a[4]), default=np.nan))
        acts.append(n.sum()), met.append(ok.sum()), units.append(found[-1])
        right = [bool(h[:3].all() and not h[3:].any()) for h in heard]
        clear.append(next((i + 1 for i in range(len(right)) if all(right[i:])), np.nan))
        for k, s in zip(*np.nonzero(asks[:, 3:])):
            kept.setdefault(seed, set()).add(("go", "take", "back", "use")[k])

    def e(v, d=0):
        v = np.array(v, float)
        v = v[~np.isnan(v)]
        return "-" if not len(v) else f"{v.mean():.{d}f}" + (f" ± {v.std(ddof=1) / len(v) ** .5:.{d}f}" if len(v) > 1 else "")
    share = lambda k: f"{k / lives:.2f} ± {(k * (lives - k) / lives ** 3) ** .5:.2f}"
    who = "" if how.get("rule") == "none" or not kept else " (" + ", ".join(sorted({a for v in kept.values() for a in v})) + ")"
    print(f"| {name} | {share(soon)} | {e(first)} | {share(sum(order))} | {e(last, 1)} | {e(met, 1)} | {e(acts)} | {np.mean(units):.0f} ({max(units)}) | {e(clear, 1)} | {'all' if how.get('rule') == 'none' else share(len(kept)) + who} |" + (f" {e([len(t) for t in tried], 1)}, {e([sum(t) for t in tried], 1)}, {e(last_tried, 1)} |" if step2 else ""), flush=True)


def turned(name, lives=160, needs=144, turn=48, **how):
    before, met, acts, heard_side = [], [], [], 0
    for seed in range(lives):
        _, per, _, _, asks = life(seed, needs=needs, turn=turn, **how)
        before.append(sum(ok for ok, _ in per[24:48])), met.append(sum(ok for ok, _ in per[-24:])), acts.append(np.mean([n for _, n in per[-24:]]))
        heard_side += bool(asks[:, 4].any()) or how.get("rule") == "none"
    e = lambda v: f"{np.mean(v):.1f} ± {np.std(v, ddof=1) / len(v) ** .5:.1f}"
    print(f"| {name} | {e(before)} | {e(met)} | {e(acts)} | {heard_side / lives:.2f} |", flush=True)


HEAD = "| | Six in a row by need 48 | first from need | Order at the end | Last 24 in four acts | Needs met | Acts | Units found (most) | Hears the three it needs alone, from need | Lives that go on hearing another (the act that asks) |"
STEP2 = HEAD + " Acts where one sense only told something, those that worked, the last at need |"

if __name__ == "__main__":
    how = dict(a.split("=") for a in sys.argv[1:])
    step2 = "push" in how or "same" in how
    print(STEP2 + "\n" + "|---" * 11 + "|" if step2 else HEAD + "\n" + "|---" * 10 + "|")
    if how:
        row(" ".join(sys.argv[1:]), step2=step2, **{k: v if k in ("rule", "who") else float(v) if k in ("step", "slip", "push") else int(v) for k, v in how.items()})
        sys.exit()
    row("**As written: 1 side, every sense heard**", rule="none")
    row("the same with the step", rule="none", step=.2)
    row("**1 side, the senses its acts need**", )
    row("the same with the step", step=.2)
    for play in (4, 8, 12):
        row(f"{play} needs of play first", play=play)
    row("8 needs of play first, and the step", play=8, step=.2)
    for m in (2, 4, 8, 16, 32):
        row(f"{m} sides, the senses its acts need", m=m)
    row("3 sides, every sense heard", m=3, rule="none")
    row("1 side, situations found before still answer", who="lot")
    row("1 side, nothing heard at first", rule="both")
    row("1 side, 1 act in 100 misjudged", slip=.01)
    print("\n" + STEP2 + "\n" + "|---" * 11 + "|")
    two = lambda name, **how: row(name, step2=True, **how)
    two("1 side, no push")
    for push in (1, 2, 4, 6):
        two(f"1 side, a push of {push} mV" if push != 4 else "**1 side, a push of 4 mV**", push=push)
    for m in (4, 32):
        two(f"{m} sides, 4 mV", m=m, push=4)
    two("1 side, 4 mV and the step", push=4, step=.2)
    two("1 side, 4 mV, 1 act in 100 misjudged", push=4, slip=.01)
    for same in (4, 12, 24):
        for push in (0, 4):
            text = f"the side at the store the same for {same} needs, " + (f"{push} mV" if push else "no push")
            two(f"**{text}**" if same == 12 else text, same=same, push=push)
    print("\nlives of 48 needs\n" + STEP2 + "\n" + "|---" * 11 + "|")
    for m in (1, 2, 4, 8):
        two(f"{m} side{'s' * (m > 1)}, 4 mV", m=m, push=4, needs=48)
    for m in (2, 4):
        two(f"{m} sides, every sense heard", m=m, rule="none", needs=48)
    print("\n| 144 needs, the side matters from the 49th | Needs met, of 25 to 48 | of the last 24 | Acts a need there (5 at the best) | Lives where the side is heard at the end |\n" + "|---" * 5 + "|")
    for name, how in (("Every sense heard", dict(rule="none")), ("The senses its acts need", {}), ("**The same, asked for again when an act fails where it should work**", dict(again=1))):
        turned(name, **how)
