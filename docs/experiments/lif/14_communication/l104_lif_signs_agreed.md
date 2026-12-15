# L104: signs agreed from shared successes

`experiments/lif/14_communication/l104_signs_agreed/` (text form, on `lib/signs`; two agents of 193 populations each).

**State (2026-12-15): a short report on the first twelve report seeds, 100 rounds (GPU, `results/l104_signs_agreed_gpu.txt`,
rows in `.json`); checked on Brian2 on report seeds 100 to 107, every condition: the same rows to the round. Before it,
four tuning seeds of 60 rounds on Brian2.**

The third of the five steps toward agents that communicate (`docs/roadmap.md`), the riskiest. Until L103 a word was
given: a population for each object, the same for both agents. Here no sign means anything at first.

## The game

Five objects both agents know by sight; eight signs on the channel. Each round the world shows A an object; A makes a
sign; B hears it and points to an object; both are told when it is the one shown. A Lewis signalling game, in spikes.

## What the network does (`lib/signs`)

- *The speaker*: the object seen (a latch) has synapses onto the signs, all at 0 to start (`<~`). Where one is written
  the sign fires; where none is, the agent's own noise picks one (`babble`, gated by `!knows`). One sign wins (`wta`)
  and is held for the round.
- *The listener*: the sign heard has synapses onto the objects, at 0 to start. Where one is written it points; where
  none is, its noise picks one (`guess`). One wins, and is held.
- *A success*, told to both, makes the sign made and the object chosen fire again; while the pairs that fired together
  fire, their synapses are written whole: the object seen onto the sign in the speaker, the sign heard onto the object
  in the listener. Nothing else is learnt, and nothing is unlearnt.

The noise is drawn by the protocol (a sign for A, an object for B, each round) and turned on with the round: it stands
for the neurons' own variability, which these circuits do not have.

## Conditions

- `agreed`: as written.
- `not heard`: the channel cut; B points from its noise alone.
- `listener alone`: only B is told of the successes. A never keeps a sign, so B learns what a sign meant once, and A
  changes it.

## Short report (report seeds 100 to 111, 100 rounds, GPU)

| condition | first ten rounds | last ten rounds | all rounds | round settled | signs used in the last ten |
|---|---|---|---|---|---|
| agreed | 0.26 ± 0.04 | 0.84 ± 0.06 | 0.69 ± 0.04 | 60.0 ± 7.4 | 4.33 ± 0.22 |
| not heard | 0.16 ± 0.03 | 0.15 ± 0.03 | 0.18 ± 0.01 | | 3.25 ± 0.22 |
| listener alone | 0.14 ± 0.02 | 0.20 ± 0.05 | 0.19 ± 0.02 | | 5.67 ± 0.26 |

(Mean ± standard error over the twelve seeds; chance 0.20. Round settled: the first of ten successes in a row, over
the 10 seeds of 12 that reached it, between rounds 26 and 92.) On 7 seeds every one of the last thirty rounds or
nearly is right. Two did not settle: seed 100 climbs slowly (0.7 over the last rounds); on seed 109 success, near 0.8
by round 50, falls back after round 60, though nothing is unlearnt (not traced; perhaps a sign written onto a second
object in the listener, so that its pointers tie). Fewer signs than objects in the last ten rounds is partly objects
not shown then, partly a sign kept for two objects (a homonym the listener cannot split).

## Checked on Brian2 (report seeds 100 to 107, 2026-12-15)

`run L104 --full` without `--gpu`, `L104_N=8` (55 min; `results/l104_signs_agreed_brian2.txt`, rows in `.json`),
compared seed by seed with the GPU report's rows (`experiments/lif/08_tokens/crosscheck_rows.py`,
`results/l104_signs_agreed_crosscheck.txt`): all 2,400 rounds of the three conditions give the same outcome on both,
so every measure and every gain is the same to the digit (agreed 0.90 ± 0.06 of the last ten rounds on these eight
seeds). The circuits have no variability of their own: the noise that picks where nothing is written is the
protocol's, drawn alike on both, and the populations' rates are far from any threshold. This checks that both
simulators compute the same circuit; it says nothing of how the game fares under neural noise (L108 lets the
neurons' noise pick).

## First runs (tuning seeds 0 to 3, 60 rounds, Brian2; `results/scratch`, not a report)

| condition | first ten rounds | last ten rounds | all rounds | signs used in the last ten |
|---|---|---|---|---|
| agreed | 0.15 ± 0.05 | 0.80 ± 0.12 | 0.61 ± 0.06 | 4.50 ± 0.29 |
| not heard | 0.12 ± 0.05 | 0.10 ± 0.06 | 0.19 ± 0.02 | 4.00 ± 0.41 |
| listener alone | 0.10 ± 0.04 | 0.25 ± 0.06 | 0.21 ± 0.02 | 6.50 ± 0.29 |

(Share of rounds where B pointed to the object shown; mean ± standard error over the four seeds; chance is 0.20.) Two
seeds of four reached ten successes in a row, both at round 49; the two others were still at 0.7 and 0.5 over the last
ten rounds. It ran as first written. The report gives 100 rounds.

- *A code settles*: by the last rounds the speaker uses one sign per object (5 on the seed that settled, of 8).
- *A sign taken twice is the slow part*: when the speaker's noise picks, for a new object, a sign the listener already
  knows, the listener points to the old object and nothing is written; the new object waits for a free sign and a lucky
  guess together.
- *Both must learn*: with the listener alone reinforced, success stays near chance, and the speaker uses more signs.

## Predictions

- *The time to agree grows with the objects and the signs taken*: a new object needs a sign not yet taken and a right
  guess in the same round; homonyms cost rounds, not errors once settled.
- *A sign, once agreed, is never changed*: no unlearning (a speaker that changed its sign would not be followed).
- *The conventions differ by seed*: which sign means which object is arbitrary (not measured beyond the count).

## Limits

- *The noise is the protocol's*, one draw a round.
- *Signs are one population each*, made one at a time: no combination of signs, no order (the roadmap's patterns in
  time are not here).
- *Fixed roles*: A speaks, B listens; each has its own map, and the two maps of one agent are not linked.
- *Nothing is unlearnt*: a wrong synapse written by chance would stay.
