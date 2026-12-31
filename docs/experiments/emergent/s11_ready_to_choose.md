# S11: the moment to choose, learned

**State (2026-12-31): step 1 (a bench) reported on 40 report seeds (100 to 139, GPU; not checked on Brian2), the five
bars passed: a choice is taken with no clock, when one option stands alone; how long the network waits is learned from
its errors and from the time it spends, to the same point from too little and from too much caution (2.89 ± 0.05 and
3.03 ± 0.05 mV, started at 2.5 and 5.0); errors twice as long make it more cautious (3.41 ± 0.05) and slower (1129 ms
against 960). In the agent (steps 2 to 4; lives of 24 needs, GPU, not checked on Brian2): the caution on the choice of
a want buys nothing (a negative finding, tuning lives). Two things are reported on twelve report seeds (300 to 311,
three conditions paired by seed, the bars written before and all held). A fixed step off a want after an act with
nothing felt halves the acts of the hand with nothing felt (0.45 ± 0.04 of those without it in the first three needs,
0.49 ± 0.03 over the life, fewer in 12 pairs of 12), meets 0.8 ± 0.2 more needs of 24 (23.0 ± 0.3 against 22.2 ± 0.4)
and saves 224 ± 47 s of a life of 1,195 (12 of 12), all before the order is known: the order is known at the same need
(13.1 ± 0.8 against 12.9 ± 0.6), in as many lives (11 of 12). A beat more a hop of a question (a relation named two
beats, 0.26 s more a question for a key: the agent's values since 2026-12-31) takes the asks for a key that name
nothing from 20 to 6 and the facts written again from 14 to 4, with 23.0 ± 0.3 needs met against 21.0 ± 1.2, the order
learned in 11 lives against 8 and the lives no longer: five facts of the 36 shown (three lives) are slow to light,
each fails in 2 asks of 3 with the hop as it was (92 of 138) and in 1 of 4 with the beat more (24 of 97), the 31
others in 2.8 % and 0.5 %. What makes them slow is traced on those lives kept cell by cell: a thing's token left alone
keeps 8 to 22 of the 30 cells a question lights, a fact told then is written from those alone, and a hop lights by
what reaches its cells in its first 100 ms (none of 50 under 449 mV, all of 122 above 528); four of the five are the
four least driven, the fifth is not explained, and no repair is run. Foretold wrong, with no bar: the step was to save
no time, and first hops to fail in under 1 ask of 100 with the beat more (2.3 %). The agent as reported loses 12 needs
of 288: 7 at their time limit in the first three needs, 2 to a slow fact, 3 where an act or its pause does not end
(not traced). Two other faults traced cell by cell on tuning lives are not repaired, and came in none of the 36 report
lives: a store named in place of the key when cells of an older fact, taken by a later writing, stand after the hop; a
want repeated to the need's time limit when the signal that pays fires all through the run (S13's subject).**
Folder: `experiments/emergent/s11_ready_to_choose/1_bench` (id S11A). Results: `results/s11a_*.txt`.

## Question

In S04 to S10 the agent chooses when a wired clock opens its choice: the window is a time. Mathias's direction
(2026-12-30): it chooses *when it is ready*, as soon as one option leads clearly, and the reward sets how clearly: too
early it errs, too late it loses time. Can a spiking circuit take its choice at a moment nothing gives it, and learn
how long to wait from its errors and from the time it spends?

## The bench

Two options. Each is backed by 20 lines of evidence of 5 neurons at 20 Hz; a trial lights 10 + d lines of the right
option and 10 - d of the other (d = 1 hard, 2, 4 easy), drawn again at each trial. The trial lasts until an option is
taken, or 3 s. A wrong choice is answered by the world's no (`erred`, 200 ms); a right one by nothing. 400 trials a
life. Nothing in the circuit or the protocol says when to choose: there is no clock and no beat.

## The circuit

- The options compete (`go = wta(base)`), each driven by its lines; the one that leads silences the other, slowly.
- An option is taken when it stands alone (`ready[i] = go[i] & !any(go[!=i])`).
- Caution is a population of 100 cells driven by the evidence being in view, which brakes both options
  (`go[i] until caution`). The more it fires, the slower the options climb and the longer the lines are summed.
- Its drive is learned by the language's three-factor rule (`caution += present rewarded by erred`): each of its
  spikes marks its synapses and costs them a little (the time spent holding back), each spike of the world's no pays
  the marks still there (1.5 s). So errors raise caution and time lowers it; where they balance is not written
  anywhere.

A first circuit held back only the reading of the choice: the choice came later and no more often right (0.90 to
0.93 at every strength), since the competition had already settled. Caution has to weigh on the competition itself.

## Development (tuning seeds 0 to 3)

Caution frozen at a strength (80 trials, 6 seeds), to see that waiting buys accuracy:

| strength (mV) | right | right, hard | ms | no choice in 3 s |
|---|---|---|---|---|
| 2.5 | 0.93 ± 0.01 | 0.82 ± 0.04 | 871 ± 12 | 0.01 |
| 3.0 | 0.95 ± 0.01 | 0.87 ± 0.04 | 961 ± 19 | 0.00 |
| 3.5 | 0.95 ± 0.01 | 0.87 ± 0.02 | 1140 ± 16 | 0.02 |
| 4.0 | 0.99 ± 0.00 | 0.96 ± 0.02 | 1287 ± 15 | 0.17 |
| 5.0 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1528 ± 41 | 0.58 |

Learned, from too little (2.5) and from too much (5.0), 400 trials, 4 seeds, at three costs of a mark (the one value
searched; the payment of an error is 0.0004):

| cost | ends at, from 2.5 | ends at, from 5.0 | no choice | errors twice as long (`harsh`), from 2.5 |
|---|---|---|---|---|
| 0.00008 | 4.32 ± 0.12 | 4.39 ± 0.26 | 0.23, 0.19 | 4.45 ± 0.38 |
| 0.0002 | 3.22 ± 0.07 | 3.69 ± 0.19 | 0.04, 0.05 | 3.95 ± 0.18 |
| 0.0004 (kept) | 2.93 ± 0.08 | 2.89 ± 0.11 | 0.01, 0.00 | 3.37 ± 0.11 |

At the cheapest time the balance sits where a fifth of the trials end with no choice. 0.0004 is kept.

## Predictions and bars (written 2026-12-30 after seeds 0 to 3, before any other seed)

Conditions: `learned` (starts at 2.5), `learned cautious` (starts at 5.0), `frozen` and `frozen cautious` (the same
starts, nothing learned), `harsh` (as `learned`, the world's no twice as long); extra, the two halves of the rule
lesioned: `unpaid` (errors pay nothing) and `free cautious` (time costs nothing, from 5.0). Measures over the last 100
trials of 400, means over seeds with standard errors.

1. **One balance from both sides.** `learned` and `learned cautious` end with strengths within 0.5 mV of each other
   (they start 2.5 apart), each having moved toward the other by more than 2 standard errors.
2. **Too much caution is unlearned.** `learned cautious` against `frozen cautious`: no choice in 3 s under 0.10 where
   the frozen one stays over 0.30; time shorter by 2 standard errors.
3. **What an error costs sets the moment.** `harsh` ends more cautious than `learned` and takes longer, each by 2
   standard errors; it is not less often right.
4. **Each half of the rule is needed.** `unpaid` ends under its start (2.5) and not more often right than `frozen`;
   `free cautious` does not come down (stays over 4.8, no choice over 0.30).
5. **Laws.** (a) In every learning condition a hard trial takes longer than an easy one by over 2 standard errors, and
   is less often right: the time of a choice tells its difficulty. (b) Measured without a bar: the choice after an
   error against the choice after a right one (the rule raises caution at once after an error, so it should be
   slower; on seeds 0 to 3 the difference is within the noise).

Not claimed: that the balance is the best one for the reward (it is where the two halves of the rule balance, set by
one value, the cost of a mark); a comparison with a choice at a fixed time.

## Seeds 4 to 15 (tuning seeds not read before the bars; `results/s11a_tune.txt`)

The five bars pass: `learned` 2.75 ± 0.08 and `learned cautious` 3.02 ± 0.09; no choice 0.01 against 0.57 frozen;
`harsh` 3.47 ± 0.16, 1120 ± 37 ms against 919 ± 19; `unpaid` 1.89, `free cautious` 5.08 ± 0.06. Nothing was changed.

## Report: seeds 100 to 139 (`results/s11a_report.txt`, 40 lives a condition, last 100 trials of 400)

| condition | caution at the end (mV) | right | right, hard | ms | ms, hard | ms, easy | no choice in 3 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `learned` (from 2.5) | 2.89 ± 0.05 | 0.94 ± 0.00 | 0.85 ± 0.01 | 960 ± 14 | 1187 ± 23 | 701 ± 9 | 0.01 ± 0.00 |
| `learned cautious` (from 5.0) | 3.03 ± 0.05 | 0.95 ± 0.00 | 0.85 ± 0.01 | 990 ± 12 | 1239 ± 20 | 722 ± 7 | 0.01 ± 0.00 |
| `harsh` (from 2.5) | 3.41 ± 0.05 | 0.96 ± 0.00 | 0.88 ± 0.01 | 1129 ± 17 | 1435 ± 26 | 806 ± 13 | 0.06 ± 0.01 |
| `frozen` (2.5) | 2.50 | 0.93 ± 0.00 | 0.82 ± 0.01 | 874 ± 6 | 1062 ± 10 | 670 ± 4 | 0.00 ± 0.00 |
| `frozen cautious` (5.0) | 5.00 | 1.00 ± 0.00 | 0.98 ± 0.01 | 1586 ± 11 | 1949 ± 29 | 1468 ± 13 | 0.55 ± 0.01 |
| `unpaid` (from 2.5) | 1.90 ± 0.00 | 0.93 ± 0.00 | 0.82 ± 0.01 | 809 ± 5 | 959 ± 9 | 633 ± 3 | 0.00 ± 0.00 |
| `free cautious` (from 5.0) | 5.23 ± 0.06 | 1.00 ± 0.00 | 0.95 ± 0.02 | 1623 ± 15 | 1961 ± 34 | 1550 ± 23 | 0.62 ± 0.02 |

1. **One balance from both sides: passed.** 2.89 and 3.03, 0.14 apart where they started 2.5 apart.
2. **Too much caution is unlearned: passed.** No choice in 3 s: 0.01 against 0.55; 990 ms against 1586.
3. **What an error costs sets the moment: passed.** `harsh` 3.41 against 2.89, 1129 ms against 960, right 0.96
   against 0.94.
4. **Each half of the rule is needed: passed.** With errors unpaid caution falls to 1.90 and the choices are those of
   the frozen circuit (0.93); with time free it does not come down (5.23, no choice 0.62).
5. **Laws.** (a) Passed: a hard trial takes 1187 ± 23 ms and is right 0.85 of the time, an easy one 701 ± 9 ms and
   1.00; the same order in every condition. (b) No slowing after an error is found: 936 ± 13 ms after an error against
   957 ± 14 after a right choice (`learned`), 1154 ± 21 against 1127 ± 17 (`harsh`). One error pays about 0.03 mV,
   too little to show on the next choice.

What the bench says beside its bars: the learned balance buys little here (0.94 right against 0.93 at the starting
strength, for 86 ms more), because the start of `learned` was close to it; the gain is in not having to be set
(from 5.0, a choice missed in two becomes one in a hundred) and in following what errors cost.
## Step 2: the agent's own race, alone (`2_choice`, id S11B; development on tuning seeds, Brian2)

The agent of S10.4 and S12.2 already chooses a want with no clock: its four channels race (`go = wta(urging)`), each
lifted by what its situation has learned (`go += fact rewarded by better`), and a want is taken when one channel stands
alone (`opened`). What a brake on that race would change was asked on the race alone, cut out of the agent with its
values: one situation, four channels, weights that do not learn. Channel 0's synapses weigh `lead` mV more than the
others'. A trial ends when a want is taken, or after 3 s; 40 choices a life. Means ± standard error over the lives of
seeds 0 and 1: a first look, not a report.

Unbraked, the wants at 2.0 mV (where the agent's wants start):

| lead of channel 0 (mV) | channel 0 taken | ms |
|---:|---:|---:|
| 0 | 0.26 ± 0.09 | 356 ± 1 |
| 0.05 | 0.45 ± 0.00 | 351 ± 2 |
| 0.1 | 0.71 ± 0.14 | 346 ± 5 |
| 0.2 | 0.93 ± 0.00 | 329 ± 1 |
| 0.3 | 0.99 ± 0.01 | 315 ± 1 |
| 0.5 | 1.00 ± 0.00 | 302 ± 2 |

No trial ends without a choice. The race as it is reads a lead of a tenth of a millivolt in 0.7 of the choices, and it
takes some 50 ms less for a clear lead than for none: the time of a choice tells how clear it was.

With S11.1's caution on it (cells driven while a choice is open and no want is taken, `wavering = choosing & !any_aim`,
which brake every channel, `go[i] until caution`), frozen at a strength:

| wants (mV) | lead (mV) | caution, brake (mV) | channel 0 taken | ms | no choice in 3 s |
|---:|---:|---|---:|---:|---:|
| 2.0 | 0.1 | none | 0.71 ± 0.14 | 346 ± 5 | 0.00 |
| 2.0 | 0.1 | 3.5, 0.1 | 0.71 ± 0.01 | 359 ± 1 | 0.00 |
| 2.0 | 0.1 | 3.5, 0.3 | 0.71 ± 0.06 | 395 ± 6 | 0.00 |
| 2.0 | 0.1 | 3.5, 1.0 | 0.90 ± 0.03 | 453 ± 4 | 0.00 |
| 2.0 | 0.1 | 2.5, 1.0 | 0.94 ± 0.06 | 414 ± 1 | 0.00 |
| 2.0 | 0.1 | 5.0, 1.0 | | | 1.00 |
| 2.0 | 0.05 | none | 0.45 ± 0.00 | 351 ± 2 | 0.00 |
| 2.0 | 0.05 | 2.5, 1.0 | 0.61 ± 0.11 | 448 ± 12 | 0.00 |
| 1.0 | 0.1 | 1.5, 1.0 | 0.74 ± 0.11 | 396 ± 8 | 0.00 |
| 1.0 | 0.1 | 2.5, 1.0 | 0.69 ± 0.06 | 371 ± 2 | 0.00 |
| 1.0 | 0.1 | 3.5, 1.0 | | | 1.00 |
| 3.0 | 0.1 | 1.5, 1.0 | 0.76 ± 0.04 | 379 ± 2 | 0.00 |
| 3.0 | 0.1 | 2.5, 1.0 | 0.89 ± 0.04 | 439 ± 2 | 0.00 |
| 3.0 | 0.1 | 3.5, 1.0 | 0.89 ± 0.04 | 422 ± 5 | 0.00 |

A brake of 1.0 mV buys accuracy for about 100 ms (0.90 to 0.94 against 0.71, the wants at 2.0 mV), in a band of
strengths. Over the band no want is taken at all, and the band moves with the level of the wants: the caution that is
right at 2.0 mV stops every choice at 1.0 mV. A brake of 3.0 mV stops every choice at each strength tried.

**The want just taken is taken again** more often than the same choices in any order would give, in the agent's lives
(S12.2's report rows, `tried`, needs 1 to 6: +0.123 ± 0.007 over any order; two choices back -0.067 ± 0.009) and on
this bench, where nothing learns (lead 0.05, unbraked, three pairs of lives: +0.25 ± 0.01, +0.18 ± 0.05, +0.27 ± 0.03).
So part of it is in the race and not in the weights.

*Foretold before the run that tests it* (8 seeds, 0 to 7, the pause between two choices made 0.5, 1 and 2 s longer; the
pause is 0.7 s on the bench): the winner's slow self-excitation (100 ms) has not run down when the next race opens, and
what is left of it favours the same channel. Then the excess of repeats is over 0 by 2 standard errors with the pause
as it is, falls as the pause grows, and is within 2 standard errors of 0 from 1 s more. **If it is still there with 2 s
more,** what carries it is not that excitation.

With the pause as it is, 8 lives (seeds 0 to 7): the want taken is the one before +0.170 ± 0.021 over any order with no
lead (0.43 ± 0.02 against 0.26), +0.185 ± 0.026 with a lead of 0.05 mV; the one two choices before +0.027 ± 0.028 and
+0.046 ± 0.031. (A first run of the longer pauses did not lengthen them, a fault of the protocol: its rows are those of
the pause as it is, and the run was made again.)

| lead (mV) | pause | same want as the one before | the same choices in any order | excess | excess, two before |
|---:|---|---:|---:|---:|---:|
| 0 | as it is (0.7 s) | 0.43 ± 0.02 | 0.26 | +0.170 ± 0.021 | +0.027 ± 0.028 |
| 0 | 0.5 s more | 0.27 ± 0.03 | 0.25 | +0.016 ± 0.026 | -0.016 ± 0.029 |
| 0 | 1 s more | 0.23 ± 0.04 | 0.24 | -0.015 ± 0.035 | +0.017 ± 0.019 |
| 0 | 2 s more | 0.24 ± 0.02 | 0.25 | -0.011 ± 0.020 | -0.031 ± 0.020 |
| 0.05 | as it is | 0.50 ± 0.03 | 0.31 | +0.185 ± 0.026 | +0.046 ± 0.031 |
| 0.05 | 1 s more | 0.31 ± 0.02 | 0.28 | +0.027 ± 0.021 | +0.025 ± 0.026 |

As foretold: the excess is there with the pause as it is (8 standard errors) and gone with a longer one, already at
half a second more. What carries it lasts under 1.2 s; the run does not say that it is the slow self-excitation rather
than another trace of that length. **A prediction of the circuit:** a choice that follows the one before by under a
second repeats it more often than its worths give (here 0.43 against 0.26 with nothing to tell the wants apart), and
no more often once a second has passed; the lead it stands for is under 0.1 mV (a lead of 0.05 mV gives channel 0
0.47 of the choices against 0.27, as much as the repeat). In the agent a choice follows the end of the act before by
about 0.55 s, so the repeat is there too (+0.123 above). It was left as it is: the step below is meant to weigh more
than that lead.

## Step 3: in the agent (`3_agent`, id S11C; development on tuning seeds, GPU)

S12.2's agent, copied, with caution on its choice of a want: `caution += wavering rewarded by fruitless` (an act that
ends with nothing felt pays the marks, each spike of caution costs a little), `go[i] until caution`.

**What the agent's lives already say** (no run: S12.2's report rows, `tried`, 12 lives). The first needs are slow
because the choices are wrong, not because they are read too soon: 0.12 right choices at the first need (56 choices),
0.13 at the second (77), 0.22 at the third; wrong choices are 0.81 ± 0.01 of needs 1 to 6, 0.57 ± 0.03 of needs 7 to
12 and 0.09 ± 0.05 after. Away from the key with nothing in hand, the two wants of the hand are taken twice as often
as the right one (688 and 667 choices against 359 over the lives).

*A fault of this folder, found on 2026-12-30 at 13:00 and repaired.* Caution's brake was first a value named `BRAKE`,
which is the library's name for the brake of the store's cells: this folder's value replaced it (an experiment's
values replace a library's of the same name, and nothing warns), every thing lit every other, the store wrote
nothing and no need was met. A first need read act by act that morning and a first batch (`s11c_d3`, four
conditions, one life) were made so and are void; the reading that stood here (a want to go that waits 8 s for the
store) was the store's silence. The value is now `C_BRAKE`, the showing writes again (`taught`, `kept`, `seen` and
`apart` at 1.00 in `as S12` and with the brake, seed 4, Brian2). The benches of steps 2 and 4 do not hold the store,
and S12.2's rows are S12.2's circuit: both stand.

*One life read act by act* (seed 4, `as S12`, 8 needs: 7 met, 251 acts, 651 s; `results/rows/S11C_2026-12-30_133019.json`).
In the first three needs, with nothing in hand and away from the key, 93 choices: the two wants of the hand 79 times
(75 with nothing felt, 0.4 s an act), the want to go to the thing 7 times (8.6 s an act) and to the store 7 times. With
the key in hand and away from the store, 69 choices: the hand 51 times, back to the thing 12 times, to the store 6
times (7 s an act). What an act took from its want's paid synapses, over the acts whose want was still over 1.5 mV
and that the next choice found in the same situation (so nothing was paid):

| the act | lasted (s) | its want lost (mV) | a second (mV) | acts |
|---|---|---|---|---|
| a want of the hand, nothing felt | 0.42 ± 0.02 | 0.102 ± 0.003 | 0.25 ± 0.01 | 38 |
| a want of the hand, another effector fired | 0.62 ± 0.02 | 0.139 ± 0.005 | 0.23 ± 0.00 | 3 |
| a want to go, arrived, the situation the same after | 3.21 ± 0.04 | 0.74 ± 0.02 | 0.23 ± 0.01 | 4 |
| a want to go, another effector fired, the store asked all the same | 8.2 | 1.65 | 0.20 | 1 |

(Over all 168 acts of the hand with nothing felt the mean loss is 0.077 mV: a want near its floor has less to give.)

So **a want pays for an act by how long it lasted**, 0.20 to 0.25 mV a second whatever the act: an act of the hand
that brings nothing costs its want 0.10 mV of its 2.0, a walk of 3 s seven times that (prediction 1: over 5; the size
is ten times the 0.02 mV a second foretold, as on the bench below). The wants of the hand, which are wrong there, are
tried 79 times before they stay under the wants to go. S13's doc has the same law on its bench (an unpaid walk costs
its want 0.20 mV, a short act 0.07), and a lead of 0.2 mV is taken 0.93 of the time (step 2).

### The fixed step

Beside the synapses that `better` pays, each want has in each situation synapses that nothing pays (1.0 mV at the
start, never more) and that the end of an act with nothing felt lowers by a step: `go += tested punished by
nothing_came`. `nothing_came` fires in the first part of the pause after an act when the body has felt nothing of it:
no arrival, nothing gained, no answer of the world, and no movement other than the one wished (a fumble is the hand's,
and the hand's own synapses pay for it). The step is the same whatever the act lasted, since the marks it takes from
are those of the last half second. The synapses are a second set because the language gives a synapse one punisher,
and `worse` has the first ones (`docs/tech_debt.md`). The wear per spike is left as it was.

This is not S13's cost of time (a situation's worth that melts while the network stays in it): the step is on the
want, and it is taken at the end of an act that brought nothing. The two are not to be credited together.

Conditions: `fee 1` (the step: first written at 0.00007 mV a spike of `nothing_came` and mark, set at 0.0000021 on
the bench below), `fee 3`, `fee 0.3`; `no fee`, the same synapses with nothing taken from them (the lesion); `as S12`, the synapses at nothing (S12.2's agent on this
circuit); `frozen caution 2.5 brake 1.0`, the brake that read small leads best on the bench, nothing learned;
`cautious caution 2.5 brake 1.0`, the same learned.

### Foretold before the first run (2026-12-30; one life a condition, seed 4, then seeds 4 to 9 for those kept)

1. *The wear.* In `as S12` and `no fee`, between two choices in the same situation the want just acted on has lost
   over 5 times more after a want to go than after a want of the hand (about 0.02 mV a second of act is expected:
   0.16 mV for 8 s, 0.01 for half a second).
2. *The step.* In `fee 1` an act the world scores as having brought nothing lowers its want's second synapses by the
   same step after a want to go and after a want of the hand (within a factor of 2), and an act that brought something,
   or a fumble, by under a tenth of it. In `no fee` they do not move. `fee 3` takes three times `fee 1`. The size
   wanted is 0.1 to 0.3 mV: enough for another want to lead after one failure. The value is set on this run.
   The first two are asked as well of those lines alone (`4_step`, id S11D, Brian2, seeds 0 to 2: one situation, an
   act of 0.5, 2 or 6 s as the protocol says, something felt or not, nothing ever paid; written while the agent's
   run waited for the card, its predictions these, no row of either read).
3. *What it buys* (6 lives). `fee` against `no fee`: a third fewer acts in the first three needs, right choices of
   needs 1 to 6 from about 0.2 to over 0.3, and not fewer needs met in the life. `no fee` is as `as S12`.
4. *The brake.* `frozen caution 2.5 brake 1.0` against `as S12`: each choice about 100 ms later, and not fewer acts in
   the first three needs nor more needs met (within 2 standard errors): the wants it would read better are the worn
   ones. **If the brake cuts the early acts by 2 standard errors, the reading above is wrong** and caution is what the
   agent lacks.

### The wear is ten times what was foretold: conditions added before any life was read

A first try of `4_step` (one life of `fee 3`, six acts) gave the wear's size: an act of 0.5 s takes 0.12 mV from
its want, one of 2 s 0.38 to 0.50, one of 6 s 1.07 to 1.45, of the 2.0 mV a want starts with. About 0.24 mV a
second, where 0.02 was foretold (the ratio foretold, over 5, is 12). One wait of 8 s leaves a want next to nothing.
The step was the same after 0.5, 2 and 6 s, 0.85 to 0.93 mV, and nothing when something was felt; that size is the
synapses' cap, as the bench then showed (below).

So a step added to such a wear changes little: the wear already takes more. Two conditions were added, their
predictions written here before the agent's first lives were read:

- `fee 1 unworn`: the synapses the reward pays no longer wear as their channel fires (`cost` 0). A want loses weight
  by the step when its act brought nothing, and when the situation's worth falls (`worse`), by nothing else.
- `no fee unworn`: its lesion, the step's synapses there and nothing taken from them.

5. *No wear.* In `fee 1 unworn`, between two choices in the same situation a want's paid synapses move by under
   0.02 mV whatever the act lasted, unless the worth fell. Away from the key with nothing in hand the two wants to go
   are taken at least as often as the two of the hand (in S12.2's lives half as often), and the first three needs take
   a third fewer acts than in `as S12`; `no fee unworn` takes more acts there than `fee 1 unworn`.
6. *What the wear was for.* It is the cost of time that made a useless step go (S04.3). Without it a want that
   brings something useless (a walk to the store with nothing in hand) falls only when the worth falls. **If
   `fee 1 unworn` meets fewer needs than `as S12`, or keeps the errand's order (`learned`) in fewer lives, the wear is
   needed** and the step goes beside it, not in its place. This needs whole lives (24 needs).

### The wear and the step on their bench (`4_step`, id S11D; tuning seeds 0 to 2, Brian2; `results/s11d_bench.txt`)

The agent's lines for the choice of a want, the end of an act and the step, alone: one situation, four wants, nothing
ever paid. The protocol makes an act last 0.5, 2 or 6 s and says whether something was felt of it (4 trials of each
kind, in an order drawn once). What an act took from its want, in mV, read where the weight was still whole (the paid
synapses over 1.5 mV of their 2.0, the step's over 0.8 of their 1.0: a weight near its floor has less to give):

| condition | wear, 0.5 s | wear, 2 s | wear, 6 s | step, 0.5 s | step, 2 s | step, 6 s | step, something felt | wants not taken |
|---|---|---|---|---|---|---|---|---|
| `fee 1` | −0.14 ± 0.01 | −0.50 ± 0.01 | −1.34 ± 0.00 | −0.16 ± 0.01 | −0.22 ± 0.00 | −0.23 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| `fee 3` | −0.13 ± 0.00 | −0.46 ± 0.03 | −1.46 ± 0.06 | −0.47 ± 0.02 | −0.61 ± 0.03 | −0.72 ± 0.03 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| `fee 10` (extra) | −0.14 ± 0.01 | −0.48 ± 0.03 | −1.44 ± 0.05 | −0.91 ± 0.02 | −0.86 ± 0.07 | −0.93 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| `no fee` | −0.15 ± 0.01 | −0.49 ± 0.01 | −1.32 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| `fee 1 unworn` | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | −0.18 ± 0.01 | −0.24 ± 0.01 | −0.23 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 |

(mean ± standard error over 3 seeds; no trial without a want taken)

- **The wear is by the second**: 0.22 to 0.28 mV a second of act, so 0.14 mV for half a second and 1.3 to 1.5 mV for
  six seconds, of the 2.0 mV a want starts with. The ratio foretold between a long act and a short one (over 5) is 10
  here; the size foretold was ten times too small. With the cost at nothing (`fee 1 unworn`) the paid synapses do not
  move (prediction 5's first line, on the bench).
- **The step is by the act**: nil when something was felt, nil in `no fee`, nil on the wants not taken, the same
  after 2 and 6 s and 0.7 of it after half a second (the marks it takes from build up over an act's first second).
  `fee 3` takes 2.8 to 3.1 times `fee 1`.
- **What did not hold as first written**: the first value of the dip (33 times this `fee 1`) emptied the synapses at
  the first act that brought nothing, and so did a third and a tenth of it (0.9 of their 1.0 mV, `fee 10` here): three
  times it took no more. The proportion holds under the cap. The size wanted, 0.1 to 0.3 mV, is `fee 1` as now
  written, and five acts with nothing felt empty a want's step synapses; nothing fills them again.

So the two losses can be told apart in the agent: the wear grows with what an act lasted, whatever it brought; the
step is taken once, and only when nothing was felt.

### The agent's first lives after the repair (seed 4, 8 needs, one life a condition; GPU)

| condition | needs met of 8 | acts | seconds | acts in needs 1 to 3 | nothing in hand, away from the key: wants to go among the choices |
|---|---|---|---|---|---|
| `as S12` | 7 | 251 | 651 | 185 | 0.20 |
| `fee 1 unworn` | 3 | 247 | 1118 | 94 | 0.89 |

(one life each: no standard error; `results/rows/S11C_2026-12-30_133019.json`)

**How the agent's first needs go, in `as S12`.** A want's weights were followed choice by choice. Until a situation
has been paid once, every want taken there wears and none rises: with the key in hand and away from the store the
four wants go from 2.0 mV to under 0.05 over the first three needs (69 choices), then one walk to the store is paid
and its want stands at 3.5 mV, 6.5 after a second pay; from there it is taken at the first choice (6 times of 6 in
needs 4 to 8). At the store with the key, `open` is paid at the second need (7.5 mV). Away from the key with nothing in
hand no want has been paid by the eighth need: all four are under 0.02 mV and the choice is drawn. The pay reaches
the situations from the reward backwards, one need or so a situation (the learned worth of S06 and S07).

So before its first pay a situation is searched by wearing, and **each want is tried there for about 8 s** (2.0 mV at
0.24 mV a second): a want of the hand some 20 times (0.4 s an act), a walk one to three times. Counted on this life,
nothing in hand and away from the key (two places): 79 acts of the hand for 14 walks in the first three needs, 2 × 2
wants × 20 foretelling 80. Once worn out the four wants are drawn evenly, so half the choices stay acts of the hand
until the pay comes. **A prediction of the circuit:** before anything is known of a situation, the tries of a want
are counted in seconds, not in tries; an act ten times shorter is tried ten times more.

**Without the wear** (`fee 1 unworn`) the paid synapses do not move unless paid (0.000 ± 0.000 mV over 167 walks:
prediction 5's first line), the wants to go are taken more than the hand's where they were taken less (0.89 of the
choices against 0.20), and the first three needs take half the acts (94 against 185). But **3 needs are met of 8,
against 7** (prediction 6): with nothing in hand the walk to the store is taken 110 times in needs 4 to 8 (346 s,
runs of up to 36 in a row). The body arrives each time, so something was felt and no step is taken; the situation's
worth does not fall, so `worse` takes nothing; and the want just taken is the likelier one at an even choice
(step 2). Nothing lowers a want that brings something felt and useless. On this one life the wear is what does it:
**the step goes beside the wear, not in its place.** The step itself is smaller in the agent than on the bench:
0.058 ± 0.005 mV an act of the hand with nothing felt (20 acts, 0.46 s each), 0.08 to 0.10 over the first ones, where
the bench gave 0.16 after half a second.

*Foretold before the next lives are read* (`fee 1`, `fee 3`, `no fee`, `fee 3 spare 2`, the brake; seed 4, 8 needs).
With the wear kept, the step does not shorten the search by its size but by what its synapses weigh. A want of the
hand that brings nothing loses its 1.0 mV of step synapses (in about 11 acts at `fee 1`, 4 at `fee 3`), while a walk
keeps its own, since the body arrives. The walks then stand 1.0 mV over the hand's wants once all the paid synapses
are worn, where in `as S12` all four are even. So:

- `fee 1` and `fee 3` give about the same: in a situation not yet paid a want of the hand with nothing felt is taken
  some 10 to 12 times a place, not 20, and hardly at all once the wants are worn out; the acts of needs 1 to 3 are a
  third to a half fewer than in `no fee` (prediction 3), and `no fee` is as `as S12` (185 acts, within the spread of
  one life, unknown here).
- `fee 3 spare 2` (the step's synapses at 2.0 mV, as much as the paid ones): after some 7 acts with nothing felt a
  want of the hand is under the walks for good in that situation, since the walks keep 2.0 mV and its own paid
  synapses only wear. Under a third of `no fee`'s acts of the hand with nothing felt. **What it risks:** a want of
  the hand written off in a situation where it is the right one is not tried again, and the need is lost there; a
  fumble is not counted as nothing felt, so this should not happen, and if a life with the step meets fewer needs
  than `no fee`, this is where to look.
- The brake (`frozen caution 2.5 brake 1.0`): prediction 4 as written. What the first life adds: the choices are of
  two kinds, drawn among wants all worn (a lead read better would be a lead that means nothing) or taken by a want
  paid some 3 mV over the others (read without a brake). The brake has nothing to read better.

### Those lives (seed 4, 8 needs, one life a condition; GPU; `results/rows/S11C_2026-12-30_142832.json`)

| condition | needs met of 8 | acts | acts, needs 1 to 3 | of the hand with nothing felt | walks | right choices, needs 1 to 6 |
|---|---|---|---|---|---|---|
| `as S12` | 7 | 251 | 185 | 136 | 36 | 0.17 |
| `no fee` | 7 | 237 | 188 | 140 | 36 | 0.17 |
| `fee 1` | 4 | 273 | 147 | 80 | 58 | 0.13 |
| `fee 3` | 8 | 144 | 117 | 68 | 34 | 0.30 |
| `fee 3 spare 2` | 7 | 139 | 98 | 43 | 37 | 0.35 |
| `frozen caution 2.5 brake 1.0` | 5 | 318 | 222 | 172 | 36 | 0.17 |

(one life each: no standard error, and nothing here is a result yet)

- **The brake does not help** on this life, as foretold (prediction 4): more acts in the first three needs (222
  against 185), fewer needs met (5 against 7), the same share of right choices (0.17).
- `no fee` is as `as S12` (188 acts against 185, 140 acts of the hand with nothing felt against 136).
- `fee 3` and `fee 3 spare 2`: a third and a half fewer acts in the first three needs (117 and 98 against 188), half
  and a third of the acts of the hand with nothing felt (68 and 43 against 140; foretold: 10 to 12 a want and a place
  where 20, and under a third with `spare 2`: 0.31), right choices 0.30 and 0.35 against 0.17, 8 and 7 needs met.
- **`fee 1` meets 4 needs of 8, and it is the step's doing.** Foretold as "about the same as `fee 3`": wrong. With
  nothing in hand at the store's place, the walk to the store is taken 89 times in needs 4 to 8 (283 s, up to 34 in
  a row), as in the life without wear. There the paid synapses of the four wants are worn to nothing, and what is
  left is the step's synapses: 0.97 mV for the walk to the store, 0.85 for the walk to the thing, which one walk that
  ended with nothing felt (why it did was not traced) had cost 0.13 mV. Nothing takes from the step's synapses of a
  walk that arrives, and the wear has nothing left to take from the paid ones: a lead of 0.12 mV that nothing ends.
  `fee 3` was spared on this life because no walk ended with nothing felt in a situation not yet paid; a step three
  times larger would make the same lead three times larger.

**The fault is in the two sets of synapses, not in the step.** In S12.2's agent all the wants of a situation not yet
paid end at one floor, nothing, and are drawn evenly from there: no useless want stays over the others. The step's
synapses have a floor of their own that time does not wear, so what the step once took from a walk is kept for good.

**The repair, and what is foretold of it** (`whole fee N`, `whole no fee`; written before the bench and the lives).
The want's weight before any pay, 2.0 mV, sits whole on the step's synapses, and these wear as the paid ones do
(the same cost a spike of the channel); the paid ones start at nothing and hold what the pay adds. One weight
before the pay, one floor, and both the wear and the step take from it. What a situation has paid a want is kept
apart from how ready the want still is to be tried there.

- On the bench (`4_step`, seeds 0 to 2): an act with something felt takes from these synapses what the wear took from
  the paid ones (0.14, 0.50, 1.34 mV for 0.5, 2 and 6 s, within 2 standard errors), an act with nothing felt that and
  the step (0.16 to 0.23 mV more at `whole fee 1`, 0.47 to 0.72 at `whole fee 3`); `whole no fee` the wear alone in
  both cases; the paid synapses stay at nothing.
- In the agent (seed 4, 8 needs): `whole no fee` is as `as S12` (within what two lives of one seed differ by: 185
  and 188 acts in the first three needs above). In `whole fee 3` a want of the hand that brings nothing is worn out
  in a situation after 5 to 8 acts where 20 (2.0 mV at 0.10 mV of wear and 0.15 to 0.3 mV of step an act), so the
  acts of the hand with nothing felt in the first three needs are under half of `whole no fee`'s, and the acts
  there a quarter to a half fewer. Once a situation's wants are all worn the draw is even, as in `as S12`: the wrong
  choices of needs 4 to 8 keep their share of acts of the hand (0.8 in `as S12`, where `fee 3` had 0.57), and no want
  is taken over 10 times in a row. Not fewer needs met than `whole no fee`. **If a life of `whole fee` still shows a
  want taken tens of times in a row,** the lead is not the floor's and the trace above is wrong.

*The repair on the bench* (`4_step`, seeds 0 to 2, Brian2; `results/s11d_bench_whole.txt`). What an act took from
the want's weight, in mV, read where it still held over 1.5 of its 2.0 mV:

| condition | nothing felt, 0.5 s | nothing felt, 2 s | nothing felt, 6 s | something felt, 2 s |
|---|---|---|---|---|
| `whole no fee` | −0.14 ± 0.01 | −0.49 ± 0.01 | −1.29 ± 0.01 | −0.42 ± 0.02 |
| `whole fee 1` | −0.28 ± 0.03 | −0.64 ± 0.05 | −1.51 ± 0.05 | −0.44 ± 0.01 |
| `whole fee 3` | −0.62 ± 0.06 | −0.99 ± 0.02 | −1.68 ± 0.07 | −0.43 ± 0.01 |

(mean ± standard error over 3 seeds, 2 to 7 acts a cell; no act of 0.5 or 6 s with something felt found the weight
over 1.5 mV)

As foretold: the wear is the one the paid synapses had (0.14, 0.49 and 1.29 mV against 0.14, 0.50 and 1.34), an act
with nothing felt takes the step besides (0.14 to 0.22 mV more at `whole fee 1`, 0.39 to 0.50 at `whole fee 3`, the
last cut by the floor), an act with something felt the wear alone in the three conditions (0.42 to 0.44 mV for 2 s),
and the paid synapses stay under 0.03 mV.

*The repair in the agent, one life a condition* (seed 4, 8 needs, GPU; `results/rows/S11C_2026-12-30_151407.json`):

| condition | needs met of 8 | acts | acts, needs 1 to 3 | of the hand with nothing felt | walks | right choices, needs 1 to 6 | longest run of one want |
|---|---|---|---|---|---|---|---|
| `whole no fee` | 7 | 258 | 200 | 156 | 32 | 0.19 | 5 |
| `whole fee 1` | 7 | 198 | 139 | 96 | 32 | 0.25 | 5 |
| `whole fee 3` | 8 | 185 | 105 | 59 | 32 | 0.31 | 6 |

(one life each: no standard error; `fee 1` above had a run of 34, `as S12` of 6)

What was foretold holds on this life. No want is taken over 6 times in a row, and `whole fee 1` meets 7 needs where
`fee 1` met 4. `whole fee 3` has 0.38 of the lesion's acts of the hand with nothing felt in the first three needs
(59 against 156; foretold under half) and 0.53 of its acts there (105 against 200; foretold a quarter to a half
fewer), and meets 8 needs against 7. Once the wants are worn the draw is as the lesion's (share of acts of the hand
in the late wrong choices 0.69 against 0.60). `whole no fee` has a few more acts than `as S12` (200 against 185 in the
first three needs). Where the estimate was off: with nothing in hand away from the key, a want of the hand is tried
11 times a place at `whole fee 3` against 23 in the lesion (foretold 5 to 8): the step there is nearer 0.08 mV an
act than 0.15 to 0.3. With the key in hand it is 7 against 28.

**The dose so far** (acts of the hand with nothing felt, needs 1 to 3, one life): 156 with no step, 96 at `fee 1`, 59
at `fee 3`. If a want is tried until its 2.0 mV are gone, the count goes as 1 / (wear + step): 0.10 mV of wear an
act gives a step of 0.06 mV at `fee 1` (0.058 ± 0.005 measured above on the other synapses) and 0.16 at `fee 3`.

**Foretold for six lives** (tuning seeds 4 to 9, whole lives of 24 needs, pairs by seed; written before they run):

1. `whole fee 3` against `whole no fee`: fewer acts of the hand with nothing felt in the first three needs in every
   pair, the mean ratio under 0.6; fewer acts in the first three needs in at least 5 pairs of 6; needs met of 24 not
   fewer (mean difference over −0.5); `learned` (the last six needs all met in 4.5 acts or fewer) in as many lives,
   or one fewer at most; no want taken over 10 times in a row in any life.
2. `whole no fee` against `as S12`: the acts of the first three needs and the needs met within 2 standard errors
   of the difference.
3. `cautious` (the caution learned, the brake on the choice) against `as S12`: not fewer acts in the first three
   needs, not more needs met (each within 2 standard errors of nothing, or worse).

If 1 holds, the report is `whole fee 3`, `whole no fee` and `as S12` on 12 report seeds (300 to 311, opened for it),
with these bars; if 3 holds the brake is written as a negative finding on the tuning lives, with their numbers.

*The six lives of `whole fee 3`, read before the others have run* (`results/rows/S11C_2026-12-30_154648.json`; a
first batch was stopped by its watch at 7.0 GB, two minutes from its end: six lives of 24 needs hold 7.1 GB).
22.5 ± 0.5 needs met of 24; in the first three needs 106 ± 6 acts, 61 ± 4 of the hand with nothing felt, 209 ± 5 s
of acts; `learned` in 3 lives of 6, from need 11.5 ± 0.3 there.

**The bar on runs is missed in 3 lives of 6**, and by far: `hold` is taken 137 to 139 times in a row in a late need
(need 18 or 21) that ends lost at its time limit, four needs in the three lives, and 72 times in a need that was
met. They are not the trap of the separate synapses (an unpaid walk kept ahead by 0.12 mV). In each of them:

1. asked for the key at the need's first act, the store names another token (5 for 9 in seeds 4 and 9, 3 for 6 in
   seed 6; the same one both times in a life that has two), and the world takes the body to that token's place
   ("a wrong place" below; read since: tokens 3 to 5 are the three stores, so a store is named as the key);
2. the body goes there and arrives, and the network holds the situation it holds when it has arrived at a thing,
   since its situations are found from what its own acts brought, not from what stands at the place;
3. in that situation `hold` is paid 7.0 to 7.6 mV on the paid synapses, the other wants under 2.3 mV: `hold` is
   taken, brings nothing, and is taken again;
4. its paid weight does not fall along the run in the late needs (7.0 mV at the first of 138 acts, 7.0 to 7.1 at
   every ninth after it) while the three other wants' rise by 0.001 mV an act: something pays the situation's
   synapses at each act as much as the wear takes. In need 12 of seed 4 the same run wore `hold` from 6.3 to 0.6 mV
   in 72 acts (0.08 mV an act, the wear) and the need was met.

The step has no hand in 3 and 4 as it is built: it takes from the weight a want has before any pay (it did: 0.31 mV
to nothing in the first acts of the run of need 12), never from what the pay wrote. Whether it has one in 1 is the
question. In S12.2's 12 reported lives no late need was lost to its time, and a place was almost always named right
or not at all. But a life's showing is the same in every condition of a seed, so a link written weak at the showing
belongs to the seed.

**Foretold before `whole no fee` and `as S12` are read on these seeds.** If the wrong place is the seed's doing, both
show it on seeds 4, 6 and 9 (a wrong place named for the same key in at least two of the three, late in the life)
with the same long run after it and needs lost to their time in the same number, within one; then bar 1's line on
runs was badly put (it should have been "no run of a want the reward never paid"), the comparison of the three
conditions stands, and the long run is the agent's own fault, to be written as such. If `as S12` names no wrong
place on these seeds and both `whole` conditions do, the weight moved to the step's synapses is the cause and the
repair is not one.

*The six lives of the three conditions* (tuning seeds 4 to 9, 24 needs a life, GPU, not checked on Brian2;
`results/rows/S11C_2026-12-30_154648.json`, `..._161259.json`, `..._163453.json`):

| measure | `whole fee 3` | `whole no fee` (the lesion) | `as S12` | the step, pairs by seed (`whole fee 3` − `whole no fee`) |
|---|---|---|---|---|
| needs met of 24 | 22.5 ± 0.5 | 22.8 ± 0.2 | 22.8 ± 0.2 | −0.3 ± 0.4 |
| acts, needs 1 to 3 | 106 ± 6 | 179 ± 6 | 181 ± 8 | −72 ± 5, fewer in 6 pairs of 6, ratio 0.59 ± 0.03 |
| of the hand with nothing felt, needs 1 to 3 | 61 ± 4 | 137 ± 5 | 137 ± 6 | −76 ± 5, fewer in 6 of 6, ratio 0.45 ± 0.03 |
| walks, needs 1 to 3 | 32.0 ± 1.3 | 29.8 ± 1.6 | 32.5 ± 2.0 | +2.2 ± 1.0 |
| seconds in acts, needs 1 to 3 | 209 ± 5 | 228 ± 8 | 233 ± 12 | −19 ± 6, less in 6 of 6, ratio 0.92 ± 0.02 |
| right choices, needs 1 to 6 | 0.27 ± 0.01 | 0.19 ± 0.00 | 0.17 ± 0.00 | +0.08 ± 0.01, more in 6 of 6 |
| acts, the whole life | 373 ± 54 | 351 ± 10 | 346 ± 9 | +23 ± 51 |
| seconds, the whole life | 1108 ± 72 | 1083 ± 15 | 1063 ± 29 | |
| longest run of one want, life by life | 138 5 137 7 7 139 | 5 6 5 6 9 8 | 6 7 6 6 8 6 | |
| `learned`, lives of 6 | 3 | 5 | 6 | |
| needs met of the last six | 0.92 ± 0.04 | 1.00 ± 0.00 | 1.00 ± 0.00 | −0.08 ± 0.04 |

(mean ± standard error over the 6 lives; the last column over the 6 pairs of one seed)

- **Bar 2 holds: the lesion is S12.2's agent.** `whole no fee` against `as S12`: −2 ± 6 acts in the first three needs,
  0.0 ± 0.3 needs met, the same acts of the hand with nothing felt (+0.5 ± 5.4). Moving the weight a want has before
  any pay to synapses of its own changes nothing by itself.
- **Bar 1, three lines of five hold.** With the step the acts of the hand that bring nothing are under half in every
  pair (ratio 0.45; the bar was under 0.6), the acts of the first three needs fewer in 6 pairs of 6 (0.59 of the
  lesion's), the needs met not fewer (−0.3 ± 0.4; the bar was over −0.5). The two others fail: `learned` in 3 lives
  against 5, and a want taken 137 to 139 times in a row in 3 lives of 6. Both failures are the late needs lost
  above. So the report on seeds 300 to 311 is not run.
- **What the step buys is acts, not much time**: 41 % fewer acts in the first three needs and 8 % less time in acts
  there (19 ± 6 s of 228). The acts it spares are those of the hand, half a second each; the walks and the questions
  asked of the store, which take the time, are as many (32.0 ± 1.3 walks against 29.8 ± 1.6).
- **Neither reading foretold is the right one.** Neither `as S12` nor `whole no fee` names a store as the key on
  these seeds (0 asks of 128 each), so it is not the seed's showing; and `whole no fee` has the weight on the step's
  synapses as `whole fee 3` has, so it is not that either. It comes with the step itself, which has no synapse onto
  the store: through what the agent does, then. (Read since on sixteen other lives: no. The store fails as often
  without the step; see *The sixteen fresh lives* below.)

*What the store named, fact by fact* (the first ask for the key in each later need of the same kind; a fact is
"written again" when the key was not named, was sought by trying and found again):

| lives | facts written | of which again | recalls of a fact written once: right, nothing, another token | the first recall of a fact: right, nothing | recalls of a fact written again: right, nothing, another token |
|---|---|---|---|---|---|
| `whole fee 3`, 6 | 27 | 9 | 76, 8, 0 | 13, 5 | 32, 1, 5 |
| `whole no fee`, 6 | 21 | 3 | 108, 3, 0 | 18, 0 | 9, 0, 0 |
| `as S12`, 6 | 20 | 2 | 112, 2, 0 | 18, 0 | 5, 0, 0 |
| S12.2 `one pool`, 12 (seeds 260 to 271) | 41 | 5 | 215, 6, 0 | 36, 0 | 14, 0, 0 |
| S12.2 `tried`, 12 | 57 | 22 | 159, 15, 2 | 32, 3 | 47, 8, 0 |
| S12.2 `acts shown`, 12 | 55 | 20 | 160, 10, 1 | 30, 4 | 36, 8, 0 |

(counts over the lives of each row; the three tokens named in S12.2's lives were a need's thing, not a store)

Two things are read there, and the second is not understood:

1. **With the step a fact fails at its first recall**: 5 first recalls of 18 name nothing, against 0 of 18 in each of
   the two other conditions (and 0 of 36 in S12.2's `one pool`). They are the facts written in the second or the
   third need of a life, asked again three needs later. The key is then sought by trying, found, and the fact
   written a second time: 9 facts written again in 6 lives against 3 and 2.
2. **A store is named as the key only for a fact written twice**: 5 recalls of 38 after a second writing, none of 84
   before one, none of 239 in the two other conditions. In the three lives it is the third kind of need's fact, and
   the same store both times in a life that has two (in seed 4 the store the body stands at, in seed 9 the need's
   own store, in seed 6 neither). The same link is read right in between and after (need 11 of seed 4 names a store
   at its first act and the key twice later in the same need). In the lives without the step the 14 recalls after a
   second writing are right: too few to say that a second writing by itself is harmless there.

So the chain, as far as it is read: the step leaves fewer acts in the first needs; a fact written then is more often
not found at its first recall (why is not traced: nothing of the acts before the writing or before the recall tells
the facts lost from the others, read act by act on seeds 4, 6 and 8); it is written again; a fact written twice
sometimes names a store; the body is taken there and `hold`, paid where a thing was reached, is repeated to the
need's time limit because its paid weight does not fall. The last two links are the agent's own, in S12.2's too; the
first two come with the step. (On these six lives. On sixteen others they do not: below.)

*The long runs, act by act* (the paid weight of the want taken, read before each act; needs counted from 0 as in the
traces; `results/rows/S11C_2026-12-30_154648.json`):

| run of `hold` with nothing felt | acts | paid weight at the first and the last act (mV) | change an act (mV) | acts where it rose |
|---|---:|---|---:|---:|
| seed 4, need 11 (ends by itself, the need is met) | 72 | 6.37, 0.68 | −0.080 | 0 of 71 |
| seed 4, need 20 | 138 | 7.08, 7.06 | −0.0001 | 64 of 137 |
| seed 6, need 17 | 109 | 7.49, 7.55 | +0.0006 | 44 of 108 |
| seed 6, need 20 | 136 | 7.54, 7.59 | +0.0004 | 58 of 135 |
| seed 9, need 20 | 135 | 7.05, 7.11 | +0.0004 | 62 of 134 |

When nothing pays, the wear ends such a run: in seed 4's need 11 the weight falls at every act of 0.4 s, goes under
another want's after 72 acts (29 s), the store is asked again and names the key. In the four other runs the weight is
raised in about half the acts, by up to 0.24 mV in one, as much as the wear takes: it stays at 7.0 to 7.6 mV to the
need's time limit. Nothing but `better` raises these synapses, so the signal of a change for the better fires while
nothing changes. S13 found the same on its bench (a want rising at rest); here it is read by its effect on the
weight, not on the signal's own spikes, which the per-cell trace below reads. It happens in the late needs, where the
situation's worth is high, and not in need 11. A step for an act with nothing felt cannot reach it (it sits on other
synapses); the repair is the signal's, S13's subject.

*The six lives traced* (`LIT=1`: the rate of each token's probe in `shown` and in `current` over the last stretches of
each question for a key, and as each fact is written; `results/rows/S11C_2026-12-30_172256.json`). The reads change
nothing: every measure of the six lives and every entry of their traces is that of the first batch.

- **Nothing is amiss where a fact is written.** In the 27 writings the key is lit alone in `shown` (83.0 ± 1.3 Hz, at
  least 68; no other token over 0.9 Hz) and the store stands alone in `current` (66.5 ± 1.3 Hz, at least 51; no other
  over 0.2 Hz). The facts lost at their first recall are written as the others are (seed 4: the key at 86 Hz and the
  store at 68 for one lost, 86 and 75 for the same fact written again and kept). Two things lit together, S12.2's
  fault, is not what happens here.
- **The 9 asks that name nothing are of two kinds.** In 3 the first hop fails: the need's thing is lit and its store
  is not named, a fact written at the showing and recalled in the needs before and after. In 6 the store stands, the
  relation is named and no key comes (0 Hz on every probe).
- **In the 5 asks that name a store**, both hops run as in the others, and once the tokens are emptied a store's
  token comes on alone in `shown` (30.4 ± 4.1 Hz; a right key: 35.7 ± 0.4 over 115 asks) with the key at under 1 Hz
  (3 Hz once). It is another kind's store in 4 of the 5 and the store asked in 1.

So the faults are in the two areas of facts, or in what they send to `shown`, which this trace did not read. The
eight lives below read how much each of the two areas fires over the same stretches.

**Or is it the seeds?** (written before the lives below are run.) The first two links may not be the step's. S12.2's
second pool was chosen on whole lives of tuning seeds 4 to 15: on these the agent as it stands was seen to keep its
store clean. On S12.2's report seeds the same agent (`tried`, seeds 260 to 271) names nothing 1.9 times a life where
`as S12` does 0.33 times here, and another token in 2 lives of 12. Any change of what the agent does gives the store
another history; `cautious`, which has no synapse onto the store either, names nothing 5 times in the six lives where
`as S12` does twice. So the step may only have taken the lives off the ones the values were chosen on.

Asked on eight lives this agent was never run on (tuning seeds 0 to 3 and 16 to 19, 24 needs, GPU; S09's and S10's
agents, before the acts were tried, had lives on them, so they are not report seeds), `whole fee 3` and `whole no
fee`, traced:

- *If the step is the cause:* `whole fee 3` names nothing at least once more a life than `whole no fee` (pairs by seed,
  over 2 standard errors), and a store as the key in at least 2 lives of 8 where `whole no fee` does in none.
- *If the seeds are:* the two are within 2 standard errors of each other, `whole no fee` names nothing once or twice a
  life as S12.2's report did, and another token is named in either. Then the late needs lost are the agent's own
  (its store, and the paid want that does not fall), and the step is not what brings them.
- Either way the step's gain is asked again: acts of the hand with nothing felt in the first three needs under 0.6
  of the lesion's, fewer in at least 7 pairs of 8; acts there fewer in at least 7 pairs of 8; needs met not fewer
  (mean difference over −0.5).

*The sixteen fresh lives* (tuning seeds 0 to 3 and 16 to 19, 24 needs a life, GPU, not checked on Brian2;
`results/rows/S11C_2026-12-30_201014.json`, `..._202519.json`, `..._204046.json`, `..._205836.json`):

| measure | `whole fee 3` | `whole no fee` (the lesion) | the step, pairs by seed |
|---|---|---|---|
| needs met of 24 | 22.9 ± 0.5 | 22.6 ± 0.3 | +0.25 ± 0.25 |
| acts, needs 1 to 3 | 127 ± 11 | 177 ± 11 | −50 ± 10, fewer in 8 pairs of 8, ratio 0.72 ± 0.05 |
| of the hand with nothing felt, needs 1 to 3 | 70 ± 7 | 131 ± 8 | −61 ± 6, fewer in 8 of 8, ratio 0.54 ± 0.04 |
| walks, needs 1 to 3 | 42.1 ± 4.0 | 34.1 ± 2.6 | +8.0 ± 3.1, more in 6 of 8 |
| seconds in acts, needs 1 to 3 | 253 ± 21 | 241 ± 17 | +12 ± 15 |
| right choices, needs 1 to 6 | 0.27 ± 0.01 | 0.19 ± 0.01 | +0.09 ± 0.02, more in 8 of 8 |
| acts, the whole life | 275 ± 28 | 354 ± 16 | −79 ± 22, fewer in 7 of 8 |
| seconds, the whole life | 993 ± 89 | 1090 ± 53 | −96 ± 62 |
| longest run of one want, life by life | 5 5 6 5 4 7 9 4 | 12 7 5 6 6 8 7 5 | |
| `learned`, lives of 8 | 7 | 4 | |
| needs met of the last six | 0.98 ± 0.02 | 0.98 ± 0.02 | 0.00 ± 0.03 |
| asks for a key that name nothing, a life | 1.25 ± 0.41 | 1.88 ± 0.52 | −0.62 ± 0.50 |
| asks that name a store as the key | 0 | 0 | |
| asks that name another key | 1 (one life) | 1 (one life) | |
| facts written again, a life | 1.25 ± 0.37 | 1.75 ± 0.45 | −0.50 ± 0.42 |

(mean ± standard error over the 8 lives; the last column over the 8 pairs of one seed)

- **The seeds, not the step.** The store names nothing as often without the step as with it (−0.62 ± 0.50 a life,
  1.3 standard errors, and on the side of the step), 1.9 times a life in the lesion as in S12.2's report (1.9), and
  another token once in each. No store is named as the key in any of the sixteen lives, where the first reading
  asked for 2 lives of 8 with the step. So the first two links of the chain above are not the step's: the store
  fails at this rate in the agent as it stands, and seeds 4 to 15, on which S12.2's values were chosen, hide it
  (0.33 a life on seeds 4 to 9).
- **The step's gain holds on lives it was not built on.** The hand's acts with nothing felt in the first three needs
  are 0.54 ± 0.04 of the lesion's (bar: under 0.6), fewer in 8 pairs of 8 (bar: 7), the acts there fewer in 8 of 8,
  the needs met not fewer (+0.25 ± 0.25; bar: over −0.5). No want is taken more than 9 times in a row, and the order
  is `learned` in 7 lives against 4.
- **It spares the hand, not the legs, so not the time.** With the step the body walks more in the first three needs
  (42 ± 4 walks against 34 ± 3; +8.0 ± 3.1) and the time in acts there is not less (+12 ± 15 s): a walk always
  ends with an arrival, so the step never charges it, and the choices it takes from the hand go to the walks. A walk
  with the question it asks of the store lasts about ten times an act of the hand (5 s against half a second, solved
  from the two columns). On seeds 4 to 9 the walks were as many and the time 8 % less (−19 ± 6 s); here it is not.
  What the step buys in both sets is fewer acts that bring nothing (about half), and here an order learned in more
  lives.
- **A store named as the key is still not understood.** It was seen in 3 lives of 6 on seeds 4 to 9 with the step
  (5 asks, each for a fact written twice) and is seen in none of these 16, where 24 facts are written again and
  recalled 71 times (66 right, 5 nothing, none a store). Over all the lives read, 3 of 14 with the step and 0 of 14 without: too
  few to lay on the step (one chance in nine by chance alone), too many to drop. The per-cell trace of seeds 4, 6
  and 9 reads those asks.
**A first hop that fails: a fact that lit too late?** (written at 21:05 on 2026-12-30, with twelve of the sixteen
fresh lives read, before the per-cell trace is read and before any life with a longer naming is run.) Over those
twelve lives (36 facts "kept in", one a kind of need a life, 255 asks) the first hop fails in 10 asks, and they fall
on the facts whose area of links fires least over the first hop's stretch in the asks that go right: 2.13 ± 0.15 Hz
for the 7 facts that fail at least once against 3.31 ± 0.12 for the 29 others (a failing fact is under another in
0.94 of the pairs); none of the 18 facts over the median (3.2 Hz) fails in 131 asks, 7 of the 18 at or under it do
(10 asks of 124). The rate over that stretch of half a second is how early in it the fact lit. The relation is named
for one beat (its signal lasts some 280 ms) and a fact under one input alone stays under its floor: a fact not lit
when the relation goes cannot light after. The second hop's 6 failures show no such relation (0.60 of the pairs).

A question's relation is then named for two beats (`NAMED=2`: 129 ms more, on both hops; nothing else changes), on
the eight lives of `whole fee 3` read above (seeds 0 to 3 and 16 to 19), where the first hop failed 7 times in 3
lives in the asks for a key the store holds (9 times in 4 lives with the asks made before the key's fact is
written, which the counts below leave out):

- *If the relation goes too soon:* first hops that fail fall to 2 or fewer over the eight lives, and asks naming
  nothing fall by half or more (10 now).
- *If the fact cannot light at that ask however long it is named:* 5 or more first hops still fail.
- The second hop's failures (3 in these lives) are not foretold to move. Nothing new may come with it: a token that
  is not the key named in at most 1 ask more than now (1), needs met not fewer (22.9 now).
*With the last four lives* (read after the lines above were written). Over the sixteen lives, 48 facts and 334 asks,
the first hop fails in 18 asks, all of them on the 24 facts at or under the median rate (3.1 Hz: 18 asks of 161,
none of 173 over it); the 12 facts that fail at least once fire at 2.09 ± 0.12 Hz against 3.32 ± 0.11 for the 36
others (under another in 0.96 of the pairs). And it is the fact, not the life. The same fact in the two conditions
of a seed (the showing is the same, what the agent does after it is not) has the same rate (r = 0.88, 0.74 to 0.95
at 95 %, 24 facts) and fails in both: 5 facts in both, 2 in the lesion alone, none with the step alone, 17 in
neither. Stated as a prediction: whether a fact will be found depends on how it was written at the showing, and can
be read, before it ever fails, from how early it lights in the asks that go right.
*Three lives cell by cell* (`whole fee 3`, seeds 4, 6 and 9, 24 needs: the spikes of the store's four areas and of the
question's signals kept cell by cell, `results/scratch/s11c_cells.py`, a scratch trace; ask for ask they are the lives
of the first batch). 136 hops are read: 72 first hops, and the 64 second hops asked once a key's fact is written.

- **A hop is a race, and one beat is short for it.** Named for one beat, a relation fires for 250 ± 13 ms (sd); the
  tokens begin to be emptied 285 ± 9 ms after it comes. A hop that holds has 40 cells of `link_on` firing together
  65 ms after the relation on average for the first hop (sd 42, at most 180; 69 hops) and 79 ms for the second (sd
  42, at most 160; 57 hops): none lights between 180 and 250 ms. The 7 hops that fail by themselves (3 first, 4
  second; 3 more second hops follow a first hop that failed) are not silent. Their cells come in over the whole
  250 ms (cells firing in each 50 ms: 1 6 11 17 34, 2 7 9 19 33, 1 9 8 17 32, 1 5 11 11 17, 3 9 10 15 20, 1 4 6 19
  18, where a slow hop that holds goes 2 9 15 33 87 67) and stop when the relation goes; the seventh reaches 49
  cells in the last 50 ms and falls back. So the race foretold above is seen, on both hops: a fact slow to light is
  lost for want of 50 to 150 ms. The four second hops lost are the first recall of a fact written once (the facts
  lost "at their first recall" above); written again, the same four facts light in 10 to 160 ms at each of their 25
  later recalls.
- **A store named as the key: the cells of an older fact, taken by a later writing.** The cells that stand after a
  hop are an assembly: 28 to 40 cells, 20 to 32 of them the same from ask to ask of one fact. A fact written a second
  time is another matter. Before its second writing the key's fact is driven in 19 to 64 cells of which 1 to 7 are
  an older fact's; after it, in 67 to 94 cells of which 4 to 21 are those of one fact of the showing (a thing "kept
  in" its store), in each of the three lives. It is read on the synapses at the life's end: in seed 4 the fact
  taken from holds written synapses from "opened by" on 24 of its 34 cells, the two other facts of the showing on 9
  of 37 and 5 of 32. Nor is it the second writings alone: of the area's 800 cells, 124 to 209 hold written synapses
  from both relations, where six facts of some 35 cells would need none. Over the 57 second hops that hold in the
  three lives, what the ask names goes with the cells of a fact of the showing that stand after the hop:

  | cells of a fact of the showing standing after the second hop | asks | the key named | that fact's store named |
  |---|---:|---:|---:|
  | 0 to 4 | 29 | 29 | 0 |
  | 5 to 9 | 13 | 12 | 1 |
  | 10 or more (of some 32 standing) | 15 | 11 | 4 |

  The token named in the 5 is each time the store of the fact whose cells stand, never another. That is the store's
  rule at work over a long life: what is new takes the cells most excitable, and a cell once taken is kept out of
  later recruitments by an inhibition that fades with each recruitment it is not in (the fading is the rule as
  written; that inhibition's weights were not kept). Stated as a prediction: a fact's answer goes to an older
  fact's token in about a quarter of the asks where a third of its standing cells are the older fact's, in none
  where 4 or fewer are, and a fact is the more exposed the more was written since the one it takes from.
- **The signal that pays fires all through a long run.** In the four runs of `hold` that last to the need's time
  limit (seed 4 need 20, seed 6 needs 17 and 20, seed 9 need 20: 137 to 142 acts with nothing felt and no reward,
  counted here whatever the want; the table above counts those of `hold`),
  `better` fires at 0.85 to 1.05 Hz a cell (0.34 to 1.32 by quarter of a run), in every act but 0 to 2
  (106 to 127 spikes an act over its 100 cells, spread over the whole act), where it fires at 4.0 Hz a cell in the
  second after a reward (98 rewards). `worth` stands at 145 Hz and its copy `before` at 105 Hz, the same in every
  quarter. In the run that the wear ends (seed 4, need 11: 73 acts), `better` does not fire once; `worth` is at
  37 Hz and `before` at 30. So the cause S13 proposed is seen in the agent, on the signal's own spikes: a worth
  held high is read as a change for the better at every moment (the gap between `worth` and `before` is 7 Hz at
  37 Hz and 40 Hz at 145), and it pays the want that is being repeated. The repair is S13's signal, not run here.
Both faults start from a hop that was not given its time: the fact not found is sought by trying and written again,
and it is the second writing that takes an older fact's cells. So one change is tried, the time: each hop is given a
beat more (`NAMED=2 LONGER=1`: the relation is named for two beats and the tokens are emptied a beat later, so a fact's
two inputs last 129 ms more; every other stretch of the question is as long as it was, and a question for a key lasts
40 beats where it lasted 38, about 0.26 s more in 4.9), on the eight fresh lives of `whole fee 3` (seeds 0 to 3 and 16
to 19), paired with the same lives above. Nothing of the store moves. *Foretold* (2026-12-30, 21:50, before any life
with a hop made longer):

- asks for a key that name nothing fall from 10 over the eight lives to 4 or fewer, and facts written again from 10
  to 5 or fewer;
- needs met are not fewer (22.9 now; mean difference by seed over −0.5), and a token that is not the key is named in
  at most 2 asks (1 now);
- if 7 or more asks still name nothing, time is not what the slow facts lack, and the repair is not one.
*A first try that tested something else* (2026-12-31, seeds 0 and 1). The knob that gives a hop its beat was first
named `LATE`, a name the values already read from the environment for the weight by which `lately` follows `worth` and
`before` follows `lately` (0.064). Setting it to 1 for the hop set that weight to 1 too (fingerprint 9216cd5345de, which
`NAMED=2 LONGER=1 LATE=1` gives again): `before` then follows `worth` at once, `better` never fires, and no want is
ever paid (the paid weights read at each choice stay at 0.00 in every situation to the life's end, where the same
lives unrepaired end at 5.3 to 6.8 on the right want of each situation). The order is not learned (wants taken as by
chance at need 23 as at need 2), needs met are 23 and 16 of 24 for 24 and 23, and the lives last 1,444 and 3,120 s
for 856 and 1,132. So these two lives say nothing of what the longer hop costs: they are an unmeant lesion of the
progress signal, and what they show is S08's (without the pay, no order). Of the store they say this much, unpaired:
their 192 asks for a key that had a fact all name the right key (66 and 126 asks), and no fact is written again.
The knob is now `LONGER` (`NAMED=2 LONGER=1` is aad63d10afa5; the four circuits as written keep their fingerprints),
and the eight lives are run again with it. The bars above stand as written.

*The eight lives with a beat more a hop* (2026-12-31; `NAMED=2 LONGER=1`, fingerprint aad63d10afa5, on a rented RTX
3090, not checked on Brian2; `results/rows/S11C_2026-12-31_000219.json`, against the same seeds as written in
`..._201014.json` and `..._204046.json`):

| measure, a life of 24 needs | a beat more a hop | as written | pairs by seed (more − as written) |
|---|---|---|---|
| needs met of 24 | 23.4 ± 0.3 | 22.9 ± 0.5 | +0.5 ± 0.5 |
| asks for a key that has a fact | 22.6 ± 0.8 | 21.3 ± 0.3 | +1.4 ± 0.9 |
| of them, name nothing | 0.12 ± 0.12 (1 in the eight lives) | 1.25 ± 0.41 (10) | −1.12 ± 0.35, fewer in 5 lives, more in none |
| ... the first hop failed | 0 | 7 | |
| ... the store stood, no key came | 1 | 3 | |
| of them, name another token | 0 | 0.12 ± 0.12 (1) | |
| facts written again | 0.12 ± 0.12 (1) | 1.25 ± 0.37 (10) | −1.12 ± 0.30, fewer in 6 lives, more in none |
| keys proposed by trying | 17.6 ± 3.6 | 25.9 ± 4.6 | −8.3 ± 4.2, fewer in 7 of 8 |
| acts | 260 ± 19 | 275 ± 28 | −15 ± 27 |
| seconds | 944 ± 63 | 993 ± 89 | −49 ± 80 |
| order `learned`, lives of 8 | 8 | 7 | |

(mean ± standard error over the 8 lives; the last column over the 8 pairs of one seed)

- **The four bars hold: time was what the slow facts lacked.** Asks that name nothing fall from 10 to 1 (bar: 4 or
  fewer), facts written again from 10 to 1 (bar: 5 or fewer), needs met are not fewer (+0.5 ± 0.5; bar: over −0.5),
  and no ask names a token that is not the key (bar: at most 2). No first hop fails in the 181 asks that had a fact,
  nor in the 21 made before the fact was known, where 9 failed as written (7 and 2). The value was not searched: it
  was read off the three lives kept cell by cell (seeds 4, 6 and 9), and it is judged on eight lives that took no part
  in that; on the four of them that are validation seeds (16 to 19) alone the asks that name nothing fall by
  1.25 ± 0.48 a life and the facts written again by 1.25 ± 0.25.
- **It costs no time.** A question for a key lasts 0.26 s more, and the lives are not longer (−49 ± 80 s): a fact
  not found was costing a search by trying, and 8 keys fewer are proposed in a life.
- **As a law of the store.** A fact is recalled when its two inputs stay together for as long as its cells take to
  light. Named for one beat (it fires 250 ms), a relation loses 9 first hops of 193; named for two, none of 202.
  On the hops that hold, the cells of a fact light 65 ms after the relation on average (sd 42, at most 180; the
  three lives cell by cell above): a store whose relations are named for less than its slowest fact takes loses
  that fact at each ask, the same one every time (above: a fact fails at the same rate in the two lives of a seed,
  r = 0.88).
- **What the longer hop moves beside.** (a) In an ask made before its fact is known, the wanted thing's own token
  stands in `shown` at the end (22 to 28 Hz) in 5 asks of 21, where it did in 1 of 23 (3 of the 5 in seed 18): the
  facts read the other way (`link_back`) fire then (8.4 Hz of the area over the last stretch) and the store gives
  the thing back. What the body does with it was not read; the facts are then written as before. (b) At the end of
  the asks that go right that area fires a little more (by life +1.0 ± 0.4 Hz) and the key stands a little less
  (34.6 against 35.8 Hz; −1.2 ± 0.8). (c) The one ask that names nothing (seed 18, need 7) lit both hops, and its
  key stood at 21 Hz at the end; in that life the key stands at 26.2 ± 0.8 Hz at the end of the right asks where
  the seven other lives are at 32 to 40, and so it did as written (28.5 ± 0.5, with `link_back` at 5.7 Hz of the
  area): a weakness of that life, with the longer hop or without. Not traced. A key that opens two stores is not it
  (7 lives of 8 have one; such a key stands as well, 34.8 ± 0.5 Hz, as one that opens one).
- The store named as the key (the second fault) cannot be judged here: it came in none of these lives as written.
  (Counted since over every kept life of the agent, [S15](s15_same_cells.md)'s step 2: 3 keys' facts of 31 written
  a second time then name a store, the three on seeds 4 to 9; 3 of 8 with S15's repair of the showing. A need
  where it happens is met once in 8.)

*The longer naming alone* (`NAMED=2`, foretold above; the smaller dose: the trace says it leaves the two inputs
together only some 40 ms more, since the current token goes 291 ms after the relation comes; fingerprint
ad42da43503d, the same eight seeds, `results/rows/S11C_2026-12-31_000547.json`). Half a repair. Asks for a key that
name nothing are 4 over the eight lives (10 as written: −0.75 ± 0.37 a life; 1 with the beat more), facts written
again 4 (10: −0.75 ± 0.25), needs met 22.9 ± 0.6 (22.9 ± 0.5), the order `learned` in 6 lives. Of the two outcomes
foretold the result falls between: 3 first hops still fail where 7 did (2 or fewer was "the relation goes too soon",
5 or more "the fact cannot light at that ask"), and the asks that name nothing do fall by half or more. The second
hop fails once (3; not foretold to move) and no token that is not the key is named. Against the beat more, pair by
pair, the naming alone leaves 0.38 ± 0.18 more asks that name nothing a life and 7.0 ± 2.9 more keys proposed by
trying (more in 6 lives of 8, fewer in none). So what a fact needs is the time its two inputs are together, and both
ends of that time count: the relation named longer gives some 40 ms and repairs half, the tokens emptied a beat
later give the rest. The showing says the same: asked right after it, the three stores are all named in 8 lives of 8
with the beat more, in 7 as written and in 7 with the naming alone (seed 17, one store of three, which was written
and is slow).

**The agent's values from here** (2026-12-31): a relation is named for two beats and each hop has a beat more
(`NAMED = 2`, `LONGER = 1` in `3_agent/circuit.consts`). The four circuits change: `whole fee 3` is aad63d10afa5 (the
eight lives above), `whole no fee` a09b1999407d, `as S12` 97726e161a79, `cautious` 205ef1dad014; `NAMED=1 LONGER=0`
gives back those of every life above the repair (f465eb4729b3, c8c9618d607c, 99e870f0162d, dc18f87cafe3). The value
does not come from a search: one value, read off three lives, kept for a gain of 3.2 and 3.8 standard errors on
eight others (2.6 and 5 on the four that are validation seeds), at no cost found.

### The report of the step and of the hop: foretold (2026-12-31, before any report seed is read)

Twelve report seeds, 300 to 311 (opened for it, `S11_SEEDS=report:300:312`), lives of 24 needs, on rented RTX 3090s
(a life is the same seed by seed there and on the 4070), not checked on Brian2. Three conditions, pairs by seed:
`whole fee 3` (the agent), `whole no fee` (the step's lesion), and `whole fee 3` with the hop as it was
(`NAMED=1 LONGER=0`, the hop's lesion).

The step (`whole fee 3` − `whole no fee`):

1. acts of the hand with nothing felt in the first three needs: the mean ratio under 0.67 (0.54 ± 0.04 on the
   sixteen fresh lives, with the hop as it was), fewer in at least 10 pairs of 12;
2. needs met not fewer (mean difference over −0.5), and the order `learned` in as many lives, or one fewer at most;
3. foretold with no bar: no time saved in the first three needs (the seconds in acts there within 2 standard errors
   of the lesion's), and more walks.

The hop (`whole fee 3` − the same with the hop as it was):

4. asks for a key that name nothing fewer by half or more over the twelve lives, and facts written again fewer by
   half or more (15 of each are expected with the hop as it was, from the eight lives above; under 6 of one, that
   one is not judged);
5. needs met not fewer (over −0.5), a token that is not the key named in at most 2 asks, and the lives not longer
   (seconds: the difference under 2 standard errors over nothing);
6. as a law, with no bar: first hops that fail are under 1 in 100 with the beat more (0 of 202 above) and about 5
   in 100 without it (9 of 193).

If the step's bars hold and the hop's do not, or the other way, each is written as it stands.

### The report: twelve lives on report seeds 300 to 311 (2026-12-31)

Rented RTX 3090s, lives of 24 needs, not checked on Brian2; the three conditions on the same twelve seeds, read once,
the bars above written before. Rows: `results/rows/S11C_2026-12-31_004545.json` (the agent, `whole fee 3`,
aad63d10afa5), `..._004736.json` (`whole no fee`, a09b1999407d), `..._004957.json` (`whole fee 3` with
`NAMED=1 LONGER=0`, f465eb4729b3). **The bars of the step and those of the hop all hold. Two things foretold with no
bar were wrong: the step does save time, and first hops fail twice as often as foretold, with the beat more and
without.**

| the step, a life of 24 needs | the agent | without the step | pairs by seed (agent − without) |
|---|---|---|---|
| acts of the hand with nothing felt, needs 1 to 3 | 63 ± 6 | 140 ± 4 | −77 ± 5; ratio 0.45 ± 0.04, fewer in 12 pairs of 12 |
| the same, the whole life | 104 ± 11 | 211 ± 13 | −106 ± 8; ratio 0.49 ± 0.03, fewer in 12 of 12 |
| acts, the whole life | 262 ± 19 | 383 ± 26 | −120 ± 14; ratio 0.69 ± 0.03, fewer in 12 of 12 |
| right choices, needs 1 to 6 | 0.28 ± 0.01 | 0.17 ± 0.01 | +0.11 ± 0.01, more in 12 of 12 |
| needs met of 24 | 23.0 ± 0.3 | 22.2 ± 0.4 | +0.8 ± 0.2, more in 9 pairs, fewer in 1 |
| needs given up at their time limit | 0.58 ± 0.26 (7 in the twelve lives) | 1.67 ± 0.43 (20) | −1.08 ± 0.23, fewer in 10 pairs, more in none |
| the first need met, lives of 12 | 7 | 2 | |
| the order `learned`, lives of 12 | 11 | 11 | |
| the need from which six in a row are good (`after`) | 13.1 ± 0.8 | 12.9 ± 0.6 | +0.2 ± 0.7 |
| acts a need, the last six needs | 4.07 ± 0.04 | 4.12 ± 0.09 | −0.06 ± 0.08 |
| walks, needs 1 to 3 | 32.8 ± 2.8 | 34.3 ± 2.4 | −1.4 ± 2.2 |
| seconds in acts, needs 1 to 3 | 219 ± 16 | 249 ± 13 | −30 ± 14, less in 8 pairs of 12 |
| seconds, the whole life | 971 ± 65 | 1,195 ± 96 | −224 ± 47; ratio 0.82 ± 0.03, less in 12 of 12 |
| ... need 1 | 155 ± 12 | 172 ± 7 | −17 ± 11 |
| ... needs 2 and 3 | 174 ± 21 | 257 ± 19 | −83 ± 17, less in 12 of 12 |
| ... needs 4 to 6 | 153 ± 26 | 237 ± 35 | −85 ± 24, less in 10 of 12 |
| ... needs 7 to 12 | 227 ± 14 | 266 ± 42 | −39 ± 37 |
| ... needs 13 to 24 | 262 ± 12 | 263 ± 13 | −1 ± 6 |

| the hop, a life of 24 needs | a beat more (the agent) | the hop as it was | pairs by seed (more − as it was) |
|---|---|---|---|
| asks for a key that has a fact | 22.0 ± 0.5 | 19.8 ± 0.8 | +2.3 ± 0.8 |
| of them, name nothing | 0.50 ± 0.34 (6 in the twelve lives) | 1.67 ± 0.83 (20) | −1.17 ± 0.61, fewer in 6 lives, more in 1 |
| ... the first hop failed | 4 | 13 | |
| ... the store stood, no key came | 2 | 7 | |
| of them, name another token | 0 | 0 | |
| facts written again | 0.33 ± 0.26 (4) | 1.17 ± 0.49 (14) | −0.83 ± 0.44, fewer in 6 lives, more in 1 |
| asks for a store (one hop) that name nothing | 2.3 ± 1.2 (27 of 693 asks) | 9.3 ± 4.5 (111 of 824) | −7.0 ± 3.3, fewer in 7 lives, more in none |
| needs lost with no place named | 0.08 ± 0.08 (1) | 2.2 ± 1.2 (26) | −2.1 ± 1.1, fewer in 3 lives, more in none |
| needs met of 24 | 23.0 ± 0.3 | 21.0 ± 1.2 | +2.0 ± 1.2, more in 5 lives, fewer in 3 |
| the order `learned`, lives of 12 | 11 | 8 | |
| stores named right after the showing (`taught`) | 0.94 ± 0.04 | 0.86 ± 0.08 | |
| keys proposed by trying | 18.8 ± 4.3 | 22.3 ± 2.2 | −3.5 ± 4.8, fewer in 10 of 12 |
| acts | 262 ± 19 | 283 ± 12 | −20 ± 21 |
| seconds | 971 ± 65 | 1,016 ± 38 | −45 ± 68 |

(mean ± standard error over the 12 lives; the last column over the 12 pairs of one seed)

- **The step's bars hold (1 and 2).** In the first three needs the acts of the hand with nothing felt are 0.45 ± 0.04
  of those without the step (bar: under 0.67), fewer in 12 pairs of 12 (bar: 10); needs met are not fewer
  (+0.8 ± 0.2; bar: over −0.5) and the order is `learned` in as many lives (11 and 11).
- **Foretold wrong (3): the step does save time.** A life with it lasts 224 ± 47 s less of 1,195, less in 12 lives of
  12, and the first three needs hold a little of that (−30 ± 14 s in acts, 2.1 standard errors, where none was
  foretold). The walks that took the time back on the tuning lives (+8.0 ± 3.1 in the first three needs) are not
  found: −1.4 ± 2.2 here, and +2.5 ± 2.2 for the agent with the hop as it was against the same lesion (not a clean
  pair: the lesion has the beat more). So the more walks were the tuning lives', not the step's.
- **As a law of the step: it saves acts, not needs.** While the order is not known the agent makes half the acts with
  nothing felt; the need at which the order is known does not move (13.1 ± 0.8 against 12.9 ± 0.6), and once it is
  known the two lives are the same (needs 13 to 24: 262 ± 12 s against 263 ± 13, 54.0 ± 2.6 acts against
  53.1 ± 2.8). What it buys in needs is at the start, before their time limit: 7 needs given up against 20, the first
  need met in 7 lives against 2. A prediction for an animal or a model with such a step: fewer fruitless tries an
  episode from the first one, and no fewer episodes before the order is held.
- **The hop's bars hold (4 and 5).** Asks for a key that name nothing are 6 over the twelve lives against 20 (bar:
  half or fewer), facts written again 4 against 14 (half or fewer); needs met are not fewer (+2.0 ± 1.2; bar: over
  −0.5), no ask names a token that is not the key (bar: at most 2), and the lives are not longer (−45 ± 68 s).
- **The law of first hops (6) was foretold too low on both sides, and is sharper than foretold.** In a question for a
  key the first hop fails in 7 asks of 300 with the beat more (2.3 %; 8 of 307 in the step's lesion, which has it too)
  and in 28 of 291 without (9.6 %), where under 1 and about 5 in 100 were foretold: the ratio holds, the level is that
  of the lives. The failures are not spread: five of the 36 facts shown (things of seeds 305, 307 and 308, the same in
  the three conditions, so a matter of the life's wiring) fail when their store is asked in 2 asks of 3 with the hop
  as it was (92 of 138: 15 of 29, 12 of 27, 24 of 30, 20 of 29, 21 of 23) and in 1 of 4 with the beat more (24 of 97),
  while the 31 other facts fail in 19 asks of 686 (2.8 %) and in 3 of 596 (0.5 %). With the hop as it was those three
  lives meet 44 needs of 72 (the thing whose store is not named is lost at each of its needs: 26 needs lost with no
  place named) and with the beat more 70 of 72; the nine other lives meet 208 and 206 needs of 216. So the store holds
  two kinds of facts, and a life's fate with a short hop is the number of its slow ones; a beat more divides a slow
  fact's failures by three and does not end them. What makes a fact slow is traced below (*What makes a fact slow*),
  on these three lives kept cell by cell. In those three lives a store's question fails with a key in hand about as
  without (18 asks of 102 against 9 of 71, with the beat more).
- **What the agent as reported loses: 12 needs of 288.** Seven are given up at their time limit, all in the first
  three needs (five lives; seed 303 alone three, a life that starts as slowly without the step: 18 needs met). Two
  follow a store's question that names nothing (seeds 305 and 308: the slow facts). Three end because an act, or the
  pause after it, does not end within the protocol's wait (seed 300 after a key taken, seed 303 after a walk to the
  store, seed 311 after a key proposed): not traced. One more such need comes with the hop
  as it was (seed 309), none in the step's lesion nor in the tuning lives above: 4 needs of 960 with the step, none
  of 480 without, which chance gives once in five.
- **The two other faults did not come here.** No ask names a token that is not the key in the 756 asks for a key
  that had a fact (three conditions), and with the step no need past the third is given up at its time limit (24
  lives; without it three are, in one life, seed 303). They stand as traced on the tuning lives, not repaired, and
  this report says nothing of how often they come.

### The caution learned, in the agent: it buys nothing (a negative finding, on tuning lives)

`cautious` is step 1's caution on the agent's choice of a want: cells that hold the choice back by a brake (0.3 mV)
whose drive (3.5 mV at the start) rises with each act that brings nothing and falls with the time spent choosing.
Six lives against `as S12` on the same seeds (4 to 9, 24 needs, GPU; `results/rows/S11C_2026-12-30_165652.json`):

| measure | `cautious` | `as S12` | pairs by seed (`cautious` − `as S12`) |
|---|---|---|---|
| needs met of 24 | 23.0 ± 0.3 | 22.8 ± 0.2 | +0.2 ± 0.3 |
| acts, needs 1 to 3 | 182 ± 8 | 181 ± 8 | +1 ± 10 |
| of the hand with nothing felt, needs 1 to 3 | 143 ± 8 | 137 ± 6 | +6 ± 8 |
| right choices, needs 1 to 6 | 0.17 ± 0.01 | 0.17 ± 0.00 | 0.00 ± 0.01 |
| acts, the whole life | 372 ± 10 | 346 ± 9 | +27 ± 10, more in 5 pairs of 6 |
| of the hand with nothing felt, the whole life | 219 ± 10 | 190 ± 8 | +29 ± 7, more in 6 of 6 |
| ms a choice, needs 1 to 3 | 327 ± 2 | 300 ± 2 | |
| ms a choice, the last six needs | 263 ± 3 | 258 ± 1 | |
| `learned`, lives of 6 | 4 | 6 | |

(mean ± standard error over the 6 lives; the last column over the 6 pairs)

Bar 3 holds, and so does prediction 4's reading: the brake does not cut the early acts (+1 ± 10) nor meet more needs
(+0.2 ± 0.3). The caution itself is learned as on the bench: it is at its ceiling of 6 mV within the first need
(5.88 ± 0.08 mV after it), where nearly every act brings nothing, still at 5.50 ± 0.05 after need 12, and down to
2.81 ± 0.10 after need 24, when acts that bring nothing have become rare; and the choices follow it, 27 ms later
than `as S12`'s in the first three needs, 5 ms in the last six. What it costs is 29 ± 7 more acts of the hand with
nothing felt over a life (more in 6 lives of 6; 6 ± 8 of them in the first three needs, where the others fall was
not traced) and the errand's order kept in 4 lives against 6.

**Why, and what it says of the two mechanisms.** Holding a choice back pays where waiting brings evidence: on the
bench one option's drive stands a little over the other's and time lets it show. In a situation the agent has not
been paid in, the wants weigh the same (all worn, or all whole), so no wait tells them apart; what tells them apart
is what an act brought. "Decide later" has nothing to read there; "do not try again here what just brought nothing"
(the step) does, and cuts those acts by half. A prediction for an animal or a model of one: caution learned from
errors slows the choices of a new situation (here by 9 %) without making them better, as long as the errors come
from what is not yet known and not from a reading taken too early.

### What makes a fact slow: its thing's token half stands when the fact is written (2026-12-31)

*Read on the three lives kept cell by cell* (`whole fee 3`, seeds 4, 6 and 9, 24 needs, the hop as it was; no run:
`slow_facts.py` beside the circuit reads the spikes and the synapses `cells.py` kept). The nine facts of the showing (a
thing "kept in" its store) are asked 300 times over the three lives (the first hop of every ask for a store or for a
key); 8 hops stay dark.

| fact (seed.thing) | first hops | dark | lights after, ms | the token at the asks, cells | of them over 50 Hz when the fact was written | synapses written a cell of the fact, from the token |
|---|---:|---:|---:|---:|---:|---:|
| 9.1 | 46 | 2 | 118.9 ± 4.4 | 29 | 16 | 8.6 ± 0.4 |
| 6.2 | 31 | 5 | 105.4 ± 6.1 | 28 | 13 | 7.2 ± 0.4 |
| 9.2 | 35 | 0 | 91.4 ± 5.1 | 29 | 14 | 7.2 ± 0.3 |
| 9.0 | 31 | 0 | 84.5 ± 5.5 | 30 | 18 | 9.7 ± 0.4 |
| 6.1 | 23 | 1 | 82.3 ± 6.7 | 30 | 17 | 8.8 ± 0.4 |
| 4.2 | 26 | 0 | 71.5 ± 5.8 | 32 | 20 | 10.5 ± 0.4 |
| 6.0 | 40 | 0 | 30.8 ± 3.1 | 34 | 19 | 9.7 ± 0.4 |
| 4.1 | 38 | 0 | 20.0 ± 1.9 | 32 | 24 | 12.6 ± 0.4 |
| 4.0 | 30 | 0 | 13.0 ± 1.5 | 28 | 21 | 11.2 ± 0.4 |

(the time to light: mean ± standard error over the fact's hops that light; the synapses: over the fact's 28 to 32 cells)

- **A token left alone keeps half to three quarters of its cells.** At the showing a thing's token is recruited where
  the network stands (`current`) while its twin is lit in `shown`: 28 to 34 cells, those every later ask lights, among
  some 60 cells over 50 Hz while the pool is open. Then the store is shown: `shown` takes the store's token and the
  thing's token holds by its own synapses alone. Within 200 ms it is down to 13 to 24 of its cells (with 3 to 12
  cells that are not its own), at 117 to 203 Hz averaged over the token's cells against 279 to 291 at an ask, and it
  stays so, cell for cell, through the 1.2 s until the fact is written.
- **The fact is written from the cells that still stand.** The rule writes a synapse only from a cell firing over
  50 Hz. A cell of the fact so holds 7.2 to 12.6 written synapses from the token (half of the cells that stood, the
  wiring's share), where a token whole would give 14 to 17. Nothing else tells the nine facts apart: from the
  relation a cell holds 9.9 to 10.9 synapses, from the fact's other cells 15.4 to 18.0, the facts have 28 to 32
  cells and share 0 to 3 of them.
- **At an ask the token is whole, and only part of it drives the fact.** Lit by its twin, the token fires with all
  its cells (28 to 34, at 279 to 291 Hz), but those that were silent at the writing have no synapse onto the fact.
  The time to light follows what stood at the writing: rank correlation −0.90 with the token's cells standing then,
  −0.88 with the synapses a cell (9 facts; −0.37 with the token's size, −0.18 with the fact's size, −0.48 with the
  relation's synapses, +0.10 with the cells shared); −17 ± 5 ms a synapse a cell, 60 ms at 10. The four facts under
  9 synapses a cell hold all the dark hops (8 of 135; none of 165 for the five others).
- **Why some asks and not all.** Within a fact the time to light spreads by 26 ms (sd) from ask to ask and hardly
  follows the token's rate at that ask (r = −0.21, 292 hops): a fact whose mean is 105 to 119 ms loses the asks of
  its tail that are not over when the relation goes (250 ms named one beat), a fact at 13 to 30 ms none.

So the law of the race has its cause one step earlier than the fact: in what the token it starts from kept of
itself once nothing lit it. Stated as a prediction: a fact told about a thing is the slower to come, and the more
often lost, the longer and the more alone the thing's token stood before the fact was written, and the same fact
told while the thing is still looked at comes fast; a fact's time to light can be read at its writing, before it is
ever asked. The facts the network writes itself ("opened by": the store's token stands alone in `current` while the
key is looked at) are written in the same way; whether that is why four of them were lost at their first recall was
not read.

*Foretold for the report's slow facts, before their trace is read* (committed at 04:19 local on 2026-12-31, 0b1bfcf,
before the trace read below was started on a rented card: the showing alone, `NEEDS_MET=0`, of seeds 305, 307 and 308,
which hold the five slow facts (305: things 0 and 1; 307: thing 0; 308: things 0 and 1) and four others, and of seeds
300, 304 and 306, whose nine facts are named at every ask; report seeds already read, on which nothing is tuned):

- *held if* each of the five slow facts holds under 7.5 synapses a cell from its token (the slowest of the nine above
  hold 7.2 and fail 5 hops of 66; these fail 2 asks of 3), its token standing with 14 cells or fewer at the writing;
  at most 3 of the 13 others are under 7.5; and over the 18 facts the share of the store's asks that fail in the
  report (the hop as it was) goes with fewer synapses a cell (rank correlation −0.5 or under).
- *refuted if* two or more of the five hold more synapses a cell from their token than the median of the 13 others:
  what makes a fact slow on the tuning lives is then not what makes the report's five slow.
- Not foretold: why one token keeps more of its cells than another.

*Read on the six showings* (the run read was started at 04:20 local, after the prediction was pushed; a first run at
04:14 kept nothing, the rented machine having no `results` folder, and was not read. The agent's values, so the
relation is named two beats; each fact is asked three times: 54 first hops, 4 dark):

| fact (seed.thing) | lights after, ms (its hops that light, of 3) | the token's cells standing at the writing, of those an ask lights | synapses written a cell of the fact, from the token | from the relation | its store's asks failed in the report (the hop as it was) |
|---|---:|---:|---:|---:|---:|
| **307.0** | 200 (1 of 3) | 8 of 30 | 4.1 ± 0.3 | 10.1 ± 0.3 | 24 of 30 |
| **308.1** | 190 ± 10 (2 of 3) | 12 of 28 | 6.1 ± 0.3 | 10.0 ± 0.3 | 21 of 23 |
| **308.0** | 170 ± 35 | 17 of 32 | 8.9 ± 0.4 | 9.7 ± 0.4 | 20 of 29 |
| **305.0** | 150 ± 20 (2 of 3) | 11 of 30 | 5.8 ± 0.2 | 10.4 ± 0.3 | 15 of 29 |
| **305.1** | 140 ± 21 | 15 of 30 | 8.1 ± 0.3 | 10.4 ± 0.4 | 12 of 27 |
| 308.2 | 130 ± 44 | 14 of 29 | 7.2 ± 0.4 | 10.6 ± 0.4 | 3 of 30 |
| 305.2 | 123 ± 3 | 17 of 29 | 8.2 ± 0.3 | 10.9 ± 0.3 | 4 of 41 |
| 307.2 | 117 ± 9 | 16 of 29 | 8.0 ± 0.3 | 10.3 ± 0.4 | 3 of 44 |
| 306.0 | 110 ± 6 | 16 of 28 | 8.2 ± 0.4 | 9.9 ± 0.4 | 0 of 15 |
| 300.0 | 83 ± 27 | 16 of 31 | 8.6 ± 0.4 | 10.5 ± 0.4 | 0 of 24 |
| 300.2 | 77 ± 17 | 16 of 27 | 9.0 ± 0.3 | 10.4 ± 0.4 | 0 of 25 |
| 300.1 | 70 ± 21 | 16 of 28 | 8.4 ± 0.4 | 11.1 ± 0.4 | 0 of 11 |
| 307.1 | 60 ± 6 | 16 of 27 | 8.4 ± 0.4 | 10.6 ± 0.4 | 0 of 21 |
| 304.0 | 60 ± 6 | 18 of 32 | 9.5 ± 0.4 | 11.2 ± 0.5 | 0 of 12 |
| 304.2 | 60 ± 12 | 19 of 30 | 9.7 ± 0.4 | 10.1 ± 0.4 | 0 of 29 |
| 304.1 | 50 ± 6 | 16 of 30 | 8.2 ± 0.3 | 10.9 ± 0.4 | 0 of 11 |
| 306.1 | 47 ± 7 | 18 of 28 | 9.5 ± 0.4 | 9.8 ± 0.4 | 0 of 18 |
| 306.2 | 27 ± 9 | 22 of 29 | 11.2 ± 0.5 | 11.2 ± 0.4 | 0 of 17 |

(the five slow facts in bold; means ± standard errors over the fact's hops, and over its 24 to 45 cells for the synapses)

**The prediction holds for three of the five slow facts and misses two: by its own rule it is neither held nor
refuted.**

- Three are as foretold: 307.0, 305.0 and 308.1 hold 4.1, 5.8 and 6.1 synapses a cell from their token, which stood
  with 8, 11 and 12 of its cells when the fact was written (bars: under 7.5, and 14 cells or fewer). Two are not:
  308.0 holds 8.9 (17 cells standing) and 305.1 holds 8.1 (15), as the facts that do not fail (the 13 others: 7.2 to
  11.2, median 8.4; 14 to 22 cells). One of the five is over that median (308.0); two would have refuted.
- The two other bars hold. Of the 13 others one is under 7.5 (308.2: 7.2; bar: at most 3). Over the 18 facts the
  share of the store's asks failed in the report goes with fewer synapses a cell from the token (rank correlation
  −0.57; bar: −0.5 or under), and so does the time to light (−0.75; −0.81 with the share of the token standing at
  the writing; −26 ± 5 ms a synapse a cell, r = −0.80, 56 ms at 10, where the tuning lives gave −17 ± 5 and 60).

*Read after, and not foretold: the three lives themselves* (seeds 305, 307 and 308 with the hop as it was, kept cell
by cell on a rented card: the report's own lives, their 27,827 trace entries the same and in the same order; 383
first hops of the nine facts, every ask for a store or for a key, of which 139 stay dark). What reaches a cell of
the fact through the synapses written at the telling is counted in each hop's first 100 ms: from the token (0.9 mV a
spike) and from the relation (2.1 mV a spike):

| fact (seed.thing) | first hops | dark | lights after, ms | from the token, mV | from the relation, mV | both, mV | its store's asks failed with the beat more |
|---|---:|---:|---:|---:|---:|---:|---:|
| **307.0** | 41 | 34 | 172.9 ± 5.7 | 131 ± 3 | 310 ± 1 | 441 ± 3 | 9 of 27 |
| **305.0** | 41 | 20 | 150.0 ± 7.5 | 150 ± 4 | 316 ± 1 | 466 ± 4 | 2 of 23 |
| **308.1** | 35 | 31 | 175.0 ± 6.5 | 149 ± 3 | 321 ± 1 | 470 ± 4 | 7 of 21 |
| **308.0** | 40 | 27 | 132.3 ± 9.8 | 177 ± 3 | 299 ± 1 | 476 ± 4 | 4 of 15 |
| 307.2 | 56 | 3 | 102.6 ± 4.3 | 185 ± 3 | 330 ± 1 | 515 ± 3 | 0 of 18 |
| **305.1** | 38 | 13 | 130.4 ± 6.4 | 206 ± 3 | 319 ± 1 | 526 ± 3 | 2 of 11 |
| 305.2 | 53 | 6 | 113.2 ± 4.9 | 201 ± 3 | 328 ± 1 | 529 ± 3 | 3 of 27 |
| 308.2 | 43 | 5 | 106.1 ± 4.2 | 194 ± 3 | 340 ± 1 | 534 ± 4 | 0 of 15 |
| 307.1 | 36 | 0 | 61.9 ± 3.5 | 232 ± 3 | 337 ± 1 | 568 ± 3 | 0 of 16 |

(means ± standard errors over the fact's hops, the time to light over those that light; the last column from the
report's rows with the beat more, lives not kept cell by cell)

- **A hop lights or stays dark by what reaches the fact's cells in its first 100 ms.** With the relation named one
  beat, under 449 mV 50 hops of 50 stay dark, from 449 to 507 mV 75 of 136, from 507 to 528 mV 14 of 75, above
  528 mV none of 122; the hops that light do so after 147 ± 4, 122 ± 4, 104 ± 4 and 71 ± 3 ms by quarter (rank
  correlation −0.73 over the 244 lit hops; −0.87 over the 292 of the tuning lives above, where the 8 dark hops are
  among the 81 under 530 mV; −0.82 over the 50 of the six showings). Over the nine facts the time to light and the
  share of the store's asks failed go with it (rank correlations −0.85 and −0.80).
- **Four of the five slow facts are the four least driven** (441 to 476 mV; the five others 515 to 568): the three
  foretold by their token (131 to 150 mV from it, against 185 to 232), and 308.0, which the count missed: its token
  gives a little less than the others' (177 mV) and its relation the least of the nine (299 mV, with 9.4 synapses a
  cell, the fewest). The relation brings more than the token (299 to 340 mV against 131 to 232), and the
  prediction counted the token's half only.
- **Why 1 ask in 4 still fails with the beat more.** With the relation named two beats (the six showings) the 4 hops
  under 472 mV stay dark and none of the 50 above: a beat more moves the edge from about 510 mV to about 470, and
  the four least driven facts stand on it (441 to 476 mV). In the report they fail 22 asks of 86 with the beat more,
  the five others 5 of 87. Whether a third beat lowers the edge again was not run; a fact under the floor one input
  alone must not pass lights at no length of hop, by the store's design.
- **Why this ask and not that one.** Within a fact the dark hops are those where less comes from the token in the
  first 100 ms (152 ± 7 mV against 187 ± 8 in the fact's lit hops, −35 ± 4 over the 8 facts that have both; from
  the relation 321 ± 5 against 321 ± 4): the token is lit anew by its twin at every ask, and how far it has come
  when the relation is named changes from ask to ask. What sets that was not read.
- **The fifth slow fact (305.1) is not explained.** It is driven as its three neighbours (526 ± 3 mV; 515, 529 and
  534 for 307.2, 305.2 and 308.2) and stays dark in 13 hops of 38 where they do in 14 of 152. It is the mildest of
  the five (12 asks of 27 failed; 2 of 11 with the beat more, as 305.2's 3 of 27). Its cells hold fewer synapses
  among themselves than all but 308.0's (17.5 a cell against 18.1 to 19.9): whether that is why was not read.

*Why one token keeps more of its cells than another: two draws among the cells recruited* (not foretold; the 18
tokens of the six showings, `TOKENS=1`; the same on the three lives):

- When a thing is first seen, 66 ± 1 cells of `current` fire over 50 Hz while the pool is open, and the rule writes
  onto all of them: 12 to 18 synapses a cell from the twin in `shown`, 28 to 39 from the other recruited cells.
- Two sets of those cells then stand for the thing. Those its twin lights at an ask: 29.3 ± 0.4 cells. Those that
  stand once the twin is gone, from which a fact told then is written: 25.9 ± 0.3 cells. They share 15.7 ± 0.7
  cells (8 to 22), where two sets of those sizes drawn blind among the recruited would share 11.6 ± 0.2, and one
  set 26.
- Neither set is told well by a count read here. The set an ask lights holds 19.8 ± 0.6 of the cells with the most
  synapses from the other recruited cells (14.6 ± 0.7 of those with the most from the twin); the set that stands
  alone holds 17.2 ± 0.5 of the cells that fired most while recruited (14.4 ± 0.6 of those with the most synapses
  from the recruited, 10.2 ± 0.5 of those with the most from the twin).

So a token is one assembly to a question and another to itself, and a fact told about a thing no longer looked at gets
their overlap, which is close to a draw: a slow fact is a matter neither of the thing nor of the life (the three slow
lives hold four facts that are not slow), and the showing does not say which facts will be slow before they are
written. Stated as predictions: (1) a fact told about a thing is lost the more often the fewer cells the thing's token
shares between what holds alone and what a question lights (under 13 cells of 30: 60 asks of 82 with a hop of one
beat; 18 or more: none of 76; between, from none to 20 of 29, and the relation's share decides); (2) a fact told while
the thing is still looked at is not slow; (3) a longer hop buys back the facts at the edge and not those under it;
(4) what a hop needs can be read in millivolts before the fact is ever asked.

*Repairs, none run* (each a trade, to search with `tune` on S03's bench and the agent before it is taken):
recruiting a token on fewer cells, or writing its synapses only onto the cells that stand once the pool has closed
(something must then hold them until they are written), so that the cells written are those that stand (a change to
`lib/emergent/recruited_tokens` or to how every experiment on it shows a thing: S09 to S14 change fingerprints); a stronger synapse from the token (0.9 mV), against the floor
that keeps one input alone from lighting a fact; a third beat (0.26 s more a question).

*To read it again* (the kept lives are not in the repository: 0.6 GB; 0.08 $ of a rented card, 25 minutes):
`NEEDS_MET=0 python cells.py 3_agent "whole fee 3" 305,307,308,300,304,306 OUT` for the showings,
`NAMED=1 LONGER=0 python cells.py 3_agent "whole fee 3" 305,307,308 OUT` for the lives, then
`python slow_facts.py OUT SEED...` (`LEAST=2` for the showings, `ASKS=rows.json@whole fee 3` for the report's
failures beside, `TOKENS=1` for a token's two sets, `HOPS=1` hop by hop).

## Not yet

- Where a learned moment could matter more in the agent than on its choice of a want (proposals, nothing run): the
  wait for an act's effect (how long the body waits before nothing is taken to have come: there time does bring
  evidence), and the moment a fact is written (when one assembly stands alone, in place of a fixed beat: the facts
  that fail at their first recall above are written on a beat).

- A repair of the slow facts (a token's two sets of cells: three proposals above, none run); the fifth slow fact,
  not explained; what sets how far a token has come when the relation is named; whether a third beat ends what the
  second leaves (1 ask in 4); whether the facts the network writes itself and loses at their first recall are
  lost the same way. The three needs of the report where an act or its pause does not end.
- The two faults traced and not repaired (cells of a fact taken by a later writing; a want repeated while the
  signal that pays fires): neither came on the report seeds, so their rate is not known.
- A comparison with a choice taken at a fixed time, at the same mean time.
- Slowing after an error (not found at this size of a payment).
- The same caution on the agent's choice of an act (S10.4's `go`), in place of its window.
- A Brian2 check.