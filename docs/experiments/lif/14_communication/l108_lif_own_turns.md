# L108: signs agreed with nobody pacing

`experiments/lif/14_communication/l108_own_turns/` (text form, on `lib/signs` with `OWN_NOISE = 1` and `OWN_TURNS = 1`;
two agents of 216 populations each).

**State (2026-12-15): a short report on the first twelve report seeds, 100 rounds (GPU,
`results/l108_own_turns_gpu.txt`, rows in `.json`); not checked against Brian2. Before it, eight tuning seeds on the GPU
and a bench of the noise's pick.**

In L104 to L107 the protocol still decided two things for the agents: it drew the noise that makes a speaker babble
or a listener guess (one draw a round), and it gave every tick of a round (speak, choose, clear). Here both come from
the circuits. The game is L104's, with the same objects in the same rounds.

## What the world still does

It shows the speaker an object and leaves it there; it watches where the listener points; it tells both of a success;
then it takes the object away. It gives no tick and draws nothing but the object.

## What the network does (added to `lib/signs`)

- *The noise* (`OWN_NOISE`): while an object is seen and no sign is recalled for it, every sign is urged alike, and a
  winner-take-all among them lets one take hold. Which one is decided by the neurons' membrane noise (4 mV, as in
  every circuit here), which differs at each moment. The listener's guess is picked in the same way among the objects
  while a sign is heard that points to none. Wiring is even (`WIRING = "even"`), so that no sign is favoured by the
  draw of its synapses.
- *The turns* (`OWN_TURNS`): the speaker makes its sign once one has won, and no other after it; the listener points
  once an object has won. Each lets the round go by itself: the speaker when the object is gone, the listener when the
  sign has stopped. The clear lasts until nothing of the round is held.

## Conditions

- `own`: as written.
- `paced`: the protocol draws the noise and gives the ticks, as in L104 (with even wiring).
- `not heard`: `own` with the channel cut.
- extra, `own turns`: the agents' turns with the protocol's noise.

## Short report (report seeds 100 to 111, 100 rounds, GPU)

| condition | first ten | last ten | all rounds | round settled | signs tried in the first twenty | time, nothing agreed (ms) | time, agreed (ms) |
|---|---|---|---|---|---|---|---|
| own | 0.27 ± 0.08 | 0.89 ± 0.04 | 0.71 ± 0.05 | 45.6 ± 4.4 (10 of 12) | 6.75 ± 0.28 | 512 ± 4 | 309 ± 0.4 |
| paced | 0.26 ± 0.04 | 0.84 ± 0.06 | 0.68 ± 0.04 | 57.8 ± 7.9 (9 of 12) | 7.00 ± 0.25 | (800, the protocol's) | (800) |
| not heard | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | | 7.67 ± 0.14 | | |
| own turns (extra) | 0.26 ± 0.04 | 0.84 ± 0.06 | 0.69 ± 0.04 | 60.0 ± 7.4 (10 of 12) | 7.00 ± 0.25 | 393 ± 2 | 377 ± 1 |

(Mean ± standard error over the twelve seeds; chance 0.20. Time: from the object shown to the listener's pointing, for
an object with no success yet and for one with a success before.)

- *The agents agree as well with nobody pacing them*: 0.89 ± 0.04 of the last ten rounds, against 0.84 ± 0.06 paced.
  Six seeds of twelve get all of the last ten right.
- *The neurons' noise explores as widely as a draw*: 6.75 ± 0.28 of the eight signs are tried in the first twenty
  rounds, against 7.00 ± 0.25 with one drawn at random each round.
- *With the channel cut the listener never points* (0.00, not chance): it guesses only when it hears a sign.
- *A sign agreed is made and understood in 309 ms, a new one in 512 ms*: recalling is one synapse away; picking by noise
  waits for one of eight equal candidates to take hold, twice over (the speaker's sign, then the listener's object).

## How it was reached (tuning seeds)

- *The pick on a bench* (`experiments/bench/signs_noise_pick`, seeds 0 to 3, 24 trials): as first written the same sign
  won every trial, because the winner held itself and was never let go; cleared with the round, one sign wins a trial
  and 6.5 of 8 are seen over 24 trials, in 350 ms. A stronger input to the winner-take-all picks in 180 ms over fewer
  signs (3.75): the faster the pick, the less the noise has to say.
- *First run of the game* (seeds 0 and 1): several signs made in one round (the speaker spoke as soon as anything
  fired), and nothing cleared (the clear leaked at the object's onset and was too weak to stop a winner that holds
  itself). Fixed by: no second sign once one is made, the winners let go with the round, a stronger clear.
- *Eight seeds*: 0.74 ± 0.05 of the last ten rounds, with errors after ten right in a row. Traced on seed 0: the
  listener's clear ended when its choice did, while the winner behind it still held; the choice lit again for a moment
  and was sometimes still on at the next round's success, which wrote the sign onto two objects. With the clear held
  until the winners are quiet: 0.85 ± 0.08 on the same seeds (paced: 0.93 ± 0.05).

## Predictions

- *A guess takes longer than a recall*, by about 200 ms here (512 against 309 ms), and the difference is the time the
  noise takes to break a tie: it grows with the number of equal candidates and shrinks as the pick is made faster,
  at the cost of variety.
- *With nothing heard, nothing is pointed at*: a listener of this kind does not guess into silence.
- *The time of a round is the agents' own*: about 0.3 s once agreed, with no clock outside them.

## Limits

- *The world still judges and tells of a success*, and shows one object at a time to the speaker only: who speaks is
  who sees, so the roles are still fixed by the world.
- *The noise is each neuron's membrane noise*, a term of the model, not a mechanism (no chaotic dynamics, no
  unreliable synapses).
- *One seed is slow* (104: 0.44 of all rounds, not settled) and seed 105 ends at 0.6 after settling at round 56: not
  traced.
- *L105 to L107 are not moved to their own noise and turns*: the switches are in `lib/signs`, but a sentence of two
  words (L107) needs the time of each word, which is still the protocol's.
