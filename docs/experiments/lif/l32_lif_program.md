# Experiment L32: the program of a chain held and run in the network (`l32_lif_program.py`)

In L31 every input that differs from one chain to the next came from outside, step by step: which question,
under which relation, into which role the answer goes, and when to stop. Here the question is loaded once,
slot by slot, before the chain starts, and the network runs it on a clock that carries no content: the same
pulses at every step, four steps whatever the program's length, so that the network has to stop by itself.

## The circuit (L31's, and)

- **The program**, two `role_register`s whose roles are slots (`s0` to `s2`): `pop` holds an operation per
  slot (op0: patient of, op1: agent of), `prl` a relation (pr0 to pr2), each written by the slot's cue while
  the program is loaded.
- **The pointer**, L21's `position_register` on a line of four places (three slots and the end), one move
  (`t_next`) and its copy (`t_settle`), as a master-slave. Its items are the questions of the program's
  registers, whose answer populations become **buses**: the operation and the relation of the slot pointed at.
- **`run`**, a latch set by `start`, which opens every pulse of the clock (`T_*`, gates by disinhibition).
- **The commands**: L31's inputs, now driven from inside.

  | Command | Driven by |
  |---|---|
  | `ask_pa`, `ask_ag` | the operation's bus and `T_ask` |
  | `copy_agent` and `clear_patient`, or `copy_patient` and `clear_agent` | the operation's bus and `T_copy`: the pointer has moved, so the bus gives the next question, and the copy puts the answer in the role it needs |
  | `r0` to `r2` | the relation's bus and `T_rel` |
  | `clear_res` | the operation's bus and `T_clear`: the result is cleared only before a question, so it is kept past the end |
  | `take`, `clear_rel`, `relation` | their pulses alone |

- **`given`**, which writes the query's object into the result register as an answer would be written: the
  first copy puts it in the role the first question needs.
- **The halt**: two detectors of silence. One is excited by `T_take` and inhibited by every answer item (a
  dead end). The other is excited by `T_copy` and inhibited by the operation's bus (the end of the program).
  Either sets a latch, `halt`, which holds `run` off until the next chain is loaded (`clear_prog`).

A chain: clear (100 ms), rest (50); each slot of the program with its operation and relation (200), rest
(100); start, the pointer set on slot 0 (200), rest (50); the object given (200), rest (100). Then four
cycles of the clock, each: copy (200), rest (100), clear the relation (100), the relation (200), rest (100),
clear the result and the pointer's next (100), rest (50), ask (200), ask and take (100), rest (100), next
(200), rest (50), settle (200), rest (150).

## Trials

The facts are L30's and L31's: twelve facts of two relations on objects 0 to 5, each stored once; the third
relation is never stored. Then, learning off, for each of the six objects, six programs (36 chains per seed,
in a random order):

| Program | Steps | What it tests |
|---|---|---|
| one step | patient of under r0 | stopping after the first slot |
| mixed 2 | patient of under r0, then under r1 | a change of relation, from the program |
| mixed back 2 | agent of under r1, then under r0 | the other operation first |
| there and back | patient of under r0, agent of under r1 | a change of operation and relation |
| alternating 3 | patient of under r0, r1, r0 | every slot |
| dead end | patient of under r0, under r2 (never stored), under r0 | stopping on silence: no answer, and none made up at the third step from the object still held |

An answer: the object whose answer population fires most over the last 150 ms of a question, above 5 Hz,
counted only if the network asked (`ask_pa` or `ask_ag` above 5 Hz then). The answer population holds its
last winner after the question by its own self-excitation, so its rate alone doesn't show that a question
was asked.

## Conditions

| Condition | What changes |
|---|---|
| program | as above |
| pointer stuck | the pointer never moves (its transitions removed) |
| no pointer | the program's registers are read whatever the pointer (their reads' holds removed) |
| no halt | the detectors don't set `halt`: `run` stays on through the four cycles |

## Measures

- **One step, ..., alternating 3:** share of the chains whose every step is right and that ask nothing
  after their last step.
- **Dead end:** share of the dead ends whose first step is right, whose second gets no answer, and that ask
  nothing after.
- **Step 1, later:** share of the first steps right, and of the later steps right (those with an answer to
  give).
- **Stopped:** share of the chains that ask nothing after their last step (after the second for the dead
  ends).
- **Kept:** share of the chains whose result register holds the final answer at the end (nothing for dead
  ends).
- **Invented:** share of the dead ends that answer their third step.
- **Nothing:** share of the later steps with an answer to give that get none, or aren't asked.

## Results

20 seeds on the GPU (`L32_GPU=1`, the 80 runs as one network, 26 minutes), with standard errors over seeds.

| Condition | One step | Mixed 2 | Mixed back 2 | There and back | Alternating 3 | Dead end |
|---|---:|---:|---:|---:|---:|---:|
| program | 1.00 ± 0.00 | 0.98 ± 0.01 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.97 ± 0.02 | 0.97 ± 0.02 |
| pointer stuck | 0.02 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no pointer | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.01 ± 0.01 |
| no halt | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.99 ± 0.01 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.00 ± 0.00 |

| Condition | Step 1 | Later | Stopped | Kept | Invented | Nothing |
|---|---:|---:|---:|---:|---:|---:|
| program | 1.00 ± 0.00 | 0.98 ± 0.01 | 1.00 ± 0.00 | 0.98 ± 0.00 | 0.01 ± 0.01 | 0.01 ± 0.01 |
| pointer stuck | 1.00 ± 0.00 | 0.04 ± 0.01 | 0.04 ± 0.02 | 0.14 ± 0.02 | 0.93 ± 0.05 | 0.03 ± 0.02 |
| no pointer | 0.51 ± 0.03 | 0.03 ± 0.01 | 0.04 ± 0.02 | 0.27 ± 0.02 | 0.27 ± 0.07 | 0.35 ± 0.03 |
| no halt | 1.00 ± 0.00 | 0.99 ± 0.00 | 0.84 ± 0.00 | 0.82 ± 0.01 | 0.97 ± 0.02 | 0.00 ± 0.00 |

The 21 chains of 720 that fail under "program" are spread over 12 seeds, none with more than 3. They are of
four kinds:
- a weak answer that the dead-end detector reads as silence, so that the chain stops after a right step;
- a wrong answer at a later step;
- a result lost at the end;
- a dead end whose second step is answered.

Brian2 stays the reference: seed 0 of "program" on Brian2 (Cython, 37 minutes) gives 1.00 on every measure and
0.00 invented and nothing, as seed 0 does on the GPU.

## What it shows

- **The network runs the program it holds.** The query is loaded once. A pointer then steps through its
  slots, and the slot pointed at drives the question, the relation and the copy into the role the next
  question needs. The clock is the same at every step, whatever the program. Chains of one to three steps,
  across relations and both operations, are right at 0.97 to 1.00. The network asks nothing after the last
  slot (stopped 1.00), and keeps the final answer in its result register (0.98).
- **It stops on a silence.** At a dead end the step under a relation never stored gets no answer. The
  network stops there, and makes nothing up for the step after it (invented 0.01). This is the first thing
  in the circuit that reads an absence of answer.
- **Each part is needed for what it does.**
  - With the pointer stuck, the first slot is run again and again. The first step is right, and nothing
    after it is.
  - With no pointer, the slots are read all at once: the buses mix the questions and the relations. Half of
    the first steps are right, and the chain is lost.
  - With no halt, every chain that ends is still right, but every dead end makes up an answer from the
    object still held (invented 0.97). Past a program's end the halt isn't needed: the empty slot asks
    nothing, and the result, cleared only before a question, is kept. So the end detector does no work here
    that the lesion can show; the dead-end detector does.
- **What had to be found.** On the probes:
  - The question passes two gates (the pulse through `run`, then the bus), so it starts late. It needed
    200 ms before `take`, or the answer was still weak when it was read.
  - The answer population holds its last winner after a question, so a rate alone counted questions never
    asked.
  - `run`'s slow recurrence outlasted a brief inhibition from the detectors: it lit again and the chain went
    on. Hence the halt latch. On one seed that latch ran away at 150 Hz and outlived its reset, until its
    feedback inhibition was doubled.
  - Program items held for seconds faded on some seeds at L28's self-excitation (0.65). At 0.75 they held,
    but only a stronger clear (35 mV) emptied them for the next chain. A slot left from the chain before was
    run past the end.
  - The result was lost when `run` died late at the end, until `clear_res` was driven by the bus, as the
    question is.

## Limits

- **The clock is still given from outside**, though it no longer carries anything about the chain: its
  pulses, their order and their lengths, the same at every step. An oscillator in the network that gives the
  pulses is left to test.
- **The program is loaded from outside, slot by slot**, the slot cues included. Where a program comes from,
  parsed from a question or chosen to reach a goal, is untouched (C8). The network carries out a program;
  it doesn't choose one.
- **Three slots, one shape of program**: a line of questions, no branching. The halt stops a chain on a
  silence; nothing chooses what to do next.
- **Small and easy**, as L30 and L31: seven objects, two relations stored.
- **Settings by hand.** L31's are unchanged. The new ones were tuned on probes of 4 to 8 seeds on the GPU:
  - the commands' weights (20 mV from a pulse alone, 5 from a bus and a pulse);
  - the question's length (200 ms before `take`), and the rest after `settle` (150 ms);
  - the halt as a latch, reset by `clear_prog` (40 mV), with stronger feedback inhibition (16 mV): on one
    seed it ran away at 150 Hz and outlived its reset;
  - the program registers' self-excitation (0.75 against L28's 0.65) and their clear (35 against 15 mV).

  Each change is described above, with what it fixed.
