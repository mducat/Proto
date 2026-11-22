# Experiment L44: the patient and the registers held through the search (`l44_lif_held_registers.py`)

L43 held each step of the guided try to its own agent. It found 0.85 of the paths, against L41's 0.99 on the
conjunctions, and 32 linked questions of 292 ended on nothing, every program failing. A probe on the GPU read every
role and register at every phase of every try, on the 12 seeds where those questions fell. It traced two causes.

**The patient's role was emptied at each question only** (`clear`, at the question's start):
- at each step's take, the gate that copies the result into the patient's role (`cp1`) let a little of B through,
  about 13 Hz;
- when the tries took the same B in turn, it added up and held itself, at about 30 Hz;
- B, held as patient while it was the agent, turned the second step's answer to another fact. Of the second steps
  run with B in the patient's role above 10 Hz after the copy, 45 of 51 failed, against 16 of 142 with the role
  empty.

**The goal faded.** The goal register held C by itself at 25 to 35 Hz, near its floor, and on some questions went
out, often during the guided try. No program could then reach C. The origin register, which gives A back at each
try's restore, is built the same way.

## The circuit (L43's, and)

- **The patient emptied before each step.** T_clear_agent, which empties the agent's role before the first step and
  before the copy, drives `clear_patient` too (20 mV, the clock's tick).
- **The registers held.** The goal and origin registers (`held_register`, L38's) take a self-excitation of 0.7, not
  0.65; the try pointer `pp` already had 0.7. `l42.net_of(registers=...)` passes the change to both.

The storage, the wave, the guided try, the programs, the facts and the questions are L43's.

## Conditions

| Condition | What changes |
|---|---|
| held registers | as above |
| patient held | the lesion of the patient emptied: the role is emptied at each question only, as in L43 |
| registers as before | the goal and origin registers as in L43 (0.65) |
| no teacher | L42's lesion: the wave learns nothing, the guided try writes no relation, and L40's search follows |

## Measures

L42's: linked, wrong, unlinked, tries, first, map, crossed, extra.

## Results

20 seeds on the GPU (`L44_GPU=20`, the 80 runs as four networks of 20), with standard errors over seeds.

| Condition | Linked | Wrong | Unlinked | Tries | First | Map | Crossed | Extra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| held registers | 0.94 ± 0.02 | 0.02 ± 0.01 | 0.93 ± 0.03 | 1.34 ± 0.07 | 0.82 ± 0.03 | 0.99 ± 0.01 | 0.08 ± 0.02 | 0.05 ± 0.03 |
| patient held | 0.91 ± 0.03 | 0.02 ± 0.01 | 0.93 ± 0.03 | 1.26 ± 0.06 | 0.82 ± 0.03 | 0.99 ± 0.01 | 0.08 ± 0.02 | 0.05 ± 0.03 |
| registers as before | 0.88 ± 0.03 | 0.03 ± 0.01 | 0.97 ± 0.02 | 1.27 ± 0.06 | 0.79 ± 0.03 | 0.99 ± 0.01 | 0.08 ± 0.02 | 0.06 ± 0.03 |
| no teacher | 0.82 ± 0.03 | 0.02 ± 0.02 | 0.96 ± 0.04 | 3.32 ± 0.06 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.05 ± 0.02 | 0.00 ± 0.00 |

L43's "held step", on the same facts and questions: linked 0.85 ± 0.03, wrong 0.03 ± 0.01, unlinked 0.95 ± 0.03,
1.20 ± 0.05 tries, first 0.79 ± 0.03.

Paths found, paired with L43's "held step" seed by seed:

| Condition | Gain over L43 |
|---|---:|
| held registers | +0.089 ± 0.019 |
| patient held | +0.059 ± 0.014 |
| registers as before | +0.031 ± 0.018 |
| no teacher | −0.030 ± 0.043 |

The 292 linked questions, by the kind of program that reaches C:

| Condition | Found by the guided try: programs repeating their relation | changing it | Wrong guided tries (repeating) | Found by the programs after | None (seeds) |
|---|---:|---:|---:|---:|---:|
| L43 | 118 / 143 | 112 / 149 | 9 (8) | 19 | 32 (12) |
| held registers | 122 / 143 | 117 / 149 | 5 (5) | 36 | 11 (6) |
| patient held | 122 / 143 | 117 / 149 | 5 (5) | 27 | 20 (7) |
| registers as before | 118 / 143 | 112 / 149 | 8 (7) | 28 | 24 (12) |
| no teacher | 0 / 143 | 0 / 149 | 0 | 242 | 45 (18) |

The 61 unlinked questions: "held registers" answers 4 of them with a path, all four by the guided try, against 3 in
L43.

Brian2 stays the reference. Seed 0 of "held registers" on Brian2 (Cython, 74 minutes) gives linked 0.92, wrong
0.00, unlinked 1.00, 1.55 tries, first 0.67, map 1.00, crossed 0.25 and extra 0.00. The same seed on the GPU finds
all 12 paths by the guided try and answers its 6 unlinked questions with nothing. The traces differ on 4 questions:
- 3 ... 1: Brian2 finds nothing, the GPU finds it by the guided try;
- 0 ... 4 and 1 ... 3: Brian2 finds the path by a program after the guided try, the GPU by the guided try;
- 2 ... 1, with two programs that reach C: Brian2 finds it by the second, the GPU by the guided try.

On L43's seed 0, Brian2 found all 12 paths, 10 by the guided try.

**Seeds 0 to 7 on Brian2**, "held step" (L43) and "held registers" (L44), against the GPU on the same seeds (the
statistical check of `docs/tools.md`; 340 minutes for the 14 runs of seeds 1 to 7, four at a time):

| | L43 | L44 | Gain, paired by seed |
|---|---:|---:|---:|
| Brian2 | 0.90 ± 0.04 | 0.92 ± 0.05 | +0.022 ± 0.042 |
| GPU, the same 8 seeds | 0.83 ± 0.06 | 0.93 ± 0.04 | +0.099 ± 0.041 |

- **L44 is the same on both**: Brian2 less the GPU, −0.004 ± 0.029.
- **L43 does better on Brian2**: +0.073 ± 0.043, most of it on seed 3 (0.93 against 0.57).
- **So the gain is smaller on Brian2**, by 0.077 ± 0.045: about 1.7 standard errors on 8 seeds, not settled. What
  L44 repairs, the patient held over from one try to the next and the goal fading, seems to fail less often on
  Brian2 than on the GPU.

## What it shows

- **The two causes are separate, and each fix acts where its cause did.**
  - The registers held: the guided try finds 239 paths, against 230, and writes a wrong program 5 times, against 9.
    In L43 the goal often went out during it.
  - The patient emptied: the guided try finds what it found before, and the programs after it find more, 28
    against 19. B no longer stays in the patient's role from one try to the next, the case where 45 of 51 second
    steps failed.
- **Together they add up.** Paths found rise from 0.85 to 0.94 (+0.089 ± 0.019 paired), and the questions that end
  on nothing fall from 32 to 11, on 6 seeds.
- **Each lesion takes back its part.** Without the patient emptied, 0.91 and 20 ending on nothing; without the
  registers held, 0.88 and 24.
- **More tries.** 1.34 tries per question, against 1.20, as the programs after the guided try find 36 paths,
  against 19.
- **Still below the conjunctions.** L41 found 0.99 of the paths, 0.96 by the guided try, and never wrote a wrong
  program. Here:
  - 11 linked questions end on nothing;
  - 5 wrong guided tries remain, each one relation twice;
  - 4 unlinked questions are answered by the guided try.

## How the settings were found

From the GPU probe of L43's "held step", then on 20 seeds against L43's:
- **The patient emptied** by T_clear_agent at the clock's tick (20 mV) was tried first, through a probe variable. On
  the probe's seeds the second step was then right in 209 of 218 cases. Alone it gave linked 0.884, 24 ending on
  nothing.
- **The registers' self-excitation** of 0.7, the value the try pointer `pp` already had, was the only one tried.
  Alone, it gave 0.912 and 20 ending on nothing. Of the 24 that remained with the patient emptied, it accounted for
  the 6 where the goal had gone out.
- A first run raised the goal register only, the origin's staying at 0.65: 0.90 ± 0.02, against 0.94 ± 0.02 with
  both. The origin register, which gives A back at each try, fades too.

The rest of the 24, read in the probe, are not traced to a cause:
- 7 programs where C was recalled as patient (`pa`) but the answer stayed weak;
- 9 where the clock stopped before the programs ran, A or B not in the agent's role when the patient was asked.

## Limits

- **Still less sure than on the conjunctions:**
  - 0.94 of the paths, against L41's 0.99;
  - 11 linked questions of 292 end on nothing;
  - 5 wrong guided tries, each one relation twice;
  - 4 of the 61 unlinked questions answered with a path, all by the guided try.
- **The gain over L43 may be partly the GPU's**: on 8 seeds of Brian2, +0.022 ± 0.042 against the GPU's +0.099 ±
  0.041 on the same seeds; L44 itself is the same on both, L43 does better on Brian2.
- **Two causes not traced:** a weak answer while the patient is recalled, and the clock stopping before the
  programs.
- **The registers are held harder, not differently.** At 0.7 they hold, but a stronger self-excitation could also
  hold what leaks into them. The register is cleared between questions by `clear_prog`, as before.
- **The emptying is the clock's.** T_clear_agent empties the patient's role at fixed times; the network doesn't learn
  when to let go of it.
- **What L43 takes, L44 takes too:**
  - the three times of binding cued from outside;
  - `explore` from outside;
  - the wave's time set by the clock;
  - one question form;
  - ties at A left to the relation register.
- **Settings by hand**, on the probe's seeds, then 20.
