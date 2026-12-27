# Experiment S06: a sequence of choices learned from one late reward (`experiments/emergent/s06_learned_sequence/`)

S04 learned one decision from a reward that comes after the answer. The reward paid every choice still marked, so a useless
step before a success was paid too, and the rules added against it worked in some lives only. Here the network has to learn
choices in a row, paid once at the end.

## Results (report seeds 112 to 123, run once, 2026-12-26)

![S06: twelve choices, the door, the order in which the choices are learned](s06_learned_sequence.png)

*Drawn by `experiments/emergent/s06_learned_sequence/figure.py`. Means and standard errors over 12 lives of 40 episodes, or 900 acts for a life that does not get shorter (drawn as far as all go).*

A small circuit (1,920 neurons at the door). Cells learn what each situation is worth; other cells (`better`, `worse`) compare it with its recent past and pay or punish the choices and the worth alike. The first version of this rule learned with no
reward at all and its result was withdrawn; this one is repaired, and was validated on seeds 12 to 19 against a bar written before (sections below).

| Rule | Reward | Task | lives that settle | after, episodes | acts, last ten episodes | order |
|---|---|---|---|---|---|---|
| **the repaired value** | given | **12 choices in a row** | **12 of 12** | 12.8 ± 0.3 | 12.00 ± 0.00 (12 the least) | -0.99 ± 0.00 |
| the same | given | **the door**: 4 choices, a wrong one undoes | **12 of 12** | 4.9 ± 0.2 | 4.00 ± 0.00 (4 the least) | |
| the same | **none** | 12 choices | **0 of 12** | | 59.6 ± 0.9 | |
| the same | **none** | the door | **0 of 12** | | 25.0 ± 1.0 | |
| the worths frozen | given | 12 choices | **0 of 12** | | 49.1 ± 1.2 | |
| the repair taken out | none | 12 choices | 12 of 12 | 2.0 ± 0.0 | 12.00 ± 0.00 | 0.00 ± 0.12 (10 lives) |
| the repair taken out | none | the door | 2 of 12; **10 locked** | 1.5 ± 0.5 (2 lives) | 34.0 ± 4.1 (40 the most allowed) | |

*Settled: ten episodes in a row that take less than half an act too many on average. Order: the correlation, in each life, of a choice's place in the chain with the episode from which it is right; negative, learned from the end. Files:
`results/s06_1_bench_repaired_gpu.json`, `..._repaired_frozen_gpu.json`, `..._burst_gpu.json`, read by `crossing.py`.*

- **Twelve choices in a row, and four where a wrong one undoes, are learned from one reward at the end.** Without the reward nothing is learned; without the learned worth the learning stays at the last choices.
- **The law: the learning goes back from the last choice to the first, about one episode a choice** (panel c: the twelfth is right from episode 1.9, the first from 13.3).
- **A second law: a signal that says "something changed" teaches a sequence in one or two passes, with no reward, in a world where only the right act changes anything. Where a wrong act changes things too, it locks the learner in a loop.** With the repair taken out and no reward ever given, 12 lives of 12 learn the chain from the second episode, in no order, and 10 of 12 are locked at the door (predicted before validation: at least 7 of 8 and 5 of 8; found there 8 and 6).
- **How a choice is paid, exactly**: by the rise of the worth, *and* by standing in a situation already worth much. `better` should be silent there and is not (up to 255 Hz with nothing changing; "A second fault", below). So "paid by the rise alone" would be false, and whether
  the rule learns as well without this fault is not known (owed).
- **`better` at the reward falls and does not vanish**: 208 ± 2 Hz in the first three episodes, 47 ± 0.4 in the last ten. At the start of an episode it goes from 0.05 ± 0.02 to 353 ± 0.2 Hz; part of that is the standing fire just said, so
  it is not shown here as the signal moving from the reward to what announces it. With no reward it stays at 0.03 to 0.05 Hz.

**What is not shown**

- **That a sequence needs a learned value.** The reward alone, with marks of 15 s set for that length, also learns twelve choices (4 lives of 4, tuning seeds, after 7.5 ± 0.6 episodes). With the marks S04 gave it (5 s) it does not go past some 8: 12 lives of 12
  settle at 4 and at 8 choices, 0 of 12 at 12 (report seeds 100 to 111, `results/s06_1_bench_gpu.txt`; this rule is paid by nothing but the reward and is not touched by the withdrawal).
- The repaired rule at 4, 8 or 24 choices in a row; the rule with the standing fire removed too (**owed**: validation, then seeds 124 on).
- **In L69's circuit the first version of the rule does not do what was hoped**: the useless step goes in 10 lives of 16 only (last section). It was not run there repaired, nor with the reward withheld.

## The check on Brian2 (written on 2026-12-26, before it runs)

`check_brian2.py`: the five cells of the report's first table, 8 seeds each (112 to 119), shorter lives: 25 episodes, or 600 acts (the report: 40 and 900), as a life of twelve choices takes a core over an hour. The GPU's lives are cut at the same length for the comparison.

*Agreement if:* with the reward, at least 7 lives of 8 settle in both tasks; without it, or with the worths frozen, none; and over the five cells no measure (episodes to settle, acts in the first and last five episodes, `better` at the reward and at the start) is
over 3 standard errors from the GPU's, two at most over 2. *First run lost (2026-12-26, no life ended or read):* stopped by its memory ceiling after 94 minutes. Each wait read again all the spikes since the start of the life, so a long life cost much more than the short ones timed. The spikes are now taken as they come, with identical reads
(`docs/tools.md`), and the run was started again at 8:31 with the same lives and the same bar, a deadline of 3.4 h. *Second run:* 13 lives of 40 at its deadline, three or four in each cell but the rewarded chain, where none ended. A life that learns costs more there: its worth cells fire more, and each of their spikes updates learning synapses. The rest is cut to six lives of the rewarded chain (seeds 112 to 117), started at 12:03; the other cells keep the lives they have. *Limit:* a life without reward ends after some 12 episodes at twelve choices, so it says that the lives go as on the GPU, not that none would settle later.

**Result (2026-12-26, 19 lives, `results/s06_1_bench_repaired_brian2.json`): the lives end as on the GPU, and the bar is missed by one measure.**

| Cell | Lives (Brian2 / GPU) | Settle, Brian2 | Settle, GPU | Episodes to settle, Brian2 | GPU |
|---|---|---|---|---|---|
| Twelve choices, reward | 6 / 12 | 6 of 6 | 12 of 12 | 12.00 ± 0.52 | 12.83 ± 0.27 |
| Door, reward | 4 / 12 | 4 of 4 | 12 of 12 | 4.75 ± 0.25 | 4.92 ± 0.15 |
| Twelve choices, no reward | 3 / 12 | 0 | 0 | | |
| Twelve choices, worths frozen | 3 / 12 | 0 | 0 | | |
| Door, no reward | 3 / 12 | 0 | 0 | | |

No measure is over 3 standard errors from the GPU's, but three are over 2, where two at most were allowed: `better` at the start in the rewarded chain (354.3 ± 0.4 Hz against 352.9 ± 0.3, +2.8), and in the door without reward the acts of the last five episodes (31.6 ± 2.4 against 25.5 ± 1.5, +2.1) and `better` at the start (0.01 Hz against 0.03, -2.1).
Of 18 measures compared, about one is expected over 2 by chance. The two of the door rest on three lives. The first is a gap of 0.4 %, on a rate that hardly varies from life to life; it changes nothing in what is learned, and its cause is not traced.

*What may be said:* what is learned, in which lives and how soon, was found again on Brian2, on fewer lives than planned (19 of 40; "7 lives of 8" could not be judged as written). *What may not:* that the check passed by its bar. The five other lives of the door without reward would tell whether its gap is real.

*Those five lives (written on 2026-12-27, before they run):* the door without reward, seeds 115 to 119, the same circuit and lengths, added to the three there are. *Expected:* none settles, and its two gaps fall under 2 standard errors. The bar is the one above, on the 24 lives then in: passed if no measure is over 3 and two at most over 2.

**Read (24 lives, same file): passed, at the limit.** No measure is over 3 standard errors, two are over 2. None of the eight lives of the door without reward settles. Of its two gaps one is gone (acts of the last five episodes 28.2 ± 2.2 against 25.5 ± 1.5, +1.0) and one stays, against what was expected: `better` at the start, 0.00 Hz against 0.03 ± 0.01 (-2.2), a few stray spikes on the GPU. The other over 2 is the rewarded chain's (354.3 against 352.9 Hz, +2.8), as before.
*What stays short of the plan:* 24 lives of 40, the rewarded cells with 6 and 4 lives (all settle), so "7 of 8" is still not judged as first written.

## How the first version was found to learn with no reward

*The first version's results are withdrawn. On report seeds 100 to 111 it settled in 12 lives of 12 at 4, 8 and 12 choices, after 4.5 ± 0.3, 10.0 ± 0.3 and 15.4 ± 0.4 episodes (`results/s06_1_bench_gpu.txt`); how much of it was owed to the reward is what the
next two sections measure. What follows is in the order it was done.*

### With the reward withheld (2026-12-25, tuning seeds 0 to 3, `results/s06_1_bench_unrewarded_gpu.json`)

The setting of the first report, `value`, 60 episodes, no reward ever (`REWARDED=0`). Drawn from the file by `experiments/emergent/s06_learned_sequence/crossing.py`.

| World | lives that settle with no reward | after, episodes | acts, last ten | order the choices settle in, no reward | with the reward (report seeds): after | order |
|---|---|---|---|---|---|---|
| chain of 4 | 2 of 4 | 26.5 ± 6.5 (2 lives) | 4.85 ± 0.09 | 0.72 ± 0.07 | 4.5 ± 0.3 | |
| chain of 8 | 2 of 4 | 49.5 ± 0.5 (2 lives) | 8.92 ± 0.43 | 0.77 ± 0.01 | 10.0 ± 0.3 | -0.95 ± 0.01 |
| chain of 12 | 3 of 4 | 46.3 ± 1.2 (3 lives) | 12.52 ± 0.43 | 0.68 ± 0.03 | 15.4 ± 0.4 | -0.88 ± 0.02 |
| the door | **0 of 4, all locked** | | 40 (the most allowed) | | not run | |

*Order: the correlation, in each life, of a choice's place in the chain with the episode from which it is right. Negative: learned from the end; positive: from the start.*

- **The chain teaches with no reward at all**, some three times more slowly than with it. Where the only act that changes the situation is the right one, "something changed" is enough.
- **The two causes leave opposite orders.** With the reward the last choice settles first; without it, the first. The order from the end is therefore the reward's mark, and the reported lives bear it.
- **At the door, where a wrong act changes the situation too, the same signal misleads**: four lives of four end in a loop. What is learned at the door with the reward does not come from this leak.
- **The signal that grows at the start of an episode proves nothing by itself** (the first version's figure): with no reward it grows as well, from 1 to 262 ± 21 Hz at 12 choices.

*Where the false signal comes from* (spikes in 20 ms bins round 122 changes of situation, 2 lives): for some 60 ms the worth nearly doubles, from 53 to 102 spikes a bin, and comes back to what it was. The new
situation's depressing synapses start with a burst (84 spikes against 43 once settled) while the old one is still on. `better` sees a rise; nothing has changed in the worth.


**Four settings of the ±20 % check leak much more** (`BIAS_L` 2, `LATE` 0.064, `RISE` 24, `HOLD_B` 7.6): twelve choices learned in one to three episodes, the same with no reward; at the door, with the reward, 12 lives of 16 are
locked from the first episode, where the reported setting settles in 4 of 4. This is how the leak was found.

### The burst and the reward, crossed (tuning seeds 0 to 3, `results/s06_1_bench_crossing_gpu.json`, read by the same script)

The repair (`MASKED=1`): `better` and `worse` are silenced for as long as a situation is new (`arriving`, in `1_bench/circuit.net`). It is a detector more, given and not learned. `LATE` is 0.064 in every cell (the weight of the
two slow steps), the setting where the leak is at its worst; at the setting reported, 0.08, the repaired rule learns nothing in 15 episodes (2 lives): there the leak was doing part of the work. 40 episodes, or 900 acts.

| Burst | Reward | chain of 12: lives that settle | after, episodes | order | the door: lives that settle | after | lives locked |
|---|---|---|---|---|---|---|---|
| **silenced** | **given** | **4 of 4** | **13.5 ± 0.7** | **-0.98 ± 0.01** | **4 of 4** | **5.3 ± 0.3** | 0 |
| silenced | none | 0 of 4 | | none | 0 of 4 | | 0 |
| left | given | 4 of 4 | 2.0 ± 0.0 | -0.19 ± 0.11 | 1 of 4 | 2 | 3 |
| left | none | 4 of 4 | 2.0 ± 0.0 | -0.19 ± 0.11 | 1 of 4 | 2 | 3 |
| silenced, **the worths frozen** (`ETA_V=0`) | given | 0 of 4 | | none | 0 of 4 (7.4 ± 0.4 acts, 4 the least) | | 0 |

- **Repaired, the rule learns from the reward and from nothing else**: with none, no life improves, and the signal of a rise stays at 0.02 Hz from the first episode to the last.
- **A law, with its limit: a signal that says "something changed" is enough to teach a sequence, in one or two passes, in a world where only the right act changes anything. Where a wrong act undoes, it locks the learner in a loop** (three lives of four),
  reward or no reward. With the burst left, the reward adds nothing in either world.
- **The learned worth is what carries the learning back**: frozen, the last choices alone are learned, as with short marks and no value.
- **Another repair was tried and not kept**: `better` reading the worth through slow synapses (`SLOWLY=1`), so that a change counts only if it lasts, with no detector added. It does not leak, but with the reward it does not learn the twelve in
  13 to 15 episodes, at strengths of 1 (`LATE` 0.08 and 0.064), 1.5 and 2.2 (0.064), 2 lives each.
- The reward alone, with long marks, learns the chain too (below). This table does not say that a sequence needs a value; it says what the value does.

*Validation, bar written before the run* (seeds 12 to 19, 40 episodes, burst silenced, `LATE` 0.064). Passed if: 12 choices with the reward, at least 7 lives of 8 settle; the door with the reward, at least 7 of 8; with no reward, none of 8 settles in either;
worths frozen, none of 8 settles at 12. Beside the counts: the order the choices settle in, and the rate of `better` in the first and last episodes. If it passes, the same cells run once on seeds 112 to 123, never looked at (100 to 111 are spent). If it does not, nothing is claimed for the value.

*Validation* (2026-12-25, `results/s06_1_bench_repaired_validation_gpu.json`, 8 lives a cell; the worths frozen in `results/s06_1_bench_repaired_frozen_validation_gpu.json`). **The bar is passed**; the same cells run once on seeds 112 to 123:

| Reward | Task | lives that settle | after, episodes | order | acts, last ten episodes | `better` at the start, first three and last ten (Hz) | at the reward |
|---|---|---|---|---|---|---|---|
| given | chain of 12 | **8 of 8** (bar: 7) | 12.4 ± 0.2 | -0.98 ± 0.01 | 12.00 ± 0.00 | 0.02 ± 0.01, 354.0 ± 0.3 | 211 ± 3, 47 ± 1 |
| given | the door | **8 of 8** (bar: 7) | 5.0 ± 0.2 | | 4.00 ± 0.00 | 0.02 ± 0.01, 353.2 ± 0.2 | 206 ± 3, 49 ± 0.3 |
| given, **worths frozen** | chain of 12 | **0 of 8** (bar: 0) | | none | 49.3 ± 1.0 | 0.02 ± 0.01, 0.03 ± 0.01 | 268 ± 3, 267 ± 1 |
| none | chain of 12 | **0 of 8** (bar: 0) | | none | 60.2 ± 1.1 | 0.02 ± 0.01, 0.03 ± 0.01 | 0, 0 |
| none | the door | **0 of 8** (bar: 0) | | | 24.3 ± 0.9 | 0.02 ± 0.01, 0.01 ± 0.00 | 0, 0 |

*The law of the burst, on the same seeds* (added before any life of the validation had run): burst left, no reward. Predicted: on the chain of 12, at least 7 lives of 8 settle, within three episodes; at the door, at least 5 of 8 are locked, and
none settles later than the third episode. Then once on 112 to 123. The law is not stated in the synthesis unless this holds.

*Read on 2026-12-26* (`results/s06_1_bench_burst_validation_gpu.json`, 8 lives a cell): **the prediction holds.** On the chain 8 lives of 8 settle, all from the second episode on, in no order from the end (-0.13 ± 0.09, over the 6 lives where it is defined).
At the door 6 of 8 are locked from the first episode; the other 2 settle at the second. Not one reward was given in these 16 lives. On 112 to 123 it holds too (Results).

*A second fault of the signal, found on S07's bench while the report was running, before any of its lives was read* (2026-12-26). `better` was meant to fire when the worth rises. It also fires, on and on, in a situation worth much where nothing
changes: its comparison with the recent past (`before`) falls behind at high rates. Measured on S07's bench, which has this rule's values: worths frozen, one situation held, rates over 3 s, one life a level.

| Weight of the worth (it goes from 0.7 to 6) | 0.7 | 1.5 | 2.5 | 3.5 | 4.5 | 6 |
|---|---|---|---|---|---|---|
| `worth` (Hz) | 27 | 48 | 74 | 97 | 118 | 146 |
| `before` (Hz) | 23 | 40 | 61 | 78 | 91 | 106 |
| **`better`, nothing changing (Hz)** | 0 | 0 | 3 | **45** | **144** | **255** |

So the rule as reported pays a choice by the rise *and* by being in a situation already worth much. What is counted stands (lives that settle, none without reward or with the worths frozen), but not the sentence "paid by the rise alone". In
the chain it does no visible harm: a situation is worth much once what follows it is learned. In S07 one life of two was locked by it. With `better` held back more by `before` (12 in place of 9.5) it is silent once a situation has settled and still sees a rise ([S07](s07_learned_errand.md)). **Owed**: that setting on
S06's tasks, with a validation and new report seeds (124 on).

**Not run, and why**: the value at 24 choices and the Brian2 check of the reported setting, which would have measured the leak; the reward alone at 24.

## The question, the prediction and the bar (written on 2026-12-25, before any run)

*Left as written. What was added after the first runs is in the next section.*

**The task.** The order of acts the wired agent has written in its circuit (L128, L129: `fetching`, `grasping`, `homing`,
`applying`). A key lies somewhere and a door is shut. Four acts are always possible: go to the key, grasp, go to the
door, apply. Four situations: away from the key with empty hands; at the key; holding it, away from the door; holding it at the
door. In each, one act leads on. The others change nothing, or undo: leaving the key for the door goes back to the first situation.
The reward comes 1 s after the door opens, and nothing else tells the network how it did.

**The mechanism.** The reward no longer pays the marks itself. A group of cells (`value`) learns what each situation is
worth; two groups fire when that worth rises (`better`) or falls (`worse`), a reward counting as a rise. `better` pays the marks and
`worse` takes from them, for the choices and for `value` alike. This is the temporal-difference account of dopamine (Schultz, Dayan and
Montague 1997; a spiking actor and critic: Frémaux, Sprekeler and Gerstner 2013; both from memory).
Marks last 1 s in place of S04's 5: a choice is paid by the situation it leads to, not by the reward.

**What is given:** the situations, the channels, the wiring that turns `value` into its change. **What is learned:** 16 weights
(situation to act) and what each situation is worth.

**Predictions**

1. With `value`, a life ends opening the door in four acts. With S04's rule (`marks alone`, 5 s) fewer lives do, since it pays the useless acts
   too; with marks as short as here and no `value` (`short marks`), the last choices are learned and the first are not.
2. The sequence is learned from its end: the last choice settles first, the first one last.
3. The signal moves: `better` fires at the reward in the first episodes, and at the start of the episode in the last ones.
4. In L69's circuit, where S04's reward pays the vain ask and the climb alike, the same rule removes the useless step in every life:
   asking again in vain leads nowhere better, so nothing pays it.

**The bar.** Values are chosen on tuning seeds 0 to 7. The report seeds are run once, and only if on seeds 12 to 19 at least 7 lives of 8 end
*settled* (over the last ten episodes, less than half an act more than four on average) and the rule beats `marks alone` by over 2 standard errors, seed
by seed. For the fourth prediction the bar is S04.5's: 15 lives of 16 without the useless step, and none whose weights die out.

**What would count against it.** `marks alone` does as well: then four choices do not need a value. Or the lives stay as different as S04.3's:
then the prediction error does not cure what S04 found.

## Added after the first runs (2026-12-25): the length of the sequence

Two tuning seeds of eight episodes showed S04's rule coming down to four or five acts already: four choices may not need a value, which would fail the
first prediction above. The question becomes how long a sequence each rule can learn, so chains of N situations are added to the door:
four acts possible in each, one leads on, the others only lose time.

**Prediction, before any run on a chain.** Under S04's rule a choice gains weight only if what the reward pays, fading with the mark (5 s), is more than the
mark's cost: about 8 s before the reward with S04's values (5 s x ln(20 spikes x 0.0001 / 0.0004)). A step takes about 0.85 s and the reward comes 1 s after the last, so its reach is about
8 choices: chains of 4 are learned, of 8 barely, of 12 not from their start. With `value` the reach has no such bound: a chain of 12 is learned, in more
episodes than one of 4.

**What would count against it.** The plain rule learns 12 as well as 4; or `value` fails at 12 as well.

## The circuit (`experiments/lib/emergent/learned_value`)

S04's situations and channels, with another third factor:

- **`value`**, 100 cells just over threshold, driven by the situation held. Their rate follows the learned weights.
- **`before`**, the same rate two slow steps late (some 200 ms).
- **`better`** fires when `value` exceeds `before`, or at a reward that `before` does not cancel; **`worse`** when it falls short. Both are silent while
  nothing changes.
- **Every learned synapse**, on `value` and on the channels, is paid by `better` for the marks it still has and loses by `worse`.
- **The situation is held** in a register until the next one, and cleared when the episode ends.

## What was tried (tuning seeds)

- **`better` and `worse` balanced over part of the range only.** At high rates `better` fired with nothing changing and paid the value that drove it: every
  worth ran to its ceiling and the choices were lost. `before` now runs a little above `value` at rest, over the whole range.
- **No situation while an act is under way.** The worth fell to nothing in the gap, and that fall punished the climb. Holding the situation until the next one
  removed it.
- **Marks of 1 s.** A useless act just before the right one was still paid, and both weights reached their ceiling. Marks of 500 ms, shorter than an act, and
  a cost per mark ten times higher separate them.
- **A cost on `value`'s own marks**, to keep its worths off their ceiling: it shortens the reach (a chain of 8 no longer learned in 20
  episodes). Dropped.
- **A wiring drawn at random by mistake** (`WIRING = "even"` lost in a copy) took S04's own rule from 0.96 to 0.63 of the last 25 questions right, on two or three
  seeds: a channel's draw then decides more than its learning.
- **`value` paid by its own rise.** The cells that start firing with a new situation are marked just as `better` fires, so a worth paid itself up to its
  ceiling. A mark now ripens: it counts after some 200 ms (`ripen`, `docs/netlang.md`), as a late dopamine pulse is found to act on synapses used a little before it
  and not on those used with it (Yagishita et al. 2014, from memory). A chain of 8 is then learned in about 10 episodes in place of 13.
- **In L69's circuit, the search went on after the answer** until the reward came, a second later, and the reward paid what it was doing then: asking in vain. An answer
  held now ends the search. S04.2 has the same loop, so this could have been why it kept its useless step: it is not (below).

## Before the validation (written on 2026-12-25, after tuning seeds 0 to 3)

On tuning seeds the two rules learn the door and the chain of 4 alike, so the first prediction above is expected to **fail**: four choices do not need a value. The
chains tell them apart: at 12, 4 lives of 4 settle with `value` (after 15 to 18 episodes) and none of 4 with `marks alone` in 60 episodes.

**The bar for the chains**, seeds 12 to 19, 60 episodes: at 12, at least 7 lives of 8 settle with `value`, and it takes fewer acts than `marks alone` over the last ten
episodes by more than 2 standard errors, seed by seed. If it holds, the report seeds are run once on lengths 4, 8 and 12.

**Validation of the chains, seeds 12 to 19** (`results/s06_1_bench_validation_gpu.txt`; mean ± standard error over 8 lives). At 12, with `value`, 8 lives of 8 settle, after 15.8 ± 0.7 episodes,
and the last ten episodes take 12.00 ± 0.00 acts. With `marks alone` none of 8 settles in 60.
**The second clause of the bar is not met as written.** `marks alone` takes 8.4 ± 6.5 acts more, 1.3 standard errors: seven lives end at 13.2 to 14.8 acts and one
goes to 66, which carries the mean and its error alike. Every life of the 8 is longer than its pair. The clause was badly chosen: it asked a mean of a
measure with no upper bound. The report seeds are run all the same, and this is a departure from the rule set above.

**For the report seeds, written before they are run** (100 to 111, 60 episodes, lengths 4, 8 and 12): what is claimed is counted in lives. At 12, at least 11 lives of
12 settle with `value` and at most 1 of 12 with `marks alone`; with `value`, the episodes before a chain settles grow with its length. The means are given too.

## Two controls added after the report: what is predicted (written on 2026-12-25, before their results are read)

**Marks as short as `value`'s, paid by the reward (`short marks`).** `marks alone` differs from `value` by several things at once: the value, but also the marks'
duration, their cost and their step. Prediction 1 named the control at equal marks, and the bench had been left without it. Same
marks as `value` on the choices (500 ms, step 0.003, cost 0.001), paid by the reward alone, with nothing to punish. Lengths 8 and 12, report seeds, once.
By the formula above its reach is 0.5 s x ln(20 x 0.003 / 0.001) = 2.0 s, the last choice or the last two. *Predicted: no life settles at 8 or at 12, the
last choice is learned and the first ones never.*

**Longer marks without the value**, tuning seeds 0 to 3. The same formula, reach = duration x ln(20 x step / cost), less the 1 s before the reward, at 0.85 s a choice:

| marks last | cost | reach | predicted wall, choices | run at | predicted |
|---|---|---|---|---|---|
| 5 s (S04) | 0.0004 | 8.0 s | 8 | 4, 8, 12 | (the report above) |
| 2.5 s | 0.0004 | 4.0 s | 4 | 4, 8 | 4 barely, 8 not |
| 10 s | 0.0004 | 16.1 s | 18 | 16, 24 | 16 learned, 24 not |
| 15 s | 0.0004 | 24.1 s | 27 | 12 | learned |
| 15 s | 0.0002 | 34.5 s | 39 | 12 | learned |
| 15 s | 0.0008 | 13.7 s | 15 | 12 | learned |
| 5 s | 0.0001 | 15.0 s | 16 | 12 | learned |

**Two controls announced above were not run: the row at 2.5 s (4 and 8 choices) and the row at 10 s (16 and 24).** They tested where the formula puts the wall. The rows at 12 had by then
shown the formula wrong three times of four, and shown that well-set long marks learn twelve; wherever these two walls had fallen, neither point would have changed. The four rows at 12 were already running when this was written, with no result seen; the others are launched after it.
That first run was stopped after 6 h, unread: some of its lives went on far longer than any before. The controls therefore stop starting new episodes once a life has made a set number of acts (`BUDGET`: 1500 at 12,
where the longest life of the report made 1218 in 60 episodes; 1000 at 4 and 8 for the wall, 1500 for `short marks`, 2500 at 16 and 24, there with 40 episodes at most). A life cut that way has not settled. The formula counts only what pays the right choice.
A longer mark also pays more of the useless acts made on the way, which it leaves out: *if chains inside the reach are not learned, that is the reason to look
at first.* **What would count against the claim made for the value:** a longer mark that learns 12 as surely and as fast as `value`. Then the value buys a
reach that does not have to be set in advance, and no more.

### What the short marks gave (report seeds 100 to 111, `results/s06_1_bench_short_gpu.txt`)

No life of 12 settles, at 8 choices or at 12: the last ten episodes take 31.9 ± 1.1 and 53.4 ± 0.9 acts. The last choice is learned in every life (by the second episode), the one before in all but one, and
the first five are never learned at 8. **As predicted**: at equal marks, it is the value that carries the learning back from the reward. It does not say the value is needed, since marks can be made longer.

### What the longer marks gave (tuning seeds 0 to 3, 12 choices, `results/s06_1_bench_longer_gpu.json`)

| marks last | cost | predicted | lives that settle | after, episodes | what the others do |
|---|---|---|---|---|---|
| 15 s | 0.0008 | learned | **4 of 4** | 7.5 ± 0.6 | |
| 15 s | 0.0004 | learned | 0 of 4 | | eleven situations right, one locked on a useless act, 14.7 to 17.0 acts |
| 15 s | 0.0002 | learned | 0 of 4 | | the acts tie at their ceiling; cut at 1500 acts |
| 5 s | 0.0001 | learned | 1 of 4 | 8 | the same |

- **What was set down as counting against the claim has happened**: a longer mark learns 12 as surely as `value`, and faster. On this bench the value buys no ability that a well-set mark lacks, up to twelve.
- **The formula is wrong for three rows of four.** It gives the reach, and forgets the useless acts, which a long mark pays as well. What separates them is the cost: it has to be high enough that an act made
  long before the reward loses, and low enough that the first choice does not. Inside the reach, a cheap mark locks a useless act in.
- **What may be left to the value**: its marks are shorter than an act whatever the length, where those of the reward have to be set for the length to learn. That is an argument, not yet a result. *Test, predicted before
  it is run, at 24 choices, tuning seeds 0 to 3, 60 episodes or 2500 acts: `value`, unchanged, settles after some 32 episodes (1.4 a choice); the reward alone with the setting that won at 12 (its reach is 15 choices) does not;
  with marks of 30 s at the same cost (reach 31) it does.* If `value` fails at 24, or if the setting of 12 also learns 24, nothing is left of the claim made for it on this bench.
- **The short side, predicted before it is run:** the setting that won at 12 (15 s, 0.0008), at 4 and 8 choices, same seeds. Its reach (13.7 s) then covers the whole episode and part of the one before, so useless acts are paid too, but
  in the chain of 12 the last situations were in that case and were learned. *Predicted: 4 lives of 4 settle at both lengths.* The comparison is then one setting for 4, 8, 12 and 24 choices, for each rule.
- **What rests on which seeds.** On report seeds: S04's rule with S04's values stops between 8 and 12, `value` learns 4, 8 and 12 with one setting. On tuning seeds only: everything about longer marks. It
  qualifies the first result; it is not itself a result until it has validation seeds of its own.
- **What a length does not test.** Here every act takes the same time. `value`'s marks (500 ms) are set for that time, as the reward's are for the length: with acts that last several seconds they would be gone before
  the next situation comes, unless the choice is held until its effect. "One setting" is about the number of choices, not about how long each takes.

## In L69's circuit (`3_types`): the fourth prediction fails

Same circuit, life (32 questions) and test as S04.2, with the value in place of the reward's marks, and smaller steps than on the benches: a choice leaves more marks
there, and with the benches' values one failure erased the whole order. Seeds 4 to 19, those of S04.5 (`results/s06_3_types_validation_gpu.txt`), mean ± standard error; the
last column is S04.5's own run, whose rule was tuned on part of these seeds.

| | `value` | `marks alone` | S04.5: the futile choice punished |
|---|---|---|---|
| lives without the useless step (one climb in under 2.1 s) | **10 of 16** | 1 of 16 | 13 of 16 |
| one climb, ms | 2200 ± 128 (14 lives) | 2530 ± 63 (15) | 1946 ± 57 (15) |
| two climbs, ms | 3406 ± 135 (13) | 4684 ± 63 (14) | 3491 ± 137 (16) |
| test, five kinds | 0.78 ± 0.07 | 0.74 ± 0.05 | 0.91 ± 0.05 |
| last 16 questions of the life | 0.89 ± 0.04 | 0.95 ± 0.01 | 0.90 ± 0.05 |

- **The bar (15 lives of 16) is not met, so the report seeds were not run on this circuit.**
- **There are two outcomes, as in S04.3.** Sorted after the fact: the 10 lives without the step answer 0.98 ± 0.02 of the test, with one climb in 1928 ± 14 ms and two in 3360 ± 19.
  The 6 others answer 0.45 ± 0.07.
- **How the 6 fail** (read from the final weights). In two (7, 13) the climb won first where both are open: it answers half of the questions, is paid for them, and
  the order learned is the wrong one. In three (5, 6, 19) ask and climb end within 0.7 of each other where only the climb is left. In one (4) asking in vain ends above.
- **Why the prediction was wrong.** "Asking in vain leads nowhere better, so nothing pays it" holds only if the marks of the vain ask are gone when the climb pays
  off. It is made some 0.5 s before the climb, about as long as a mark lasts.
- `marks alone` here also stops searching once it has an answer, and keeps its useless step: the search going on after the answer was not what kept it.
