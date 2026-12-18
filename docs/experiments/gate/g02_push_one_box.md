# Experiment G02: a box pushed onto its target (`experiments/gate/g02_push_one_box/`)

The first pushing puzzle, on G01's map (a ring of eight places round a centre reached from one of them only), with no
doors. A box lies on the middle place of a side, its target on a corner of that side; the agent starts two or three
places past the target, so that the shortest way to the box arrives from the target's side and would push the box away
from it. The world pushes the box one place on when the agent moves into its place, and refuses the move when the box
would go into a wall.

Where to stand is the network's: asked where the box is, it keeps that place's token (`box_here`), and a wave from it
(lib/map_plan's) gives every place its pointer toward the box. Asked where the target is, it keeps the target's
pointer (`aimed`): the move that leads from the target to the box. That move asked again from the box's token ends on
the place behind the box, in line with the target: one link of the map followed, with no geometry and no
coordinates. A second wave, seeded there, is not let through the box's place (`occupy`: its token lit with no
pointer), so the walk goes round; a last wave, seeded on the box's place, takes the agent one move into it. The
protocol stages these steps (the questions, the waves, the walks) and carries out the moves in the world; what each
question asks and where each wave starts is the network's.

Controls: "no aim" (the target's move not kept: nothing is asked from the box, the agent goes straight to the box);
"no detour" (the box's place not shut to the second wave: the walk behind may go through the box).

## Results (as its gates, the first 12 report seeds, `results/g02_push_one_box_gates.txt`; mean ± standard error over seeds)

| condition | solved | box | target | behind | moves |
|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 5.50 ± 0.15 |
| no aim | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 2.50 ± 0.15 |
| no detour | 0.33 ± 0.14 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 3.17 ± 0.41 |

whole - no aim: +1.00 ± 0.00 on 12 seeds (the run stopped at 12 once the contrast was established; 36 runs, under a
minute on the CPU). Developed on tuning seeds 0 and 1, checked on 0 to 5 (6 of 6, the lesions 0 of 6), nothing tuned.

What it predicts:

- Where to stand costs one step of a question: 850 ms, the time of a fact retrieved (G01: 850), whatever the place.
  With no aim the loop has nothing to ask and ends in 150 ms on the box's place.
- The moves are those of the way round, to the move: 5 from two places past the target, 4 from three, and the push
  (5.50 ± 0.15 = the mean of 6 and 5). Straight to the box, 2.50 ± 0.15 moves, and the box pushed off its target's line.
- Without the box's place shut to the wave, the puzzle is solved only where the two ways round the box are as long (the
  agent three places past the target: 4 seeds of 12, probably those, not checked seed by seed); elsewhere the wave's
  shortest way goes through the box and the walk pushes it into the corner behind, where it sticks.
- A puzzle takes 49.3 ± 0.5 s of the network's time, of which three waves 14.3 s each: the waves, not the reasoning,
  are what takes time (G01 the same).

## Limits

- One push, on one line: the box is never pushed twice, nor turned. The links of the map do not change when the box
  moves (`holds` stays on its first place); a second push would need the box's place written again.
- The box's place is lit with no pointer for the second wave by the protocol's `occupy`, at the time it stages; the
  network keeps the token, the protocol says when the wave starts.
- Gate rows only, not a spiking result: as for every gate experiment, it moves to `experiments/lif/` for its report.
