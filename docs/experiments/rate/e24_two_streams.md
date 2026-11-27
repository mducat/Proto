# Experiment 24: two streams when the shared inhibition is cut (`e24_two_streams.py`)

One of the two cheap tests the essay names (§9.2). There is one workspace because one inhibitory layer covers the
whole mesh: unity is built in, not explained. The essay predicts that cutting the shared inhibition between two
halves of the mesh would give two streams.

## Setup

e03's stream with no input: six unrelated (orthogonal) concepts, arousal 0.8, noise 0.05, 4000 steps, no learning.
The concepts are split into two halves of three, each an area of input of its own (`area_inhibition`), and the share
of inhibition a half takes from the other half's activity (`inhibition_across`) is set from 1 (shared: every unit
inhibited by every other, as in e03) to 0 (cut).

The system's own workspace still observes the whole mesh. Beside it, two observers each read one half only: a
`Workspace` with the same settings, which broadcasts nothing and changes no dynamics. They say whether a half on its
own holds states, which the one workspace can't say.

The halves have the same time constants, so started together they would keep in step with no coupling at all. The
second half is therefore held silent for 100 to 400 steps at the start (a drive of −2 on its units, drawn per seed),
and the halves' state onsets are compared from then on: uncoupled halves keep that offset, coupled ones are pulled
into step or apart.

| Condition | `inhibition_across` |
|---|---:|
| shared | 1 |
| 0.5 | 0.5 |
| 0.25 | 0.25 |
| cut | 0 |

Measures: *states*, recorded by the system's workspace; *both on*, the share of steps in which each half has a
concept active (its units' mean above `active_threshold`); *per half*, the states each observer records (mean of the
two halves); *concepts*, the concepts each observer's states reach, of 3; *together*, the share of steps in which
both observers hold a state; *locked*, the share of one half's onsets within 25 steps of an onset in the other, less
that share with the other half's onsets shifted by a random offset (0: independent; above: in step; below: kept
apart).

## Results

20 seeds, means with standard errors.

| Inhibition across | States | Both on | Per half | Concepts | Together | Locked |
|---|---:|---:|---:|---:|---:|---:|
| shared | 17.05 ± 0.05 | 0.00 ± 0.00 | 8.55 ± 0.03 | 1.85 ± 0.05 | 0.00 ± 0.00 | −0.09 ± 0.01 |
| 0.5 | 12.85 ± 0.30 | 0.12 ± 0.00 | 19.68 ± 0.36 | 3.00 ± 0.00 | 0.10 ± 0.00 | −0.05 ± 0.04 |
| 0.25 | 1.30 ± 0.11 | 0.48 ± 0.00 | 33.55 ± 0.15 | 3.00 ± 0.00 | 0.43 ± 0.00 | −0.42 ± 0.02 |
| cut | 1.30 ± 0.11 | 0.78 ± 0.00 | 25.90 ± 0.12 | 3.00 ± 0.00 | 0.68 ± 0.00 | 0.03 ± 0.08 |

As in e03, the standard errors near 0 say that the seeds hardly change these runs (orthogonal concepts, low noise).

- **Cut, the mesh holds two streams.** Each half holds a state of its own 0.68 of the time while the other holds
  one, each goes through its three concepts (about 26 states per half in 4000 steps), and their onsets are
  independent (locked 0.03 ± 0.08): the offset given at the start is kept, so nothing couples them.
- **Shared, there is one stream.** The two halves are never active together, and the observers' states add up to the
  workspace's (8.55 per half, 17 in all).
- **In between, the halves alternate rather than run apart.** At 0.25 both are on half the time but their onsets are
  kept apart (−0.42): partial inhibition couples the halves in antiphase. At 0.5 they mostly take turns.
- **The one workspace records nothing once the halves run together.** From 0.25 down it records about one state per
  run, during the silence at the start, when only one half is active. Two unrelated concepts active at once have a
  binding of about 0.71 (`binding`), below `ignite_at` (0.85): the coherence measure, not the inhibition, then keeps
  the record single. So the prediction holds at the level of the mesh, but in this architecture a second stream is
  never recorded unless it has a workspace of its own; the observers here are measures, not part of the system.

## Limits

- The observers broadcast nothing: two streams that each fed back their own content (a workspace per area) were not
  built, and would be the test of whether the streams are two recorded successions rather than two oscillations.
- The halves are disjoint by construction: no links run between them, so cutting the inhibition removes their only
  coupling. With learned links across the halves the result could differ.
- Only the stream with no input, at one arousal and noise.
