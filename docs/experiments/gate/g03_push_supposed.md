# Experiment G03: a push supposed before it is made (`experiments/gate/g03_push_supposed/`)

G02's world (a ring of eight places round a centre, a box on the middle place of a side, its target on a corner of
that side) and G02's network, with a check before the act. Each seed runs two puzzles on one map, one from each side
of the box, in a drawn order: the agent starts two or three places from the box, on the target's side or behind.

The network keeps the places of the box and of the target, each from its question (`box_here`, `target_here`). A
wave from the box leads the walk there, but a move that would enter the box's place is held while the walk runs
(`halt`: not given to the world): the walk stops beside the box and keeps that move (`aimed`). The move asked again
from the box's place ends where the box would go: the push supposed, on the map, with nothing done in the world. That
token against the target's place gives the network's answer, `fits` or `misfits`. The protocol reads the answer and
stages what follows: if it fits, the agent pushes from where it stands (`pushing` lets the hold go); if not, it goes
round as in G02 (the target's own move to the box, asked from the box's place, ends behind it; a wave shut at the
box's place leads the walk there), then pushes.

Controls: "no supposition" (no hold: the walk pushes the box from wherever it arrives; a push is final, the puzzle
ends there); "no aim" (extra: the supposition made, the way round not aimed, G02's lesion).

## Results (as its gates, the first 12 report seeds, two puzzles a seed, `results/g03_push_supposed_gates.txt`; mean ± standard error over seeds)

| condition | solved | supposed | decision | moves from behind | moves from the target's side |
|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.42 ± 0.15 | 8.58 ± 0.15 |
| no supposition | 0.50 ± 0.00 | | | 2.42 ± 0.15 | 2.58 ± 0.15 |
| no aim | 0.50 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.42 ± 0.15 | 2.58 ± 0.15 |

whole - no supposition: +0.50 ± 0.00 on 12 seeds (the run stopped at 12 once the contrast was established). 24
puzzles solved of 24; the place where the box would go found 24 times of 24, and the answer right 24 times of 24 (12
fits, 12 misfits). Without the hold, every puzzle from behind is solved and every one from the target's side lost: the
box pushed into the corner behind, where it sticks. Developed on tuning seeds 0 to 5 (12 of 12), nothing tuned.

What it predicts:

- A supposed push costs one step of a question, 850 ms, whether it fits or not: the same as G02's place behind and
  G01's retrieved fact. Nothing is searched: one link of the map is followed from the box.
- The moves are the shortest the answer allows: from behind, the way to the box and the push (2.42 ± 0.15); from the
  target's side, the way to the box, the way round it (six moves on this ring) and the push (8.58 ± 0.15 = 1 or 2,
  plus 6, plus 1). A refused push costs the way round, never a stuck box.
- What the hold changes is only the act: the walk, the waves and the questions are those of G02, and a puzzle from
  behind takes the same moves with or without it.

## Limits

- The supposition is one move ahead, on one box: the box's own later moves are not followed (G02's limit: the map's
  `holds` stays on the box's first place, so a second push would need the box's place written again).
- The protocol reads `fits` or `misfits` and stages the next step; the network gives the answer, not the schedule.
- A move into the box's place is held only while a walk runs (`follow`): the wave's survey asks that move too.
- Gate rows only, not a spiking result.
