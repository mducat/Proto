# L99: a world with its own pace

`experiments/lif/08_tokens/l99_own_pace/` (text form, on `lib/kind_rules`; fourteen tokens, no kind; L98's model).

**State (2026-12-14): a short report on the first twelve report seeds (GPU, `results/l99_own_pace_gpu.txt`, rows in
`results/l99_own_pace_gpu.json`); not checked on Brian2.** Before it, eight tuning seeds.

In L98 the sign of the cycle moved on at each move of the agent, and the wave that plans the walk could clock the
model: both counted the same thing. Here the sign moves on by the world's clock, every 4.0 to 5.6 s (drawn by
seed), whatever the agent does, and it is hidden once the agent sets out: while it plans, on the way and at the
gate nothing shows it. To push the gate when it is open the network has to know what the sign is *now*, from the
sign it last saw and the time gone by: it needs a clock of its own, and how long a sign lasts in that clock's
units. The prediction is then in time, not in steps.

## The world

L98's: a ring of eight places round a centre, a gate on the ring, a sign of a cycle of four, the gate open under
one. The sign changes at fixed times of the world's clock. The map is shown, the gate at its place, and the agent
watches the sign through one cycle (five signs). Nothing is told of the order of the signs, of how long one lasts,
nor of the one that opens the gate. Five episodes, the gate as the goal each time: the agent is put on a place (the
centre first, then four others, one to four moves from the gate), sees the sign change once, and sets out; the
sign is hidden from then on. At the gate it pushes when the network says so, and the world answers: open, or shut.
The protocol is the world only: it moves the sign by its clock (`now()`), carries out the walk, and answers a push.

## What the network does

Added to `lib/kind_rules`, beside L98's signs and its chain of what follows what:

- *A clock of beats.* Sixty-four populations that follow one another by themselves, one at a time, about 128 ms
  each (L33's ring, the statement `ring` of the text form): a beat holds by its own slow excitation through
  depressing synapses and ends as they run down; no timer is coded. Left alone the last beat carries the first
  on (a lap of about 8.2 s).
- *A turn.* A sign seen to change starts the clock again from its first beat (a latch held until the first beats
  fire, which silences the beat running).
- *How long a sign lasts.* The beat the clock had reached when the next change is seen is kept in synapses onto
  the population that makes a turn (`period_over <~ beat`, written in one interval watched). From then on the
  clock turns by itself each time it comes to that beat: it goes round at the world's pace, unseen.
- *The model stepped by the clock.* The first beats of each turn give the four ticks of L98's step: the sign that
  was watched after the sign foreseen answers, the sign foreseen is let go, the one that answered takes its
  place. Nothing from outside steps the model.
- *At the gate.* At a fixed beat of each turn (the eighteenth, about 2.3 s into a sign) the agent pushes if the
  gate was found open under the sign foreseen. With no sign known to open it, it pushes at each turn (it tries),
  and the sign foreseen when the gate gives way keeps that.

## Controls

- `tracked`: as written.
- `own pace`: the beat kept is not written (the lesion of what this experiment adds): the clock goes round at its
  own pace, a lap of 8.2 s, and steps the model once a lap.
- `last seen` (extra): the model is never stepped: the sign foreseen stays the last one seen.

## Short report (report seeds 100 to 111, GPU)

| condition | gate open at the first push, episodes 2 to 5 | by distance: 1, 2, 3, 4 moves | sign foreseen right at that push | periods unseen | the model's turn before the world's, ms | questions failed |
|---|---|---|---|---|---|---|
| tracked | 1.00 ± 0.00 (48 of 48) | 16 of 16, 12 of 12, 15 of 15, 5 of 5 | 1.00 ± 0.00 (60 of 60) | 6.62 ± 0.25 (3.4 to 11.4) | −194 ± 68 (−650 to 450) | 0 of 168 |
| own pace | 0.19 ± 0.06 (9 of 48) | 4 of 16, 2 of 12, 1 of 15, 2 of 5 | 0.08 ± 0.03 (5 of 60) | 7.83 ± 0.34 | 127 ± 299 | 94 of 168 |

(Mean ± standard error over the twelve seeds, whose worlds' periods run from 4.0 to 5.6 s, 5.03 ± 0.16; the counts
are episodes.) The predictions, on these seeds:

- *The sign is known unseen*: 48 first pushes of 48 find the gate open, at every distance and every period, the
  sign the model is at right in 60 of 60 (the first episodes too), after 3.4 to 11.4 periods with nothing shown.
- *The clock drifts by a part of a beat each period*: here mostly late, −32 ± 10 ms a period, 650 ms at most
  (seeds 103 and 109), the gap of a seed the same way in its four episodes.
- *A clock is not enough*: at its own pace the gate is open at 9 first pushes of 48, under chance for one sign in
  four, and the sign foreseen is right in 5 of 60.
- *The first episode costs up to four tries*: 2.33 ± 0.31.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | gate open at the first push, episodes 2 to 5 | sign foreseen right at that push | periods unseen | the model's turn before the world's, ms | questions failed |
|---|---|---|---|---|---|---|
| tracked | 0 to 7 | 1.00 ± 0.00 (32 of 32) | 1.00 ± 0.00 | 6.78 ± 0.28 (3.4 to 11.4) | 14 ± 115 (−550 to 800) | 0 of 112 |
| own pace | 0 to 2 | 0.50 ± 0.25 (6 of 12) | 0.27 ± 0.18 | 8.31 ± 0.68 | 392 ± 687 | 17 of 42 |
| last seen | 0 to 1 | 0.00 ± 0.00 (0 of 8) | 0.25 ± 0.25 | | | 12 of 28 |

(Mean ± standard error over the seeds; the worlds' periods on seeds 0 to 7 are 4.4, 5.4, 5.6, 5.4, 5.2, 4.0, 4.2
and 4.6 s.) By distance, `tracked` passes 1.00 at one, two, three and four moves, the sign unseen for 4.8 ± 0.6,
7.2 ± 0.2, 8.0 ± 0.8 and 8.8 ± 0.9 periods. In the first episode the gate gives way at the first to the fourth
try (3.1 ± 0.4).

## Predictions

- *The sign is known unseen.* After 3 to 11 periods with nothing shown (the plan, the walk, the wait at the
  gate), the sign the model is at is the world's, and the gate is pushed while it is open, whatever the period
  of the world between 4.0 and 5.6 s: the period was learned from one interval watched.
- *The clock drifts by a part of a beat each period, one way for a given network.* On a seed the model's turn
  comes before the world's (up to 800 ms after 10.4 periods on seed 5, about 75 ms a period) or after it (550 ms
  after 7.5 periods on seed 3), and the gap grows with the periods unseen; over the seeds it averages out
  (−5 ± 17 ms a period). The push comes 2.3 s into a sign of 4.0 to 5.6 s: at 75 ms a period the first push would
  fall outside the sign after some twenty-five to thirty periods unseen. Not reached here (11.4 at most).
- *A clock is not enough: it has to go at the world's pace.* With the beat not kept the clock steps the model
  once a lap (8.2 s) and the sign foreseen is wrong three times in four. It still passes on one seed of three,
  whose period (5.6 s) is near two thirds of a lap: the gate was found open under the sign the model was then at,
  and three periods later the model is again at that sign.
- *With no step the sign foreseen is the last one seen*: the agent does not push (five episodes of eight), or
  pushes as the world is elsewhere.
- *The first episode costs up to four tries*: nothing says which sign opens the gate; the model's sign when it
  gives way is kept, once.

## What was traced

- A chain of latches, each setting the next by a slow relay, does not make a clock: its beats rush on (50 ms)
  and stick on a latch half set. L33's ring does (a lap within 50 ms of 8.2 s on three seeds, alone on a bench).
- A turn's own burst does not restart the ring while a beat runs: that beat holds the first off and its next
  goes on. The turn is held in a latch until the first beats fire, and silences the beat running; the latch comes
  some tens of ms after the turn, or the beat is silenced before it is kept in synapses.
- The population a single beat fires through its synapses needs a low floor of its own (10 mV; the floor of an
  answer, 110 mV, is made for the five units of an identity), and synapses strong enough for a beat that fires
  weakly (24 mV): at 8 mV one turn in five was missed and the model fell a sign behind.
- At the gate the open sign can be a whole cycle away: the wait is a cycle long, not a lap.

## Limits

- Twelve report seeds, a short report; no Brian2.
- *One interval watched, one period.* A sign that lasts longer than a lap of the clock (8.2 s), or signs of
  unequal lengths, are not handled; the period is not corrected afterwards (the clock is not set again by what
  is found at the gate, and a world that changed its pace would not be noticed).
- *The clock's grain is a beat*: the turn comes at the start of the beat kept, up to a beat early each period.
- *Only the present is tracked.* The agent does not leave so as to arrive as the gate opens (L98's plan): that
  needs the length of its walk in the clock's beats. It waits at the gate for the sign.
- *What the protocol decides*: when the sign is watched (`pacing`: the one interval that writes the period), the
  ticks of the look at a sign, and that the agent pushes only once it stands at the gate.
- The ring is restarted by a latch and a delay set by hand (`turning`, `turn_due`); L98's parts are copied here.
