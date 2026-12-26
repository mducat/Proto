# Experiment S04: one decision of the control learned from a late reward (`experiments/emergent/s04_learned_order/`)

In L69 a question about an individual is answered by a loop that asks the relation first and climbs to the type
(`is a`) if the individual holds nothing under it. That order is written in the circuit: moves are tried in the order
of their index, and `is a` has the highest. This is experiment 3 of `docs/design/emergent_circuits.md`: can that one
decision be learned from a reward that only comes once the answer is known?

## The learned part (`experiments/lib/learned_order`)

- **Situations.** Three groups of cells fire while the loop wants its next operation, one a situation: both
  operations left to do, only the relation asked left, only the climb left.
- **Channels.** Two channels, "ask" and "climb", compete. Every situation drives both, with the same weight at the
  start, so the noise of the neurons picks.
- **Three factors.** A spike that precedes a channel's spike marks the synapse; a mark fades in 5 s and costs a little
  weight; a reward pays the marks still there. The reward is one signal, the same to every synapse, 1 s after the
  answer.
- **Letting go.** A channel opened on an operation that cannot be done tires, and the other has its turn.

**What is still given.** The situations, the two channels, the competition, the letting go, and which operations are left
(L69's own memory of what was tried). What is learned is six weights between groups: in which situation, which channel.

Values were chosen by hand on tuning seeds 0 to 3. Two attempts came first. With one group per operation free and one
per operation tried, the wrong channel was paid with the right one, because a group stayed on across situations.
With marks that fade in 2.5 s, the order of section 1 was learned, and not the reverse one: its reward comes later after
the first choice.

## 1. The decision alone (`1_bench`)

L69's questions with its delays, played by the protocol: 60 questions a life, half `own` (the individual's link
differs from its type's: climbing first gives the wrong answer), the rest one or two climbs up. GPU, 12 report seeds
(100 to 111), last 25 questions, mean ± standard error over seeds; `results/s04_1_bench_gpu.txt`, each question and
reward in `results/s04_1_bench_gpu.json`:

| Condition | Rewarded | Right | Asks first (`own`) | Lives that end asking first |
|---|---|---|---|---|
| **learned** | a right answer | **0.93 ± 0.06** | 0.92 ± 0.07 | 11 of 12 |
| **reversed** | the most general answer | **0.97 ± 0.01** | 0.00 ± 0.00 | 0 of 12 |
| shuffled | as often, same moment, whatever the answer | 0.74 ± 0.11 | 0.67 ± 0.14 | 8 of 12 |
| any moment | as often, at a random moment | 0.77 ± 0.11 | 0.75 ± 0.13 | 9 of 12 |
| frozen | (weights fixed) | 0.58 ± 0.03 | 0.49 ± 0.03 | (0.3 to 0.7 of the choices) |

- **What is rewarded decides the order.** The same circuit, from the same weights, ends asking first when the individual's own
  answer is paid and climbing first when the most general one is.
- **It is fast.** Right answers are 0.79 ± 0.05 over the first ten questions and 0.89 ± 0.05 over the next ten; `reversed`
  goes from 0.71 ± 0.09 to 0.92 ± 0.06.
- **A reward that says nothing also fixes an order**, an arbitrary one, and more often the useful one (17 lives of 24):
  whatever is done gets paid, and the asking comes last before the answer. So `learned` against `shuffled` is a weak
  comparison here (0.19 ± 0.14); `learned` against `reversed` is the one that carries the claim.
- **One life of 12 had not settled**: it hesitated, climbed first for some 18 `own` questions in a row, and asked first
  again on its last two.

## 2. In L69's circuit (`2_types`)

L69's circuit and world, 223,760 neurons, with only the rule that picks the next relation replaced by the learned part.
A life is two worlds of 16 questions; then learning is switched off and L69's own test is run, on L69's world for that
seed. The network gets 4 s a step before the protocol gives up, against 2.5 s for the wired L69: on tuning seeds, 2.5 s cut
some of its climbs short.

The criterion was written before the run: a life has learned at the first question that opens a run of eight right
answers. GPU, 12 report seeds (100 to 111), run once, mean ± standard error over seeds; `results/s04_2_types_gpu.txt`, each question and
reward in `results/s04_2_types_gpu.json`; wired L69 on the same seeds in `results/l69_types_individuals_s04_seeds_gpu.txt`.

**During the life** (questions right, by blocks of eight):

| Condition | 1 to 8 | 9 to 16 | 17 to 24 | 25 to 32 | Lives that met the criterion | Lives that end asking first |
|---|---|---|---|---|---|---|
| **learned** | 0.76 ± 0.09 | 0.86 ± 0.06 | 0.99 ± 0.01 | **1.00 ± 0.00** | **12 of 12**, at question 1 to 16, median 3.5 | **12 of 12** |
| shuffled | 0.62 ± 0.10 | 0.59 ± 0.11 | 0.64 ± 0.13 | 0.62 ± 0.12 | 6 of 12 | 7 of 12 |
| any moment | 0.64 ± 0.10 | 0.74 ± 0.11 | 0.79 ± 0.10 | 0.80 ± 0.09 | 9 of 12 | 9 of 12 |
| frozen | 0.53 ± 0.04 | 0.56 ± 0.06 | 0.54 ± 0.04 | 0.61 ± 0.06 | 3 of 12 | (chance) |

Over the last 16 questions, `learned` is above `shuffled` by 0.36 ± 0.12, above `any moment` by 0.20 ± 0.10 and above
`frozen` by 0.42 ± 0.04, seed by seed.

**On L69's test, learning off:**

| Questions right | own | inherited | second | none | new | the five kinds |
|---|---|---|---|---|---|---|
| wired L69 | 1.00 ± 0.00 | 0.92 ± 0.06 | 0.96 ± 0.04 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.975 ± 0.013 |
| **learned** | 1.00 ± 0.00 | 0.96 ± 0.04 | 0.96 ± 0.04 | 0.75 ± 0.13 | 0.83 ± 0.11 | **0.900 ± 0.044** |
| shuffled | 0.58 ± 0.15 | 0.46 ± 0.13 | 0.92 ± 0.06 | 0.75 ± 0.13 | 0.50 ± 0.15 | 0.64 ± 0.09 |
| any moment | 0.71 ± 0.13 | 0.67 ± 0.14 | 0.88 ± 0.09 | 0.75 ± 0.13 | 0.67 ± 0.14 | 0.73 ± 0.10 |
| frozen | 0.38 ± 0.12 | 0.17 ± 0.07 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.42 ± 0.15 | 0.59 ± 0.05 |

- **The decision is learned, from the reward alone, in every life**, and on the kinds it was rewarded for it answers as
  the wired circuit does.
- **It is worse where nothing is to be found** (`none`, never asked in the life): 0.25 ± 0.13 below the wired circuit.
  Over the five kinds it is 0.075 ± 0.043 below. Section 3 traces it: two equal weights that
  block each other.
- **What the reward says is what counts.** A reward given as often whatever the answer leaves the
  order to chance. Three lives of `frozen` met the criterion by luck, so a run of eight is a weak criterion alone; the
  last block is the stronger evidence.

**How long it takes, and why.** From the start of the loop to the relation taken, ms:

| Climbs | 0 | 1 | 2 | per level |
|---|---|---|---|---|
| wired | 398 ± 2 | 1526 ± 38 | 2708 ± 45 | about 1150 |
| learned | 498 ± 2 | 2495 ± 61 | 4560 ± 141 | about 2030 |

The first choice costs 100 ms more. Each level costs about 0.9 s more, and the weights say why. With both operations left,
"ask" is favoured (7.8 against 3.4). Once the relation has failed and only the climb is left, the two channels weigh
the same (7.3 ± 0.5 against 7.1 ± 0.2): the network asks again in vain, tires, then climbs, and the reward pays both. So
**a useless step that always precedes a success is kept.** This is a prediction of the rule: such steps should disappear only
if the wait itself costs reward.

**With no climb allowed**, the lesion's profile is the wired one: `own` stays (0.92 ± 0.06 against 1.00 ± 0.00), `inherited`
and `second` fall to 0, `none` stays (0.83 ± 0.11 against 1.00 ± 0.00).

**What was designed.** The decision's part (what L69 does not have) has 25,000 synapses, of which 2,400 (9.6 %) are learned; over the
whole circuit, 99.96 % are innate (`docs/design/innate_share.md`, which corrects the 5 % given here before). The other 90.4 % of the part (situations, competition, letting go, the link to the search) are drawn by hand, and so is the rest of L69.

**The rule's values moved by 20 %**, one at a time, on `1_bench` (six values up and down: gain, cost, fading of the
marks, delay of the reward, starting weight, tiring; seeds 12 to 19, on which nothing was tuned; last 25 questions; GPU, `results/s04_1_sweep_gpu.txt`,
written by `1_bench/sweep.py`):

- The useful order is learned in 96 lives of 96, 0.95 ± 0.01 right on average. The worst is 0.74 ± 0.07, with tiring 20 %
  weaker: the order is right, and what fails is probably a channel that lets go too late (not traced).
- The reverse order is less sure: 85 lives of 96, 0.88 ± 0.03 right, 0.76 ± 0.13 at worst.
- A reward 3 s after the answer in place of 1 s does as well (0.99 ± 0.01, and 0.96 ± 0.03 for the reverse order).

## 3. When waiting costs (`3_waiting`)

In section 2 the network keeps a useless step: the relation asked again in vain before the climb. Does it go when
waiting costs? Two costs were tried on tuning seeds, on the decision alone.

- **The world pays less for a late answer** (the reward shrinks by e every 1.5 s the answer took). It hardly helps. The
  reward is one signal for the whole question: a late answer pays the useless step less, and the climb less with it.
- **Each choice pays for the time it waits for its reward.** The synapse computes it and the protocol gives nothing more:
  marks fade in 2.5 s in place of 5, and a mark costs relatively more. A choice then gains only if the reward comes
  within about 3.5 s of it. The ask in vain is made before the climb, so it is the first to fall short.

**Prediction, written before the run in L69's circuit:** the two weights of "only the climb left" part, climb over
ask; the relation is no longer asked again in vain; a level climbed takes close to the wired 1150 ms, plus the 100 ms
of the choice, against 2030 ms in section 2. **What would count against it:** the weights do not part, or they part
and the time does not fall.

**The decision alone** (`1_bench`, last six questions of each kind; time to the answer in ms; report seeds 100 to 111 on
the GPU, `results/s04_1_bench_waiting_gpu.txt`, `_late_gpu.txt`, `_late_control_gpu.txt`). Without the useless step the
times are 400, 2200 and 4000.

| Rule | Right | own | one climb | two climbs | Lives without the useless step |
|---|---|---|---|---|---|
| as in section 1 | 0.93 ± 0.06 | 477 ± 73 | 2871 ± 109 | 4933 ± 216 | 2 of 12 |
| a late answer pays less | 0.92 ± 0.03 | 400 ± 0 | 2789 ± 154 | 4605 ± 197 | 4 of 12 |
| the same gain and cost, reward not shrinking | 0.95 ± 0.03 | 536 ± 132 | 2685 ± 104 | 4606 ± 125 | 4 of 12 |
| **each choice pays for its wait** | **1.00 ± 0.00** | 400 ± 0 | **2281 ± 77** | **4160 ± 86** | **11 of 12** |

**What it costs: the reverse order.** Rewarded for climbing first, 3 lives of 12 learn it (0.52 ± 0.09 right), against
0.97 ± 0.01 with section 1's rule. That order's answer comes about 3.3 s after its first choice, close to where a
choice stops gaining. The six tuning seeds had all learned it. So the rule now favours what pays soon: **an order
is learned only if its reward falls within the time a mark lasts**.

**First run in L69's circuit**, lives of 32 questions, the wired step time (2.5 s) given back; section 2's life had 4 s. Report seeds
100 to 111, `results/s04_3_waiting_gpu.txt`.

| | wired L69 | section 2 | each choice pays for its wait | the same, reward whatever the answer |
|---|---|---|---|---|
| last eight of the life | | 1.00 ± 0.00 | 0.91 ± 0.04 | 0.93 ± 0.03 |
| test, five kinds | 0.975 ± 0.013 | 0.900 ± 0.044 | 0.79 ± 0.09 | 0.69 ± 0.09 |
| `none` | 1.00 ± 0.00 | 0.75 ± 0.13 | 0.67 ± 0.14 | 0.58 ± 0.15 |
| `new` | 1.00 ± 0.00 | 0.83 ± 0.11 | 0.83 ± 0.11 | 0.50 ± 0.15 |
| one climb, ms | 1526 ± 38 | 2495 ± 61 | 2210 ± 145 (10 lives) | 2458 ± 119 (11) |
| two climbs, ms | 2708 ± 45 | 4560 ± 141 | 3710 ± 174 (10 lives) | 4256 ± 287 (8) |

- **The prediction held in part.** Where only the climb is left the weights are 2.4 ± 0.6 (ask) and 4.4 ± 0.7 (climb),
  against 7.3 and 7.1. Seven lives lost the useless step or most of it (one climb in 1850 to 2150 ms) and made no error
  on the test.
- **The other lives lost more than time.** Every error of the test is in four lives (100, 101, 105, 106), all ending
  with the two weights less than 1.4 apart, and every one is a question given up, never a wrong answer.
- **The reward whatever the answer does nearly as well here**, unlike in section 2 (0.62 ± 0.12 in the last eight). With short marks,
  *when* the reward comes already sorts the choices: a choice that finds the answer is close to it.

**Why `none` and `new` are lost.** One failed `none` of section 2 was followed step by step on tuning seed 2. The two channels
weigh the same when only the climb is left; at the third thing visited the relation is asked again and again, no
channel wins in the end, and the network stays silent until the protocol gives up. `none` takes the most levels, so it meets that tie most often.
In that trial it is a defect of the learned part and not of the time allowed. `new` was not followed step by step; it
fails in the same way, a question given up.

**Second prediction, written on 2026-12-24 after the first run and before the second.** The first run held in part (below), and the
lives that failed ended with weights still close. On tuning seeds 4 to 9, twice the questions (64) gave 6 lives of 6
with every kind right. So, on the same 12 report seeds with lives of 64 questions (a second look at these seeds: the length was chosen after
seeing the first, though confirmed on tuning seeds only): the weights part and the
test equals the wired one within its error. S04.2's rule given the same longer life keeps its useless step: if it loses it
too, the length of the life explains the gain and not the cost of waiting. `shuffled` ends below `learned`: if it does
not, the timing of the reward does the work and what it says does not.

**Second run**, lives of 64 questions, 12 report seeds; `results/s04_3_waiting_long_gpu.txt`, `s04_2_types_long_gpu.txt`,
`s04_3_waiting_long_shuffled_gpu.txt`. Section 2's rule keeps its 4 s a step, the others have 2.5 s.

| | wired L69 | section 2's rule | each choice pays for its wait | the same, reward whatever the answer |
|---|---|---|---|---|
| last eight of the life | | 1.00 ± 0.00 | 0.98 ± 0.01 | 0.93 ± 0.04 |
| test, five kinds | 0.975 ± 0.013 | 0.867 ± 0.033 | 0.82 ± 0.08 | 0.74 ± 0.08 |
| `none` | 1.00 ± 0.00 | 0.75 ± 0.13 | 0.67 ± 0.14 | 0.50 ± 0.15 |
| `new` | 1.00 ± 0.00 | 0.83 ± 0.11 | 0.92 ± 0.08 | 0.83 ± 0.11 |
| one climb, ms | 1526 ± 38 | 2530 ± 65 | 2124 ± 96 (11 lives) | 2326 ± 136 (11 lives) |
| two climbs, ms | 2708 ± 45 | 4588 ± 169 | 3725 ± 221 (10 lives) | 4056 ± 242 (9 lives) |
| lives without the useless step | | 1 of 12 | **7 of 12** | 5 of 12 |

![S04: learning curve, test, time to an answer, lesion](s04_learned_order.png)

*Drawn from the saved rows by `experiments/emergent/s04_learned_order/figure.py`: means and standard errors over 12 seeds.*

- **The second prediction failed.** Twice the life does not make it reliable: 7 lives of 12 lose the useless step, as in the
  first run, and the test stays 0.16 ± 0.08 below the wired one. The 6 tuning seeds of 6 were luck.
- **The cost of waiting does what it was meant to, when it takes.** The longer life alone does not remove the step
  (1 life of 12 with section 2's rule). One climb is 0.41 ± 0.11 s faster with the cost, seed by seed.
- **There are two outcomes, and the two weights tell them apart.** Sorted after the fact: in the 7 lives where climb ends more than 2 above
  ask, the test is 0.986 ± 0.014 (wired, same seeds: 0.971 ± 0.018), `none` is right every time, and a level takes
  1396 ± 4 ms, 234 ± 30 more than wired: about what two choices a level cost. In the 5 others the test is
  0.58 ± 0.12 and a level takes about 2.1 s. Of the 17 errors, 16 are in these five.
- **What the reward says is no longer shown to matter.** Given as often whatever the answer, it does nearly as well: 5 lives of 12
  without the useless step, a test 0.08 ± 0.10 below, the last 16 questions 0.08 ± 0.04 below. With short marks the
  delay does most of the sorting: whichever choice finds an answer is close to the reward. That learning comes from a right answer rests on
  section 2's rule, not on this one.

**Why some lives do not get there** (read from the final weights; the course of the weights was not followed). The two weights grow together and
stop at the ceiling (100, 108: 7 to 8 against 6), or neither grows for want of successes (106, 109: 2 to 5). Either way every
trial then marks both, and nothing tells them apart. Which way a life goes is probably decided early, by whether the network happens to
climb first.
**Prediction:** the length of life will not cure it; what would is a rule in which one channel's gain is the other's
loss, or a choice noisy enough to try the climb first now and then.

## 4. A choice that changes nothing is punished at once (`4_futile`, `5_futile_types`)

*(Control not run, noted 2026-12-25 after S06: the lives with the reward withheld altogether. The punishment is a signal of its own, and may teach something without the reward; `shuffled` gives the reward at another moment, which
is not the same. Sections 1 to 3 are paid by the reward only.)*

Section 2's rule is kept as it was (its gain, cost and marks of 5 s). One signal is added, which the loop already has: a channel
that opened an operation that cannot be done lets go (`tired`). When nothing has started by then, a cell of the channel's own (`futile[c] =
tired[c] & !any(step)`) takes from the marks the channel still has (`go[k] += fact punished by futile[k] : dip=0.0006`,
`docs/netlang.md`). The futile choice's marks are the freshest, so they lose most. The world gives nothing more, and the reward is as before.

**Which signal was needed**, on the decision alone, tuning seeds, 60 questions. Lives without the useless step at sizes 0.0001 and
0.0003: 0 and 0 of 4 with one signal for both channels, 2 and 3 of 4 with one per channel, which leaves the climb's marks alone; the first
was not tried at larger sizes. Taking only from the synapses active at that moment, not from the marks, did no better (6 of 6
at its best, but the reverse order learned by 4 of 6) and was dropped. One signal per channel, seeds 0 to 11: 11 of 12
at 0.0009, **12 of 12 at 0.0018**, kept, where `reversed` is learned by 12 lives of 12. `shuffled`, at 0.0012, is right 0.68 ± 0.12,
against 0.81 ± 0.10 on the same seeds with no punishment. The rule in which one channel's gain is the other's loss was not written: this one held first.

**Predictions, written before the validation and report runs:**

1. Where only the climb is left, climb ends well above ask in every life, the relation is not asked again in vain, and a level
   takes about 1400 ms (the wired 1160 and two choices).
2. `none` and `new` are no longer given up, the tie between the two weights being their cause.
3. On the decision alone, `shuffled` stays near `frozen` and `reversed` is still learned.

**What would count against it:** lives that keep the step, or the third failing. The rule goes to the report seeds only if it
holds on tuning seeds 12 to 19.

**The first version failed there, and why.** With `tired` itself as the punishment (0.0018), the decision alone was perfect on seeds
12 to 19 (`learned` and `reversed` right 8 of 8). In L69's circuit 3 lives of 8 learned, and in most others every
weight fell toward 0. The cause, measured on seeds 14 and 18: an operation takes about 250 ms to start in L69, against about 140 on the
decision alone, and meanwhile `tired` gives 0.3 to 0.7 stray spikes a cell. So good choices were punished as well. The gate `!any(step)` brings
this to 0 on good choices and leaves 0.5 to 1.5 on futile ones (then raised by its weight).

**The second version was too strong.** At 0.001, chosen on seeds 0 to 7 of the decision alone (8 of 8), `learned` fell to 0.87 ± 0.09 on
seeds 12 to 19, and in L69's circuit 5 of the first 7 lives (seeds 4 to 10) lost the step while the 2 others ended with low weights and
0.4 on the test. That run was stopped there. A futile ask also takes from the marks of the right ask made a second before on the same
channel: when it happens often, before the climb is learned, the good choice weakens too, answers fail, and
no reward repairs it. Sizes again, seeds 0 to 19 of the decision alone, lives without the step: 17 of 20 at 0.0002, 19 at 0.0004, **19 at
0.0006**, kept, 19 at 0.001.

**Criterion for going on, written before the third try:** in L69's circuit, seeds 4 to 19, at least 15 lives of 16 without the
useless step and none whose weights die out. Seeds 12 to 19 are no longer fresh: two of them served to find the first fault.

**Third try: not met, so the report seeds were not run.** 13 lives of 16 without the step (`results/s04_5_validation_gpu.txt`; the
first two versions in `s04_5_validation_v1_gpu.json` and `_v2_gpu.json`). Life of 32 questions, 2.5 s a step, tuning seeds, mean ±
standard error, sorted after the fact on the right:

| | 16 lives | the 13 without the step | the 3 others (8, 9, 19) |
|---|---|---|---|
| last eight of the life | 0.88 ± 0.06 | 0.97 ± 0.03 | 0.50 ± 0.14 |
| test, five kinds | 0.91 ± 0.05 | 0.97 ± 0.02 | 0.67 ± 0.18 |
| `none` | 0.94 ± 0.06 | 1.00 ± 0.00 | 0.67 ± 0.33 |
| `new` | 0.81 ± 0.10 | 0.92 ± 0.08 | 0.33 ± 0.33 |
| a level climbed, ms | 1509 ± 71 (15 lives) | 1409 ± 10 | 2163 ± 188 (2 lives) |

On the decision alone, seeds 12 to 19 (`results/s04_4_validation_gpu.txt`): `learned` 0.93 ± 0.07, `shuffled` 0.81 ± 0.13, `frozen` 0.60 ± 0.03, `reversed`
0.88 ± 0.10.

- **The first two predictions hold in most lives, not in all.** Where the step goes, a level takes the 1400 ms expected and `none` is
  never given up. Climb ends more than 2 above ask in 14 lives of 16. The numbers cannot be set beside section 3's 7 of 12: other seeds,
  the ones the rule was tuned on.
- **The third does not hold.** `shuffled` is not near `frozen`: a punishment for what is futile sorts the choices whether or
  not the reward means anything. `reversed` is learned by most lives, not all.
- **What the failures share is not settled.** In life 19 the right ask itself lost its lead (3.4 against 4.0), as expected if the
  punishment reaches its older marks; in 8 and 9 the two weights stay close where only the climb is left.

**So section 2's rule stays the result to show.** Not tried: this gate with a punishment that reaches only the synapses active at that moment, which would spare
the right ask made before on the same channel. The first trial of that kind, above, used the ungated signal.
Not tried either: one channel's gain as the other's loss, so that two weights cannot
stay close. These two are what would come next here.

## What it shows, and what it does not

- One decision of a wired control can be replaced by a learned one, from a delayed scalar reward and a local rule, in a
  few questions, on the full circuit. That is the case experiment 3 was sized to test.
- It is a choice between two channels in three situations, named in advance. Finding the situations, or learning a longer
  sequence, is not shown.
- The reverse order was learned on the decision alone. In L69's world it would need the level climbed in the situations.
- **Brian2.** The two simulators give the same spikes on the rule without noise (`tests/test_gpu.py`). `1_bench` on Brian2, 8 report
  seeds (`results/s04_1_bench_brian2.txt`), against the GPU's 12: `learned` 0.99 ± 0.01 (0.93 ± 0.06), `reversed` 0.89 ± 0.09
  (0.97 ± 0.01), `frozen` 0.58 ± 0.04 (0.58 ± 0.03). With section 3's values (`results/s04_1_bench_waiting_brian2.txt`):
  `learned` 0.99 ± 0.01 (1.00 ± 0.00), the useless step gone in 6 lives of 8 (11 of 12). `reversed` 0.80 ± 0.10 (0.52 ± 0.09), 5 lives of 8 above
  0.9 right (3 of 12): the two differ by 0.28 ± 0.13, 2.1 standard errors, with lives that either learn or do not. So
  that the reverse order becomes unsure is seen on both, and how often is not settled. **Owed:** the life in L69's circuit, 223,760 neurons, over 5 h on Brian2.
