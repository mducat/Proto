# Experiment L40: the path search on recruited units (`l40_lif_recruited_search.py`)

L39 found paths of two steps by trying the four programs of two relations, on L30's conjunctions: a unit per
pair (relation, object), wired in advance. L36 bound facts with units recruited by use, committed only while
bound, and L32's chains ran on them nearly as surely as on the conjunctions. Here the search runs on them: each
try reads two recruited units in turn, one per step, and the comparison with the goal is made on what the second
returns. It brings together the two lines of L34 to L39: units given to the facts as they come, and a step
chosen by its outcome.

## The circuit (L39's, and)

- **L36's pools in place of L30's conjunctions**, through the hooks in L30's and L39's nets
  (`l39.net_of(..., binding=...)`, L35's binding): `pu` for the agents, `au` for the patients (L39's pointer over
  the programs is `pp`), 12 units each, the commitment gated by `bind`.
- **The inputs `store`, `wipe` and `bind`**, as in L36.

A fact is stored in L36's two phases: after the second object, rest (100 ms), recruit (`store`, 300), bind
(`bind` and learning on, 300), rest (200); `wipe` empties the committed latches at the start. The questions, the
search and the measures are L39's.

## Conditions

| Condition | What changes |
|---|---|
| recruited | as above |
| conjunctions | L39's circuit and its conjunctions, on the same trials (`store`, `wipe` and `bind` cue nothing) |
| no commitment | the recruited pools, the committed latches' holds removed |

## Results

20 seeds on the GPU (`L40_GPU=30`, the 60 runs as two networks of 30, 11 minutes), with standard errors over
seeds.

| Condition | Linked | Wrong | Unlinked | Tries |
|---|---:|---:|---:|---:|
| recruited | 0.75 ± 0.04 | 0.00 ± 0.00 | 1.00 ± 0.00 | 2.31 ± 0.07 |
| conjunctions | 0.86 ± 0.03 | 0.00 ± 0.00 | 1.00 ± 0.00 | 2.28 ± 0.07 |
| no commitment | 0.02 ± 0.01 | 0.07 ± 0.02 | 0.89 ± 0.03 | 2.43 ± 0.37 |

"conjunctions" gives L39's 0.86 on the same trials, with the two phases of storing.

Brian2 stays the reference. Seed 0 of "recruited" on Brian2 (Cython, 41 minutes): linked 0.75, wrong 0.00,
unlinked 1.00; the same seed on the GPU: 1.00, 0.00, 1.00. Three paths of twelve differ, within the spread
across seeds (a standard deviation of about 0.18 on "linked"): the two draw the same synapses but not the same
noise, which decides a recruitment here and there, as in L35.

## What it shows

- **The network finds paths through facts it gave units to as they came.** On recruited units the search finds
  0.75 of the paths of two steps, against 0.86 on units wired for every pair, in as many tries. It never keeps a
  program that doesn't reach the goal, and ends with nothing when none does (1.00), as on the conjunctions.
- **The gap is the one the chains showed.** A try reads two recruited units in turn; L36's later steps were right
  at 0.89 against 0.99, and here a path is found at 0.75 against 0.86. A step on a recruited unit is a little
  less sure, and the search, like a chain, multiplies its steps.
- **Without commitment nothing is found** (0.02): one unit takes every pair, as in L34 to L36, and the search
  reads it at every step. It is the only condition that keeps a program not reaching the goal (wrong 0.07).

## Limits

- **Below the conjunctions** (0.75 against 0.86): a step on a recruited unit is less sure (L36).
- **L39's limits hold**: four programs in a fixed order, two steps, patient-of only, the clock and the loading
  from outside.
- **L36's hold too**: the phases of storing cued from outside, nothing frees a unit, the pool sized by hand,
  each fact stored once (L37's learning for facts met again isn't used here).
- **Settings by hand**: L36's and L39's, unchanged.
