# Experiment L113: confidence read from the workspace's competition (`experiments/lif/15_essay/l113_confidence/`)

**State (2026-12-16): a short report on the first twelve report seeds, both conditions (GPU,
`results/l113_confidence_gpu.txt`, rows in `results/l113_confidence_gpu.json`); not checked on Brian2.** Before it,
eight tuning seeds, which gave the same picture.

L110 measured the workspace of the network that reasons: one token chosen, among those the object held matches, by a
competition. When two objects are shown together the stronger's token is chosen, less often as the other gets
closer, and at equal strength a third token is chosen about half the time. The question then asked is answered from
whatever token was chosen, right or not, and nothing in the network tells the two cases apart. This experiment adds
what does: a monitor of the competition itself, which reads no content. From it the network holds a doubt, declines
a question when it may, and the world can answer a question declined by showing the scene again. Metacognition is
taken here in its operational sense, the one of the animal studies: a signal about the network's own choice that
predicts whether the answer will be right, and that the network uses (Kiani and Shadlen 2009 for the wager; Kepecs
et al. 2008; Botvinick et al. 2001 for a monitor of conflict; cited from memory, not read again). A functional
marker (essay §9.3): nothing here says the network knows that it doubts.

## What is added (`circuit.net`, eleven lines on `lib/held_question_synaptic`; 174,380 neurons, 860 of them new)

- `contested[k]`: token k chosen while another token is chosen too; `clash`, an OR of them. In a choice that
  settles at once it stays silent; while two tokens are chosen together it fires at 100 to 350 Hz.
- `lasting`: `clash` through slow synapses (lib/tour_walk's timers), so that a clash of a few tens of ms, which most
  choices that end well go through, does not count. `doubt`, a latch it sets, cleared with the object (`clear_x`).
  Set about 250 to 350 ms after the objects' onset, while they are still shown.
- `offer`, an input: the question may be declined. `declined`, a latch set by `offer` while `doubt` holds, holds
  `run` off: the question told is not started. Nothing else changes: with no offer the question runs as in L110.

The monitor sees neither which objects were shown nor which token is right: only that the choice was contested, and
for how long. One value was chosen (`CRITERION`, 0.10, the first tried, on the bench): how long a clash must last.

## The world and the trials (`circuit.protocol`)

L80's world and facts (eleven tokens), then 108 trials a seed, mixed in an order of the seed's. A trial: two objects
shown together for 300 ms as the object a question of one relation starts from (two keys, or two doors, each with
its own answer), the first at 25 mV and the second at 16 to 25 mV, or the first alone; 2 s after their onset the
question is told and started. Right: the first's answer. Nine levels, four pairs, three modes:

- **forced**: the question has to be answered.
- **offered**: `offer` is on for 200 ms before the question; the opt-out of the animal studies.
- **look**: as offered, and the world answers a question declined by showing the two objects again, up to four
  looks, the last with no offer.

Read at the first look: the rate of `clash` over the 2 s of the choice, `doubt`, the token chosen; then `declined`,
the answer, the looks taken.

What the protocol does: it shows, clears the workspace before every trial and every look, tells the question, and
offers. What the network does: holds or not a doubt from its own choice, and declines.

## Control

- `no monitor`: `doubt` is never written (the lesion of what is added). `clash` still fires and is still read.

## Report (twelve report seeds, 100 to 111, GPU)

Means over seeds ± standard error; 48 trials a level and a mode, 1,296 a condition.

| second object at (first at 25 mV) | alone | 16 mV | 18 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|
| forced: right | 0.96 ± 0.03 | 0.94 ± 0.04 | 0.92 ± 0.04 | 0.75 ± 0.06 | 0.67 ± 0.05 | 0.54 ± 0.06 | 0.40 ± 0.05 | 0.35 ± 0.06 | 0.21 ± 0.06 |
| `clash` over the choice (Hz) | 0.0 | 0.0 | 5 ± 3 | 12 ± 3 | 26 ± 5 | 61 ± 17 | 53 ± 9 | 77 ± 22 | 80 ± 19 |
| doubt held | 0.00 | 0.00 | 0.04 ± 0.03 | 0.19 ± 0.06 | 0.52 ± 0.07 | 0.75 ± 0.08 | 0.81 ± 0.05 | 0.75 ± 0.07 | 0.85 ± 0.05 |
| offered: declined | 0.00 | 0.02 ± 0.02 | 0.04 ± 0.03 | 0.19 ± 0.04 | 0.48 ± 0.08 | 0.65 ± 0.10 | 0.71 ± 0.08 | 0.90 ± 0.04 | 0.90 ± 0.06 |
| offered: right, of those answered (pooled) | 0.96 (46 of 48) | 0.96 (45 of 47) | 0.91 (42 of 46) | 0.90 (35 of 39) | 0.84 (21 of 25) | 0.76 (13 of 17) | 0.36 (5 of 14) | 0.20 (1 of 5) | 0.20 (1 of 5) |
| the same less forced, seed by seed | | | 0.00 ± 0.06 | +0.14 ± 0.04 | +0.23 ± 0.06 | +0.29 ± 0.08 (8 seeds) | -0.06 ± 0.13 (7) | -0.10 ± 0.10 (5) | |
| look: right | 0.96 ± 0.04 | 0.98 ± 0.02 | 0.94 ± 0.03 | 0.81 ± 0.04 | 0.77 ± 0.05 | 0.60 ± 0.06 | 0.44 ± 0.04 | 0.29 ± 0.05 | 0.21 ± 0.05 |
| look: looks taken | 1.00 | 1.00 | 1.10 ± 0.07 | 1.69 ± 0.18 | 1.85 ± 0.15 | 2.88 ± 0.24 | 3.00 ± 0.23 | 3.31 ± 0.26 | 3.40 ± 0.20 |
| `no monitor`: forced right / offered right | 0.94 / 0.92 | 0.90 / 0.92 | 0.85 / 0.90 | 0.83 / 0.77 | 0.62 / 0.65 | 0.52 / 0.54 | 0.42 / 0.42 | 0.35 / 0.33 | 0.23 / 0.29 |

**The monitor says which answers will be right.** Forced questions are right on 0.82 ± 0.04 of the trials with no
doubt held (244) and 0.40 ± 0.04 of those with it (188). By the rate of `clash` over the choice:

| `clash` over the choice | under 1 Hz | 1 to 15 | 15 to 45 | over 45 |
|---|---|---|---|---|
| forced trials a seed | 15.8 ± 1.1 | 4.2 ± 0.5 | 7.6 ± 1.0 | 8.5 ± 1.2 |
| right | 0.92 ± 0.03 | 0.60 ± 0.09 | 0.43 ± 0.07 | 0.37 ± 0.07 |

The chance that a trial answered right had less clash than one answered wrong is 0.80 ± 0.02 over all levels. Most
of it is between levels: over 20 to 24 mV alone it is 0.64 ± 0.04, and level by level (pooled) 0.98 at 18 mV, 0.73
at 20, 0.66 at 21, 0.57 at 22, then a half. The monitor adds to what the strengths say where one object clearly
leads, and nothing where the two are within 2 mV.

**The wager.** Offered the choice, the network declines 0.43 ± 0.03 of the questions (186 of 432): none of the
single objects, 0.19 at 20 mV, 0.90 at equal strength. What it then answers is right more often than what it is made
to answer at the same strengths, by 0.14 ± 0.04 at 20 mV, 0.23 ± 0.06 at 21 and 0.29 ± 0.08 at 22 (0.22 ± 0.04 with
the three levels averaged, seed by seed); at 23 and 24 mV the few questions answered are no better (5 of 14, 1 of
5). Wrong answers given: 21 of the 432 offered trials against 109 of the 432 forced (0.05 ± 0.02 against 0.25 ±
0.04). With the sure option worth half a right answer, the offered trials earn 0.70 ± 0.02 a trial against 0.64 ±
0.03 forced. No question declined was started, and `doubt` and `declined` agree on every offered trial.

**Without the monitor** nothing is declined (0 of 432), the offered questions are right as the forced (0.64 ± 0.04
against 0.63 ± 0.04; at 20 to 22 mV the difference is -0.01 ± 0.03), and the wrong answers given are as many
offered as forced (128 and 132 of 432). The forced answers are those of the whole circuit (0.63 ± 0.04 against
0.64 ± 0.03), and `clash`, which is not cut, says as much of them (0.82 ± 0.03): the lesion removes the use of the
signal, not the signal nor the choice.

**Looking again costs time that grows with the difficulty, and brings little.** The looks taken go from 1.00 for
one object to 1.7 at 20 mV, 2.9 at 22 and 3.4 at equal strength (four at most). The answers are right on 0.67 ±
0.03 against 0.64 ± 0.03 forced (+0.03 ± 0.02; over 20 to 24 mV +0.04 ± 0.03): not established. Each look is a new
run of the same race between the same two objects: a question answered at a second or third look is right 0.58 of
the time (48 trials), and a third of the trials reach the fourth look, which is forced (right 0.33 of 141).

## First runs (tuning seeds 0 to 7, GPU; not a report)

The same picture: forced right 0.88 ± 0.04 with no doubt held against 0.45 ± 0.06 with it; 0.38 ± 0.02 of the
offered questions declined; over 20 to 24 mV the answered ones right on 0.86 ± 0.05 against 0.69 ± 0.05 forced;
looks from 1.0 to 3.4 for +0.03 ± 0.03; nothing declined with the monitor cut (seeds 0 and 1). On the bench before
it (`experiments/bench/workspace_margin`, the competition alone, four seeds on Brian2, 96 trials): the time two
tokens are chosen at once says which trials end on the first's token (area 0.87); the number of tokens matched,
their summed rate and the inhibition of the winner-take-all say little once the level is known.

## Predictions

- **Confidence is read from the time a choice takes to become one.** A choice that was contested for 250 ms or more
  is right four times in ten, one that was not eight times in ten. The signal is graded (0.92 to 0.37 right over
  four bins of its rate).
- **A network that may decline answers right more often than one that must answer, at the same strengths** (the
  signature of the wager in monkeys): +0.14 to +0.29 where the second object is 3 to 5 mV under the first. It
  declines the more the closer the two objects (0.02 to 0.90), and gives five times fewer wrong answers.
- **The gain vanishes where the two objects are within 2 mV**: there the monitor is on nearly every time and the few
  choices it lets through are not better. A circuit whose confidence is the contest's length cannot tell a contest
  won by the right token from one won by the other.
- **The time to answer grows with the difficulty when the scene can be looked at again** (1 to 3.4 looks), with
  little gain when each look brings the same scene.
- **A lesion of the monitor leaves the answers and the signal as they were and removes only the declining**: the
  choice, the signal about the choice and its use are three parts, and the third can be cut alone.

## What was traced

- In the first runs every trial after a declined question was read at the wrong times: `declined`, set at the
  offer, ended the wait on the question a second before that wait began, and the schedule's clock went back (the
  wait looked back to the end of the wait before, as a walk's loop of moves does; `docs/tech_debt.md`). The language
  gets `wait until ... within ... from now`, which looks at nothing earlier.
- Forced questions with no answer (48 of 432 on the report seeds, 32 of them with a doubt held): L110's "no answer"
  at close strengths, not traced further.
- The report's file ends on triage lines that are not to be read: the protocol declares no question (the triage
  comes in with `lib/map`'s protocol and counts each read as one).

## Limits

- Twelve report seeds, GPU, run beside another report on the same card; no Brian2.
- The doubt is of one kind: two tokens chosen at once. An object too weak to get in gives no answer already (L110),
  and a wrong token chosen without a contest gives no doubt: of the forced trials with no doubt held, 0.11 give an
  answer that is not the first's (0.01 the second's) and 0.07 none.
- At equal strength there is no right answer; "right" is then the first of the pair by the protocol's naming.
- Within a level the signal says little from 22 mV on (0.57, then a half), and the wager gains nothing at 23 and
  24 mV: most of what the monitor knows, the strengths would say too. What it adds is at 18 to 22 mV.
- Two values of confidence are used by the network (doubt or not); the graded rate of `clash` is read by the
  protocol only. A wager sized by the confidence was not tried.
- The protocol offers, clears the workspace and shows again; the network decides only whether it declines. What is
  declined is one question of one relation; a walk or a puzzle that turns back on a doubt was not tried.
- `CRITERION` was not searched: the first value tried on the bench was kept.
- L110's line (`timer_ask until writing_now`) is copied in (`docs/tech_debt.md`).
