# Experiment L36: recruited units committed only while bound (`l36_lif_bound_commitment.py`)

In L35, L32's programs ran on L34's recruited units, and chains fell to 0.28 to 0.70. Here the commitment of a
recruited unit comes only while its pair is bound, and the same chains are right at 0.82 to 0.99.

## What failed in L35: an audit of the storing

On 8 seeds (192 facts by pool), L35's storing recruited exactly one new unit for 52 % of the facts, none for
24 %, two or more for 23 %, and took a unit again for 1 %. Read in 25 ms bins, a fact that recruited two:
1. at 25 ms the residual fires, the first free candidate wins, its fresh latch bursts (113 Hz), its unit fires
   at 248 Hz and silences the residual, and its committed latch is already set (80 Hz);
2. the committed latch holds the candidate off and the residual is silent, so the fresh latch, not yet
   settled, collapses;
3. the residual comes back, and the next free candidate wins: a second unit;
4. both fresh latches settle, and both units bind to the pair.

The facts that recruited none came last: the doubled facts had used the pool up (12 units for 12 pairs). L35
had raised the commitment from 2 to 4 mV after a probe where a unit was taken for four facts in a row. At 4 mV it
sets too early, as above; lowered to 1.5 mV it never sets, and the first unit takes every pair. No weight
satisfies both while the commitment can happen during recruitment.

## The circuit (L35's, and)

- **A cue `bind`**, on with learning in the second phase of a fact's storing, as `store` is in the first.
- **The commitment gated by it** (`recruited_pool(..., bind=...)`): each fresh latch reaches its committed latch
  through a gate by disinhibition that `bind` opens (`pp_k{j}`, `ap_k{j}`). While `store` is on nothing commits,
  so the candidate isn't cut off; while `bind` is on the residual is off, so nothing competes.

The rest is L35's: L32's program, pointer, clock from outside, commands and halt; L34's pools (12 units by role,
one unit per fact held at 80 mV, the commitment at 4 mV); facts stored in two phases.

On the audit, with the commitment gated: one new unit for every fact (96 by pool, 4 seeds), and 95 of 96 pairs
answered right when asked just after the storing.

## Conditions

| Condition | What changes |
|---|---|
| bound | the commitment only while `bind` is on |
| storing | L35's: the commitment while recruiting (no `bind`) |
| no commitment | the bound pools, the committed latches' holds removed |
| conjunctions | L30's conjunctions, on the same trials |

Trials and measures are L32's (36 chains per seed).

## Results

20 seeds on the GPU (`L36_GPU=40`: the 80 runs as two networks of 40, 30 minutes), with standard errors over
seeds.

| Condition | One step | Mixed 2 | Mixed back 2 | There and back | Alternating 3 | Dead end |
|---|---:|---:|---:|---:|---:|---:|
| bound | 0.99 ± 0.01 | 0.92 ± 0.04 | 0.91 ± 0.03 | 0.93 ± 0.03 | 0.82 ± 0.04 | 0.90 ± 0.03 |
| storing | 0.70 ± 0.06 | 0.42 ± 0.06 | 0.46 ± 0.06 | 0.46 ± 0.06 | 0.28 ± 0.06 | 0.66 ± 0.04 |
| no commitment | 0.16 ± 0.03 | 0.02 ± 0.01 | 0.01 ± 0.01 | 0.01 ± 0.01 | 0.00 ± 0.00 | 0.11 ± 0.02 |
| conjunctions | 0.98 ± 0.02 | 0.97 ± 0.02 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.97 ± 0.02 |

| Condition | Step 1 | Later | Stopped | Kept | Invented | Nothing |
|---|---:|---:|---:|---:|---:|---:|
| bound | 0.99 ± 0.00 | 0.89 ± 0.02 | 0.99 ± 0.00 | 0.88 ± 0.02 | 0.04 ± 0.02 | 0.07 ± 0.02 |
| storing | 0.70 ± 0.04 | 0.43 ± 0.04 | 1.00 ± 0.00 | 0.52 ± 0.04 | 0.03 ± 0.02 | 0.05 ± 0.01 |
| no commitment | 0.14 ± 0.01 | 0.16 ± 0.01 | 0.99 ± 0.01 | 0.21 ± 0.01 | 0.04 ± 0.04 | 0.12 ± 0.02 |
| conjunctions | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.99 ± 0.00 | 0.98 ± 0.01 | 0.02 ± 0.02 | 0.01 ± 0.00 |

"storing" gives L35's numbers to the digit: the same circuit and trials.

Brian2 stays the reference. Seed 0 of "bound" on Brian2 (Cython, 59 minutes): every program right (1.00),
later steps 1.00, invented 0.00. The same seed on the GPU: 1.00 but alternating 3 at 0.83, later steps 0.97,
invented 0.00, nothing 0.03. The two agree within one chain.

## What it shows

- **The when of the commitment was the fault.** Committed only while bound, each fact takes one unit, and the
  chains run on recruited units nearly as on units wired for every pair: first steps 0.99 against 1.00, later
  steps 0.89 against 0.99, chains of three steps 0.82 against 0.99. Committed while recruiting, the same circuit
  gives 0.28 to 0.70.
- **The control is untouched**: the network stops after the last slot (0.99) and at a dead end, and makes
  little up (0.04).
- **What is left are mostly silences at later steps** ("nothing" 0.07): a step under a relation changed, where
  the unit answers too weakly to drive what it taught.
- **The two phases now each do one thing.** Recruiting decides which unit, and nothing is learned or committed;
  binding learns and commits, and nothing competes. Each decision is cued from outside; only the residual's,
  whether to recruit at all, is the network's.

## Limits

- **Still a little below the conjunctions** at later steps (0.89 against 0.99) and in chains of three (0.82
  against 0.99).
- **A fact stored once only**, as in L32. Stored twice, on an audit, the residual rightly recruits nothing the
  second time, but the binding relearned without a driven unit spread through the associations (61 answers
  right of 192). Rate-selective learning fixes it on the audit; that is L37's.
- **The phases are cued from outside** (`store`, `bind`), as storing was in L27 to L35.
- **L34's limits otherwise hold**: nothing frees a unit, the pool is sized by hand.
- **On L32's clock**, not L33's.
