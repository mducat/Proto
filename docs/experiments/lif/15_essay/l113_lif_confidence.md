# Experiment L113: confidence read from the workspace's competition (`experiments/lif/15_essay/l113_confidence/`)

**State (2026-12-16): run on eight tuning seeds (GPU), the main condition, and its lesion on two; no report yet; not
checked on Brian2.**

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

## First runs (tuning seeds 0 to 7, GPU, 864 trials; `results/scratch`, not a report)

Means over seeds ± standard error; 32 trials a level and a mode.

| second object at (first at 25 mV) | alone | 16 mV | 18 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|
| forced: right | 0.97 ± 0.03 | 0.94 ± 0.04 | 0.91 ± 0.07 | 0.91 ± 0.05 | 0.84 ± 0.07 | 0.69 ± 0.08 | 0.50 ± 0.07 | 0.50 ± 0.09 | 0.38 ± 0.07 |
| `clash` over the choice (Hz) | 0.0 | 0.0 | 0.1 | 9 ± 7 | 22 ± 11 | 43 ± 11 | 47 ± 10 | 53 ± 13 | 75 ± 20 |
| doubt held | 0.00 | 0.00 | 0.00 | 0.09 ± 0.07 | 0.25 ± 0.07 | 0.44 ± 0.06 | 0.72 ± 0.06 | 0.84 ± 0.08 | 0.84 ± 0.10 |
| offered: declined | 0.00 | 0.00 | 0.00 | 0.12 ± 0.08 | 0.31 ± 0.06 | 0.59 ± 0.12 | 0.72 ± 0.03 | 0.81 ± 0.10 | 0.88 ± 0.07 |
| offered: right, of those answered | 1.00 ± 0.00 | 0.94 ± 0.04 | 0.91 ± 0.05 | 0.97 ± 0.03 | 0.90 ± 0.07 | 0.72 ± 0.16 | 0.75 ± 0.16 | 0.61 ± 0.20 | 0.00 (4 answered) |
| look: right | 0.94 ± 0.04 | 0.91 ± 0.07 | 1.00 ± 0.00 | 0.94 ± 0.04 | 0.84 ± 0.07 | 0.78 ± 0.09 | 0.59 ± 0.07 | 0.44 ± 0.09 | 0.34 ± 0.07 |
| look: looks taken | 1.00 | 1.00 | 1.00 | 1.03 ± 0.03 | 1.84 ± 0.17 | 2.38 ± 0.14 | 2.78 ± 0.38 | 3.19 ± 0.20 | 3.44 ± 0.30 |

- **The monitor says which answers will be right.** Forced questions are right on 0.88 ± 0.04 of the trials with no
  doubt held and 0.45 ± 0.06 of those with it. By the rate of `clash` over the choice: 0.92 ± 0.04 right under 1 Hz
  (18 trials a seed), 0.79 ± 0.08 from 1 to 15 Hz, 0.57 ± 0.11 from 15 to 45, 0.51 ± 0.10 above. The chance that a
  trial answered right had less clash than one answered wrong is 0.82 ± 0.04 over all levels, and 0.78 ± 0.05 over
  the levels 20 to 24 mV alone.
- **The wager.** Offered the choice, the network declines 0.38 ± 0.02 of the questions, none up to 18 mV and 0.88
  at equal strength, and what it answers is right more often than what it is made to answer: over 20 to 24 mV,
  0.86 ± 0.05 against 0.69 ± 0.05 forced, +0.17 ± 0.05 seed by seed (over all levels 0.89 ± 0.04 against 0.74 ±
  0.04). Wrong answers given: 0.04 ± 0.02 of the offered trials against 0.18 ± 0.03 of the forced. No question
  declined was started.
- **Without the monitor** (`no monitor`, seeds 0 and 1): no question declined, and the offered ones right as the
  forced (0.68 ± 0.02 against 0.68 ± 0.07 over 20 to 24 mV).
- **Looking again costs time that grows with the difficulty, and brings little.** The looks taken go from 1.00 up
  to 18 mV to 2.4 at 22 mV and 3.4 at equal strength (four at most). The answers are right on 0.72 ± 0.05 over 20 to
  24 mV against 0.69 ± 0.05 forced (+0.03 ± 0.03: not established). Each look is a new run of the same race between
  the same two objects, and the fourth is forced.

On the bench before it (`experiments/bench/workspace_margin`, the competition alone, four seeds on Brian2, 96
trials): the time two tokens are chosen at once says which trials end on the first's token (area 0.87); the number
of tokens matched, their summed rate and the inhibition of the winner-take-all say little once the level is known.

## To be stated as predictions once on report seeds

- **Confidence is read from the time a choice takes to become one**, not from the strength of what was shown: at a
  given pair of strengths, the trials with less clash are right more often.
- **A network that may decline answers right more often than one that must answer**, at the same strengths (the
  signature of the wager in monkeys), and declines the more the closer the two objects.
- **The time to answer grows with the difficulty when the scene can be looked at again**, with little gain when
  each look brings the same scene.
- **A lesion of the monitor leaves the answers as they were and removes only the declining**: the choice and the
  knowledge of the choice are two circuits.

## What was traced

- In the first runs every trial after a declined question was read at the wrong times: `declined`, set at the
  offer, ended the wait on the question a second before that wait began, and the schedule's clock went back (the
  wait looked back to the end of the wait before, as a walk's loop of moves does; `docs/tech_debt.md`). The language
  gets `wait until ... within ... from now`, which looks at nothing earlier.
- Forced questions with no answer (0.08 ± 0.03 of them, nearly all with a doubt held): L110's "no answer" at close
  strengths, not traced further.

## Limits

- Tuning seeds only; no Brian2.
- The doubt is of one kind: two tokens chosen at once. An object too weak to get in gives no answer already (L110),
  and a wrong token chosen without a contest gives no doubt: of the forced answers given with no doubt held, about
  one in ten is not the first's.
- At equal strength there is no right answer; "right" is then the first of the pair by the protocol's naming, and
  the monitor says nothing of it (area 0.5 on the bench).
- Two values of confidence are used by the network (doubt or not); the graded rate of `clash` is read by the
  protocol only. A wager sized by the confidence was not tried.
- The protocol offers, clears the workspace and shows again; the network decides only whether it declines. What is
  declined is one question of one relation; a walk or a puzzle that turns back on a doubt was not tried.
- `CRITERION` was not searched: the first value tried on the bench was kept.
- L110's line (`timer_ask until writing_now`) is copied in (`docs/tech_debt.md`).
