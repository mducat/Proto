# Experiment L43: the guided step held to its own agent (`l43_lif_held_step.py`)

L42 ran L41's ordered search on L36's recruited units. Its guided try wrote a wrong program 19 times in 292, each
time one relation twice. The trace showed why:
- when B was copied into the agent's role, the first step's relation was still held;
- B's unit for that relation then had its whole pair and fired, though no pointer was set on it;
- it drowned the unit pointed at, and kept its relation's latch `go` on.

The same leak found the programs that repeat their relation. Of the 143 linked questions whose programs all repeat
their relation, L42's guided try found 119; of the 149 whose programs all change it, 64. Without the relation held,
B's unit pointed at faded before its latch was set. L42 took nothing from `lead` while T_copy was on, because the
first step's unit, still lit through the copy, set its relation again.

Here the first step's relation is emptied before B is put in the role, and B's unit pointed at writes the second
step by itself.

## The circuit (L42's, and)

`l42.net_of(condition, held=...)` adds, for L43 only:
- **The relation emptied in the guided try.** T_clear_agent and T_copy, through gates that the try pointer's first
  place opens (`cut_rel`), inhibit the relation register (80 mV). When B is copied, B's unit for the first step's
  relation has half its pair only.
- **`lead` taken while B is copied**, as while A is restored: `lead_on` is held off by T_clear_agent alone, not by
  T_copy.
- **The latches `go` emptied:**
  - T_clear_agent inhibits them (60 mV). L42's reset left a few hertz, which the second step's relation pulse
    brought back;
  - `clear_prog` empties them between questions;
  - `bind` holds their input off, since `lead` fires at 180 Hz while a fact is bound.

The storage, the wave, the programs, the facts and the questions are L42's.

## Conditions

| Condition | What changes |
|---|---|
| held step | as above |
| relation held | the lesion of the relation emptied: the first step's relation is held when B is copied, with the latches as above |
| no teacher | L42's lesion: the wave learns nothing, the guided try writes no relation, and L40's search follows |

## Measures

L42's: linked, wrong, unlinked, tries, first, map, crossed, extra.

## Results

20 seeds on the GPU (`L43_GPU=20`, the 60 runs as three networks of 20, 44 minutes), with standard errors over
seeds.

| Condition | Linked | Wrong | Unlinked | Tries | First | Map | Crossed | Extra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| held step | 0.85 ± 0.03 | 0.03 ± 0.01 | 0.95 ± 0.03 | 1.20 ± 0.05 | 0.79 ± 0.03 | 0.99 ± 0.01 | 0.08 ± 0.02 | 0.06 ± 0.03 |
| relation held | 0.80 ± 0.04 | 0.05 ± 0.01 | 0.85 ± 0.04 | 1.41 ± 0.08 | 0.66 ± 0.04 | 0.99 ± 0.01 | 0.08 ± 0.02 | 0.05 ± 0.03 |
| no teacher | 0.69 ± 0.04 | 0.02 ± 0.02 | 0.96 ± 0.04 | 3.19 ± 0.06 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.05 ± 0.02 | 0.00 ± 0.00 |

L42's "recruited wave", on the same facts and questions: linked 0.79 ± 0.03, wrong 0.07 ± 0.02, unlinked
0.96 ± 0.02, 1.46 ± 0.07 tries, first 0.63 ± 0.04.

The 292 linked questions, by the kind of program that reaches C:

| Condition | Found by the guided try: programs repeating their relation | changing it | Wrong guided tries (repeating) | Found by the programs after | None |
|---|---:|---:|---:|---:|---:|
| L42 | 119 / 143 | 64 / 149 | 19 (19) | 48 | 39 |
| held step | 118 / 143 | 112 / 149 | 9 (8) | 19 | 32 |
| relation held | 118 / 143 | 75 / 149 | 14 (14) | 40 | 43 |

Against L42 on the same questions:
- "held step" finds 32 paths that L42 missed;
- L42 finds 14 that "held step" misses.

The 32 linked questions that end on nothing fall on 12 of the 20 seeds, up to 6 on one.

Brian2 stays the reference. Seed 0 of "held step" on Brian2 (Cython, 71 minutes) gives linked 1.00, wrong 0.00,
unlinked 1.00, 1.17 tries, first 0.83, map 1.00, crossed 0.25 and extra 0.00. The same seed on the GPU finds the same
12 paths and answers its 6 unlinked questions with nothing. The traces differ on 3 questions, all by the guided try:
- 3 ... 1 and 1 ... 3: Brian2 finds the path by the first program after the guided try, the GPU by the guided try;
- 4 ... 5, with two programs that reach C: both find it by the guided try, Brian2 by the one, the GPU by the other.

On L42's seed 0, 4 of the 18 questions ended differently on the two platforms; here every question ends the same
way, found or answered with nothing.

## What it shows

- **Each guided step is now written by its own agent's unit.** With the first step's relation emptied, the guided
  try finds the programs that change their relation nearly as often as those that repeat it (112 of 149, against
  118 of 143). In L42 it found 64 of 149, because the relation still held drove the step. The programs that repeat
  their relation are found as often as before, now by the unit pointed at rather than by the relation left over.
- **Fewer tries and fewer wrong programs.** Paths found rise from 0.79 to 0.85, in 1.20 tries against 1.46, with
  0.79 found by the guided try against 0.63. The guided try writes a wrong program 9 times against 19.
- **The relation held is the cause.** With the latches as in "held step" but the relation held, the guided try
  writes one relation twice 14 times and answers more unlinked questions (unlinked 0.85): B's unit for the first
  relation, not pointed at, fires with its whole pair.
- **Still less sure than on the conjunctions.** L41, on the conjunctions, found 0.99 of the paths, 0.96 by the
  guided try, and never a wrong program.
  - 32 linked questions end on nothing, the programs after the guided try failing too, on 12 of the 20 seeds;
  - 8 of the 9 wrong guided tries still write one relation twice.

## How the settings were found

On 8 seeds (0 to 7) on the GPU, against L42's 72 paths found by the guided try and 5 wrong:
- **The guide as a plain excitation, not a loop.** The pointer, through the try pointer's first place, drove its
  unit directly, below threshold alone, so that only a unit pointed at and holding its agent would fire, as L41's
  gate does with the agent's item.
  - At 4 mV: 35 found by the guided try, 13 wrong.
  - Without L42's loop, the unit of A rose to 35 Hz only, and its latch wasn't set.
  - At 6 and 8 mV, the unit of the first step, driven by its pointer alone, set its relation again at the second.
- **The relation emptied at T_clear_agent alone.** The relation register kept 38 Hz after the copy, enough to light
  B's unit for it. Emptied over T_copy too, it was gone.
- **The latches' reset.** L42's reset by T_clear_agent left a few hertz in `go`; the relation pulse at T_rel2
  then wrote that relation, which lit its unit for B, which set the latch again. The 60 mV inhibition empties it.
  The latches were also found set before the first question, by `lead`'s activity while facts were bound.
- **An inhibition of `go` at T_copy too** (60 mV) kept B's latch from being set: B's unit peaks just after the copy.
- **The loop cut between the steps.** T_clear_agent also inhibited each unit and its guide (40 mV), so that the first
  step's unit stopped with its agent. On 20 seeds it changed nothing: linked 0.86 ± 0.03 with it, 0.85 ± 0.03
  without, first 0.78 against 0.79. It was dropped.

Two fixes of L42, tried first on seeds 0 to 3, failed:
- the relation emptied with `lead` still held off while T_copy was on;
- the latch set more easily.

They are in L42's notes.

## Limits

- **Less sure than on the conjunctions:**
  - 0.85 of the paths, against L41's 0.99;
  - 32 linked questions of 292 end on nothing, the programs failing too;
  - 9 wrong guided tries, 8 of them one relation twice, by a cause not traced.
- **The emptying is wired to the guided try.** The gates that empty the relation are opened by the try pointer's
  first place, and T_clear_agent and T_copy are the clock's. The network doesn't learn when to let go of a relation.
- **What L42 takes, L43 takes too:**
  - the three times of binding cued from outside;
  - `explore` from outside;
  - the wave's time set by the clock;
  - one question form;
  - ties at A left to the relation register.
- **Settings by hand**, found on 8 seeds, then 20.
