# Experiment L38: the relation found by trying (`l38_lif_relation_search.py`)

In L32 the program of a chain is given: which question, under which relation, at each step. Here a step is
chosen by its outcome. Asked how two objects are related ("A ... B?"), the network tries the relations one after
another. Under each it asks for the patient of A and compares the answer with B, held as a goal. It stops on the
relation that gives B and keeps it in its relation register; if none does, it ends with nothing. This is the
first experiment where the network chooses what to do next, rather than carrying out a program given to it
(C8).

## The circuit (L31's, and)

- **A goal register** (`held_register`, `goal_k`): one object, written by the cue `goal` from the object given.
- **A pointer over the relations** (`rp`, L21's `position_register` on four places: r0 to r2 and the end). `start`
  sets it on r0, `T_next` moves it one on, `T_settle` copies the move (master-slave, as L32's pointer).
  `clear_prog` empties it before a question.
- **`run`**, a latch set by `start`, through which every pulse of the clock passes (`T_*`), as in L32.
- **The commands**:
  - `T_clear_rel` clears the relation register;
  - `T_rel` writes it (`relation`) with the relation pointed at, through a gate per pointer item onto `r0` to
    `r2`;
  - `T_ask` asks for the patient of the agent held (`ask_pa`).
- **The hit**: a gate per object, the answer's item through the goal's (`hit_k`: the answer is the goal). The
  hits set a latch, `found`, which holds `run` off: the clock stops, and the relation tried is kept.
- **The end**: the pointer's end place sets a latch, `exhausted`, which holds `run` off as well.

The clock comes from outside, as in L32. A cycle: clear the relation (100 ms), the relation (200), rest (100),
ask (300), rest (100), next (200), rest (50), settle (200), rest (150). Four cycles a question.

## Trials

- **Storing:** L30's twelve facts (r0 and r1 on objects 0 to 5, each stored once).
- **Questions**, learning off, in a random order:
  - for each fact (r, A, B), "A ... B?" (12): the answer is r;
  - for each object A, an object B it acts on under no relation (6): the answer is none.
- **A question:** clear (100 ms), rest (50), A as agent (200), rest (50), B as goal (200), rest (100), start
  (200), rest (50), then four cycles.
- **The relation found:** the relation register's item over the last 200 ms of the question, if `found` fired
  (above 20 Hz, at any time in the question); none otherwise.

## Conditions

| Condition | What changes |
|---|---|
| search | as above |
| pointer stuck | the pointer never moves: only r0 is tried |
| no goal | the hit gates are open whatever the goal (their holds removed): the first answer stops the search |
| no hit | the hits don't set `found`: nothing stops the search on a match |

## Measures

- **Linked:** share of the linked pairs whose relation is found right.
- **Wrong:** share of the linked pairs given another relation.
- **Unlinked:** share of the unlinked pairs answered with none.
- **Tries:** the cycles in which a question was asked, for the linked pairs found right.

## Results

20 seeds on the GPU (`L38_GPU=40`, the 80 runs as two networks of 40, 6 minutes), with standard errors over seeds.

| Condition | Linked | Wrong | Unlinked | Tries |
|---|---:|---:|---:|---:|
| search | 0.95 ± 0.02 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.49 ± 0.01 |
| pointer stuck | 0.50 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no goal | 0.50 ± 0.00 | 0.50 ± 0.00 | 0.02 ± 0.01 | 1.00 ± 0.00 |
| no hit | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | |

Brian2 stays the reference. Seed 0 of "search" on Brian2 (Cython, 10 minutes): linked 1.00, wrong 0.00,
unlinked 1.00, 1.50 tries; the same seed on the GPU gives the same, every question right.

## What it shows

- **The network finds a relation by its outcome.** Given two objects, it tries the relations in turn and keeps
  the one whose answer is the goal: 0.95 of the linked pairs, in 1.49 tries on average (one for a fact of r0,
  two for one of r1). It never keeps a wrong relation, and when no relation links the pair it ends with none
  (1.00). What it misses, it misses by stopping on nothing, not by choosing wrong.
- **Each part is needed for what it does.**
  - With the pointer stuck, only r0 is tried: exactly the facts of r0 are found (0.50).
  - With no goal, the first answer stops the search: r0 every time, right for half the pairs and wrong for
    the other half, and given to the unlinked pairs as well (unlinked 0.02).
  - With no hit, nothing stops the search on a match: it runs to the end and finds nothing.
- **The comparison is a binding of its own**: a gate per object, the answer through the goal. It is L30's
  conjunction at its simplest, an item of one register opening for the same item of another.

## What had to be found

- **The pointer kept its end place** from one question to the next: `start` set r0, but the end place still
  lit set `exhausted` at once, and `run` never started. `clear_prog` now empties the pointer.
- **The latch `found` fades** over the cycles left after a hit (from about 120 Hz to under 20), so it is read
  over the whole question, not at its end. The tries are read over each question's whole phase, which `found`
  cuts short on a hit.

## Limits

- **One step, three relations, a fixed order.** The network searches by trying each relation in turn, as a
  pointer steps through slots in L32; it doesn't search a path of several steps ("how is A related to C through
  some B?"), nor order its tries.
- **One question form**: the patient of the agent given. The agent of the patient, and the role to ask in, are
  not chosen.
- **The clock and the loading come from outside**, as in L32.
- **On L30's conjunctions**: the recruited units of L36 aren't used here.
- **Settings by hand**: L32's for the clock, the pointer and the latches; the goal register and the hits as
  L30's relation register and gates. They worked at the first try once the pointer was emptied.
