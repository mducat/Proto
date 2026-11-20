# Experiment L34: units recruited by use (`l34_lif_recruited.py`)

L30 bound facts of several relations through a unit per pair (relation, object), wired in advance for every
pair. Its units grow as relations times objects, though most pairs are never used: in L30, 21 per role are
wired and 12 stored. Here a pool of units, none for a pair in advance, gives each pair a unit when a fact first
needs it. The units grow as the pairs stored, and a relation stored later takes units from the same pool.

A count model came first: units drawn at random, each taking a few objects and relations ("mixed selectivity",
which the essay named as the cheaper code), never beat a unit per pair at the same cost on a table of facts
(0.81 against 1.00 with 21 units, 0.94 against 1.00 with 120 for 20 objects and 6 relations). A table is
dense, so every pair in use needs units of its own. The saving lies in not wiring the pairs never used.

## The circuit (L30's, with a fourth relation, and)

- **A recruited pool per role** (`recruited_pool`, a new motif): `pp` for the agents, `ap` for the patients,
  18 units each (as many as the pairs stored). Each unit has plastic synapses (the triplet rule) from the
  role's items and from the relation items; they start at 0.
- **Recruiting**, while `store` is on (learning off):
  - **The residual** (`pp_new`): `store` excites it and every unit inhibits it, so it fires if no unit answers
    the pair held.
  - **The candidates** (`pp_c{j}`, one per unit): the residual drives them, and each holds the later ones off,
    so the first free one wins. This is the deterministic form of the allocation of memories to the most
    excitable neurons (Josselyn and Frankland 2018).
  - **Two latches**: the winner sets `fresh` (recruited for this pair) and `com` (committed). `fresh` holds
    every candidate off (one unit per pair) and drives its unit, whose firing silences the residual; `com`
    holds its candidate off for good.
- **Binding**, with learning on and `store` off: the unit driven by its fresh latch fires while the relation
  and the object are held, and its synapses from them saturate. The other units are silent and learn nothing.
  L28's associations learn from the units.
- **`clear`** empties the fresh latches at each fact and question; **`wipe`** empties the committed ones at
  the start (latches can start lit).

A fact: clear (100 ms), rest (50), the relation (200), rest (100), the first object with its role's cue (200),
rest (100), the second (200), rest (100); recruit (`store`, 300); bind (learning on, 300); rest (200).

## Trials

- **Storing:** L30's twelve facts (r0 and r1 on objects 0 to 5), then six facts of r2, stored after in the same
  pool. Each object is the agent of one fact of r2 and the patient of one, never acting on itself, nor on what
  it acts on under r0 or r1. r3 is never stored, nor the seventh object.
- **Questions**, learning off, in a random order: each object of a fact in each role under r0 to r2 (36), the
  seventh object under r0 both ways (2), and objects 0 to 5 under r3 (6). A question and an answer as in L30.

## Conditions

| Condition | What changes |
|---|---|
| recruited | as above |
| no commitment | a unit taken can be taken again (the committed latches' holds removed) |
| no priority | the free candidates all compete (their holds on the later ones removed) |
| small pool | 12 units per role, as many as the pairs of r0 and r1: none left for r2 |
| conjunctions | L30's code: a unit per pair wired in advance, 28 per role (4 relations, 7 objects) |

## Measures

- **By agent, by patient:** share of the questions about a fact of r0 or r1 answered right, asked after r2 is
  stored.
- **New relation:** share of the questions about a fact of r2 answered right.
- **Other:** share of the questions about a fact answered with another relation's object.
- **Silent object, silent relation, self:** as in L30; the relation never stored is r3.
- **Units per pair:** the units committed at the end, per pair stored (1: a unit each). For the conjunctions,
  the units wired per pair stored (28 / 18).

## Results

20 seeds on the GPU (`L34_GPU=50`: the 100 runs as two networks of 50, 7 minutes), with standard errors over
seeds.

| Condition | By agent | By patient | New relation | Other | Silent object | Silent relation | Self | Units per pair |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| recruited | 0.86 ± 0.02 | 0.83 ± 0.04 | 0.81 ± 0.04 | 0.08 ± 0.01 | 0.95 ± 0.03 | 0.91 ± 0.03 | 0.03 ± 0.01 | 0.94 ± 0.03 |
| no commitment | 0.16 ± 0.01 | 0.13 ± 0.02 | 0.15 ± 0.02 | 0.32 ± 0.01 | 1.00 ± 0.00 | 0.97 ± 0.01 | 0.18 ± 0.01 | 0.06 ± 0.00 |
| no priority | 0.17 ± 0.02 | 0.14 ± 0.02 | 0.10 ± 0.01 | 0.21 ± 0.02 | 0.28 ± 0.09 | 0.10 ± 0.03 | 0.36 ± 0.02 | 0.23 ± 0.02 |
| small pool | 0.77 ± 0.03 | 0.75 ± 0.04 | 0.35 ± 0.03 | 0.22 ± 0.01 | 0.75 ± 0.08 | 0.79 ± 0.04 | 0.05 ± 0.01 | 0.67 ± 0.00 |
| conjunctions | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.56 ± 0.00 |

Brian2 stays the reference. Seed 0 of "recruited" on Brian2 (Cython, 7 minutes) against the same seed on the
GPU: by agent 1.00 against 0.83, by patient 0.67 against 0.83, new relation 0.75 against 0.92, other 0.08
against 0.03, silent relation 0.83 on both, silent object 0.50 against 1.00, 0.94 units per pair against
1.00. The two draw the same synapses but not the same noise; one seed's answers move by a few questions, within
the spread across seeds (a standard deviation of about 0.1 to 0.15 on each measure).

## What it shows

- **Facts are bound by units the network gives them as it needs them.** With no unit wired for a pair, 18 pairs
  per role took 0.94 units each, against 1.56 wired by the conjunctions. Questions about the first two relations
  are answered right at 0.83 to 0.86, and about the relation stored later, from the same pool, at 0.81. A
  relation never stored is mostly silent (0.91), as is an object never stored (0.95).
- **It costs accuracy.** The conjunctions answer every question right. Here the errors are of two kinds:
  - silences, when the unit of the pair answers but too weakly to drive what it taught;
  - another relation's answer (0.08), when a unit took two pairs, or a unit of the same object under another
    relation answered as well.
- **Each part is needed for what it does.**
  - With no commitment, the first unit is taken again for every pair: one unit holds almost all the facts
    (0.06 units committed per pair). Answers fall to 0.13 to 0.16, and a third give another relation's object.
    The silences stay (1.00 and 0.97): the one unit, bound to many pairs, doesn't answer an object or a
    relation it never held.
  - With no priority, the free candidates all compete: few units are committed (0.23 per pair), most facts get
    no unit of their own, and answers fall to 0.10 to 0.17. Nothing is silent any more (0.10 and 0.28), and a
    third of the answers give the object given.
  - With a pool of 12, the units run out at the end of r0 and r1. Those are recalled about as well (0.75 and
    0.77), and r2's facts, with no unit left, mostly aren't (0.35). A full pool doesn't overwrite what it holds;
    it fails to store what comes after.

## What had to be found

The pool was found on probes of the pool alone (6 to 18 units, 4 and 12 pairs, 6 to 8 seeds, many settings at
once on the GPU), then of L34 (3 to 4 seeds):
- **Competing candidates with equal input never chose.** A winner-take-all among identical candidates is
  symmetric, and noise alone didn't break it. Hence the priority order.
- **In one phase, recruiting, committing and learning raced each other.** If the unit learned fast, it
  silenced the residual before its latch was set; if slowly, a second unit was recruited. And a committed unit
  that half-matched the pair (the same relation) fired a little and learned the new object. Hence two phases:
  recruit with learning off, then bind with the recruited unit alone driven.
- **The latches started lit**, so `wipe` empties them at the start. A fresh latch strong enough to hold after
  a brief set ran away and outlived `clear` until its feedback inhibition was tripled (24 mV), as L32's halt
  latch needed.
- **Two units were recruited for a pair** at the first settings, one of them shared with the next pair. The
  fresh latch's hold on every candidate and the candidates' holds on the later ones at 60 mV (not 20) stopped it.
- **A unit answers its pair at about 30 Hz** through its learned synapses, against a conjunction's relay.
  The associations learning from the pools saturate at 28 mV, not L28's 16, without which most answers were
  silent.
- **Slow (NMDA) learned synapses**, supralinear for coincident inputs, were tried for a sharper coincidence:
  no gain at this setting. `plastic(..., slow=True)` stays in the library, on the GPU too.

## Limits

- **Less accurate than the conjunctions**: 0.81 to 0.86 against 1.00. A unit's answer through its learned
  synapses is weak (about 30 Hz), and a whole pair beats a half by about a factor of two only. A sharper
  coincidence (dendritic, or learned with a threshold that rises) is left to find.
- **A pair stored twice takes a second unit** on the probes: a learned unit's graded answer doesn't silence the
  residual cleanly. L30's trials present each fact once, so it isn't measured here; facts repeated over a life
  would fill the pool.
- **Recruitment is cued from outside**, in two phases (`store`, then learning on), as storing was in L27 to L30.
  The residual decides whether to recruit, not when.
- **The pool is sized by hand** (18 per role), and nothing frees a unit: a full pool stores nothing more.
- **Three populations a unit** (the unit, its candidate, two latches with their inhibition): the saving is in
  units per pair, not in neurons. It grows with the share of pairs never used; here, 18 of 28.
- **Settings by hand**, on probes of 3 to 8 seeds; the pool works in a narrow range (see above).
- **Not yet in the chains** (L31 to L33), which still use L30's conjunctions.
