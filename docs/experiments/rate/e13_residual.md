# Experiment 13: match and residual (`e13_residual.py`)

Roadmap step 3, for claim C11 (§5.2): the match of a prediction holds a state and its residual
displaces it. Until now an input excited units by resemblance alone. With `input_channels="two"`
(`proto.core.channels`) the input is split against the mesh's prediction:

- **the prediction** is the sum of the patterns of the active units, weighted by their activity;
- **the match** is the part of the input along the prediction, at most as much as is predicted (3
  replicas at activity 0.5, `prediction_full`, predict one concept fully). It drives the units it
  resembles, so it supports the units that predicted it;
- **the residual** is the rest of the input. It drives the units it resembles, and beyond a floor
  (`reset_floor` 0.7) it suppresses every active unit in proportion to its size (`residual_reset`), as
  a mismatch resets a state in adaptive resonance.

Several stimuli at once are one input, split once, so two familiar concepts seen together are predicted
together. The default stays one channel, and the runs of experiments 01 to 12 are unchanged bit for bit.

Two settings were found by probing on 4 seeds before the run:

- Without `prediction_full`, units rarely reach activity 1, so even an exact prediction left a
  residual.
- Without the floor, noise alone reset familiar states: at sense noise 0.5 a familiar object leaves
  about 0.6 of the input as residual, against about 1 for an unpredicted one.

**Protocol.** Two objects of the sensory layer (experiment 12) are made familiar: 5 observations of
each, through one sense, imprinted with no dynamics. Then, with no learning:

- **A. Familiar**: an observation of object A for 1000 steps from rest; share of steps a state holding
  A is held, states formed, mean residual.
- **B. Unexpected**: once a state holds A, the input switches to an observation of B for 400 steps;
  share of trials in which a state holding B forms (displaced), and the steps it takes (latency).
- **C. Expected**: once a state holds A, the input switches to a new observation of A; share of trials
  in which the held state ends within 50 steps (interrupted, though nothing new was seen).

Conditions: one channel (as before), two, two without the reset, the residual removed at the switch
(removed from the start, nothing would ever be held, since at rest the whole input is residual), and the
match removed from the start. 20 seeds; means with standard errors.

| Noise | Condition | Held | States | Residual | Displaced | Latency (steps) | Interrupted |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | one channel | 0.98 ± 0.00 | 0.50 ± 0.14 | 1.00 | 1.00 | 18.7 ± 0.2 | 0.00 |
| 0 | two | 0.98 ± 0.00 | 0.65 ± 0.13 | 0.03 ± 0.00 | 1.00 | 19.9 ± 0.2 | 0.00 |
| 0 | no reset | 0.98 ± 0.00 | 0.65 ± 0.13 | 0.03 ± 0.00 | 1.00 | 19.3 ± 0.2 | 0.00 |
| 0 | no residual | 0.98 ± 0.00 | 0.65 ± 0.13 | 0.03 ± 0.00 | 0.00 | | 0.00 |
| 0 | no match | 0.00 ± 0.00 | 0.00 | 0.51 ± 0.00 | | | |
| 0.5 | one channel | 0.68 ± 0.01 | 3.25 ± 0.10 | 1.00 | 1.00 | 29.1 ± 3.5 | 0.75 ± 0.10 |
| 0.5 | two | 0.61 ± 0.01 | 2.95 ± 0.05 | 0.66 ± 0.01 | 1.00 | 27.4 ± 1.4 | 0.05 ± 0.05 |
| 0.5 | no reset | 0.60 ± 0.01 | 2.90 ± 0.07 | 0.64 ± 0.01 | 1.00 | 63.4 ± 3.5 | 0.10 ± 0.07 |
| 0.5 | no residual | 0.61 ± 0.01 | 2.95 ± 0.05 | 0.66 ± 0.01 | 0.00 | | 0.05 ± 0.05 |
| 0.5 | no match | 0.00 ± 0.00 | 0.00 | 0.79 ± 0.01 | | | |

With one channel the residual column is 1 by definition. Without the match no state ever holds A, so
B and C can't be run.

- **Both lesions fail as C11 predicts.** Without the match a familiar input is never held (0.00): once
  predicted, it drives nothing. Without the residual an unexpected input never displaces the held state
  (0.00 of 20 trials). Both are close to built in: with the match removed a predicted input has no
  channel left, and with the residual removed an unpredicted one has none. What the experiment adds is
  that the intact pair works: it holds as well as one channel, and displaces as fast.
- **The two channels tell an expected change from an unexpected one; one channel doesn't.** At noise
  0.5 a new observation of the same object ends the held state in 0.75 of trials with one channel, and
  in 0.05 with two: it is mostly predicted, so it passes through the match. An observation of another
  object still displaces the state every time, in 27 steps.
- **The reset is what makes displacement fast under noise.** Without it, an unexpected object takes
  63 steps instead of 27. Without noise the reset changes nothing, because the old state ends by
  inhibition as quickly.
- **The floor is a placeholder.** It is set at what noise leaves of a familiar input at noise 0.5. It
  should come from how large the residual usually is, which would need a running estimate of it.

Functional markers only (§9.3, §9.4). Running time: 6 s.
