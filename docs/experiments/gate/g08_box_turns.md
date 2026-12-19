# Experiment G08: a box that turns (`experiments/gate/g08_box_turns/`)

A full grid of three rows of four places (the tour that shows it goes along every link, each place after its first
found again). The box and its target in different rows and columns, so that the box's way bends; drawn so that every
shortest way of the box can be pushed (a place to push from at each step). The agent starts off the rectangle
between them.

G04's network, aimed otherwise. Before each push a wave is seeded on the target's place and run to its last
generation: every place gets its move toward the target, the box's place included. With the box's place current,
that move is kept (`take_aim`): the push to make now. Its inverse asked from the box's place (`use_push`) ends on the
place behind the box. Then as in G04: the network says whether the agent stands there, the agent goes round if not
(a wave shut at the box), pushes, the box's place is moved by the push made, and the network says whether the box is
on its target. Since the push is read each time from the box's own place, the way may bend; a place with two moves
toward the target (an even split, the box in neither the target's row nor its column) keeps both, and the question
behind follows one.

Control: "one direction" (the box's move read once, at the first push, and kept: the protocol does not aim again).

## Results (as its gates, the first 12 report seeds, `results/g08_box_turns_gates.txt`; mean ± standard error over seeds)

| condition | solved | aim | behind | here | moved | done | pushes | moves |
|---|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.33 ± 0.14 | 6.08 ± 0.23 |
| one direction | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.50 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.75 ± 0.25 |

whole - one direction: +1.00 ± 0.00 on 12 seeds. Every box brought round its bend onto its target, every push one
place nearer, in the fewest pushes (2.33 ± 0.14, the distance from box to target). With the first direction kept the
box goes straight on past the bend: the second push is asked from a place that is not behind it, and the box stops
one push in. Developed on tuning seeds 0 to 5 (6 of 6); the read of the place behind accepts either of two right
places, after the first runs showed the network following the other of an even split.

What it predicts:

- Each push costs a wave from the target (19.3 ± 0.4 s on twelve places), and nothing more is planned: the way is
  read push by push from where the box is, so a box moved by someone else would be followed with no extra cost.
- An even split is kept as two moves, and the question behind follows one of them by the loop's order of search, not
  by chance: the same layout gives the same way.
- The moves the agent makes are the walks round the box at the bend, and the pushes (6.08 ± 0.23).

## Limits

- The layouts are drawn so that every shortest way of the box can be pushed: a way that needs a detour of the box
  (a place behind at a wall) is not met, and the network would not see it (it reads the box's move, not whether it
  can be pushed there; G06's check would).
- Gate rows only, not a spiking result.
