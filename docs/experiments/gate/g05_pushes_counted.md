# Experiment G05: pushes counted before they are made (`experiments/gate/g05_pushes_counted/`)

A ladder of two rows of six places, every neighbour joined (the rungs shown by the tour as places found again). A
box on the first row, its target one to four places further along that row, the agent on the second row.

G04's network with a second place it moves: where the box would be (`ghost`). After the aim (a wave from the box's
place run to its last generation, so that the target has its pointer wherever the agent stands), the ghost is set
on the box's place, and before any act the push toward the target (the inverse of the target's move to the box,
`use_push`) is asked from the ghost's place; the ghost moves to the place it ends on, and the network is asked whether
that is the target's place (`fits`). The protocol repeats the step until it fits: the count of steps is the pushes
the box needs, found by a supposition the world never sees. Then the pushes are made as in G04.

Control: "not followed" (the ghost not moved on after its first step: the chain stays where it began).

## Results (as its gates, the first 12 report seeds, `results/g05_pushes_counted_gates.txt`; mean ± standard error over seeds)

| condition | counted | supposed | solved | pushes | ms chain, 1 push | 2 | 3 | 4 |
|---|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.67 ± 0.31 | 850 ± 0 | 1700 ± 0 | 2550 ± 0 | 3400 ± 0 |
| not followed | 0.17 ± 0.11 | 0.33 ± 0.09 | 1.00 ± 0.00 | 2.67 ± 0.31 | 850 ± 0 | | | |

whole - not followed (counted): +0.83 ± 0.11 on 12 seeds, p = 1.3e-05. Every count right, every step of every chain
on the right place, and the pushes then made equal the count. Without the ghost moved, only the boxes one push away
are counted right (2 of 12); the pushes are made all the same, since G04's loop does not use the count. Developed on
tuning seeds 0 to 5 (6 of 6), after one fix: the aim's wave stopped at the agent's token and left the target with no
pointer when the agent was nearer the box; it now runs to its last generation.

What it predicts:

- The time to foresee a sequence of pushes grows in a straight line with their number: 850 ms a push (the network's
  loops; the staging between steps adds about 1.9 s a step). A chronometric law of the kind found for mental scanning
  and mental rotation: the further the box must go, the longer the thought, at a fixed rate a step.
- The count is made by the same operation that moves the box's place after a real push (G04): a supposed push and a
  push made differ only in what is kept (the ghost or the box's place).
- A chain stopped after its first step counts one push whatever the distance: the losses are of the long chains.

## Limits

- The chain's steps are staged by the protocol (recall, ask, check, move the ghost); the network answers each step.
- One line only: the count is of pushes in one direction.
- Gate rows only, not a spiking result.
