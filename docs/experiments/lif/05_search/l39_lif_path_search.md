# Experiment L39: a path of two steps found by trying (`l39_lif_path_search.py`)

L38 found the relation linking two objects in one step. Here the network finds a path of two: asked how A is
related to C through some B, it tries the four programs of two relations (r0 then r0, r0 then r1, r1 then r0,
r1 then r1). For each:
1. it puts A back as agent;
2. it asks for A's patient under the first relation, and keeps the answer;
3. it copies the answer into the agent's role;
4. it asks again under the second relation;
5. it compares that answer with C, held as a goal.

It stops on the program that reaches C, which its pointer then holds; if none does, it ends with nothing. The
program is no longer given (L32) nor a single relation found (L38): a sequence of two operations is chosen by
where it leads.

## The circuit (L31's, and)

- **Two registers of one object** (`held_register`): `orig` (A, written by the cue `origin`) and `goal` (C,
  written by the cue `goal`).
- **A pointer over the programs** (`pp`, L21's `position_register` on five places: the four programs and the
  end), set on the first by `start`, moved by `T_next`, the move copied by `T_settle`; `clear_prog` empties it.
- **`run`**, a latch through which every pulse passes, and the latches that hold it off: `found` and
  `exhausted` (the pointer's end place), as in L38.
- **The commands**, each a pulse through `run`:
  - `T_clear_agent` clears the agent's role, and `T_restore` writes A into it (a gate per object of `orig`);
  - `T_clear_rel` clears the relation register; `T_rel1` and `T_rel2` write the program's first and second
    relation (gates of the pointer's items onto `r0` and `r1`);
  - `T_clear` clears the result; `T_ask` asks for the patient and `T_take` keeps the answer (L31's result);
  - `T_clear_agent` again, then `T_copy` writes the result into the agent's role (L31's copy);
  - `T_ask2` asks the second step.
- **The hit**: a gate per object, the answer's item through the goal's, onto `hit_sum`, counted only at the
  second step (a gate of `hit_sum` by `T_ask2`, `hit_now`); it sets `found`.

A try (one program), on a clock from outside, 2.65 s: clear the agent (100 ms), A back (200), clear the relation
(100), the first relation (200), clear the result (100), ask (200), ask and take (100), rest (100), clear the
agent (100), copy (200), rest (50), clear the relation (100), the second relation (200), rest (50), ask (300),
next (200), rest (50), settle (200), rest (100). Five tries a question.

## Trials

- **Storing:** L30's twelve facts (r0 and r1 on objects 0 to 5).
- **Questions**, learning off, in a random order:
  - for each object A, each object C reached from A by some program, that is neither A nor one of A's patients
    in one step: "A ... C?", the answer being the programs that reach it;
  - for each A, an object no program reaches (nor one step): the answer none.

  About 18 questions a seed, a third of them unlinked.
- **A question:** clear (100 ms), rest (50), A as origin (200), rest (50), C as goal (200), rest (100), start
  (200), rest (50), then five tries.
- **The program found:** the pointer's item over the last 100 ms, if `found` fired at any time (above 20 Hz).

## Conditions

| Condition | What changes |
|---|---|
| search | as above |
| pointer stuck | the pointer never moves: only r0 then r0 is tried |
| no goal | the hit gates open whatever the goal: the first second step answered stops the search |
| no copy | the result isn't copied into the agent's role: the second step asks about A again |

## Measures

- **Linked:** share of the linked questions given a program that reaches C.
- **Wrong:** share of them given a program that doesn't.
- **Unlinked:** share of the unlinked questions answered none.
- **Tries:** the programs tried (a second step asked), for the linked questions found right.

## Results

20 seeds on the GPU (`L39_GPU=40`, the 80 runs as two networks of 40, 11 minutes), with standard errors over
seeds.

| Condition | Linked | Wrong | Unlinked | Tries |
|---|---:|---:|---:|---:|
| search | 0.86 ± 0.04 | 0.00 ± 0.00 | 1.00 ± 0.00 | 2.30 ± 0.09 |
| pointer stuck | 0.25 ± 0.03 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.03 ± 0.02 |
| no goal | 0.21 ± 0.03 | 0.50 ± 0.05 | 0.30 ± 0.08 | 0.96 ± 0.03 |
| no copy | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | |

The search's misses, by the first program that reaches C (over the 20 seeds): 7 of 80 for r0 then r0, 9 of 88
for r0 then r1, 12 of 61 for r1 then r0, 11 of 63 for r1 then r1. All are misses by stopping on nothing.

Brian2 stays the reference. Seed 0 of "search" on Brian2 (Cython, 23 minutes): linked 1.00, wrong 0.00,
unlinked 1.00, 2.25 tries; the same seed on the GPU gives the same.

## What it shows

- **The network finds a path of two steps by where it leads.** It tries the four programs in turn, each a
  sequence of two questions with the answer carried from one to the next, and keeps the one that reaches the
  goal: 0.86 of the linked questions, in 2.30 tries on average. It never keeps a program that doesn't reach C,
  and when none does it ends with nothing (1.00).
- **What it misses, it misses by stopping on nothing**, a little more often the later the program that reaches C
  (from 9 % to 17 to 20 %): each try is a chance for a step to fail, and a step's failure is silence, not a
  wrong answer.
- **Each part is needed for what it does.**
  - With the pointer stuck, only r0 then r0 is tried: about a quarter of the paths are found.
  - With no goal, the first second step answered stops the search: half the answers are wrong, and most
    unlinked questions are given a program (unlinked 0.30).
  - With no copy, the second step asks about A again, and no path is found: the copy carries the first step's
    answer into the second.

## Limits

- **Four programs, tried in a fixed order**: the search is exhaustive over a list given by the wiring, not a
  search that grows or orders its tries by what it has learned (C8, and the planning of L26).
- **Two steps, patient-of only**: longer paths, the agent-of question, or a mix, aren't searched.
- **The clock and the loading from outside**, as in L32 and L38.
- **On L30's conjunctions**: the recruited units of L36 and L37 aren't used here.
- **Settings by hand**: L38's and L31's, unchanged; the gates that put A back as L31's copies. They worked at
  the first try.
