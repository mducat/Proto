# Experiment L110: the workspace in the network that reasons (`experiments/lif/15_essay/l110_workspace/`)

**State (2026-12-15): first runs on four tuning seeds (GPU); the short report on twelve report seeds is running. Not
checked on Brian2.**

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

## First runs (four tuning seeds, GPU; not a report)

**Access: whole or not at all, and slower near the threshold.**

| object shown for 300 ms at | 14 mV | 16 | 17 | 18 | 19 | 20 | 22 | 25 | 32 | 40 |
|---|---|---|---|---|---|---|---|---|---|---|
| answered right | 0.00 ± 0.00 | 0.08 ± 0.08 | 0.58 ± 0.08 | 0.92 ± 0.08 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.92 ± 0.08 |
| answered wrong | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| token chosen after (ms) | never | 430 (one) | 405 ± 30 | 298 ± 35 | 198 ± 16 | 168 ± 11 | 105 ± 4 | 73 ± 0 | 59 ± 1 | 50 ± 0 |

Between 16 and 18 mV the share of questions answered goes from 0.08 to 0.92; below, nothing is held and nothing is
answered; a question is never answered by another token. Shown at 25 mV for 50 ms an object gets in 0.75 ± 0.16 of
the time (one seed answers wrong there, 0.17 ± 0.17), for 100 ms or more always. At 17 mV the token is chosen about
100 ms after the object is gone (300 ms): what was shown is held by the latches and goes on spreading. With `no hold`
(one seed) no question is answered at any strength.

**Rivalry: the stronger wins; at equal strength, sometimes neither.**

| second object at (first at 25 mV) | 25 mV | 22 | 20 | 18 | 16 |
|---|---|---|---|---|---|
| the first's answer | 0.38 ± 0.07 | 0.75 ± 0.14 | 0.94 ± 0.06 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| the second's answer | 0.38 ± 0.07 | 0.06 ± 0.06 | 0.00 | 0.00 | 0.00 |
| no answer | 0.12 ± 0.12 | 0.06 ± 0.06 | 0.06 ± 0.06 | 0.00 | 0.00 |

One token is chosen every time (two at first, one let go within a second). At equal strength it is one of the two
objects three times in four; the rest of the time a third token is chosen, whose object was not shown: the two
patterns held together (five or six of the eight feature units) contain the pattern of other objects. Traced on seed
0: the person's token chosen for the two keys shown together. With `no rivalry` (one seed) no rivalry trial is
answered, and questions about one object are answered wrong a third of the time (0.00 with the competition): the
tokens that share two units with the object are read too.

**Overlap: a question waits for a write.**

| 20 questions with a link written during them | right | ends after (ms) | the link written |
|---|---|---|---|
| whole | 1.00 ± 0.00 | 2464 ± 29 | 0.95 ± 0.05 |
| `no wait` (L80's circuit) | 0.70 ± 0.06 | 2432 ± 61 (those right) | 0.95 ± 0.05 |
| nothing shown | 1.00 ± 0.00 | 2358 ± 11 | |

The time to the question's end against the time the link's showing starts, one question each (whole): 2500, 2660 and
2760 ms at 0, 100 and 200 ms, then 2340 at 300; 2400, 2440, 2530 at 600 to 800 and 2730 at 1000, then 2370; 2480,
2580, 2690 at 1500 to 1700, then 2340; from 1800 on about 2350. Three stretches, one for each relation of the
question: a write that falls on a read delays the question by what is left of the write, up to 400 ms, and one that
falls between two reads costs nothing. With `no wait` the six questions lost are in those stretches (0, 100, 200,
800, 1000 and 1700 ms).

## To be stated as predictions (numbers from the report)

- **Access is all or none, with a threshold, and never partial.** A weak object gives no answer, not a wrong one.
- **The time to get in grows toward the threshold** (50 ms far above it, over 400 ms just above), and near it the
  content gets in after the object is gone.
- **Two objects at once: one content, the stronger's; at equal strength a third, never shown, one time in four.** An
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
