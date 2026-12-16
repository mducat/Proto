# Experiment L121: a doubt on each supposition (`experiments/lif/15_essay/l121_doubt_graded/`)

**State (2026-12-16): reported on twelve report seeds (GPU, not checked on Brian2). Each thing the network can
suppose carries, from one question to the next, how much it is doubted: a middling doubt once it stood, less when it
stood again, more each time it is refuted; and the least doubted is supposed first. Over eleven episodes in a row
where the key that fits changes twice, the network makes the number of suppositions its levels of doubt say on 127
episodes of 132 (0.96 ± 0.02) and ends on the key that fits on 129 of 132: from the second episode it tries first the
key that stood, against the order it learned them in, and after a change it tries the old key first twice more (it
was sure of it), then no more. With no doubt kept 59 of 132 (L119's order, at every question); with a refutation not
counted 105 of 132 (a key it is sure of is tried first for ever).**

L119's network proposes its own suppositions, in the order it learned the things of a kind, and starts afresh at
each question: what stood the last time is not tried first, what was refuted is tried again as if nothing had been
seen. Mathias's proposal (2026-12-16): a middling doubt when a supposition has stood once, less doubt when it stands
again, and the reverse when it fails. Here that doubt is a level each token holds, the network's own stages move it,
and the order of the suppositions follows it. The doubt is a state of the circuit that orders what it does next: a
functional marker (essay §9.3), not L114's doubt, which is a token linked to what it is about and can be said.

## What is added (`circuit.net`, L119's lines copied and one part)

- **Four levels of doubt a token.** Three latches (`sure`, `fair`, `doubted`), and `plain` when none holds (nothing
  is known of it as a supposition). They are cleared by nothing a question does.
- **A step noted when the loop's end is judged.** When the supposition tried stands (`held_up`) or is refuted
  (`refuted`), the token tried notes the step to take, from the level it has: one down in doubt if it stood (doubted
  to plain, plain to fair, fair to sure), one up if it was refuted (sure to fair, fair to plain, plain to doubted).
  The note is a latch of its own (`up_fair`, `down_plain`, ...), and the level does not move yet: a level that moved
  during the judgement would be read again by it and step twice.
- **The step taken when the next question is announced.** While `new_question` is told, a token with a note lets
  go of its level; after it (`stepping`, until the question's loop runs), the note sets the new level, and is let go
  once that level holds.
- **The least doubted first.** Among the tokens listed and not refuted in this question (L119's `eligible`), the
  one supposed is a `sure` one if any, else a `fair` one, else a `plain` one, else a `doubted` one; among equals,
  the first learned (L119's line, on `best` instead of `eligible`).

## The trials (`circuit.protocol`)

L119's world (L80's facts and a third door no key is known to open) and L119's episode: the owner of the key that
opens door 3 is in view, door 3 is shown, "who owns what opens it" told once, the loop started; the network ends on
`stands`. Eleven episodes follow one another: the second key learned fits three times (K K K), then the first four
times (P P P P), then the second again four times (K K K K). Between two episodes the protocol announces a new
question and tells nothing of what was tried. What the levels say, were every step taken:

| episode | 1 K | 2 K | 3 K | 4 P | 5 P | 6 P | 7 P | 8 K | 9 K | 10 K | 11 K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| suppositions, whole | 2 | 1 | 1 | 2 | 2 | 1 | 1 | 2 | 2 | 1 | 1 |
| no doubt kept (the order learned) | 2 | 2 | 2 | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 2 |
| refuted not counted | 2 | 1 | 1 | 2 | 2 | 1 | 1 | 2 | 2 | 2 | 2 |

`made` is the share of episodes with the number of the first line; `level` reads each key's level after each
episode (16 reads a seed) against the level the steps give. Three believed questions before and after.

## Report (twelve report seeds 100 to 111, GPU; `results/l121_doubt_graded_gpu.txt`)

| | whole | no doubt kept | refuted not counted |
|---|---|---|---|
| episodes ending on `stands` | 0.98 ± 0.01 (129 of 132) | 0.97 ± 0.01 | 0.98 ± 0.01 |
| on the key that fits (`held`) | 0.98 ± 0.01 | 0.97 ± 0.01 | 0.98 ± 0.01 |
| suppositions as the levels say (`made`) | 0.96 ± 0.02 (127 of 132) | 0.45 ± 0.01 (59) | 0.80 ± 0.01 (105) |
| suppositions, the first episode | 2.00 ± 0.00 | 2.00 ± 0.00 | 2.00 ± 0.00 |
| the two episodes after a first success (1) | 1.00 ± 0.00 | 2.00 ± 0.00 | 1.00 ± 0.00 |
| the two after a change (2) | 1.92 ± 0.06 | 1.46 ± 0.05 | 1.92 ± 0.06 |
| the two after those (1) | 1.06 ± 0.03 | 1.52 ± 0.02 | 1.48 ± 0.02 |
| levels read as the steps give (`level`) | 0.94 ± 0.03 | 0.19 ± 0.00 | 0.50 ± 0.00 |
| a key that stood from nothing known: fair | 0.92 ± 0.04 | 0.00 | 0.33 ± 0.00 |
| a fair key that stood again: sure | 0.92 ± 0.04 | 0.00 | 1.00 ± 0.00 |
| believed questions, before and after | 1.00, 1.00 | 1.00, 1.00 | 1.00, 1.00 |
| an episode's time, one supposition (s) | 6.74 ± 0.01 | 6.78 ± 0.01 | 6.78 ± 0.01 |
| two suppositions (s) | 9.07 ± 0.04 | 9.10 ± 0.05 | 9.05 ± 0.01 |

`made`, whole against no doubt kept: +0.52 ± 0.02 on 12 seeds (paired, p = 4e-11); against refuted not counted:
+0.17 ± 0.02 (p = 3e-5). The run stopped at twelve seeds of forty, both contrasts established.

## First runs (eight tuning seeds 0 to 7, GPU; not a report)

The whole circuit: 88 episodes of 88 with the suppositions the levels say, every level read as the steps give (128
of 128), one supposition 6.77 ± 0.01 s, two 9.19 ± 0.08 s. The circuit ran as written on its first seeds; no value
was set on them (the latches and gates have the values of L119's).

## Predictions

- **What stood is tried first, and saves a supposition.** From the second episode the key that stood is supposed
  first, though it was learned second: one supposition instead of two, 6.7 s instead of 9.1 s (2.3 s, the time of
  a supposition, L119).
- **Perseveration grows with the successes before a change, one episode a level.** After three successes (sure) the
  old key is tried first in the two episodes that follow a change, and no more: one refutation makes it fair, a
  second plain, and the new key, which stood meanwhile, passes it. After one success (fair) the levels give one
  such episode. The circuit with a refutation not counted never lets go (2 suppositions an episode for as long as
  the second key learned fits: 1.48 against 1.06 in the two episodes after those of the change).
- **A doubt is a count with a ceiling.** Beyond two successes nothing is added (`sure` stays `sure`): ten successes
  are let go as fast as two. A circuit with more levels would persevere longer; the number of levels is the
  longest perseveration.
- **Equal doubts fall back on the order learned.** After episode 8 the two keys are at the same level (fair) and in episode 9 the
  first learned is tried: the second error after the second change is that order's, not a memory's.

## What was traced

The five episodes lost by the whole circuit are three losses and their two consequences. On seeds 103 (episode 8)
and 105 (episode 5) the first loop ends with nothing listed and the network is at a loss with no supposition made:
L119's loss (the read of "a door is opened by a key", seed 103 there too), in the library, not traced further.
No step is then noted, and a later episode (10, 6) makes a supposition more than the protocol's count says, which
the levels the network holds do say. On seed 101 (episode 7) both keys are refuted, the one that fits too. The two
controls lose three or four episodes too (`end`): the losses are the base's, not the doubt's.

## Limits

- The levels are four, wired; a doubt is not a quantity. The steps are of one level whatever the surprise.
- The doubt is on the token as a thing to suppose, whatever the question: a key doubted as what opens door 3 is
  doubted as what opens any door. A doubt on a supposition (this key for this door) needs a place of its own (a
  token of the supposition, as L114's doubt is linked to what it is about).
- The step is taken when the protocol announces the next question (`new_question`); the question, the outcome in
  view and the first start are the protocol's, as in L119.
- Two candidates. With more, a `sure` one that is refuted is passed only by one that stood: the others wait behind
  it, in the order learned.
- A supposition that stands, however sure, is still not written as a belief.
- L119's lines are copied a second time (`docs/tech_debt.md`).
- Not checked on Brian2.
