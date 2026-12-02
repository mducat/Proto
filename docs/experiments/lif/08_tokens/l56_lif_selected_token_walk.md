# Experiment L56: L55's token step driven by L51's loop of selection (`l56_lif_selected_token_walk.py`)

L55 walked a path held as tokens on L50's clock, with the relations asked given from outside. Here nothing is timed
from outside but the question, an origin and a goal.

The step's commands are channels chosen by a winner-take-all, each held until a detector sees its effect (L51a's
loop). The walk goes on from the token reached, along whatever link leaves the current token, until the answer is
the goal.

## The circuit

**The path and the step.** The path is L55's, X r1 A r2 B r3 A r2 C, written by L54's writing. The step is L55's
circuit. Its inputs, given by the clock's ticks in L55, are now driven by the channels:

| Channel | Wins when | Drives | Done when |
|---|---|---|---|
| ask | an agent is held (`ag_on`: `x` or `cur`), no token reached (`res_off`), not fresh, not moved | both relations' asks | the answer is read (`ans_on`), which sets fresh |
| clear | fresh, an agent held, no hit | `clear_x` (the agent and `cur`) | `ag_off` |
| copy | fresh, the agent empty | `copy` (the token reached into `cur`) | `ag_on`, which sets moved; moved holds fresh off |
| clear_res | moved, a token still reached | `clear_ans` | `res_off`, which holds moved off |
| stop | fresh and the answer the goal (`hit`: `goal_i` relayed while `ans_i`) | `found` | none |

**Failures.** Each timed channel has a timer (slow, about 300 ms) that gives up and sets `dead`, which ends the
walk. An ask that reaches nothing, because no link leaves the current token, ends it there.

**What L55's circuit needed to run under the loop:**
- *The asks and the copy were driven too hard.* Driven at the channels' rates (150 to 250 Hz), they leaked through
  every gate they feed: every `ar` gate, and every module's copy into `cur`. They are now driven at 3 mV, which
  brings them close to the clock's inputs (about 45 Hz).
- *The token reached and the current token faded.* At L54's self-excitation they faded within 300 ms of the ask,
  before the loop's copy. 0.3 of slow self-excitation was added to both.
- *The hit leaked.* The hit gate relays the goal while the answer holds. With the answer (300 Hz) as the source, it
  leaked through the hold and stopped every walk at its first answer.
- *The latches came back after a pulsed reset.* A latch reset by a done pulse of 100 ms returned from its slow
  recurrence: fresh at 30 to 45 Hz after the copy sent a second clear and stalled the walk. Fresh and moved are now
  reset by levels (moved holds fresh off, `res_off` holds moved off). `again` and `start` reset the latches between
  questions, and `again` lasts 400 ms.
- *L55's cuts, first left out.* L56 built L55's circuit but named the run by its own condition, so L55's cuts
  (declared under "token step" and "content step") were not applied: the copy still wrote the answer into the agent,
  which was then matched by content. A latch holding the agent empty after the first step was added against it,
  taken for a rebound. With the cuts applied, the latch changed nothing (the same table on 8 tuning seeds) and was
  removed. The table below is from the run with the cuts applied.
- *The ask's end.* The ask ends on the answer read, not on the token reached, so that the hit is known when fresh
  sets.

## Conditions

| Condition | What changes |
|---|---|
| selection | the token step (L55's, the copy of the answer into the agent cut) driven by the loop |
| content step | L55's content step driven by the same loop: each step finds the agent's tokens by content |
| no competition | the winner-take-all's inhibition cut (L51a's lesion) |

The reference on the clock is L55 itself: the same circuit, with the relations asked given at L55's times. A clock
of ticks driving the channels was tried and dropped: driven by ticks, the channels fired too weakly to drive their
inputs.

## Questions and measures

**The questions.** Three trials a seed, each a new path. After each path, four questions from X:
- goal A (one step);
- goal B (two steps, through the first A);
- goal C (four steps, through both A);
- an object not on the path (none).

**The measures:**
- **one**, **two**, **four**: the share of questions that end on `found` held (above 50 Hz over 100 ms), the answer
  at its onset the goal;
- **followed**: of the questions found right, the share where the answers' bursts along the walk are the path's
  objects in order (a shortcut from the first A to C counts as found, not as followed);
- **none**: no `found` for the goal off the path;
- **time**: ms from start to `found`, over all the questions found right.

Settings were tuned on 8 tuning seeds, in about eight rounds of probes, and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L56_GPU=8`, about 10 min for the three conditions on an RTX 4070),
with standard errors over seeds (`results/l56_lif_selected_token_walk_gpu.txt`):

| Condition | One | Two | Four | Followed | None | Time (ms) |
|---|---:|---:|---:|---:|---:|---:|
| selection | 1.00 ± 0.00 | 0.97 ± 0.01 | 0.93 ± 0.03 | 0.98 ± 0.01 | 1.00 ± 0.00 | 1099 ± 15 |
| content step | 1.00 ± 0.00 | 0.53 ± 0.05 | 0.42 ± 0.05 | 0.75 ± 0.03 | 1.00 ± 0.00 | 599 ± 11 |
| no competition | 0.99 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.99 ± 0.01 | 1.00 ± 0.00 | 239 ± 2 |

**Selection.** Driven by the loop, the token walk finds goals two and four steps away at 0.97 and 0.93. Of the walks
that found their goal, 0.98 went through the path's tokens in order, both visits of A included. A walk to a goal off
the path never stops on a wrong answer (1.00). The time is the mean over questions of one, two and four steps.

**Content step.** With the same loop, the content step finds B at 0.53. At the first A it takes either link, and C,
reached directly, counts as found but not followed (0.75). (The table is from the run with L54's cuts
carried over, L55's note; the walk drives both relations' asks, so the cuts change little.)

**No competition.** Without the winner-take-all, every channel whose conditions hold opens at once. The walk answers
its first step (0.99) and then never another.

**Against L55.** L55 on the clock answered 0.99 and 0.97 at the two visits of A. The loop does about as well, with
nothing timed from outside but the question.



**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l56_lif_selected_token_walk_brian2_check.txt`, 42 min on
Brian2 for 16 runs): the gain of selection over the content step, paired by seed, at two steps +0.500 ± 0.141 on Brian2 against +0.417 ± 0.083 on the GPU (difference +0.083 ± 0.137), at four +0.500 ± 0.141 against +0.667 ± 0.126 (difference −0.167 ± 0.089, just under two errors: the content step does better on Brian2, 0.50 against 0.33).

## Limits

- **The walk takes whatever link leaves the current token, not a relation asked.** The relations matter only in
  writing. Choosing the relation is left to the next step (as L51b's relation channel did).
- **The settings were found against leaks, as in L51a and L51b.** Five fixes went into the circuit: drives turned
  down, self-excitation added, gates turned around, resets by level, the ask ended on the answer.
- **The fixes are L56's alone.** The extra self-excitation of `res` and `cur` was not put back into L54 and L55.
- **The path is one structure in one presentation.** Modules are not freed or reused (L57 frees them, on the clock).
- **A walk to a goal off the path does not stop at the end of the path.** It goes on past C (the bursts show A and C
  in turn), though it never stops on a wrong answer.
- **Not checked on Brian2.**
- **Functional markers only** (§9.3, §9.4).

## Then

Modules freed and reused: free the tokens of a structure no longer needed, and write a second one into them, so
that the links no longer follow the order in which the modules fill.
