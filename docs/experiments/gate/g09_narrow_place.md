# Experiment G09: a push refused, and the way changed (`experiments/gate/g09_narrow_place/`)

G08's world and network (a full grid of three rows of four, a box whose way bends), with one place the map does not
tell: too narrow for the box. The agent walks through it; the box is not pushed into it. The world puts it where the
box's first push would take it (read from the place behind that the network found): the first plan always fails.

The refused push leaves the box and the agent where they were. The push asked was kept all the same (G04's `shove`,
written when the move into the box's place is asked); asked again from the box's place it ends on the narrow place,
which the network marks (`note_refused`: `closed`). Every later wave from the target is shut there (`route_shut`: the
marked place lit with no pointer, as G02 shuts the box's own place), so the box's own move, read again, leads round
it: the other of the two moves its place had toward the target.

Control: "no memory" (the refusal not kept: the same move read again, refused again, until the pushes run out).

## Results (as its gates, the first 12 report seeds, `results/g09_narrow_place_gates.txt`; mean ± standard error over seeds)

| condition | solved | refused (place marked) | refusals | pushes | moves |
|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.42 ± 0.15 | 9.08 ± 0.53 |
| no memory | 0.00 ± 0.00 | 1.00 ± 0.00 | 7.00 ± 0.00 | 0.00 ± 0.00 | 2.00 ± 0.43 |

whole - no memory: +1.00 ± 0.00 on 12 seeds. One refusal each time, the narrow place marked right each time, and the
box then brought round it in the fewest pushes. Without the mark, the same push is asked seven times and refused
seven times. Developed on tuning seeds 0 to 5 (6 of 6): the narrow place is set from the place behind the network
found, not from the first of the box's moves read, since an even split keeps two moves and the question behind
follows either.

What it predicts:

- One failure is enough: a refused act changes the plan at once and for good, at the cost of one question (850 ms)
  and a mark. What is learnt is a place, not a rule: a second box would avoid it too, the agent still walks on it.
- The refusal costs the moves to the first place behind and back round (9.08 ± 0.53 moves against G08's 6.08 ±
  0.23 on the same kind of layout), and no push.
- Without the mark the agent is stuck in a loop of the same act, as a plan that is not told of its failure.

## Limits

- The world puts the narrow place on the first plan: it is a test of what a failure changes, not of how often plans
  fail.
- Only places with another way round are met (the box always had two moves toward its target at the start).
- Gate rows only, not a spiking result.
