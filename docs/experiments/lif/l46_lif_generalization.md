# Experiment L46: L45's circuit, as it stands, on tasks it was not tuned on (`l46_lif_generalization.py`)

From L40 to L45, each experiment traced a failure with a probe and added a wire, a register or a loop, set by hand
on the GPU, on L42's facts (12 facts of two relations over six objects) and on the seeds it reported. Here nothing
is set: L45's circuit runs on facts it never saw, on seeds never used for tuning (`REPORT_SEEDS`, 100 to 139).

## The tasks

The circuit's wiring is drawn from the number of objects and relations (`l30.IN_FACTS`, `l30.STORED`, read from
`L30_IN_FACTS` and `L30_STORED`): an object's places, registers and items, a relation's leads, one recruited unit
per fact in each pool, one program per pair of relations. Each relation is a permutation of the objects in facts
with no fixed point, and no two relations agree on any object.

| Task | Objects in facts | Relations | Facts | Units per pool | Programs | Questions per seed |
|---|---:|---:|---:|---:|---:|---:|
| as tuned | 6 | 2 | 12 | 12 | 4 | 17.6 (14.9 linked) |
| more objects | 9 | 2 | 18 | 18 | 4 | 36.5 (27.5 linked) |
| more relations | 6 | 3 | 18 | 18 | 9 | 12 (all linked) |

"as tuned" is L45's task on new seeds. With three relations, a pair of objects is linked by some path of two steps
almost always, so the questions with no path are left out of that task.

**Not run: paths of three steps.** The number of steps is not drawn from the task: the clock has two steps, and
each program is a pair of relations wired in advance. A path of three steps needs new wiring (eight programs for
two relations, 27 for three), so the circuit cannot be run on it as it stands. That is a result: the length of a
path is set by the wiring, not by the network (roadmap, "one step repeated"). Nor is another question form run,
for the same reason: the question's form is wired too.

## Conditions

| Condition | What changes |
|---|---|
| amplified | L45's circuit |
| no teacher | L42's lesion: the wave learns nothing, the guided try writes no relation, and the programs follow in their fixed order, each step's unit amplified |

## Measures

L42's (linked, wrong, unlinked, tries, first, map, crossed, extra), and *none*: the linked questions per seed that
end on nothing.

## Results

40 report seeds on the GPU (`L46_GPU=20`), with standard errors over seeds.

| Task | Condition | Linked | Wrong | Unlinked | Tries | First | Map | Crossed | Extra | None |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| as tuned | amplified | 0.95 ± 0.01 | 0.02 ± 0.01 | 0.93 ± 0.03 | 1.39 ± 0.06 | 0.78 ± 0.03 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.01 ± 0.01 | 0.40 ± 0.12 |
| as tuned | no teacher | 0.97 ± 0.01 | 0.01 ± 0.00 | 0.98 ± 0.01 | 3.33 ± 0.04 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.06 ± 0.01 | 0.00 ± 0.00 | 0.38 ± 0.13 |
| more objects | amplified | 0.93 ± 0.01 | 0.02 ± 0.00 | 0.93 ± 0.01 | 1.48 ± 0.04 | 0.75 ± 0.02 | 0.99 ± 0.01 | 0.12 ± 0.02 | 0.11 ± 0.07 | 1.45 ± 0.36 |
| more objects | no teacher | 0.93 ± 0.02 | 0.01 ± 0.00 | 0.98 ± 0.01 | 3.43 ± 0.02 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.11 ± 0.01 | 0.00 ± 0.00 | 1.52 ± 0.39 |
| more relations | amplified | 0.95 ± 0.01 | 0.04 ± 0.01 | - | 1.34 ± 0.07 | 0.84 ± 0.02 | 0.99 ± 0.01 | 0.24 ± 0.03 | 0.07 ± 0.03 | 0.20 ± 0.07 |
| more relations | no teacher | 0.97 ± 0.01 | 0.02 ± 0.01 | - | 4.05 ± 0.08 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.10 ± 0.01 | 0.00 ± 0.00 | 0.05 ± 0.03 |

Paths found, against "as tuned" (not paired: each task draws its own facts), and the teacher paired seed by seed:

| Task | amplified − as tuned | no teacher − as tuned | amplified − no teacher (paired) |
|---|---:|---:|---:|
| as tuned | | | −0.017 ± 0.011 |
| more objects | −0.021 ± 0.018 | −0.032 ± 0.020 | −0.006 ± 0.008 |
| more relations | −0.002 ± 0.016 | +0.004 ± 0.015 | −0.023 ± 0.015 |

The linked questions, by the kind of program that reaches C (with three relations, the programs repeating their
relation are three of nine):

| Task | Condition | Found by the guided try: programs repeating their relation | changing it | Wrong guided tries (repeating) | Found by the programs after | None (seeds) |
|---|---|---:|---:|---:|---:|---:|
| as tuned | amplified | 222 / 262 | 246 / 334 | 14 (13) | 98 | 16 (11) |
| as tuned | no teacher | 0 / 262 | 0 / 334 | 0 | 576 | 15 (9) |
| more objects | amplified | 406 / 507 | 417 / 594 | 20 (17) | 199 | 58 (23) |
| more objects | no teacher | 1 / 507 | 0 / 594 | 0 | 1027 | 61 (24) |
| more relations | amplified | 50 / 58 | 353 / 422 | 17 (15) | 52 | 8 (7) |
| more relations | no teacher | 0 / 58 | 0 / 422 | 0 | 466 | 2 (2) |

Unlinked questions answered with a path: "as tuned" 9 of 109 amplified, 3 without the teacher; "more objects" 25 of
360 and 7.

**Where the misses of "more objects" fall.** Spread evenly through the run (17, 20, 18 and 24 of the linked
questions in each quarter, amplified) and over the objects (7 % of the questions on objects 6 to 8, 7 % on 0 to 5):
neither a drift over a run twice as long nor the objects added.

**A probe of "more objects"** (amplified, 12 of the 23 seeds with a linked question ending on nothing, every phase
of every try read on the GPU). Of the 34 linked questions that end on nothing there, by what the programs that
should reach C did:

| What the right programs did | Questions |
|---|---:|
| A not the agent: the guided try's B stays in the agent role through every try | 11 |
| B not copied as the agent after the first step | 8 |
| the first step's answer wrong or silent | 9 |
| B not copied, or the first step wrong (two programs) | 1 |
| the second step's answer wrong | 3 |
| C reached, not detected | 2 |

- **The agent held too long.** In 11 questions the guided try copies B into the agent role, at about 150 Hz, and
  the clear at its end leaves it at 28 to 58 Hz (the median of the other questions is 20). Each restore then fails
  to bring A back, though the origin register holds it at about 40 Hz, and every program starts from B. L45's
  probe, on six objects, did not show it.
- **The copy and the first step.** In 9 questions B is not copied as the agent; in 9 the first step answers
  another object: in some, the object of the other relation; on one seed, a patient held from try to try beside the
  right one; on another, a unit bound to the wrong patient, recalled at 360 Hz with the right relation.

The misses are those of the holds and clears set at fixed times, met more often over 37 questions than over 18, not
of the recall or of the wave: the map is still 0.99, and what crosses grows only to 0.12.

Each task took, on the GPU in networks of 20: "as tuned" about 1.5 h, "more objects" about 3.8 h (25.8k neurons,
685 s simulated a seed), "more relations" about 2.2 h (24.4k neurons, 410 s).

## What it shows

- **On new seeds, the circuit does what it did.** On L42's task, on seeds it was never set on, it finds 0.95 of the
  paths in 1.39 tries (L45: 0.94 in 1.37), and without the teacher 0.97 (L45: 0.95). The settings were not fitted
  to the seeds they were found on.
- **More relations: it holds.** With three relations, 18 facts and nine programs, it finds 0.95 of the paths in
  1.34 tries, as on two; without the teacher 0.97, in 4.05 tries of nine. The guided try finds 0.84 of the paths
  first, more than on two relations, and the linked questions ending on nothing are fewer (0.20 a seed). What
  grows is what the wave crosses: 0.24 of the stored facts have a second link, against 0.08, and the wrong guided
  tries rise a little (17 against 14, on fewer questions).
- **More objects: a little less.** With nine objects and 18 facts, 0.93 of the paths in both conditions, 0.02 to
  0.03 below "as tuned" (about one and a half standard errors). The linked questions ending on nothing double per
  question (58 of 1101 against 16 of 596). A probe traces most of them to the roles' holds and clears, set at fixed
  times by the clock: the guided try's B left in the agent role so that A is never restored (11 of 34), B not
  copied (9), and the first step's answer wrong (9). The recall and the wave scale: the map stays at 0.99.
- **The teacher still buys speed, not paths**, in every task: the guided search finds as many paths as the
  exhaustive one, or slightly fewer (−0.006 to −0.023), in a third of the tries; with nine programs, in 1.34 tries
  against 4.05. It answers unlinked questions more often (0.93 against 0.98).
- **The length of a path is wired.** Paths of three steps and another question form cannot be asked of the circuit
  as it stands; this, more than the numbers above, is where it stops being general.

## Limits

- **Small sizes.** Nine objects and three relations are 1.5 times L42's; how the misses grow further is not known.
  Each object adds its places, registers and items, each relation a program per relation: the wiring grows as the
  objects and as the square of the relations, by hand.
- **One length and one question form**, both wired.
- **Not paired across tasks**: each task draws its own facts, so a difference between tasks of 0.02 is within
  about one and a half standard errors.
- **Not checked on Brian2.** The next statistical check (about 8 seeds) is due after this experiment
  (`docs/tools.md`).
- **What L45 takes, L46 takes too**: the three times of binding cued from outside, `explore` from outside, the
  wave's time set by the clock, ties at A left to the relation register, the settings by hand.
