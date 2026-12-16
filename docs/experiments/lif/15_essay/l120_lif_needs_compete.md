# Experiment L120: needs that compete for the workspace (`experiments/lif/15_essay/l120_needs_compete/`)

**State (2026-12-16): a short report on the first twelve report seeds, three conditions (GPU,
`results/l120_needs_compete_gpu.txt`, rows in `results/l120_needs_compete_gpu.json`); not checked on Brian2.
Nobody asks the network anything: three needs with a level each compete, the one in control puts its own question
to the workspace, and lets go when it is met. Two needs pressing at once are both served, one after the other, on 136
trials of 144 (7 of 144 with the competition cut, 7 of 144 with no release); three are served in the order of their
levels on 20 trials of 24 (none in either control). Before it, seven tuning seeds, which gave the same picture.**

The essay gives reasoning its purpose by needs and goals (§4): needs compete, the winner speaks for what would meet
it, and "who gives the top-level order" is answered by "no one: arbitration among goals" (§9.1). This was built on
the rate model and the first spiking agent (L16 to L18), never in the network that reasons (L19 on), where every
question is told and started by the protocol. Here the protocol is only a body and a world. What L110 found is used
as it is: an object enters the workspace whole or not at all, and two objects shown together give, at equal
strength, a third token about half the time. So the needs do not meet in the workspace: they compete before it, and
only the winner's goal is shown to it.

## What is added (`circuit.net`, L110's line and two parts on `lib/held_question_synaptic`; 9 tokens, 165,680 neurons)

- **Needs.** Three inputs, each with a level (its drive in mV, set by the protocol as the body would), and one
  winner among them (`urge`, the same motif as the choice of a token), which holds by itself and holds the others
  off. It is let go when the body says the need is met (`met`).
- **The need in control asks.** A need in control alone (`sole`: while two hold together nothing is begun) goes
  through three stages, each a latch, each ended by its effect and not by the protocol:
  1. *wipe*: the inputs that clear a question are driven (what the protocol's `reset` does), until nothing of the
     question before is held;
  2. *present*: the thing that would meet the need is put on the input a thing seen comes by (`origin`), at about
     the rate of a thing seen, and the slots are filled with the need's question (where is it kept, what opens
     that), until a token is chosen and the slots hold it;
  3. *launch*: `start`, until the loop runs.
  The loop is then L80's: the relations are followed from the token of the thing to the token of the key.
- **What is given, not learnt:** which thing meets which need (`GOAL`) and the question a need asks (`CHAIN`). The
  facts (where each thing is kept, what opens each store) are shown once, as in L80, and could be others.

About thirty lines of logic. What the protocol still does: it sets the levels, reads the token the question ends on,
and when that token is the key of the store of a need that presses, puts that need's level to nothing and says
`met` (the world acts and the body answers). It tells no relation, shows no object and starts nothing after the
facts.

## The world and the trials (`circuit.protocol`)

Three things that each meet a need, the store each is kept in, the key that opens each store: six links, shown
once. Then, in one session a seed (32 trials):

- **One need** alone at 12 to 40 mV (25 mV is the circuit's own drive, about 47 Hz).
- **Two needs** at once, the first at 25 mV, the second at 25 to 16; twice a level, with other needs.
- **Three needs** at 32, 25 and 20 mV, twice.
- **A late need**: one need at 25 mV; 400 ms after its question has started, another rises to 25 to 100 mV.

## Controls

- `no arbitration`: the needs do not hold each other off and none waits for the other (the lesion of the
  competition: two goals reach the workspace together, as L110's two objects).
- `no release`: a need met keeps control (the lesion of what ends a spell of control).

## Report (twelve report seeds, GPU)

Means over seeds, ± standard error; 12 trials a level for one need, 24 for the others.

**One need: it takes control whole or not at all, later the nearer the threshold.**

| level | 12 mV | 14 | 16 | 18 | 20 | 25 | 32 | 40 |
|---|---|---|---|---|---|---|---|---|
| served | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.92 ± 0.08 |
| control taken after (ms) | never | never | 846 ± 104 | 204 ± 10 | 150 ± 6 | 100 | 100 | 100 |
| key reached after (ms) | | | 3633 ± 113 | 3000 ± 23 | 2950 ± 22 | 2962 ± 45 | 2925 ± 29 | 2932 ± 18 |

Below 16 mV nothing happens in four seconds; from 16 mV the question is put and answered (71 of 72). The time to
take control falls from 0.85 s at the threshold to the protocol's resolution (waits are read every 50 ms). The same
in both controls, as it should be: one need has no rival.

**Two needs: one at a time, the more pressing first, then the other.**

| second need at (first at 25 mV) | 25 mV | 24 | 23 | 22 | 20 | 16 |
|---|---|---|---|---|---|---|
| both served, in turn | 1.00 ± 0.00 | 0.96 ± 0.04 | 1.00 ± 0.00 | 0.92 ± 0.08 | 0.88 ± 0.09 | 0.92 ± 0.08 |
| the more pressing first | 0.42 ± 0.08 | 0.83 ± 0.07 | 1.00 ± 0.00 | 0.96 ± 0.04 | 0.96 ± 0.04 | 0.92 ± 0.08 |
| control taken after (ms) | 304 ± 15 | 238 ± 18 | 192 ± 6 | 165 ± 5 | 115 ± 5 | 100 ± 0 |
| `no arbitration`: some need served first | 0.54 ± 0.11 | 0.54 ± 0.13 | 0.54 ± 0.11 | 0.62 ± 0.12 | 0.58 ± 0.14 | 0.54 ± 0.14 |
| `no arbitration`: both served | 0.04 ± 0.04 | 0.08 ± 0.06 | 0.08 ± 0.06 | 0.00 | 0.00 | 0.08 ± 0.06 |
| `no release`: both served | 0.17 ± 0.09 | 0.12 ± 0.09 | 0.00 | 0.00 | 0.00 | 0.00 |

Whole, some need is served first on 141 trials of 144 and both on 136. At equal levels either goes first (0.42:
the first-named no more often than the other); one mV of difference is enough for the more pressing to go first
five times in six, two mV for always (112 of 120 over the five unequal levels). The decision takes three times
longer at equal levels than with a clear difference. With `no arbitration` the two things are shown together and
the question ends on a key of either need about half the time and on another token or nowhere the other half
(L110's rivalry), the more pressing first on 31 of 120; the second is served on 7 trials of 144. With `no release`
the first need is served as in the whole circuit (142 of 144) and keeps control: the second is served on 7 of 144.

**Three needs: served in the order of their levels on 20 trials of 24** (0.83 ± 0.11), all three served on the
same 20; 0 of 24 in each control.

**A need that rises during another's question waits, unless it is far stronger.**

| the late need at (the first at 25 mV) | 25 mV | 32 | 40 | 60 | 100 |
|---|---|---|---|---|---|
| the first question goes on to its end | 0.92 ± 0.06 | 0.92 ± 0.06 | 0.75 ± 0.10 | 0.04 ± 0.04 | 0.00 |
| both served | 0.83 ± 0.11 | 0.88 ± 0.09 | 0.83 ± 0.09 | 0.79 ± 0.11 | 0.75 ± 0.13 |
| the late need served after (ms from its onset) | 4045 ± 221 | 4341 ± 42 | 4182 ± 103 | 3252 ± 61 | 3010 ± 27 |

Up to 32 mV against 25 the need in control keeps the workspace and the late one waits for it to be met (4.0 to 4.3 s
from its onset, against 2.95 s for a need alone: what was left of the first question). At 60 mV and over it takes
control: the stages start again from the wipe, the question under way is dropped, the late need is served as fast as
a need alone (3.0 to 3.3 s), and the first is served afterwards. Both are served on 98 trials of 120 (6 with
`no arbitration`, 54 with `no release`, where a need no longer driven is displaced by one at 32 or 40 mV but not by
one at 25).

## Predictions

- **A need acts or does not: there is a level under which nothing is begun**, and the time to begin grows toward it
  (0.1 s far above, 0.85 s at the threshold).
- **Between two needs the time to decide grows as they get closer** (100 ms at 9 mV of difference, 304 ± 15 at
  none), and at equal levels the choice is the noise's. Hesitation without a controller: the essay's undecided state
  (§4) lasts here a third of a second, not for ever, because the competition has no stable tie.
- **One goal at a time reaches the workspace, so the second need waits for the first's whole question**
  (a late need is served 4.0 to 4.3 s after its onset where a need alone takes 2.95): serial, not shared. With the needs let into the workspace together
  (`no arbitration`) neither is served reliably: arbitration has to come before the content.
- **Control has inertia.** A need already in control is not displaced by one a little more pressing (7 mV: 0.92
  kept), and is by one far more pressing (35 mV: 0.04): to interrupt takes more than to win from rest (1 to 2 mV).
  An interruption costs the question under way, which is asked again from its start.
- **Letting go is a signal of its own.** Without it the first need served holds the workspace and nothing else is
  done, though its level is at nothing.

## First runs (seven tuning seeds, whole; not a report)

The same picture: one need served from 16 mV (41 of 42); both of two on 0.86 to 1.00 of the trials by level, the
more pressing first on 0.43 at equal levels, 0.79 at 1 mV, 0.86 to 1.00 beyond; three in order on 14 of 14; the first
question kept on 0.93, 0.86, 0.71 of the trials for a late need at 25, 32, 40 mV, never at 60 or 100. The two
controls on one tuning seed.

## What was traced (tuning seed 0, while writing the stages)

- **A latch left alone fires at about 50 Hz, driven at 200 to 470.** A slow timer read from a stage's latch had no
  set delay (never, or within 50 ms). The dwells are timed from the steady input (`tonic`) relayed while the stage
  holds.
- **A stage set by the brief end of the one before, which it shuts at once, stayed half lit** and held the one
  before down. The stages are set harder, hold more (1.15, as a link's units), and the thing is shown until the loop
  runs.
- **`start` driven by a latch (300 Hz) leaked through the gate that marks the token a question starts from**
  (lib/held_question's `home`, made for an input at 47 Hz): every token was marked, and tokens took the links of
  others read later (the store of a second need's thing given for the first's). The stages drive the library's
  inputs at about the rate the protocol does.
- **A slot written all along a stage held its relation at 470 Hz**, which the veto that holds the next slot off let
  through: the second relation was asked first. A slot is written until it is marked full.
- **The protocol's waits ended on latches left by the question before** (`run`, `dead`): it waits for the stage
  that follows the wipe first.

## Limits

- **Seeds 100 and 109 hold 29 of the 35 trials lost in the whole circuit** (pairs, three needs and late needs
  together), from the middle of the session on and for every need after that: located, not traced. A link lost or
  taken during the session is the likely cause (nothing retries: see below); to trace on tuning seeds with a longer
  session.
- **What meets a need and what to ask about it are wired** (`GOAL`, `CHAIN`), three needs, one question of two
  relations each. Learning what meets a need (a level that falls after an act, L111's writing by surprise) is the
  next step.
- **The act is a token read by the protocol.** The key is not fetched nor the store walked to (L76 to L94 do that,
  on another base); a puzzle here is the chain from the thing to its key. No motor gate (§4).
- **A question that ends on the wrong token is not asked again**: the need stays in control and nothing more
  happens (the trial is counted lost). Nothing judges the answer in the network.
- **Goals do not vote on a plan** (§4): the need in control drives the workspace, the others are silent. Curiosity
  (L112) is not among the needs.
- **The levels are set by the protocol** and do not rise by themselves; `met` is the body's signal, given by the
  protocol.
- The threshold and the margins are in mV of drive on inputs of twenty neurons: this circuit's values. The stages'
  values (two dwells, three weights) were set by eye on one tuning seed from the rates, not searched. A question
  takes 2.9 s from the need's onset, of which about 1 s are the two dwells.
- Functional markers only (essay §9.3). Not linted (`docs/tech_debt.md` on lint's cost). Not checked on Brian2.
