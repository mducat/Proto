# Experiment L110: the workspace in the network that reasons (`experiments/lif/15_essay/l110_workspace/`)

**State (2026-12-15): a short report on the first twelve report seeds, four conditions (GPU,
`results/l110_workspace_gpu.txt`, rows in `results/l110_workspace_gpu.json`); not checked on Brian2.** Before it,
four tuning seeds, which gave the same picture.

The essay's central object is a workspace: one content at a time, which gets in by crossing a threshold and holding
itself (C1), chosen among several by inhibition (C2). Its claims were tested on the rate model and on the first
spiking circuits (L01 to L18), never on the network that reasons (L19 on), where nothing is called a workspace. This
experiment asks them of L80's network as it is (`lib/held_question_synaptic`, 173,520 neurons): facts shown once,
questions of one to three relations followed by the network. It builds no new ability; it measures three things the
circuit already does, each with the part removed, and one line is added where a measure showed a defect.

What plays the workspace's part in this circuit:

- the object a question starts from is held as a pattern by latches (`agent`), after the input is gone;
- one token is chosen among those the pattern matches, by a winner-take-all (`chosen`);
- the chosen token's links are read on layers every token shares (`trace`, `stored`), which a token being written
  also uses: one content on them at a time.

## The world and the trials (`circuit.protocol`)

L80's world and facts (eleven tokens: two keys, two doors, their kinds, a room, a person, a house, a keeper). Then,
in one session a seed:

- **Access.** A question of one relation whose object is shown for 300 ms at 14 to 40 mV (the circuit's own drive
  is 25 mV, about 47 Hz; 16 mV is 14 Hz, 20 mV 28 Hz), or at 25 mV for 50 to 200 ms; three objects a level. Read:
  whether its token is chosen 200 ms after the object is gone, the time from the object's onset to that token being
  chosen, and whether the question is then answered right, or wrong.
- **Rivalry.** Two objects shown at once as the one the question starts from, the first at 25 mV and the second at
  25 to 16 mV; the question has another answer for each. Read: the token chosen before the question starts, and the
  answer.
- **Overlap.** A question of three relations (2.4 s), and a link between two tokens written while it runs: the
  object the link ends on shown with its relation (400 ms, the relation 300) from 0 to 2400 ms after the question's
  start, five links a session, the times shifted by the seed. Read: whether the question is right, when it ends, and
  whether the link, asked afterwards, was written.

## What is added (`circuit.net`)

One line. A token is not read while another writes (the layers are shared; L80), and the walk's ask gives a relation
up when nothing is reached in about 200 ms (`timer_ask`, lib/tour_walk). So a link shown during an ask was read as no
link: the question climbed by `is a`, ended early or on another token. `timer_ask until writing_now` holds the ask's
timer off while a token writes: the question waits.

## Controls

- `no hold`: the latches of `agent` do not hold themselves (C1's lesion: what sustains the content).
- `no rivalry`: the winner-take-all's inhibition is cut, every token that matches is chosen (C2's lesion).
- `no wait`: the line added is cut, which is L80's circuit as it was.

## Report (twelve report seeds, GPU)

Means over seeds, ± standard error. 36 questions a level for access (three objects a seed), 48 trials a pair for
rivalry, 60 questions with a link written during them.

**Access: whole or not at all, and slower near the threshold.**

| object shown for 300 ms at | 14 mV | 16 | 17 | 18 | 19 | 20 | 22 | 25 | 32 | 40 |
|---|---|---|---|---|---|---|---|---|---|---|
| answered right | 0.00 ± 0.00 | 0.06 ± 0.04 | 0.64 ± 0.10 | 0.94 ± 0.04 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| answered wrong | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.03 ± 0.03 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| token chosen after (ms) | never | 380 ± 80 (2 seeds) | 414 ± 23 | 290 ± 15 | 202 ± 10 | 156 ± 7 | 97 ± 2 | 76 ± 1 | 60 ± 0 | 52 ± 1 |
| `no hold`: answered right | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.06 ± 0.04 |
| `no rivalry`: right / wrong | 0.00 / 0.00 | 0.08 / 0.00 | 0.47 / 0.08 | 0.69 / 0.14 | 0.58 / 0.22 | 0.47 / 0.31 | 0.39 / 0.39 | 0.22 / 0.50 | 0.00 / 0.42 | 0.00 / 0.31 |

Between 16 and 18 mV the share of questions answered goes from 0.06 to 0.94; below, nothing is held and nothing is
answered. One question of 360 is answered by another token (at 17 mV). Shown at 25 mV for 50 ms an object gets in
0.89 ± 0.05 of the time (wrong 0.03 ± 0.03), for 100 ms or more always. At 17 mV the token is chosen about 100 ms
after the object is gone (300 ms): what was shown is held by the latches and goes on spreading.

With `no hold` the token is still chosen while the object is shown (after 85 ± 1 ms at 25 mV, 201 ± 19 at 22) but
nothing outlasts the object and no question is answered (2 of 36 at 40 mV, where the input alone lasts long enough).
With `no rivalry` the questions answered right fall as the object gets stronger (0.69 ± 0.06 at 18 mV, 0.22 ± 0.06
at 25, none at 32) and the wrong ones rise to a half: the tokens that share two units with the object are read too,
the more the stronger the pattern. (Standard errors of that row: 0.04 to 0.10.)

**Rivalry: the stronger wins; at equal strength, often neither.**

| second object at (first at 25 mV) | 25 mV | 22 | 20 | 18 | 16 |
|---|---|---|---|---|---|
| the first's answer | 0.21 ± 0.05 | 0.58 ± 0.06 | 0.79 ± 0.05 | 0.94 ± 0.03 | 0.98 ± 0.02 |
| the second's answer | 0.27 ± 0.06 | 0.10 ± 0.05 | 0.06 ± 0.04 | 0.02 ± 0.02 | 0.02 ± 0.02 |
| no answer | 0.27 ± 0.11 | 0.12 ± 0.06 | 0.10 ± 0.04 | 0.04 ± 0.03 | 0.00 ± 0.00 |
| another answer (the rest) | 0.25 | 0.20 | 0.05 | 0.00 | 0.00 |

At equal strength the answer is that of one of the two objects about half the time (0.21 and 0.27, no side
favoured); the rest of the time a third token is chosen, whose object was not shown, and the question gives its
answer or none: the two patterns held together (five or six of the eight feature units) contain the pattern of
other objects. Traced on tuning seed 0: the person's token chosen for the two keys shown together. Three mV of
difference are enough for the stronger to win six times in ten, seven for nineteen in twenty. With `no hold` or
`no rivalry` no trial gives either object's answer.

**Overlap: a question waits for a write.**

| 60 questions with a link written during them | right | ends after (ms) | the link written |
|---|---|---|---|
| whole | 1.00 ± 0.00 | 2480 ± 17 | 0.93 ± 0.04 |
| `no wait` (L80's circuit) | 0.68 ± 0.03 | 2428 ± 27 (those right) | 0.93 ± 0.04 |
| nothing shown (24) | 0.96 ± 0.04 | 2366 ± 12 | |

The time to the question's end against the time the link's showing starts (whole, two or three questions a time):
2530 to 2730 ms at 0 to 200 ms, then 2330 to 2380 at 300 and 400; rising again from 2410 at 700 to 2770 at 1000,
then 2310 to 2400 from 1100 to 1400; 2480 to 2680 at 1500 to 1700, then about 2350 (two questions of nineteen
later, 2830 and 2510). Three stretches, one for each relation of the question: a write that falls on a read delays
the question by what is left of the write, up to 400 ms, and one that falls between two reads costs nothing. With
`no wait` 19 of the 60 questions are lost. One question with nothing shown is lost in both (not traced), and four
links of 60 are not written.

## Predictions

- **Access is all or none, with a threshold, and never partial.** A weak object gives no answer, not a wrong one.
- **The time to get in grows toward the threshold** (50 ms far above it, over 400 ms just above), and near it the
  content gets in after the object is gone.
- **Two objects at once: one content, the stronger's; at equal strength a third, never shown, about half the time.** An
  object made of the features of two others is the illusory conjunction of feature-integration accounts (Treisman
  and Schmidt 1982, cited from memory, not read): here it follows from features held as one pattern with nothing
  that says which belong together. The essay's answer is an eye that takes one object at a time (§9.7).
- **Writing goes before reading.** A link shown is written whatever the question does; the question in progress
  waits, by up to the length of the write, only when the write falls on one of its reads. The human result nearest to
  it (the psychological refractory period, Pashler 1994, cited from memory) has the opposite order: the task
  under way is kept and the new one waits. Stated as a difference.

## What was traced

- A link shown during an ask made the question give the relation up (seed 0: `timer_ask` 200 ms into the write, the
  relation marked tried, a climb by `is a`): the cause of the line added.
- In the protocol's first form the questions that followed the overlaps waited on the network (`wait until dead`)
  after questions that had not: the wait looked back to an earlier `dead` and the schedule's clock went back
  (`docs/tech_debt.md`). The overlaps and what follows them use fixed windows.

## Limits

- Nothing here is new behaviour of recurrent networks: a latch has a threshold and a winner-take-all chooses. What is
  shown is that the network that reasons has the workspace's two markers at the place where content enters it, with
  their lesions, and what they cost. Functional markers only (essay §9.3).
- The rate of the token chosen, read 200 ms after the object is gone, is not two-valued near the threshold (it is
  still rising); "whole or not at all" is said of the answers, not of that rate.
- The broadcast is not lesioned: the layers every token shares are what a question reads, so cutting them removes
  the questions themselves.
- Rivalry is between two objects shown as the start of one question. Two questions at once cannot be asked: the
  circuit has one set of slots.
- The threshold is in mV of drive on an input of twenty neurons; it is this circuit's, set by its latches' values.
- Not linted (the protocol is long; `docs/tech_debt.md` on lint's cost). Not checked on Brian2.
