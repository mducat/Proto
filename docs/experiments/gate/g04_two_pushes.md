# Experiment G04: two pushes in a row (`experiments/gate/g04_two_pushes/`)

A ring of twelve places (the edge of a square of four by four), a box on the second place of a side, its target on
the far corner of that side: two pushes. The agent starts on one of the eight places off that side.

The map is written once and not again: when the box moves, the world does not show it at its new place (a second
`holds` would sit beside the first in the box's store). The network moves the box's place itself. The move that
entered the box's place, given to the world, is kept (`shove`); asked from the box's place it ends on the place the
box went to, and that token replaces the old one (`clear_box`, `keep_box`). Each push is G02's: a wave from the box's
place gives the target's move toward the box, asked from the box it ends behind it. Two checks are the network's
answers, which the protocol reads to stage the next step: whether the place behind is where the agent stands
(`there`, `elsewhere`: the walk round is skipped), and whether the box is now on its target (`fits`, `misfits`: stop
or push again). Three pushes at most.

Control: "box not moved" (the push not kept: the box's place stays where it was).

## Results (as its gates, the first 12 report seeds, `results/g04_two_pushes_gates.txt`; mean ± standard error over seeds)

| condition | solved | moved | behind | here | done | pushes | moves |
|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.00 ± 0.00 | 7.08 ± 0.62 |
| box not moved | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 6.08 ± 0.62 |

whole - box not moved: +1.00 ± 0.00 on 12 seeds. Every box on its target in two pushes, the network's new place of the
box right 24 times of 24, its two checks right every time (here: 12 times elsewhere, 12 times already there; done:
12 misfits after the first push, 12 fits after the second). Developed on tuning seeds 0 to 5 (6 of 6), nothing tuned.

What it predicts:

- Moving a thing's place costs one step of a question (850 ms), as finding the place behind it: the box is followed
  by the same operation that supposed a push in G03 (a link of the map read from the box's token).
- After a push the agent stands behind the box for the next push in the same direction: the second push costs no walk
  (here: already there each time), the moves are the way round to the first place behind and two pushes.
- Without the push kept, the network believes the box is where the agent now stands: the next wave starts under its
  feet and no move is made (one push only, the box short of its target).
- A wave on twelve places takes 13.4 ± 0.8 s: three waves a push, the waves again the bulk of the time (a puzzle
  76.9 ± 4.5 s).

## Limits

- Pushes along one line only: the box is never turned.
- The box's place is moved by the push the agent made, not by what it sees: a push refused by a wall would be moved
  all the same (never met here: the target is the corner).
- Gate rows only, not a spiking result.
