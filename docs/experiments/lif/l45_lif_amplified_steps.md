# Experiment L45: each step's unit amplified while its question is on (`l45_lif_amplified_steps.py`)

L44's search on recruited units found 0.94 of the paths, against L41's 0.99 on the conjunctions, and 11 linked
questions of 292 ended on nothing. A probe on the GPU read every phase of every try, on the 9 seeds where it missed.
It traced most of what is left to the programs that run after the guided try:
- **in the guided try**, the unit pointed at is relayed back onto itself (L42's guide): it fires at 100 to 200 Hz,
  and the patient it recalls (`pa`) at 250 to 370 Hz;
- **in the programs**, there is no pointer and no loop: the unit fires from its pair alone, at about 30 Hz, the
  patient at about 90 and the answer at 9 to 32 Hz, near what the hit and the result need. Of the 11 programs that
  failed where every program failed, 5 had the second step's answer too weak for the hit, 3 the first step's too
  weak for B to be copied as agent, and 1 each the clock stopped, the first step wrong, the second step wrong.

## The circuit (L44's, and)

- **Each step's unit amplified.** Each recruited unit of the patients' pool (`pu_j`) is relayed back onto itself
  through a gate (`amp_j`, L41's guide gate) that the question opens (`ask_pa`), with L42's guide weight (30 mV):
  the guided try's loop, opened by the question rather than by the pointer.
- **Shut in the guided try.** The guided try's pointer (`pp_0`) inhibits the gates (L42's unguide weight). The
  guided try has its own loop; with both, the first step's unit stayed on through the copy and the guided try wrote
  one relation twice (12 wrong guided tries on 20 seeds, −0.027 against L44).

The storage, the wave, the guided try, the programs, the facts and the questions are L44's.

## Conditions

| Condition | What changes |
|---|---|
| amplified | as above |
| not amplified | the lesion of the loop (`amp_j` onto `pu_j`): L44's circuit, with the gates idle |
| no teacher | L42's lesion: the wave learns nothing, the guided try writes no relation, and L40's search follows, each step's unit amplified |
| neither | both lesions: L40's search, not amplified |

## Measures

L42's: linked, wrong, unlinked, tries, first, map, crossed, extra.

## Results

40 seeds on the GPU (`L45_GPU=20`, as networks of 20), with standard errors over seeds.

| Condition | Linked | Wrong | Unlinked | Tries | First | Map | Crossed | Extra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| amplified | 0.94 ± 0.01 | 0.03 ± 0.01 | 0.96 ± 0.02 | 1.37 ± 0.07 | 0.79 ± 0.03 | 0.99 ± 0.01 | 0.08 ± 0.01 | 0.08 ± 0.04 |
| not amplified | 0.92 ± 0.02 | 0.03 ± 0.01 | 0.99 ± 0.01 | 1.31 ± 0.06 | 0.80 ± 0.03 | 0.99 ± 0.01 | 0.09 ± 0.01 | 0.08 ± 0.04 |
| no teacher | 0.95 ± 0.01 | 0.01 ± 0.01 | 0.97 ± 0.02 | 3.33 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.06 ± 0.01 | 0.00 ± 0.00 |
| neither | 0.87 ± 0.02 | 0.02 ± 0.01 | 0.98 ± 0.01 | 3.35 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.06 ± 0.01 | 0.00 ± 0.00 |

Paths found, paired seed by seed (the same draws):

| Comparison | Gain |
|---|---:|
| the loop, with the teacher (amplified − not amplified) | +0.019 ± 0.009 |
| the loop, without it (no teacher − neither) | +0.082 ± 0.022 |
| the teacher, without the loop (not amplified − neither) | +0.054 ± 0.021 |
| the teacher, with the loop (amplified − no teacher) | −0.009 ± 0.019 |

The 574 linked questions, by the kind of program that reaches C:

| Condition | Found by the guided try: programs repeating their relation | changing it | Wrong guided tries (repeating) | Found by the programs after | None (seeds) |
|---|---:|---:|---:|---:|---:|
| amplified | 230 / 276 | 223 / 298 | 15 (13) | 86 | 17 (11) |
| not amplified | 228 / 276 | 230 / 298 | 12 (11) | 71 | 30 (17) |
| no teacher | 0 / 276 | 0 / 298 | 0 | 543 | 23 (16) |
| neither | 0 / 276 | 0 / 298 | 0 | 498 | 64 (29) |

The 122 unlinked questions: "amplified" answers 5 with a path, 4 by the guided try; "not amplified" 2, both by the
guided try; "no teacher" 4 and "neither" 2, by the programs.

**A probe of the loop** (seeds 1 and 11, the programs): with the loop, the unit of the step asked fires at about
62 Hz, against 30; the patient at about 143 Hz, against 90; the answer at 36 to 42 Hz. The unit of the other step
stays silent: the loop amplifies only a unit its pair already drives.

**The draws.** Adding populations changes the synapses drawn, even when the populations do nothing. "not
amplified" does what L44's "held registers" does, with idle gates in addition, yet on L44's 20 seeds it differs
from it on 65 linked questions of 292, and finds 0.916 of the paths against 0.941. A change to the circuit is
therefore judged against its own lesion, on the same draws, and not against the experiment before it. An effect of
about 0.02 needs more than 20 seeds: on 20, the gain was +0.017 ± 0.012.

## What it shows

- **The loop makes the programs surer.** Without the teacher, where every path is found by the programs in L39's
  order, the loop raises the paths found from 0.87 to 0.95 (+0.082 ± 0.022), and the linked questions that end on
  nothing fall from 64 to 23. The probe shows why: the unit of the step asked fires twice as hard, and the answer
  clears the hit and the result.
- **With the teacher, it adds less** (+0.019 ± 0.009): the guided try, which already had its loop, finds 453 paths
  against 458, as it should with the loop shut there; the programs after it find 86 against 71, and the questions
  ending on nothing fall from 30 to 17.
- **The teacher now buys speed, not paths.** With the loop, the guided search finds as many paths as the
  exhaustive one (−0.009 ± 0.019) in 1.37 tries against 3.33. Without the loop it found more (+0.054 ± 0.021): it
  made up in part for the programs' weak steps. What the guided try still costs is its wrong programs: 15 of the
  amplified search's 18 wrong answers on linked questions, where the exhaustive search gives 8.
- **More answers where there is no path.** 5 of the 122 unlinked questions are answered with a path, against 2;
  the amplified steps also carry a little further what is not there.
- **Still below the conjunctions.** 0.94 of the paths, against L41's 0.99 in 1.08 tries.

## Limits

- **With the teacher, a small effect**, two standard errors on 40 seeds against its own lesion; the draws of a
  circuit alone move the paths found by about as much.
- **The guided try no longer adds paths.** Its wrong programs (one relation twice) are what keeps the guided search
  at the exhaustive one's level.
- **Checked on Brian2 over 8 report seeds** (100 to 107; the statistical check of `docs/tools.md`, about 5 hours
  for the 16 runs, four at a time), paths found, the gain paired by seed:

  | | not amplified | amplified | Gain |
  |---|---:|---:|---:|
  | Brian2 | 0.93 ± 0.04 | 0.97 ± 0.03 | +0.037 ± 0.023 |
  | GPU, the same 8 seeds | 0.92 ± 0.04 | 0.95 ± 0.03 | +0.033 ± 0.017 |

  The gain is the same on both (Brian2 less the GPU, +0.003 ± 0.022), and so are the tries (1.43 ± 0.13 against
  1.38 ± 0.13, amplified) and the wrong answers (0.02 ± 0.01 against 0.04 ± 0.03). Unlike L44's gain over L43,
  this one does not depend on the simulator; it stays small, under two standard errors on 8 seeds.
- **The loop is the guided try's, opened by the question.** It is wired for every unit of the patients' pool, by
  hand; nothing learns when to amplify.
- **Shut by the pointer**, from outside the loop: the two loops are not one mechanism.
- **Unlinked questions answered a little more often** (0.96 against 0.99).
- **What L44 takes, L45 takes too:**
  - the three times of binding cued from outside;
  - `explore` from outside;
  - the wave's time set by the clock;
  - one question form;
  - ties at A left to the relation register.
- **Settings by hand**: the gate and the weight are L41's and L42's, the only ones tried.
