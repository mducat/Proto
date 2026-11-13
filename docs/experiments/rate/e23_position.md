# Experiment 23: a position register (`e23_position.py`)

Roadmap step 8 (§9.7), with the working memory of §2. In experiment 22 nothing held where one is while
thinking: the start was shown for a moment and then faded, and recall fell into hubs made by the shared
moves. A transition's node needs two of its parts (the place and the move) to tell it from the others, and
with the place faded only the move was left.

## The register

A position register holds a drive (`position_hold` 1.0, in the units of the mesh's other drives) on the source's copy of the place one
is at, while the stream runs (`CognitiveSystem.held`, a working memory given by hand). With
`position_update`, each state that ignites with a place in the target's area other than the one held moves
the register there: a place reached is now where one is. The update is written in Python, outside the
mesh (`RoleLearner._think_from`).

## Conditions

All are experiment 22's (`position_condition`):

| Condition | What changes |
|---|---|
| no register | experiment 22's design, the goal held |
| position held | the start held for the whole recall, never moved |
| position updated | the register follows the places reached, the goal held |
| position updated, goal not held | the same without the goal |

Questions as in experiment 22. With a register, the transition question holds the cued place after the
cue. **Held**: the mean activity of the units the register drives, while it drives them, during the plans.

## Results

20 seeds, with standard errors over seeds.

| Condition | Transition | Legal | Reached | Chance | Moves | Held |
|---|---:|---:|---:|---:|---:|---:|
| no register | 0.46 ± 0.03 | 0.72 ± 0.04 | 0.17 ± 0.02 | 0.29 ± 0.03 | 3.21 ± 0.34 | |
| position held | 0.38 ± 0.03 | 0.76 ± 0.04 | 0.14 ± 0.02 | 0.23 ± 0.02 | 2.63 ± 0.24 | 0.18 ± 0.01 |
| position updated | 0.38 ± 0.03 | 0.75 ± 0.04 | 0.10 ± 0.02 | 0.20 ± 0.02 | 2.36 ± 0.24 | 0.27 ± 0.03 |
| position updated, goal not held | 0.38 ± 0.03 | 0.78 ± 0.05 | 0.14 ± 0.02 | 0.20 ± 0.03 | 2.42 ± 0.30 | 0.33 ± 0.03 |

## What it shows

- **The register doesn't hold.** The place it drives stays at 0.18 to 0.33 of full activity: the drive
  loses against the inhibition of the copies that recall brings up. In the traces, during the cue itself,
  the place's copy already loses against the move's, which is linked to more transitions.
- **So it doesn't help.** The transition question gets worse (0.38 against 0.46), and plans still reach
  the goal less often than random walks (0.10 to 0.14 against 0.20 to 0.23), goal held or not.
- **Probes on 3 seeds found no setting that fixes it**: a stronger drive (2.0), inhibition by area (each
  area mostly inhibited by itself, as in experiment 19), and a higher threshold for nodes so that one part
  alone can't fire them (the nodes then never fired: transition 0.24, as without nodes). These settings were
  not kept.

A drive added to a unit is not a register: it holds nothing against competition, and it can't be written.
A register is an operation of its own (a latch), and so is a node that needs all its parts (an AND). These
are taken up as motifs of the spiking core, each tested alone (experiment L19).

## Limits

- The register is a drive given by hand, and its update is written in Python.
- One drive strength was run on 20 seeds; others were probed on 3.
- Experiment 22's settings are kept, including its hand choices.
