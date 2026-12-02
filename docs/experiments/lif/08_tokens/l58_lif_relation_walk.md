# Experiment L58: the relation chosen on the loop (`l58_lif_relation_walk.py`)

L56's walk took whatever link left the current token, until the answer was the goal. Here the question gives an
origin and a relation per step, as L50's questions do. At each step the walk follows the asked relation from the
token reached, and it stops after the last step; the answer is its result. Nothing is timed from outside but the
question.

## The circuit

L56's loop on L55's tokens (`l56.net_of(..., program=4)`, `program_part`), with:

- **The program.** Four slots, `prog_n_r`: a holding latch per step and relation (recurrence 1.3), set with the origin
  by `q_n_r`, reset by `again`.
- **The step reached.** A slot is available (`avail_n`) while it holds a relation and is not used. The first available
  slot (`first_n`, each available slot holding the later ones off, as L34's recruitment) gives the relation of the
  step, `rel_now_r`.
- **Noting and using a slot.**
  - The slot asked is noted at the ask: `now_n`, set by the ask channel while `first_n`.
  - It is used once the token reached is copied in: `used_n`, set by `moved` while `now_n`.
  - Because the slot is noted at the ask, its use cannot run on into the next slot while `moved` lasts.
- **The ask.** L56's channel, its drive of `ask_r` released by `rel_now_r` (2 mV through a gate with a hold of 90).
- **The stop.** It wins when fresh and the slot asked is the last one (`end`: `now_n` and no later slot available).
  It is vetoed while `moved` is on and while no answer is held. It sets `found`, and the answer is read at its onset.

**The leaks found while tuning**, each a setting in the code with its comment:
- *The ask's drive.* At L56's 3 mV the ask fired at 90 Hz and its `ar` gates at 200 Hz, which leaked through the links
  of the relation not asked. It is now 2 mV.
- *A leftover `fresh`.* A `fresh` left from the question before, back after `again`, stopped a question whose ask
  reached nothing. The stop now needs an answer held.
- *The stop before the next ask.* The stop won before the next ask: `fresh` fades after the copy while the next slot,
  already the last, sets `end`. `moved` now vetoes the stop.
- *Slots that faded.* At a recurrence of 1.0 a slot faded from 230 to 90 Hz in 1.2 s, and the last slot of a
  four-relation question went silent before its step. The slots now hold at 1.3 and are reset twice as hard.
- *Slots used up early.* `moved` and the ask channel leaked through the gates of slots not asked; held by their
  recurrence, the used latches grew to 30 to 100 Hz and used up a later slot early. They are now set at 20, and a used
  latch inhibits its slot at 15 instead of 150, so only a latch set in full (about 300 Hz) silences it. Turned round
  (the slot's own population as the source), the gates noted and used the slots asked too weakly.

**Tried first and dropped.** L51a's counter of places (`position_register`), moved by the copy: a place was copied too
weakly to win over the old one, and the next move counted from the old place, losing a step in three.

**Also found here: L54's cuts were not applied in L55.** L54's cuts (each ask through its own relation's links only)
were not carried into L55, so an ask also followed the other relation's links. L55 to L57 were run again with the
cuts carried over (see L55).

## Conditions

| Condition | What changes |
|---|---|
| selection | as above |
| any relation | the ask also drives both relations' asks (L56's walk): the lesion of the choice |
| content step | L56's content step under the same loop: each step finds the agent's tokens by content |
| no competition | the winner-take-all's inhibition cut |

## Questions and measures

**The questions.** L55's path X r1 A r2 B r3 A r2 C, three trials a seed, five questions after each, from X:
- **one**: r1 (answer A);
- **two**: r1 r2 (answer B);
- **four**: r1 r2 r3 r2 (answer C);
- **none**: two questions with a relation that leads nowhere, r1' (the other relation than r1) and r1 r2', whose
  answer is none.

**The measures.** The share of each kind of question found right: `found` held and the answer at its onset right. For
**none**, the share that end without `found`. **time** is the ms from start to `found` on the questions found right.
Settings were tuned on 8 tuning seeds, in about fifteen rounds of probes, and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L58_GPU=8`, 19 min for the four conditions on an RTX 4070), with
standard errors over seeds (`results/l58_lif_relation_walk_gpu.txt`):

| Condition | One | Two | Four | None | Time (ms) |
|---|---:|---:|---:|---:|---:|
| selection | 1.00 ± 0.00 | 0.82 ± 0.05 | 0.54 ± 0.07 | 0.82 ± 0.03 | 754 ± 41 |
| any relation | 1.00 ± 0.00 | 0.88 ± 0.04 | 0.57 ± 0.07 | 0.06 ± 0.02 | 721 ± 38 |
| content step | 1.00 ± 0.00 | 0.40 ± 0.05 | 0.18 ± 0.04 | 0.81 ± 0.02 | 498 ± 28 |
| no competition | 0.95 ± 0.02 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.97 ± 0.02 | 202 ± 2 |

**The relation chosen.** It shows in the questions with a relation that leads nowhere. The walk answers none to 0.82
of them; without the choice (any relation) it follows the link of the other relation and answers none to 0.06.

**On the path's own questions,** each token has one link out, so the choice changes nothing (any relation 0.88 and
0.57 on two and four steps, as selection's 0.82 and 0.54).

**What fails is the step reached.** The walk stops a step early or late on two-step questions (0.82) and on half of
the four-step ones (0.54). L56's walk to a goal, which needs no count, found the same goals at 0.97 and 0.93.

**Content step.** As before, it fails at the first A (0.40, 0.18).

**No competition.** It answers its first step (0.95) and then nothing; its "none" is high only because it never goes
on.


**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l58_lif_relation_walk_brian2_check.txt`, 74 min on
Brian2 for 16 runs): the gain of selection over any relation, paired by seed, on the questions with no answer +0.708 ± 0.042 on Brian2 against +0.792 ± 0.052 (difference −0.083 ± 0.063), at two steps 0.000 against −0.125 (difference +0.125 ± 0.108).

## Limits

- **The step reached rests on settings found against leaks.** Seven of them went into L58, on top of L56's five.
  The tracking fails on some seeds, which a four-step question shows most.
- **The program is given at once with the origin and held for the question.** It is a register of four slots, each a
  latch per relation: the question's relations are not given one at a time or read from a structure.
- **No question asks from a token in the middle of the path, or names a token.**
- **Functional markers only** (§9.3, §9.4).

## Then

L59: freeing decided by the network. Then pointers instead of wires (L60) and distributed codes (L61), roadmap item 7.
