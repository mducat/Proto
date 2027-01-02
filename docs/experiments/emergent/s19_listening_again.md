# Experiment S19: a sense it has learned to ignore begins to matter (`experiments/emergent/s19_listening_again/`)

**State (2027-01-02): reported, seeds 340 to 351, GPU only, not checked on Brian2; its six bars are met.** The sense it had learned to ignore is heard again 3.6 ± 0.7 needs after it begins to matter, in 12 lives of 12, and 45.1 ± 1.1 needs of the 48 after the change are met. Without the rule it is never heard again, and 31.8 ± 1.6 are met. One life of 12 falls apart, and in 7 the order comes back with a detour (the report, below). The tuning lives come first on this page; the rule, the forecasts, the bars and the stop rules were each written before the lives they judge.

[S18](s18_what_acts_need.md)'s network finds which senses its own acts need, hears those alone, and learns the order of its acts as if the others were not there. What it gives up, it gives up for good. That is right in a world that does not change, and where no act ever fails by chance.

## The question

A sense it no longer hears begins to matter. Does the network notice, from nothing but its own acts, which sense to hear again, and learn what to do with it?

## The world

S18's: an errand of four acts (go, take, back, use), five senses, of which two say nothing of what to do: which of three things is wanted, and a light, on the left or on the right, drawn by lot at each arrival. After 48 needs, and nothing says so, the store opens **with the light on the left only**. With the light on the right, `use` does nothing, and what is right there is `back`: it draws the light again. Five acts a need on average are then the best there is, where it was four.

It is what psychology calls an extra-dimensional shift: what to do comes to depend on a dimension one has learned to leave aside.

## The rule

S18's rule is Mill's method of agreement: *an act that works again although a sense has changed does not need that sense.* This one is his method of difference:

> An act that fails where, by all it still asks for, it should have worked, needs something it no longer hears. It asks again for the senses that are not as they were the last time it worked.

- **"Where it should have worked"** is read on what S18's circuit already has: the act has worked before, and none of the senses it asks for is otherwise than it was then. So most failures say nothing: `take` tried far from the thing was bound to fail, and the act knows it. In S18's world, where nothing changes, such a failure never happens in the sketch. (In its lives the only ones were the fault of the world that `SENT_BACK` mends: an act after a lost need, the body beside the thing and its senses cleared.)
- **A failure has to last** a tenth of a second before anything is written. Once in some 250 needs the pause that ends an act lights before the body has set off ([S08](s08_found_situations.md)'s race); the setting off calls it back, and the judgement with it.
- **Which sense** is not known: all those that are not as they were are asked for again, here the light and, most often, the thing wanted. S18's rule sorts them out: the next time the act works with another thing wanted, that one is given up again.
- **What an act remembers** has to be the last time it worked, sense by sense; S18's circuit keeps every time it did, and then nothing is ever to blame (the sketch's last line below). What a sense says at a success now wipes what it said before (one-shot synapses, cleared by the sense's other lines).
- **The demand is written again at one go**, on synapses of its own, as strong as the first ones (9 mV), and S18's `odd` wipes them as it wears the others.

Nothing tells the network that the world has changed, and no reward enters the rule. 4,360 neurons more than S18's 53,400. Without it the circuit is S18's, the same to the shape (`deaf`, the lesion).

## The sketch (`sketch.py`: S18's, with its choice as measured on spikes; 40 lives a line)

The light matters from the 49th need on (96 needs):

| | Six in a row from need (lives) | The light heard for good, from the need after the change (lives) | `use` with the light on the wrong side | Needs met, of the 48 after | Acts too many a need, 1st to 24th need after | the last 24 | Six in a row again, from the need after (lives) | Units found (most) | Acts |
|---|---|---|---|---|---|---|---|---|---|
| **S18's rule and this one** | 14.8 ± 0.2 (40) | **3.0 ± 0.3 (40)** | 57 ± 5 | **46.8 ± 0.3** | 10.8 ± 0.7 | **0.8 ± 0.1** | 23.7 ± 1.5 (37) | 40 ± 1 (55) | 866 ± 20 |
| S18's rule alone | 14.8 ± 0.2 (40) | never (0) | 232 ± 22 | 41.7 ± 0.4 | 22.0 ± 0.5 | 24.5 ± 0.5 | (6, by luck) | 32 ± 1 (39) | 2,479 ± 38 |
| every sense heard for good | never (0) | always | 271 ± 19 | 37.9 ± 1.5 | 18.8 ± 1.6 | 6.4 ± 1.2 | 27.7 ± 2.2 (28) | 36 (36) | 1,662 ± 80 |
| the rule, heard from the second such failure | 14.8 ± 0.2 (40) | 3.1 ± 0.3 (40) | 69 ± 7 | 46.1 ± 0.5 | 12.0 ± 1.0 | 1.4 ± 0.4 | 24.3 ± 1.4 (38) | 41 ± 1 (57) | 916 ± 35 |
| the rule, every success remembered | 14.8 ± 0.2 (40) | never (0) | 232 ± 22 | 41.7 ± 0.4 | 22.0 ± 0.5 | 24.5 ± 0.5 | (6, by luck) | 32 ± 1 (39) | 2,479 ± 38 |

"Six in a row": six needs met with three acts too many at the most, in all. An act too many is one that was not the right one where it was made.

What to expect of the lives:

1. **It hears the light again within a few needs of the change** (3.0 ± 0.3; 99 lives of 100 by the 8th), and nothing else for good: the thing wanted is heard for a need or two, then given up again.
2. **The lesion never does.** It does `use` over and over before a closed store, 24 acts too many a need, to the end of its life: perseveration.
3. **Having learned to ignore costs less than having heard everything all along.** The network that hears every sense has learned `use` with the light on the right too, for each of the three things, and has to unlearn it there. The one that listens again meets new situations, with nothing to unlearn. It is so too when the change comes once the order is held by both, after the 160th need: 39.3 ± 1.3 needs met of the 48 that follow with every sense heard, 46.6 ± 0.3 with the rule.
4. **The price is a relapse.** Every situation is new once the light is heard, even those the change does not touch. The first act of a need, always `go`, is `go` in 0.89 ± 0.02 of the needs before the change, in 0.24 ± 0.02 of the 4th to the 9th after it (an even draw gives 0.25), in 0.99 at the end. It takes 24 needs to learn again, where the first time took 15.
   *It is the mark of having learned which sense matters.* A network that hears every sense, and meets the change once it holds the order (after its 160th need), loses nothing of what the change leaves alone: `go` first in 0.99 ± 0.01 before, 0.97 ± 0.01 after, 0.97 ± 0.01 at the end. Each of its situations is a lesson of its own.
5. **An old lesson comes back with its situation.** In three lives of four (78 of 100), a need is lost to some 50 `use` in a row: with the thing and the light both heard again, the units found in the first five needs of the life answer, and what they learned then, before anything changed, is to do `use` whatever the light.

**When acts fail by chance.** In a world that does not change but where 1 act in 100 comes to nothing, listening again costs little, since a sense heard again for nothing is given up at the next successes, and what had been learned without it is then back, its units with it: six in a row from need 14.8 ± 0.3 for 14.7 ± 0.3, 561 ± 8 acts for 553 ± 8. So one failure is enough, and the simplest rule is kept. Where 1 act in 100 is *misjudged* (a failure felt as a success can cost an act a sense it needs, which S18 would never get back), 16.2 ± 0.5 for 14.7 ± 0.3.

**With more senses ignored the shift takes no longer.** The thing wanted, the light, and more lights that never say anything (`m=`; 144 needs, 40 lives a line; not to be run here):

| Senses it had given up | The light heard for good, needs after the change | Six in a row again, needs after | Acts too many a need, 1st to 24th need after | Units found (most) |
|---|---|---|---|---|
| 2 | 3.0 ± 0.3 | 26.8 ± 2.4 | 10.8 ± 0.7 | 40 ± 1 (55) |
| 3 | 2.8 ± 0.3 | 24.5 ± 2.1 | 10.3 ± 0.7 | 64 ± 2 (100) |
| 5 | 2.9 ± 0.3 | 28.1 ± 1.9 | 9.1 ± 0.3 | 113 ± 5 (186) |
| 9 | 2.9 ± 0.3 | 26.9 ± 1.8 | 10.1 ± 0.4 | 162 ± 7 (248) |
| 17 | 3.2 ± 0.3 | 32.3 ± 2.3 | 11.1 ± 0.3 | 216 ± 11 (511) |

One failure asks again for every sense that has changed since the last success, half of them or so; the next successes give up those that do not matter, as they did at the start. What grows is the number of units.

**What it will not notice.** If later the light stops mattering, nothing fails, and nothing is learned: in 40 sketched lives `use` is not tried once with the light on the right in the 72 needs that follow. The network notices a world that becomes stricter, never one that becomes looser. (S18's push tries an act once; something would have to try it again from time to time.) Nor does it notice a sense that changes what is worth doing but not what any act brings, S18's own limit: no act fails there.

*Tried and left out:* holding an act back where S18's push has found that it can't work. It learns a little sooner (13.1 ± 0.3), but after the change what the push had settled is no longer true, and only 28 lives of 40 hold the order again.

## The checks on spikes, before any life (Brian2)

- *The rule's part alone* (`rule_alone/`, read by its `check.py`): three sets of 36 acts drawn by lot, `use` at the store most often, the store opening with the light on the left only from the 12th act on; in two of the sets one act in ten is felt the wrong way round. Eleven acts failed where they should have worked. After each act the twenty demands are as the rule says: 2,160 readings, none wrong. Asked for again, a sense is at 9.0 mV at once; given up, at 0.00. A success misjudged costs an act a sense it needs, and the next failure for want of it gives it back.
- *The guard*: two sets of 16 acts, most of them walks whose pause is lit 60 ms before the body sets off: nothing is written (640 readings, none wrong). Without the guard the same pauses write (one set of 16: `go` asks again for three senses, 20 readings of 320 wrong). In a true failure the judgement comes 50 ms after the pause begins, the writing from 150 ms on, well within its 250.
- *Failures that had to come:* three more sets of 36 acts, most of `take` and `use` made where they can't work (2,160 readings, none wrong). In all these sets an act that had worked before failed 81 times with a sense it asks for otherwise than it was, and nothing was written. That rules out a slip in 1 such failure of 27 (at 95 %), no better: a life has some 300 of them.
- *The whole circuit, its acts told* (`again led`, 57,840 neurons: the hand is shown each act from the pause on; seeds 1 and 19, three needs each, 38 acts, the store opening with the light on the left only from the third need on). In the first life `use` gives up the thing and the light at the second need, where it works with both changed. At the third it fails with the light on the right. Nothing it still asks for had told so: from 183 ms after the pause begins it asks again for the two senses that are not as they were, the light and the thing, at 9.0 mV, and both are heard at the next choice. It fails there once more, foreseen now, and nothing is written. Then it works with the light on the left and another thing: it gives up the thing again and keeps the light. In the second life the light had been on the right each time so far and only the thing had changed: the failure was foreseen, nothing is written, and the next success, with both changed, gives up both, as S18's rule has it. Of the six acts with nothing felt in the two lives one was unforeseen, and it alone wrote.

## The runs, the bars, the stop rule

Tuning seeds, 96 needs, the GPU; up to the change the worlds of S18's step 4, the same draws. Twelve lives, some two hours and a half: `again` and `deaf`, the lesion, seeds 0 to 3; `again unpaid`, no reward ever, seeds 0 and 1, 24 needs with the change after the 12th; `every sense`, seeds 0 and 1.

| `again`, 4 lives | Foretold | Bar |
|---|---|---|
| 1. Before the change: demands written again; six in a row | none; 4 of 4, from need 15 to 20 | none in 3 or more; 4 of 4 |
| 2. The light heard for good by the 10th need after the change | 4 of 4, from the 3rd | 4 of 4 |
| 3. Heard at the end: the four senses that matter, and not the thing wanted | 4 of 4 | 3 or more |
| 4. Acts too many a need, the last 24 needs | 0.8 | 3 or fewer in 3 or more |
| 5. Needs met, of the 48 after the change | 46.8 | 44 or more on average |
| 6. `deaf`: the light heard; acts too many a need over the last 24 | never; 24 | never in 4 of 4; 10 or more in 4 of 4 |
| 7. `again unpaid`, 2 lives: the light given up, then heard again; wants; the order | by need 8; from the 2nd to the 6th need after the change; none over 2.1 mV; none | 2 of 2; none over 2.5 mV; none |

**With no bar:** `every sense` against `again` on the same seeds (foretold: 9 needs met fewer after the change, and 5 acts too many more a need at the end, but some of its lives do well: two can show it, not settle it). The first act of a need, `go`, across the change: foretold to fall in `again` (0.91, then 0.25) and to go on rising in `every sense`, which has not learned the order by then (0.29, then 0.62). The need lost to an old lesson.

**Stop rule, after the four lives of `again`:** the light not heard again by the 24th need in 2 or more, or a sense the acts need not heard at the end in 2 or more, or demands written again before the change in 3 or more: refuted, and written so; the other cells are not run. No value changes once a life is read.

*Forecast against us:* `unforeseen` is a gate that has to stay shut through some 300 acts that fail as they should, and opens a latch. If it lets a few spikes through, senses come back for nothing before the change; look there first.

## The lives: `again`, seeds 0 to 3 (2027-01-01, the GPU, 55 min; `results/s19_1_again_gpu.*`, read by `bars.py`)

| | Foretold (the sketch) | Read | Bar |
|---|---|---|---|
| 1. Before the change: demands written again; six in a row | none; 4 of 4, from need 15 to 20 | 0, 4, 0, 0; 4 of 4, from need 14, 14, 15, 17 | none in 3 or more; 4 of 4: **met**, with no margin |
| 2. The light heard for good, from the need after the change | 3.0 ± 0.3 | 1, 3, 6, 3: **3.2 ± 1.0** | 4 of 4 by the 10th: **met** |
| 3. Heard at the end: the four that matter, not the thing wanted | 4 of 4 | 4 of 4 | 3 or more: **met** |
| 4. Acts too many a need, the last 24 | 0.8 ± 0.1 | 0.2, 3.1, 0.3, 1.9: 1.4 ± 0.7 | 3 or fewer in 3 or more: **met**, with no margin |
| 5. Needs met of the 48 after the change | 46.8 ± 0.3 | 47, 44, 48, 45: **46.0 ± 0.9** | 44 or more on average: **met** |
| Acts too many a need, 1st to 24th need after | 10.8 ± 0.7 | 12.8 ± 2.3 | |
| Six in a row again, from the need after | 23.7 ± 1.5 (37 lives of 40) | 26, 38, 26, never | |
| `use` with the light on the wrong side | 57 ± 5 | 78 ± 33 | |
| The first act of a need is `go`: before; 4th to 9th need after; the last 12 | 0.89; 0.24; 0.99 | 0.98 ± 0.02; **0.29 ± 0.08**; 1.00 ± 0.00 | |
| A need lost to some 50 `use` in a row, the old lesson | 78 lives of 100 | 3 of 4 (60, 58 and 59 in one need) | |
| Units found; acts | 40 ± 1; 866 ± 20 | 36 ± 3; 921 ± 90 | |

**The stop rule does not strike:** the light heard again in 4 lives of 4, the senses the acts need heard at the end in 4 of 4, demands written before the change in 1. The other cells are run.

- **The network notices, from its own acts alone, which sense to hear again.** The price is the one foretold, a relapse: the first act of a need, which the change does not touch, falls to chance and is learned again.
- **A false alarm has a price of three needs.** In seed 1 `use` asks again for the light and the thing at the 35th need, where it has just worked and nothing has changed. The next three needs take 17, 29 and 6 acts instead of 4: the units of the finer situations answer again, and know nothing. Then the rule gives both up and the old units are back, their lessons with them. Another of its kind in seed 3, at the 61st need. The causes are below; no value changes meanwhile.
- **Where the last acts too many are.** Over the last 12 needs seeds 0 and 2 make none. Seeds 1 and 3 make 8 and 19, all of them one act in one situation: `go` at the thing with the thing in hand, the light on one side, which draws the light again and leads to the sibling situation, where `back` is known. It is the lock of [S16](s16_ended_marks.md): a detour through the sibling learned first is truly paid. S18 had none because it had no siblings left. Here the light is needed by `use` alone, and **what one act needs, all acts hear**: each of the other three steps has two situations where one would do. An act that heard only its own senses would have neither the locks nor the relapse of `go`. That is the next question this opens, not one of this page.

## The other cells: without the rule, without reward, every sense heard (2027-01-01, the GPU; `results/s19_1_deaf_gpu.*`, `_deaf_b_`, `_unpaid_`, `_every_`)

| After the change, means over the lives | `again`, 4 lives | `deaf`, 4 lives (foretold) | `every sense`, 2 lives (foretold) |
|---|---|---|---|
| The light heard again | 4 of 4 | **0 of 4** (never) | always heard |
| Needs met, of 48 | 46.0 ± 0.9 | 31.2 ± 2.5 (41.7 ± 0.4) | 33, 45 (37.9 ± 1.5) |
| Acts too many a need, the last 24 | 1.4 ± 0.7 | 11.9 ± 3.5: 7.8, 21.4, 12.8, 5.5 (24.5 ± 0.5) | 13.5, 0.7 (6.4 ± 1.2) |
| Six in a row again | 3 of 4 | 0 of 4 | 1 of 2, from the 18th need |
| `use` with the light on the wrong side | 78 ± 33 | 626 ± 114 (232 ± 22) | 306 ± 45 (271 ± 19) |
| Acts in the whole life | 921 ± 90 | 1,505 ± 132 | 1,934, 1,220 |

![Acts a need along the life, and the senses heard](s19_lives.png)

*Left, acts a need, means of six needs with their standard error over the lives; lines: the sketch, in which nothing comes from these lives. Right, the senses the four lives of `again` hear. `figure.py` draws it.*

- **Bar 6, half missed.** The lesion never hears the light again (4 of 4, met). It was to make ten acts too many a need or more over the last 24 needs in all four lives, and does in two. Seed by seed the rule gains 14.8 ± 1.8 needs met and 10.5 ± 3.2 acts a need at the end.
- **Why it does less badly:** at the store, laden, it cannot tell the two lights apart, and what it does there is a mix. Three lives of the four end with `use` and `back` both in play whatever the light: `back` draws the light again, and `use` then opens the store one time in two. The sketch had it `use` on and on. It pays otherwise: five to seven needs of the last 24 are still given up.
- **Bar 7 is met:** unpaid, the light is given up by need 3 and 4 and heard again from the 7th and the 3rd need after the change (foretold from the 2nd to the 6th), no want passes 2.0 mV, and no order is learned. Neither leaving a sense aside nor taking it up again asks anything of the reward.
- **Every sense heard, two lives that go opposite ways:** they settle nothing, as written before.

### The false alarms and the lost demand, seen on their spikes (2027-01-01; `results/s19_moment_1_35.*`, `_1_39.*`, `_3_61.*`)

- **Seed 1, 35th need: a success felt as the wait ends.** The store opens at the very moment the wait for an effect runs out. The pause lights, and for the 40 ms that `brought` takes to hold, nothing seems to have come of the act: the surprise is latched, and 100 ms later it writes. The wait lasts some 300 ms and the world answers in 200 to 300, so this has to come now and then. Repair: what is felt clears the surprise.
- **Seed 1, 39th need: `take` gives up a sense it needs,** the thing in hand, and its next failure gives it back. What it knew of that sense had been wiped earlier in the life, before the stretch kept. Two causes can do that, and neither was seen at work here: the end of an act undone, as in [S18's seed 330](s18_what_acts_need.md), two values kept at once, each of which puts out the other; or a success felt at the very end of the wait, which the pause leaves too little time to keep (next).
- **Seed 3, 61st need: no alarm.** A stray burst during a walk writes 3.4 mV on a sense that `use` already asks for. Harmless.

*The repaired circuit* is the condition `again sure` (ee240cbd6e28; the other conditions keep their fingerprints): what is felt clears the surprise, and the pause is put out once its next stage holds. On the rule's part alone (`rule_alone/`, Brian2, 2 sets of 20 acts, six successes in ten felt 30 ms after the pause has lit: `LATE=.6 LEAD=30 RIGHT=1 ACTS=20`), 7 successes of 38 write demands as the circuit is and none when repaired, and the one true failure of each set writes in both. With the pause and the effect at the same instant neither writes (2 sets of 40 acts). *What this does not repair:* such a success is sometimes not kept, or only in part (the comparison takes 250 ms, the pause leaves some 340): in one set of the two `use` then gave up three senses it needs, in both circuits. A pause that waits for the comparison to end, or a longer wait, would see to it; not tried. The whole repaired circuit with its acts told (`again sure led`, Brian2, seed 1, `NEEDS_MET=3 TURN=2`, 18 acts) does as the one before it: three needs met of three, `use` asks again for the light at the third, at 9.0 mV, gives up the thing, and nothing else is written. It has lived no life yet. All the lives above are played on the circuit as it was. A report, if there is one, should run on `again sure`, after four tuning lives of it on seeds not used here.

## The repaired circuit: four tuning lives, then a report (the bars of the four lives written on 2027-01-01 at 20:30, before any of their rows)

**The four lives.** `again sure` (ee240cbd6e28), seeds 4 to 7, 96 needs, the change after the 48th, the GPU, two lives a batch. The report is run only if bars 1 to 5 above are met as they stand: no demand written again before the change in 3 lives or more, and six in a row in 4 of 4; the light heard for good by the 10th need after the change in 4 of 4; the four senses that matter heard at the end, and not the thing wanted, in 3 or more; 3 acts too many a need or fewer over the last 24 in 3 or more; 44 needs met or more of the 48 after the change, on average. If one is missed, no report seed is read, and it is said so here.

**The lesion is `deaf sure`** (f0b85077f648), not `deaf`: `again sure` differs from `deaf` by the rule and by the repair of the pause, so a comparison of the two would not be of the rule alone. The repair's other half is a part of the rule itself. Two tuning lives of it (seeds 4 and 5), without a bar, only to see that it lives as `deaf` does.

**Read (21:15 and 22:07; `results/s19_2_sure_a_gpu.*`, `_sure_b_`, `_deaf_sure_`): the five bars are met, the report is run.**

| Tuning lives | `again sure`, seeds 4 to 7 | `deaf sure`, seeds 4 and 5 |
|---|---|---|
| 1. Before the change: demands written again; six in a row | none in 4 of 4; from need 16, 15, 16, 16 | none; from need 16, 15 |
| 2. The light heard for good, from the need after the change | 4, 2, 2, 2: 2.5 ± 0.5 | never |
| 3. Heard at the end: the four that matter, not the thing wanted | 4 of 4 | 0 of 2 |
| 4. Acts too many a need, the last 24 | 1.0, 1.9, 0.1, 1.3: 1.1 ± 0.4 | 7.9, 14.0 |
| 5. Needs met of the 48 after | 48, 46, 48, 46: 47.0 ± 0.6 | 32, 29 |
| Six in a row again, from the need after | 32, never, 24, never | never |
| The first act of a need is `go`, 4th to 9th need after | 0.25 ± 0.11 | 1.00 |

The lesion loses its needs in two ways, with the repair as without it (`deaf`): by acts in vain until the need's time is over (24 of 35 here, 47 of 68 there), and by choosing nothing at all for 5 s (11 of 35, 21 of 68), from the 13th need after the change on. It perseveres, then it also falls silent.

## The report (written on 2027-01-01 at 22:07, before any of its lives)

**The claim.** A network that has learned to ignore a sense notices, from nothing but an act that fails where it should have worked, that the sense has begun to matter; it hears it again, and goes on meeting its needs. Without that signal it never does.

Seeds 340 to 351, never read: twelve lives of `again sure` (ee240cbd6e28) and twelve of `deaf sure` (f0b85077f648), 96 needs, the change after the 48th, the GPU, `report.py`, read by `bars.py`. No life is left out, no value changes.

| | Foretold (the sketch, and the 8 lives with the rule and 6 without read so far) | Bar |
|---|---|---|
| 1. Before the change, with the rule: demands written again; six in a row | none in 12; 12 of 12, from need 15 to 16 | none in 10 or more; 11 or more |
| 2. The light heard for good by the 10th need after the change | with the rule 12 of 12, from the 3rd; without it never | 11 or more; 0 of 12 |
| 3. Heard at the end, with the rule: the four senses that matter, not the thing wanted | 12 of 12 | 10 or more |
| 4. Acts too many a need over the last 24, with the rule | 1.2; 3 or fewer in 11 | 3 or fewer in 10 or more |
| 5. Needs met of the 48 after the change, with the rule | 46.5 | 44 or more on average |
| 6. The same, seed by seed, with the rule less without it | 15 more (13 to 20 in the 6 pairs read) | 10 more or more on average, by more than 2 standard errors over none, and more in 11 pairs or more of 12 |

Bar 6 replaces the one on the lesion's acts at the end, missed by half above: the lesion mixes `use` and `back` at the store, which costs it needs more surely than acts. It was rewritten knowing the six pairs, and is said so.

**With no bar.** *The order held again* (six in a row), foretold in 8 lives of 12, none without the rule: the sketch says 37 of 40, the lives read so far 5 of 8, for the detour through the sibling situation told above. *The relapse*: the first act of a need, `go`, which the change leaves alone, falls from 0.99 to about 0.27 in the 4th to the 9th need after it, near chance, and is back at 1.00 over the last 12; without the rule it does not fall there. *The old lesson*: some 50 `use` in one need in half of the lives. *The lesion's silence*: needs lost with nothing chosen.

*Forecast against us.* Bar 4 has the least room: 7 lives of the 8 read so far are under 3, and a life locked in the detour can pass it.

### Read (2027-01-02, 09:22; `results/s19_r_again_*`, `s19_r_deaf_*`; RTX 4070, GPU only, not checked on Brian2)

**The six bars are met.** Twenty-four lives of twenty-four, no value changed, none left out.

| | `again sure`, 12 lives | `deaf sure`, 12 lives | Bar |
|---|---|---|---|
| 1. Before the change: demands written again; six in a row | none in 12; 12 of 12, from need 15.8 ± 0.5 | none; 12 of 12, from need 16.3 ± 0.7 | 10; 11: **met** |
| 2. The light heard for good, from the need after the change | **12 of 12, 3.6 ± 0.7** (1 to 7) | **0 of 12** | 11 by the 10th; 0: **met** |
| 3. Heard at the end: the four that matter, not the thing wanted | 12 of 12 | 0 of 12 | 10: **met** |
| 4. Acts too many a need, the last 24 | 3 or fewer in 11 (0.4 to 2.4), 31.7 in one; 3.9 ± 2.5 | 13.5 ± 2.7 | 10: **met** |
| 5. Needs met of the 48 after the change | **45.1 ± 1.1** | 31.8 ± 1.6 | 44: **met** |
| 6. The same, seed by seed, with the rule less without | **13.2 ± 2.0 more**, more in 12 pairs of 12 (1 to 23) | | 10, over 2 standard errors, 11 of 12: **met** |
| Six in a row again, once the light is heard, from the need after the change | 9 of 12, 30.2 ± 0.8 (foretold 8 of 12) | | |
| The first act of a need is `go`: before; 4th to 9th need after; the last 12 | 1.00; **0.35 ± 0.09**; 0.94 ± 0.06 | 1.00; 0.93 ± 0.05; 0.81 ± 0.08 | |
| `use` with the light on the wrong side; acts in the whole life | 114 ± 43; 968 ± 66 | 682 ± 62; 1,556 ± 88 | |

![Acts a need along the life, and the senses heard](s19_report.png)

*As the figure above, on the report's lives.*

- **It hears the sense again in every life, soon and for good,** with no false alarm in 576 needs before the change: the repair holds.
- **The relapse is there,** as foretold: `go`, which the change leaves alone, falls near chance in the lives that listen again and stays in those that do not.
- **The gain is a little under the forecast** (13.2 for 15 needs, 45.1 for 46.5), for one life, next.
- **One life falls apart, seed 350** (34 needs met; its lesion 33). From the 58th need on one unit answers at the store, laden, with the light on either side (523 choices on the right, 29 on the left). `use` pays there on the left and comes to nothing on the right: 350 times over the last 24 needs. From the 84th need on, the step before it is unlearned too. The light is heard, but this unit does not tell its two sides apart. No other life of the twelve has such a unit at the store. It is read on the rows; how the unit came to stand for both was not looked for on the spikes. A unit written with the senses of two places is a fault known since S18's seed 325.
- **The order comes back with a detour in seven lives** (340 to 343, 345, 347, 349): `go` again in one situation, the light on one side, at the thing or with it in hand, 16 to 31 times over the last 24 needs. It draws the light again and leads to the sibling situation, where the right act is known. It is the lock told above, about one act a need, and it keeps the order from being held for the last six needs in 7 lives of 12 (six of them, and seed 350). In four others the last 12 needs have not one act too many.
- **The lesion in two lives seems to hold the order again** (from the 5th and the 14th need after the change): the draw had put the light on the left. Neither keeps it. It loses 198 needs, 148 with the time over and 50 with nothing chosen for 5 s; ten lives of twelve fall silent so, first between the 68th and the 90th need.

**What it predicts**, as laws to hold against behaviour: the sense is heard again within 7 needs of the change; the price is paid on what did not change, the first act of the sequence, at chance for some needs; without the signal of an unforeseen failure the animal learns as well, then perseveres, then ceases to act.

*Owed:* the check on Brian2, before the result is shown to a supervisor or written into the essay. *Open:* an act that hears its own senses alone would lose the detour and the relapse; the unit that stands for two situations.

## What it stands against

- *Extra-dimensional shifts.* Rats whose prefrontal cortex has lost its noradrenaline learn as the others do, shift within a dimension and reverse as well as they do, and are slow in one case only: when the dimension they had learned to leave aside begins to matter ([Tait et al. 2007](https://research-portal.st-andrews.ac.uk/en/publications/lesions-of-the-dorsal-noradrenergic-bundle-impair-attentional-set/), abstract; [McGaughy, Ross and Eichenbaum 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2615225), text). The lesion here has that shape: without the signal that an act failed where it should have worked, the network learns as well and never shifts. Noradrenaline has been proposed as the signal of what is not expected ([Dayan and Yu 2002](https://papers.neurips.cc/paper/2002/hash/758a06618c69880a6cee5314ee42d52f-Abstract.html), abstract). Where the likeness stops: in the sketch a reversal (the other light opens the store) needs the signal too, and rats do without.
- *What the change leaves alone* has been measured in animals and children since 1971: in such a shift half of the pairs to tell apart keep their answer. Pigeons hardly err on those ([Tighe and Graf 1972](https://link.springer.com/content/pdf/10.3758/BF03342571.pdf), text: three of four never), nor turtles; children of four do far better on them than on the others; children of ten do no better (Tighe, Glick and Cole 1971, as told by [Medin 1973](https://link.springer.com/content/pdf/10.3758/BF03200200.pdf), text). It was read as pairs learned one by one, or as one problem; Medin finds that in the animals' data neither is quite so. Here the first are a network that hears everything, the second one that has found which sense matters, and the relapse is the price of the second (forecast 4).
- *Attention in conditioning* has two accounts that pull opposite ways: it goes to what predicts well (Mackintosh 1975), or to what still surprises (Pearce and Hall 1980); both effects are seen ([Esber and Haselgrove 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3136838), text). Here they are the two halves of one account kept by each act: it works although a sense has changed, and stops listening to it; it fails unforeseen, and listens again.
- *In spikes,* a signal of surprise lets a network learn faster when the rule of its world switches ([Barry and Gerstner 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10906910), text). It raises plasticity everywhere; it does not say which sense to hear.
- *Programs* that learn what an action needs take a failure that should not be as the sign of a missing precondition, and look for it in what differs from the last success ([Carbonell and Gil 1990](https://knowledgecaptureanddiscovery.github.io/expect_site/link/gil-mlbook3.pdf), text): the same step, done by a search. What the circuit adds is what it costs: the relapse, the old lesson that comes back, the change it can't see.
