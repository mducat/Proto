# Experiment L115: doubt said to another agent (`experiments/lif/15_essay/l115_doubt_said/`)

**State (2026-12-16): reported on twelve report seeds (GPU). What is said is passed whole: every name is said and
heard on the token expected (48 of 48), the listener declines every wager on a thing the speaker said it doubts and
no other (1.00 against 0.00, on twelve seeds of twelve), on scenes it never saw, and nothing with the channel cut.
What is said is only as good as the speaker's own note (L114): it says its doubt for 0.86 ± 0.06 of the things it
doubted and 0.29 ± 0.09 of the others, and the listener's wagers taken are not established as better than its forced
answers (+0.09 ± 0.09).**

L114 made the doubt a token: a link from the things doubted to the token of an object that stands for doubt, kept,
consulted and reached by questions. What is a token can be said, as L102 to L109 say tokens. Two agents, each L114's
network, share the facts and the words; one sees the scenes and the other does not. The first tells the second
which things it doubts, and the second, offered wagers on things it has not seen contested, declines those. A
functional marker (essay §9.3): a link passed from one store to another.

## What is added (`circuit.net`, L114's lines copied and two parts; 191,560 neurons an agent)

- **Said.** Asked to name (`say_name`), the speaker reads the token it is on back as its object and says its word.
  Asked how sure (`say_sure`, with L114's consult), it says the word for doubt when what it reaches by `sure` is the
  object of doubt.
- **Heard.** A name heard enters by the input a thing seen comes by (`origin`), weakly, so that the listener comes
  to the token as if it had seen the thing; the word for doubt sets the listener's own `doubt`. Its own noting
  (L114's) then writes the link, on its own token for the thing. Nothing is copied between the stores: the listener
  writes with its own circuit what the words made it hold.

## The trials (`circuit.protocol`)

L114's world: four things, each always beside the same other thing at 16, 20, 23 or 24 mV against 25, dealt by the
seed. Agent A answers twelve scenes (B at rest). Then for each thing: shown alone to A, A names it and says whether
it doubts it; B only hears. Then B is offered eight wagers (two a thing) on things shown alone, answers its own
twelve scenes, and is asked "is it sure?" of each thing.

Controls: `not heard` (the channel carries nothing). L114's lesions are not run again.

## Report (twelve report seeds 100 to 111, GPU, commit 46147e0; `results/l115_doubt_said_gpu.txt`)

Means over seeds ± standard error. Circuits `said` e62161a1224f, `not heard` ec7300399060.

| | `said` | `not heard` |
|---|---|---|
| names said, on the object of the token | 1.00 | |
| names heard, on the listener's token for it | 1.00 | |
| speaker says doubt, things it doubted in a scene / others | 0.86 ± 0.06 / 0.29 ± 0.09 | |
| listener declines, things said doubted / others | 1.00 / 0.00 | 0.00 |
| listener's "is it sure?" on doubt, things said doubted / others | 1.00 / 0.00 | 0.00 / 0.00 |
| listener's wagers declined | 0.54 ± 0.05 | 0.00 |
| listener's scenes right, forced | 0.67 ± 0.05 | 0.70 ± 0.05 |
| right among the wagers taken | 0.76 ± 0.09 | 0.70 ± 0.05 |
| right among the wagers declined | 0.63 ± 0.11 | none |
| gain (taken less forced) | +0.09 ± 0.09 | 0.00 |
| the listener's own latch at a wager | 0.00 | 0.00 |

| thing beside at | 16 mV | 20 | 23 | 24 |
|---|---|---|---|---|
| speaker's scenes right | 1.00 | 0.81 ± 0.10 | 0.69 ± 0.13 | 0.28 ± 0.11 |
| listener's scenes right | 0.94 ± 0.06 | 0.72 ± 0.13 | 0.78 ± 0.11 | 0.25 ± 0.13 |
| said doubted (and then declined) | 0.17 ± 0.11 | 0.92 ± 0.08 | 0.50 ± 0.15 | 0.58 ± 0.15 |

The channel loses nothing on these seeds: the listener's wagers follow what was said on every seed, and the answer
to "is it sure?" too. The gain does not follow, seed by seed +0.50 to -0.58: the speaker's note is on the tokens it
chose, not on the things shown (L114), so that it says a doubt for a thing at 20 mV on eleven seeds of twelve, most
of them answered right in its own scenes, and for half of the things at 23 and 24 mV. The listener declines what it
would have answered right as often as the rest (0.63 right among the declined against 0.67 forced).

On tuning seeds 0 to 7 (first runs): names 1.00, heard on the token expected for 0.91; on seven seeds the listener
declines every wager on a thing said doubted and no other (the eighth lost at the facts, an object taking two
tokens); +0.14 ± 0.07.

## Predictions

- **A doubt said is taken whole.** The listener has no grade and no source: one word heard once is a doubt of its
  own, declined 1.00 of the time, where its own doubts noted are declined 0.65 (L114). Testimony weighs more than
  its own sight here, since the word sets the doubt with no contest to fail.
- **The speaker's error of identification is passed on.** A doubt noted on a look-alike is said of the look-alike,
  and the listener declines it with full confidence: the error does not shrink in the telling.
- **A name heard must be weaker than a thing seen.** Driven onto the pattern held, a name brought a look-alike token
  in with it and the listener held a doubt of its own about the name (unfounded 0.5 on the first run); by the input
  of sight at a low weight, none (0.00 on twelve report seeds).

## What was traced

- **A name heard straight onto the pattern held drove a look-alike in too**, and the listener noted a doubt of its
  own (now by `origin` at `EAR = 1`; at 2 no doubt, at 5 a doubt).
- **A token not chosen wrote during another's note**, at a marking of 400 Hz against a veto of 250, and the
  listener's link was lost (follows 0.44 on four seeds). The veto is 500 and no token notes while any other port
  fires. These two are in L115 only (`docs/tech_debt.md`).
- **An object taking two tokens at the facts** shifts the tokens (one tuning seed of eight): a loss of the base
  library, not of this experiment.

## Limits

- The gain is not established. The channel is not what limits it: the speaker's note is (L114's limit, the note on
  the tokens chosen).
- The protocol leads the talk: it shows each thing to the speaker, asks it to name and to say, in turn. Neither
  agent chooses to tell or to ask (L108's turns are not here).
- One word, one grade: doubt or nothing. The listener cannot weigh a doubt said against what it sees itself, nor
  know who said it.
- The listener never contradicts: its own scenes, seen after, change nothing of the link.
- L114's lines are copied in, with two fixes L114 lacks.
