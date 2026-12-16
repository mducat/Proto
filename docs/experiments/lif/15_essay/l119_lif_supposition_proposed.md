# Experiment L119: a supposition proposed by the network (`experiments/lif/15_essay/l119_supposition_proposed/`)

**State (2026-12-16): reported on twelve report seeds (GPU, not checked on Brian2). Told a question once with what is
seen in view, the network proposes its own suppositions: it lists the keys it knows, supposes them in the order it
learned them, drops and marks those whose consequence is not what it sees, and ends by itself on the one that stands
or on none left. 35 episodes of 36 end as they should with the number of suppositions the place of the key that fits
says (1, 2, 2); "what opens door 3" is then right on 35 of 36 (L117, the suppositions proposed by the protocol: 35 of
36); what is believed is as it was (60 questions of 60). With no list 12 of 36 (nothing is supposed); with the tried
forgotten 12 of 36 (the first key is supposed again and again, 5.5 times in 16 s).**

L117's network tests a supposition and gives it up when its consequence is not what is seen, but every supposition
is handed to it: the protocol tells `suppose`, shows a key and door 3 as the door it opens, asks the question again,
shows the owner seen and tells when to judge, key after key. Here the question is told once, with the owner in view,
and the loop started; nothing more is told. The network lists the keys it knows, supposes the first, asks its own
question again, compares, drops what is refuted, remembers that it tried it, and takes the next, until a supposition
stands or none is left. What the protocol did in L117 between two suppositions (about ten pulses) is now a chain of
five latches in the network. A functional marker (essay §9.3).

## What is added (`circuit.net`, L116's and L117's lines copied and seven parts; 225,600 neurons)

- **The things of a kind.** A kind holds no link to its individuals (L69: three links fill a store). Instead, each
  token has a small population (`member`) with synapses from the units of an identity, written (`<~`) while the
  token stores that it `is a` kind: the kind's identity then fires the tokens said to be of it, all at once, however
  many. A unit shared with another identity does not (five units against one; the weight, 0.5 mV, is the one value
  set here).
- **Listed.** When the first word's step of a question is taken, the tokens that answer the token it ended on are
  latched (`listed`): "what opens door 3" ends on the kind `key` (door 3 is a door, a door is opened by a key), and
  the two keys are listed.
- **Judged without being told.** L117's comparison (the token the loop is on, read back as a thing, against the
  thing in view), read when the loop has ended (`dead`, through two relays) instead of when `check` is told.
- **Refuted: dropped, marked, cleared.** `revising` gives L116's `drop`, marks the token tried as `ruled_out`, and
  drives the inputs the protocol pulses before a question (`again`, `clear_x`, `clear_answer`, `clear_q`), until the
  loop, the slots and the supposition are seen cleared.
- **The next taken.** `proposing` takes the first token listed and not ruled out (`trying`), or latches `at_a_loss`
  when none is left.
- **The supposed link written by the network.** `posing` sets `supposing`; the token the question started from
  (`subject`) fires its port and the identity of the token tried, permuted by the question's first word, appears on
  L116's supposed layer: door 3 `opened by` this key, written as a conclusion is (L72), on the layers a drop clears.
- **The question asked again.** `relaunching` puts the subject back as the current token, fills the slots from
  their echo (L118's) and fires the `start` input, until the loop runs.

The stages are latches, each set by the one before once its work is seen done (the loop cleared, a token taken, the
loop running) and cleared by the stage after the next or by a relay that only a full rate fires. One duration is a
timer: how long the supposed link is written (about 250 ms).

## The trials (`circuit.protocol`)

L117's world. Three episodes a seed, in an order dealt: the owner in view is the person (key A's), the keeper (key
B's) or the house (which owns no key). An episode: the loop and the question before are cleared, the owner is put in
view and stays, door 3 is shown, "opened by, belongs to" told, `start` pulsed. The protocol then waits for `stands`
or `at_a_loss` (16 s at most), counting the times `supposing` rises. Then "what opens door 3" is asked, and the
supposition is told to be dropped before the next episode. Five questions on what is believed before, and after.

What the protocol still does: it tells the question and puts the outcome in view, as a world would; it starts the
first loop; it asks the final question.

Controls: `no list` (the synapses from a kind to its things are not written: nothing to suppose) and `tried
forgotten` (a token refuted is not marked).

## Report (twelve report seeds 100 to 111, GPU; `results/l119_supposition_proposed_gpu.txt`)

Means over seeds ± standard error. Circuits `whole` 06a36ef6181d, `no list` 5ee0aab172fd, `tried forgotten`
83409b575f3e.

| | `whole` | `no list` | `tried forgotten` |
|---|---|---|---|
| before (believed facts) | 1.00 (60 of 60) | 1.00 | 1.00 |
| the episode ends on the right signal | 0.97 ± 0.03 (35 of 36) | 0.33 (12: at a loss, rightly, where neither fits) | 0.33 (12: where the first fits) |
| suppositions made, the key that fits listed first | 1.00 ± 0.00 | 0 | 1.00 ± 0.00 |
| ... second | 1.83 ± 0.17 (2 on 11 seeds, 0 on one) | 0 | 5.50 ± 0.50, never ending |
| ... neither fits | 2.00 ± 0.00 | 0 | 6.00 ± 0.00, never ending |
| the token held at the end is the key that fits | 0.96 ± 0.04 (23 of 24) | 0 of 24 | 12 of 24 |
| "what opens door 3" at the end | 0.97 ± 0.03 (35 of 36) | 0.33 (12) | 0.33 (12) |
| ... the key that fits listed first | 12 of 12 | 0 of 12 | 12 of 12 |
| ... second | 11 of 12 | 0 of 12 | 0 of 12 |
| ... neither fits (a key, by its kind) | 12 of 12 | 12 of 12 | 0 of 12 |
| after (believed facts) | 1.00 (60 of 60) | 1.00 | 1.00 |
| s, the key that fits first | 6.79 ± 0.02 | 4.69 ± 0.03 (at a loss) | 6.80 ± 0.04 |
| s, second | 8.57 ± 0.43 (9.01 ± 0.03 on the eleven that end right; 3.8 on seed 103) | 4.68 ± 0.03 | not ended at 16 s |
| s, neither | 9.20 ± 0.03 | 4.69 ± 0.03 | not ended at 16 s |

In `no list` the first loop ends on what the facts give (a key, by its kind, through a door), which is not the owner
seen; nothing answers the kind, and the network is at a loss at once: right only where no key fits. In `tried
forgotten` the key refuted is taken again: the series never reaches the second key.

The loss of `whole` (seed 103, the keeper seen): the first loop goes from door 3 to the kind `door` and does not read
that a door is opened by a key; it climbs to `thing` and ends there, nothing is listed and the network is at a loss
with no supposition made. The question asked afterwards fails on the same link. Located, not traced (the library's
read).

## First runs (eight tuning seeds 0 to 7, GPU; not a report)

`whole`: 24 episodes of 24 end on the right signal with the right number of suppositions (1, 2, 2), the token held
is the key that fits on 16 of 16, "what opens door 3" right on 24 of 24, believed facts 40 of 40 before and after;
6.84 ± 0.05 s where the first key listed fits, 9.09 ± 0.03 where the second does, 9.21 ± 0.03 where neither. Before
the last two fixes below, on three seeds: `no list` right only where neither fits (3 of 9), `tried forgotten` right
only where the first fits.

## Predictions

- **Elimination is serial, in the order the things were learned, and its time is the place of what fits.** The
  first loop takes 4.4 s (the question told, the climb, the end on nothing); each supposition adds 2.1 to 2.3 s
  (written, the question asked again, judged): 6.79 ± 0.02 s where the first key learned fits, 9.01 ± 0.03 where the second does.
  Finding that none fits takes as long as finding the last (9.20 ± 0.03 s).
- **The network's own pace is three times the protocol's.** L117's suppositions, shown and asked by the protocol,
  take 7.6 s each; the same step made by the network takes 2.1 to 2.3 s: nothing is shown again, the link is written from
  inside and the words come back from their echo.
- **Without the memory of what was refuted, perseveration.** With the mark cut the first key is supposed, refuted,
  dropped and supposed again, 5.5 times in 16 s, at the same pace; the test, the drop and the list are intact. What
  is lost is only what comes after the first failure (12 of 12 where the first key fits, 0 of 24 elsewhere).
- **Nothing to suppose is known at once.** With no list the network is at a loss after one loop (4.7 s), and its
  answer is the one its facts give (a key): what the list adds is the individuals, not the inference by kind.
- **A first loop that does not reach the kind proposes nothing.** The list is taken where the question's first step
  ends: a link not read on the way (seed 103) leaves it empty, and the network gives up rather than suppose
  something else. As in L117, errors of reading become errors of omission, not wrong beliefs (no supposition that
  did not fit was kept, 0 of 35).
- **A test costs nothing believed.** 60 questions of 60 on believed facts after three episodes a seed and 58
  suppositions in all, 35 of them refuted.

## What was traced

- **A latch cleared for 100 ms comes back.** Cleared by a signal that lasts 100 to 250 ms, a latch fired again by
  its own slow excitation (the token tried, seed 0: two keys supposed at once; a latch that delayed the judgement:
  judged twice). The library's registers did the same under a clear of 100 ms. Here a latch is held off for good
  (`trying until ruled_out`), or cleared by every later stage, or replaced by relays.
- **A stage cleared by the next does not hand over.** At the next latch's first spikes the one before stopped
  feeding it, and it fired at 50 Hz for 200 ms and died (seed 3). Cleared by the stage after the next, or by a relay
  that only the next one's full rate fires.
- **A timer on a latch is all or none.** A slow relay fed by a latch (55 to 460 Hz as it sets) fired at once or
  never. Fed at the tonic input's rate through a conjunction it gives 250 ms at 0.8 mV, 3.8 s at 0.4 and nothing at
  0.2: one duration is kept on it, the rest goes by what is seen done.
- **A relation given up was still asked.** A step given up by its timer was asked for 100 to 150 ms more as its
  latch faded, while the next was asked; the first's address vetoed the second's (door 3: `opened by`, nothing,
  then `is a`). `ask[r] until tried[r]`.
- **The ask's timer gave up a step just before its read, on some seeds.** After a relation that reaches nothing the
  timer was still firing when the next was asked: door 3's `is a` was marked tried as its read came (80 Hz for
  100 ms), and the loop ended on nothing: 5 episodes of 24 on the first eight seeds; a timer 20 % slower never
  fired on two other seeds. With `WIRING = "even"` (L83's: every neuron of a target the same number of synapses),
  24 of 24. The library's walk has this margin wherever a relation that fails is followed by a climb
  (`docs/tech_debt.md`).

## Limits

- The network proposes the individuals of one kind, the one the question's first step ends on, as the link of the
  question's first word from its subject. It does not choose which link of a chain to suppose, nor suppose a thing
  in sight, a kind, or two links at once.
- The order is the order learned (the first token listed). Nothing weighs the candidates: not a doubt noted on one
  (L114), not how often it was right, not what it shares with the thing seen. Two keys: the series is two long; a
  list of three or more is built the same way and was not run.
- The protocol still tells the question, puts the outcome in view (and it stays in view), starts the first loop and
  asks the final question. A question the network asks itself, or an outcome it goes and looks for, is not here.
- A supposition that stands is still a supposition: nothing writes it as a belief (L117's limit).
- One duration is a timer (the writing of the supposed link), and a latch's rate cannot feed one; the stages hold by
  the order of their clears, set by hand.
- This circuit is wired evenly (`WIRING = "even"`), L116 to L118 are not: their numbers are not comparable seed by
  seed, and the walk's margin found here (a step given up as its read comes) is theirs too.
- The logic simulator (`--lite`) runs the stages but not the list: a kind's identity fires there every token that
  shares a unit with it.
- L116's and L117's lines are copied in (`docs/tech_debt.md`). Not checked on Brian2.
