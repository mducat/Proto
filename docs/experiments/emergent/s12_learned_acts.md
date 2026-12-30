# S12: the acts learned by trying

**State (2026-12-30): step 1 (a bench) reported on 40 report seeds (100 to 139, GPU; not checked on Brian2), all bars
passed: which effector brings which effect is learned from the world's answers in 2.8 ± 0.3 wishes (1.00 right at the
first try afterwards), learned again in 5.6 ± 0.5 wishes when two effectors exchange their effects; without the world's
no the old habit stays (0.34 right). Step 2, in the agent, reported on 12 seeds never read (260 to 271, GPU; no Brian2):
with nothing showing it its acts the agent finds them in its first three needs (4.58 ± 0.66 movements not wished a
life, none after), and loses nothing else for it (263 needs met of 288 against 249 with the acts shown, the order of
acts learned in 10 lives of 12 against 9). Three bars passed; the fourth, on a repair of the store made on the way, is
half missed: the second pool keeps things apart (0 of 72 against 2) and does not make more needs met than its lesion
(263 against 268), because a store's place is then less surely written.**

Folders: `experiments/emergent/s12_learned_acts/1_bench` (id S12A), `2_agent` (id S12B). Results: `results/s12a_*.txt`,
`results/s12b_*.txt`.

## Question

S07 to S10's agent learns the order of its acts, but which of its effectors brings each effect (go, take, use) is
shown to it at the start (`told_hand`, `told_effect`, kept in a latch an effect). Can that be learned too, from what
the world answers when an effector moves, by the rule the order is learned with?

## The bench and the circuit

Three effects, three effectors; which brings which is drawn for each life and told to nobody. A wish (S10.4's
`wished`, played by the protocol) stays on until the effect comes or eight tries. The effectors compete (`hand =
wta(urge)`, with the values of S10.4's `go`); one moves when it stands alone; the world answers `came` or `failed`,
and the try is cleared. The synapses from the wish to the effectors are learned: `hand += wished rewarded by came`,
`hand += wished punished by failed` (the values of S10.4's choice of an act: 2 mV at the start, eta 0.001, cost
0.0001, dip 0.0003, a mark of 500 ms). After 60 wishes the world changes: two effectors exchange their effects; 60
more wishes.

## Development (tuning seeds 0 to 3; nothing was tuned, the values are S10.4's)

| condition | right at the first try, wishes 31 to 60 | tries, first 9 wishes | five in a row from wish | after the change, last 30 | five in a row from wish |
|---|---:|---:|---:|---:|---:|
| `learned` | 1.00 ± 0.00 | 1.97 ± 0.21 | 3.75 ± 1.25 | 1.00 ± 0.00 | 6.0 ± 1.2 |
| `unpunished` | 1.00 ± 0.00 | 3.33 ± 0.32 | 7.75 ± 3.84 | 0.38 ± 0.04 | 52.5 ± 1.5 |
| `frozen` | 0.37 ± 0.03 | 6.06 ± 0.22 | | 0.38 ± 0.04 | |

## Predictions and bars (written 2026-12-30 after seeds 0 to 3, before any other seed)

Conditions: `learned`; `unpunished` (the world's no takes nothing); `frozen` (nothing learned). Means over seeds with
standard errors.

1. **The acts are learned.** `learned`: right at the first try at least 0.95 over wishes 31 to 60, five in a row from
   wish 15 at the latest on average; `frozen` under 0.5.
2. **And learned again when the world changes.** `learned`: at least 0.90 over the last 30 wishes after the change.
3. **The world's no is what unlearns.** `unpunished` learns the first acts (at least 0.90) and does not learn the
   changed ones: under 0.60 after the change, its first try on a changed effector being the old habit in over 0.8 of
   the cases.
4. **Laws.** (a) While nothing is known a wish takes (K + 1) / 2 = 2 tries with the no, each effector tried once at
   most, and more without it: `unpunished` over `learned` by 2 standard errors over the first 9 wishes. (b) A habit
   costs more than ignorance: after the change five right in a row come later than at the start (paired by seed, 2
   standard errors), and the first wishes take more tries than at the start (2.8 against 2.0 on seeds 0 to 3).

## Seeds 4 to 15 (tuning seeds not read before the bars; `results/s12a_tune.txt`)

All bars pass: `learned` 1.00 before and after the change, five in a row from wish 2.4 ± 0.4, then 6.8 ± 1.3;
`unpunished` 0.97 then 0.33, old habit 0.98; `frozen` 0.33. Nothing was changed.

## Report: seeds 100 to 139 (`results/s12a_report.txt`, 40 lives a condition)

| condition | right at the first try, wishes 31 to 60 | tries, first 9 wishes | an effector tried again, first 9 | five in a row from wish | after the change, last 30 | tries, first 9 after | five in a row from wish | first try is the old habit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `learned` | 1.00 ± 0.00 | 1.88 ± 0.07 | 0.58 ± 0.05 | 2.8 ± 0.3 | 1.00 ± 0.00 | 2.98 ± 0.08 | 5.6 ± 0.5 | 0.26 ± 0.01 |
| `unpunished` | 0.95 ± 0.02 | 3.51 ± 0.23 | 2.51 ± 0.23 | 7.4 ± 1.1 | 0.34 ± 0.02 | 5.36 ± 0.18 | 31.3 ± 5.6 | 0.96 ± 0.02 |
| `frozen` | 0.33 ± 0.01 | 5.59 ± 0.17 | 4.59 ± 0.17 | | 0.32 ± 0.01 | 5.45 ± 0.19 | | 0.29 ± 0.03 |

1. **The acts are learned: passed.** 1.00 right at the first try, five in a row from wish 2.8; frozen 0.33.
2. **Learned again when the world changes: passed.** 1.00 over the last 30 wishes.
3. **The world's no is what unlearns: passed.** Without it 0.95 before the change, 0.34 after, the first try on a
   changed effector being the old habit 0.96 of the time; a tenth of its wishes are given up after eight tries.
4. **Laws.** (a) Passed: 1.88 ± 0.07 tries a wish while nothing is known (2 if each effector were tried once; an
   effector is still tried again 0.58 times a wish), 3.51 ± 0.23 without the no. (b) Passed, on the means and their
   standard errors (not paired by seed): after the change five right in a row come at wish 5.6 ± 0.5 against 2.8 ±
   0.3 at the start, and a wish takes 2.98 ± 0.08 tries against 1.88 ± 0.07: a habit costs about one try more than
   ignorance.

The values are those of S10.4's choice of an act, not searched.
## Step 2: in the agent (`2_agent`, id S12B)

S10.4's agent (needs, a body, the order of acts learned from reward, a store nobody laid out, keys found by trying
and marked), whose acts are no longer shown: `told_hand`, `told_effect` and the latches `apt` are gone. When a channel
is chosen and its effect wished, four effectors compete (`hand = wta(urge)`, three bring go, take and use, one
nothing); the one that stands alone moves. The body feels whether the movement was the one wished (`felt_right`) or
another (`felt_other`), and the synapses from the wish to the effectors are learned from that with step 1's lines and
values. A movement that was not wished brings nothing; the act ends by its pause as an act in vain does.

Conditions: `tried` (the result); `acts shown` (the world leads the right effector at each act and nothing of the acts
is learned: S10.4's agent on this circuit); extra `led` (as `tried`, the order of acts given by the world) and
`unpunished`.

**Development** (`led`, six needs a life, tuning seeds 0 to 3). One fault: after a want to go that moved nothing the
store is asked all the same, and the act ends later than the 2.5 s the protocol waited (five needs lost of 12): the
protocol waits for the act's own end. Then 24 needs of 24 are met; the three acts are found during the first need (4
to 7 movements not wished a life, none after it); the keys of 12 stores of 12 are found in 1.92 ± 0.16 tries, none
tried again.

**Predictions and bars (written 2026-12-30 after those four short led lives, before any whole life).** Whole lives of
24 needs, 12 seeds a condition.

1. **The acts are found.** `tried`: the right effector moves in at least 0.95 of the last 40 acts, and ten in a row
   from the 15th act at the latest (mean).
2. **Nothing else is lost.** `tried`: the keys of at least 0.875 of the stores found, a key tried again under 0.1 a
   need (S10.4's bar); lives ending with the order of acts learned: at least 9 of 12, and at most two fewer than
   `acts shown`.
3. **Laws.** With four effectors of which one brings each effect, an effect takes 1.5 movements not wished if none is
   made twice: 4.5 a life; the no does not rule an effector out for good (step 1: 0.58 tried again), so between 4 and
   8 a life are expected, all in the first three needs (under 0.1 a need after them). The order of acts is not
   learned later than with the acts shown (within 2 standard errors).

**First whole lives, tuning seeds 4 to 15.** The acts' bars pass: the right effector in 1.00 of the last 40 acts, ten
in a row from act 7.75 ± 0.84; 4.92 ± 0.51 movements not wished a life, none after the third need; the order learned
at need 13.33 ± 0.69 against 12.50 ± 0.50. One bar is missed: the order of acts is learned in 8 lives of 12 (bar: 9;
`acts shown`: 7). The lives lost are the same in both conditions (seeds 8, 11, 15) and lose their stores, not their
acts: the first store is proposed as a key, up to 265 times a life. 54 needs of 288 are lost (`acts shown`: 80).

### The fault traced: two things lit where the network stands (the base's, so S10.4's too)

A probe `at` reads `current` as the library's `name` reads `shown` (taught when a token takes its place, heard by
nothing). On seed 8's timeline the showing is right in `shown` (each look names its token). When the last key takes
its place in `current`, the cells of the first store come on beside its own (22 to 40 Hz against 75) and stay; the
kind is then written onto both, and each listing of the keys calls the store.

**A check that takes 2 minutes** (`seen`, `apart`; run after the showing in every life, alone with `NEEDS_MET=0`): each
store and key is looked at again and the rates of the twelve probes of `current` are read over 250 ms. A thing stands
apart when no other thing's cells fire at over a third of its own rate. On seeds 4 to 15 it finds 4 things of 72 not
apart, in the three lives lost and in no other. `shown` holds no such pair.

One change a run, on those twelve lives (the showing and the check only; `results/s12b_showing_checks.txt`):

| change | things not apart, of 72 | lives with one | what else |
|---|---:|---:|---|
| none | 4 | 3 | the pairs: 3 and 9 each with the other (seed 8), 9 with 4, 9 with 3 |
| the token stands 150 ms later (the look comes by a relay, which outlasts it) | 3 | 2 | other lives than before (seeds 10, 11) |
| the look 100 ms shorter | 6 | 5 | 2 looks of 72 call another thing's token |
| the look 150 ms shorter | 33 | 12 | the keys' tokens are not recruited |
| excitability rule, target rate a quarter (`RATE x0.25`) | 5 | 4 | the last keys recruit nothing (9 lives) |
| excitability rule, twice as fast (`ETA x2`) | 30 | 12 | |
| `shown` onto `current` at 0.8 (`ACROSS x0.8`) | 0 | 0 | a partner at 11 to 22 Hz in 6 lives |
| shared inhibition of every area at 1.3 (`IE x1.3`) | 0 | 0 | no partner over 10 Hz; 5 looks of 72 call nothing |
| **a second pool on `current` alone, 0.3 mV (kept)** | 0 | 0 | no partner over 10 Hz; 1 look of 72 calls nothing |
| the same at 0.5 mV | 0 | 0 | none; the stores' facts asked later: 33 of 36 against 35 |

When the token stands is not the cause: moving it moves the fault to other lives. What removes it is more shared
inhibition where the network stands; on every area it weakens the recall by a look, so it is added to `current`
alone: `one_stands`, a second pool of 100 inhibitory cells driven as the library's, 0.3 mV onto the area beside the
library's 1.0. With the library's inhibition alone two assemblies can fire together there, one at 75 Hz and one at 20
to 40.

**A law of the store.** In every pair found, a thing recruited late (the last two keys, tokens 8 and 9) is joined by
one recruited early (tokens 3, 4 or 0, among the first four of ten). The excitability rule protects a cell that was
recruited and lets that protection fall at each later recruitment: the first things are the least protected when the
last ones arrive. Read from which pairs form, not from the weights. It predicts that a store shown more things loses
its first ones first.

**Whole lives with the second pool, tuning seeds 4 to 15** (24 needs a life; `results/s12b_tune_tried.txt`,
`results/s12b_tune_shown.txt`):

| measure | `tried` | `acts shown` | `tried`, before the repair |
|---|---:|---:|---:|
| needs lost, of 288 | 15 | 18 | 54 |
| stores whose key is found | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.89 ± 0.06 |
| keys tried the first time | 1.92 ± 0.12 | 1.86 ± 0.14 | 1.76 ± 0.14 |
| a key tried again | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 |
| lives ending with the order learned | 10 of 12 | 10 of 12 | 8 of 12 |
| ... from need | 12.00 ± 0.48 | 12.91 ± 0.69 | 13.33 ± 0.69 |
| last six needs met | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.87 ± 0.07 |
| things standing apart after the showing | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.94 ± 0.03 |
| right effector, last 40 acts | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 |
| ten right in a row from act | 7.67 ± 0.67 | (led) | 7.75 ± 0.84 |
| movements not wished, a life | 4.50 ± 0.42 | 0.67 ± 0.26 | 4.92 ± 0.51 |
| ... a need, after the third | 0.00 ± 0.00 | 0.03 ± 0.01 | 0.00 |

The three bars pass. The needs still lost are among the first two of a life (the order of acts is not learned yet and
the need's time runs out); every later need is met in the twelve lives.

**Report: plan (written 2026-12-30 before the run).** Seeds 260 to 271, of the second set of report seeds, opened for
it (`S12_SEEDS=report:260:272`); 24 needs a life. Conditions `tried`, `acts shown` and the lesion of the repair,
`one pool` (as `tried`, the second pool weighing nothing). Bars 1 to 3 unchanged, and:

4. **The second pool keeps things apart.** `tried`: at most 1 thing of 72 not apart after the showing. `one pool`: at
   least 2 (about 4 expected, in 2 to 4 lives), every pair joining one of the last two things recruited with one of
   the first four, and fewer needs met than `tried`.

### Report (2026-12-30, seeds 260 to 271, GPU)

`results/s12b_report_tried.txt`, `results/s12b_report_shown.txt`, `results/s12b_report_onepool.txt`. Means over the 12
lives ± standard error.

| measure | `tried` | `acts shown` | `one pool` |
|---|---:|---:|---:|
| needs lost, of 288 | 25 | 39 | 20 |
| stores whose key is found | 0.97 ± 0.03 | 0.97 ± 0.03 | 1.00 ± 0.00 |
| keys tried the first time | 1.72 ± 0.10 | 1.78 ± 0.11 | 1.94 ± 0.12 |
| a key tried again, a need | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| lives ending with the order learned | 10 of 12 | 9 of 12 | 9 of 12 |
| ... from need | 12.50 ± 0.79 | 11.56 ± 0.47 | 12.60 ± 0.69 |
| last six needs met | 0.97 ± 0.03 | 0.96 ± 0.03 | 0.99 ± 0.01 |
| stores' places named after the showing, of 36 | 33 | 33 | 36 |
| things not apart after the showing, of 72 | 0 | 0 | 2 |
| right effector, last 40 acts | 1.00 ± 0.00 | 0.99 ± 0.00 (led) | 1.00 ± 0.00 |
| ten right in a row from act | 9.17 ± 1.31 | (led) | 9.25 ± 1.27 |
| movements not wished, a life | 4.58 ± 0.66 | 1.17 ± 0.34 | 4.00 ± 0.49 |
| ... a need, after the third | 0.00 ± 0.00 | 0.04 ± 0.01 | 0.00 ± 0.00 |

1. **The acts are found: passed.** The right effector moves in 1.00 of the last 40 acts, ten in a row from act 9.17 ±
   1.31 (bar: the 15th).
2. **Nothing else is lost: passed.** The keys of 0.97 of the stores are found (bar: 0.875), none tried again; the order
   of acts is learned in 10 lives of 12 (bar: 9; `acts shown`: 9).
3. **Laws: passed.** 4.58 ± 0.66 movements not wished a life (4 to 8 foretold, 4.5 if none is made twice), none after
   the third need. The order of acts is learned at need 12.50 ± 0.79, against 11.56 ± 0.47 with the acts shown: 0.94 ±
   0.92 later, within 2 standard errors.
4. **The second pool keeps things apart: passed. It makes more needs met than its lesion: missed.** With it no thing
   of 72 stands with another; without it 2 do (lives 264 and 271), and both pairs join a key recruited last (token 8 or
   9) with the first store (token 3), as the law of the store foretold; a third, weaker (15 Hz, life 262), is the same
   pair. But the lives with the pool meet 263 needs of 288 and those without it 268: 0.42 ± 1.14 fewer a life, paired
   by seed.

**What the second pool costs.** With it a store's place is not named after the showing for 3 stores of 36 (lives 260,
268, 271), for none without it. In lives 260 and 268 that store then stays silent when its place is asked (21 and 12
times) and 8 and 3 of its needs are lost; life 271 loses nothing by it. Without the pool, the pair of life 271 costs 6
needs (the first store's token is proposed as a key 15 times) and the pair of life 264 none. Over both sets of seeds
(tuning 4 to 15 and these): things not apart 6 of 144 without the pool and 0 of 144 with it; stores' places not named 1
of 72 without and 5 of 72 with. More shared inhibition where the network stands trades two assemblies lit together
against a place not written, as the store's floor trades false answers against silences (S09.3). The gain seen on the
tuning seeds (273 needs met against 234) was read on the lives where the fault had been found. So the second pool is
not shown to be a repair: its weight is a value that trades two things, to be searched as one (`tune`, on search and
validation seeds), unless the place's writing at the showing is made firm first.

**What `tried` loses.** Of its 25 needs, 11 are those of a store whose place was not written (lives 260 and 268), 13 are
among the first six needs of a life, before the order of acts is learned, and one is later (life 271, need 10). With the
acts shown one more life is slow (261: 12 needs lost, the order not learned at its end by the measure, keys proposed
131 times); the same seed loses one need when the agent finds its acts. Not traced.

## Not yet

- The second pool's weight searched as a value that trades two things, or the writing of a store's place made firm at
  the showing; S10.4 run again with what is kept.
- With the learned moment to choose (S11), in one agent.
- A Brian2 check.