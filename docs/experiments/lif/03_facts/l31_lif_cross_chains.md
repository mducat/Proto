# Experiment L31: recalls chained across relations (`l31_lif_cross_chains.py`)

L29 chained recalls on facts of one relation, and L30 bound facts of several relations by conjunctions. Here a
chain asks each step under a relation of its own: "who hit the one A helped?" needs the patient of A under
"helps" recalled and put in the patient's place, the relation held changed to "hits", and the agent asked
for. The object must stay held in its role while the relation changes.

## The circuit (L30's, and)

- **L29's result register and copies**, as they were: `res_k` written from the answer while `take` is on,
  and gates from it into the agent register (`copy_agent`) and the patient register (`copy_patient`), the
  other role cleared meanwhile. Their gates read through depressing synapses (L29's values).
- **`clear_rel`**, which empties the relation register alone (15 mV). L30's `clear` empties the roles too,
  so it can't be used between steps.

A step, on a clock given from outside: clear the result (100 ms), rest (50), the question (200, `take` on for
its last 100), rest (100), copy into the role the next question gives (200), rest (100), clear the relation
(100), the next relation with its cue (200), rest (100).

## Trials

The facts are L30's: twelve facts of two relations, each a permutation of objects 0 to 5 with no object
acting on itself and no object acting on the same object under both, each stored once. The third relation
is never stored. Then, learning off, for each of the six objects, six chains (36 per seed, in a random order):

| Chain | Steps | What it tests |
|---|---|---|
| same 2 | patient of under r0, then under r0 | L29's chain, on L30's circuit |
| mixed 2 | patient of under r0, then under r1 | a change of relation |
| mixed back 2 | agent of under r1, then under r0 | the same, the other way |
| mixed there and back | patient of under r0, agent of under r1 | never gives A back (under one relation it would) |
| alternating 3 | patient of under r0, r1, r0 | two changes in a row |
| dead end | patient of under r0, then under r2 | the second step under a relation never stored: no answer |

A chain starts with clear (100 ms), rest (50), its first relation with its cue (200), rest (50), the object
with its role's cue (200), rest (100). An answer: the object whose answer population fires most over the last
150 ms of the question, above 5 Hz.

## Conditions

| Condition | What changes |
|---|---|
| chains | as above |
| relation kept | the relation is never changed: the first one is held through the chain (the same clock, with no inputs) |
| relation ignored | L30's lesion: the conjunctions open whatever the relation |
| no result | L29's lesion: the copy reads the answer itself while the question is on |

## Measures

- **Same 2, mixed 2, mixed back 2, mixed there and back, alternating 3:** share of the chains whose every
  step is right.
- **Dead end:** share of the dead ends whose second step gets no answer (their first is counted in step 1).
- **Step 1:** share of first steps right.
- **Later:** share of the later steps right (those with an answer to give: all but the dead ends' second).
- **After a switch, after the same:** the same, for the steps whose relation differs from the step before,
  and for those under the same relation.
- **Old relation:** share of the later steps after a switch answered as the relation before would answer.
- **Nothing, stuck:** share of the later steps with no answer, or with the previous step's answer again.

## Results

20 seeds, with standard errors over seeds.

| Condition | Same 2 | Mixed 2 | Mixed back 2 | There and back | Alternating 3 | Dead end |
|---|---:|---:|---:|---:|---:|---:|
| chains | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| relation kept | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| relation ignored | 0.25 ± 0.03 | 0.24 ± 0.03 | 0.28 ± 0.03 | 0.23 ± 0.03 | 0.08 ± 0.02 | 0.00 ± 0.00 |
| no result | 0.17 ± 0.03 | 0.13 ± 0.03 | 0.18 ± 0.02 | 0.00 ± 0.00 | 0.02 ± 0.01 | 1.00 ± 0.00 |

| Condition | Step 1 | Later | After a switch | After the same | Old relation | Nothing | Stuck |
|---|---:|---:|---:|---:|---:|---:|---:|
| chains | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| relation kept | 1.00 ± 0.00 | 0.17 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.85 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| relation ignored | 0.49 ± 0.02 | 0.30 ± 0.02 | 0.30 ± 0.02 | 0.30 ± 0.04 | 0.33 ± 0.01 | 0.00 ± 0.00 | 0.01 ± 0.00 |
| no result | 1.00 ± 0.00 | 0.12 ± 0.01 | 0.11 ± 0.01 | 0.17 ± 0.03 | 0.01 ± 0.00 | 0.78 ± 0.03 | 0.02 ± 0.01 |

The run takes 64 minutes (Brian2, Cython, 80 runs; see `docs/tools.md`). On the GPU (`L31_GPU=1`, the 80 runs as
one network, `proto.lif.sim.gpu`) it takes 5 minutes, and every measure falls within these standard errors: 0.99 ±
0.01 for the mixed back chains and the dead ends, 1.00 elsewhere for chains; relation kept, 0.84 ± 0.01 old
relation; relation ignored, 0.49 ± 0.02 first steps; no result, 0.76 ± 0.03 nothing (`results/l31_lif_cross_chains_gpu.txt`).

## What it shows

- **Recalls chain across relations.** Every chain is right at every step, whether its relation changes
  between steps or not, once or twice in a row, forward, backward, or there and back; the dead end's second
  step, under a relation never stored, gets no answer every time. The object copied stays held in its role
  while the relation is cleared and changed: L29's clock and L30's circuit compose with one input added
  (`clear_rel`), and nothing was tuned for it.
- **The relation changed is what answers.** With the relation kept, the chains under one relation stay right
  (same 2, after the same 1.00), and every step after a planned change is wrong (0.00): it is answered as the
  relation before would answer (old relation 0.85; the rest are the alternating chains' third steps, which
  follow on from an answer already wrong, so that the old relation's answer, counted from the right one,
  can't match). The there-and-back chains then give the object back, as L29's do; the dead ends go on under
  r0 and answer.
- **Each lesion fails as in its own experiment.**
  - With the conjunctions open whatever the relation (L30's lesion), half of the first steps are right (both
    answers fire, one gets through), and the chains fall near the product of their steps (0.25 for two,
    0.08 for three); the relation never stored is answered as the others (dead end 0.00).
  - Without the result register (L29's lesion), the first step is right and the chain is lost after it:
    0.78 of later steps get no answer. Its dead ends are right only because nothing answers anyway.

## Limits

- **The program is given from outside**, as in L29: which question, under which relation, where the answer
  goes, and the clock. The network carries out an inference across relations; it doesn't choose one (C8).
- **No branching, no stop or answer check**, as in L29. A dead end gives no answer, but nothing in the network
  reads that silence: a longer chain would go on from nothing.
- **Small and easy**, as L30: seven objects, two relations stored, each object in one fact per role and
  relation.
- **Settings by hand:** L29's and L30's, unchanged; `clear_rel` at 15 mV, as the other clears. None was tuned
  for L31.
