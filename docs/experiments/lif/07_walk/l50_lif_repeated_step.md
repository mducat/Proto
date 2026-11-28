# Experiment L50: one step repeated in place of the programs listed (`l50_lif_repeated_step.py`)

Run on the GPU on the 40 report seeds through the suite. The design agreed is `docs/design/one_step_repeated.md` (roadmap item 3), on L45's circuit
(item 2: L45's registers, not L49's, for now).

From L39 to L49 a path is found by trying programs wired in advance. A program is a pair of relations on the try
pointer `pp`, and a try has two steps. The programs grow as R^k, and a path of three steps cannot be asked (L46).
L41's wave already sets, at every object it reaches, a pointer to the relation that leads one step closer to the
goal, and the guided try follows them. Here the guided try's step is the only one, applied again and again until
the goal: the length of a path is not wired.

## The circuit (L45's, and)

No setting is changed. Two things change in the wiring and the clock:
- **The hit at every step.** Every step after the first asks through `T_ask2`, whose gate counts the hit (L39's),
  and takes its answer (`T_take`) so that it can be copied into the agent's role for the next step.
- **No programs.** `start` sets the try pointer on its first place, and nothing moves it (no `T_next`, no
  `T_settle`). The programs' gates and the end place stay shut, and every step is the guided try's: the relation
  written is the one the pointers at the agent lead to (`go_r`, L42 and L43), at the origin restored for the first
  step (`T_rel1`) and at the answer copied in for the next (`T_rel2`).

L45's loop on the step's unit is shut by the try pointer's first place, as in L45, so it stays shut here. The step's
unit is amplified by the guide's own loop, the pointer's relay. The design's "no loop" lesion therefore has nothing
to remove, and is replaced by "no copy" below.

## Trials

L42's storage, on the same draws. A question: L41's loading, the goal, 600 ms for the wave, start, then up to
`CYCLES` steps (4):

| Step | Ticks |
|---|---|
| first | clear the agent (100 ms), the origin back as agent (200), clear the relation (100), the relation (`T_rel1`, 200), clear the result (100), ask (200), ask and take (100), rest (100) |
| each next | clear the agent (100), copy the result in as agent (200), rest (50), clear the relation (100), the relation (`T_rel2`, 200), rest (50), clear the result (100), ask, the hit counted (300), ask and take (100), rest (100) |

A walk ends on `found`, which holds the clock off, or after four steps. A walk with no pointer at its agent writes
no relation and ends on nothing (L32's dead end); the way back is item 4's. A question takes at most 6.8 s, against
about 17 s for L45's six tries.

**Tasks** (through the suite, `proto.lif.suite`): "as tuned" and "mirror" ask L39's questions, the same draws as
L45's, so that a run pairs with L45 question by question. "three steps" (`SUITE_STEPS=3`) asks the pairs at a
distance of exactly three, and for each origin one object that no walk of up to four steps reaches, if there is one
(on 6 of the 40 report seeds there is no pair at a distance of three, and on none an object out of reach).

A question's answers are the walks that first reach C at their last step, of up to four steps. On the two-step
task, the objects L39 counts unlinked (no program of two reaches them) are all three steps away on the report
seeds (109 questions), with two relations on six objects. They are linked here and counted apart (`farther`), so
that `linked` stays comparable with L45's.

## Conditions

| Condition | What changes |
|---|---|
| repeated step | as above |
| no teacher | L42's lesion: the wave learns nothing and no pointer is set; no relation is written and every walk ends on nothing at its first step. It says that the walk is the pointers', not the clock's |
| no copy | the result isn't copied into the agent's role: the walk cannot pass its first step. It says that a path found is compounded from steps |

The reference, L45's programs, is its own run, compared through the suite (`--against
l45_lif_amplified_steps:amplified`): paths found paired by seed, and the linked questions found there and missed
here.

## Measures

- **linked**: share of the questions at the task's distance given a walk that reaches C.
- **wrong**: share of the questions with a walk, `found` firing on relations that don't lead to C.
- **unlinked**: share of the questions no walk reaches answered none. On six objects there are no such questions
  on the report seeds, so a dead end is tested only through the lesions ("no teacher", "no copy").
- **farther**: share of the questions further than the task's distance (up to four steps) found.
- **steps**: steps taken less the fewest, for the walks found right.
- **loops**: share of the linked walks whose relations held lead back to an object already walked.
- **map, crossed, extra**: L42's.

The walk is read from the relation held at each step's ask, while the clock lets it through. With the suite: none
(linked questions ending on nothing), and systematicity (mirror against as tuned, question by question).

## Done when

On the report seeds, paths of three steps are found with no setting changed from two, at a rate near the compound
of a step's (0.95 per step gives about 0.86 over three), with the lesion of the wave at zero.

## Results

The suite on the 40 report seeds (100 to 139), on the GPU in batches of 10, after the check of the GPU against Brian2
(85 min for the three tasks). Means with standard errors over seeds; `none` is the questions with a walk per seed
that end on nothing. `unlinked` is left out: on six objects no question is out of reach.

**As tuned** (paths of two steps, L45's questions):

| Condition | Linked | Wrong | Farther | Steps | Loops | Map | Crossed | Extra | None |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| repeated step | 0.80 ± 0.03 | 0.07 ± 0.01 | 0.64 ± 0.05 | 0.03 ± 0.01 | 0.08 ± 0.02 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.01 ± 0.01 | 2.65 ± 0.41 |
| no teacher | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | 0.59 ± 0.07 | 0.00 ± 0.00 | 0.06 ± 0.01 | 0.00 ± 0.00 | 17.62 ± 0.15 |
| no copy | 0.05 ± 0.01 | 0.08 ± 0.01 | 0.02 ± 0.01 | 0.06 ± 0.05 | 0.57 ± 0.04 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.01 ± 0.01 | 15.38 ± 0.32 |

**Mirror** (every fact reversed):

| Condition | Linked | Wrong | Farther | Steps | Loops | Map | Crossed | Extra | None |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| repeated step | 0.82 ± 0.02 | 0.08 ± 0.01 | 0.68 ± 0.05 | 0.02 ± 0.01 | 0.07 ± 0.01 | 1.00 ± 0.00 | 0.09 ± 0.01 | 0.02 ± 0.01 | 2.20 ± 0.31 |
| no teacher | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | – | 0.58 ± 0.08 | 0.00 ± 0.00 | 0.06 ± 0.01 | 0.00 ± 0.00 | 17.57 ± 0.15 |
| no copy | 0.06 ± 0.01 | 0.08 ± 0.01 | 0.01 ± 0.01 | 0.07 ± 0.05 | 0.57 ± 0.04 | 1.00 ± 0.00 | 0.09 ± 0.01 | 0.02 ± 0.01 | 15.30 ± 0.30 |

**Three steps** (the pairs at a distance of exactly three; 34 seeds have one):

| Condition | Linked | Wrong | Steps | Loops | Map | Crossed | Extra | None |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| repeated step | 0.63 ± 0.05 | 0.16 ± 0.04 | 0.05 ± 0.03 | 0.10 ± 0.04 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.00 ± 0.00 | 0.70 ± 0.15 |
| no teacher | 0.00 ± 0.00 | 0.00 ± 0.00 | – | 0.58 ± 0.08 | 0.00 ± 0.00 | 0.06 ± 0.01 | 0.00 ± 0.00 | 3.10 ± 0.31 |
| no copy | 0.01 ± 0.01 | 0.13 ± 0.04 | 1.00 (one walk) | 0.60 ± 0.06 | 1.00 ± 0.00 | 0.08 ± 0.01 | 0.00 ± 0.00 | 2.65 ± 0.29 |

**Systematicity** (mirror against as tuned, question by question, 692 pairs):

| Condition | Mirror − as tuned | Agree | Chance |
|---|---:|---:|---:|
| repeated step | +0.017 ± 0.019 | 0.73 ± 0.03 | 0.70 ± 0.02 |
| no teacher | 0.000 ± 0.000 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no copy | +0.001 ± 0.012 | 0.91 ± 0.01 | 0.91 ± 0.01 |

**Against L45** (`--against l45_lif_amplified_steps:amplified`; L45's suite run on the same 40 seeds, 153 min: as tuned
0.95 ± 0.01 of the paths, mirror 0.95 ± 0.01, agree 0.91 against chance 0.91). Paths found, paired by seed;
"lost" is L45's linked questions found there and missed here, "gained" the questions found here that L45 found
not or didn't count linked (its unlinked objects three steps away, `farther` here):

| Task | Condition | L50 − L45 | Lost | Gained |
|---|---|---:|---:|---:|
| as tuned | repeated step | −0.152 ± 0.025 | 102 | 82 |
| as tuned | no teacher | −0.950 ± 0.011 | 566 | 0 |
| as tuned | no copy | −0.896 ± 0.014 | 534 | 3 |
| mirror | repeated step | −0.136 ± 0.019 | 95 | 87 |
| mirror | no teacher | −0.951 ± 0.010 | 567 | 0 |
| mirror | no copy | −0.896 ± 0.014 | 535 | 1 |

What they say:
- **A path of three steps is found for the first time** (0.63 ± 0.05), with no setting changed from two, on a task
  the programs cannot ask. On the two-step task the objects three steps away are found at 0.64 ± 0.05, the same.
- **The step is the guided try's, and as sure as it.** Paths of two steps are found at 0.80 ± 0.03, near L45's
  guided try alone (0.79 ± 0.03 of the paths, `first`), and below L45 with its programs (0.95 ± 0.01 in the suite's run,
  −0.152 ± 0.025 paired by seed, 102 of L45's paths lost): the programs were the fallback that found the rest. Wrong walks (0.07) are about as many as L42 found on its guided try.
- **The done criterion is not met.** 0.80 over two steps is about 0.89 per step, which compounds to 0.72 over
  three; the three-step walks find 0.63 and are wrong more often (0.16 ± 0.04). A dead end can't be undone, and
  each step adds a chance of a wrong relation. Both are what item 4 (a way back, by selection) and a surer guided
  step address.
- **The lesions are clean.** Without the teacher nothing is found (0.00): the walk is the pointers'. Without the
  copy 0.05: a walk can't pass its first step, so a path is compounded from steps. (A few walks are found without
  the copy, likely an answer left in the agent's role; not traced.)
- **Mirror and as tuned agree hardly more than chance** (0.73 against 0.70): which paths are missed depends on the
  draws of the network, not on the structure of the question. The mirror finds as many (+0.017 ± 0.019).
- **Loops** under the lesions (0.58) are not walks that loop: with no relation written, the relation read at each
  step is the noise's, and the walk rebuilt from it through the facts returns. The measure means something only for
  walks whose relations were written: 0.07 to 0.10 for the repeated step, an upper bound.

## Open questions (from the design)

- Whether the wave, set once 600 ms after the goal, holds its pointers over four steps, and the try pointer its
  first place (L41 raised its self-excitation to 0.7 when a place faded within a try).
- Whether the guide gate fires as surely for an agent copied in as for the origin restored (L43 found the first
  step's relation lingering at the copy).
- Whether a pointer set on a unit that doesn't lead closer (L42's `extra`) makes walks loop: counted, not prevented.

## Limits

The two-step paths found (0.80) are fewer than with L45's programs (0.94): the step alone has no fallback. With two relations on six objects, every object is within reach, so the
answer none is not asked of the intact circuit. The walk stops on the goal or on a dead end, and cannot go back. The number of
steps is the schedule's (four), not decided by the network. Functional markers only (§9.3, §9.4).
