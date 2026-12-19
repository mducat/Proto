# Experiment G06: a dead box seen before it is tried (`experiments/gate/g06_dead_box/`)

G05's ladder of two rows of six places. The target on the first row next to its end; two boxes on that row: one at
the end, against the wall (dead: the place to push it from would be beyond the wall), one one or two places before
the target (live). The agent starts on the second row. The boxes are taken up in a drawn order.

G04's network with one check more. For each box: its place kept, a wave from it run to its last generation, the
target's move to it kept and asked again from it (G02's place behind). For the dead box that move is asked at a wall:
the loop reaches no place and ends on the box's own token. Asked whether the place behind is another place
(`check_behind`: `somewhere`) or the box's own (`nowhere`), the network says, before any walk, that the box cannot be
pushed onto the target; the protocol, reading that answer, leaves it and takes up the other. A live box is pushed as
in G04.

Control: "no foresight" (no answer `nowhere`: the first box asked is tried, dead or not).

## Results (as its gates, the first 12 report seeds, `results/g06_dead_box_gates.txt`; mean ± standard error over seeds)

| condition | solved | dead seen | live box chosen | boxes looked at | pushes | moves |
|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.58 ± 0.15 | 1.42 ± 0.15 | 3.92 ± 0.26 |
| no foresight | 0.42 ± 0.15 | 0.42 ± 0.15 | 0.42 ± 0.15 | 1.00 ± 0.00 | 0.50 ± 0.19 | 3.17 ± 0.39 |

whole - no foresight: +0.58 ± 0.15 on 12 seeds, p = 0.0024. Every dead box left before any walk (7 seeds of 12 took
it up first), every live box pushed onto the target. Without the answer, the puzzle is solved only when the live box
comes first (5 of 12); the dead one is walked to and the push refused by the wall. Developed on tuning seeds 0 to 3,
nothing tuned.

What it predicts:

- A dead box is known in 1200 ms, a live one in 850 (`ms behind`, 952 ± 26 over the boxes looked at): the "no" (a move
  asked at a wall, the loop ending when nothing is reached) is 350 ms slower than the "yes". The same asymmetry as in
  human judgements, where a negative answer is slower than a positive one.
- What is checked is a place, not a rule about walls: a box is dead here because the one place it could be pushed
  from does not exist on the map. A box with a place behind it but none in front would be found live (not met here).
- Looking at a dead box first costs one wave, two questions and a check (about 20 s), and no move.

## Limits

- Dead in one sense only: no place to push from. A box pushed into a corner away from its target (G02's control) is
  not foreseen here.
- The order the boxes are taken up in is the protocol's (drawn); the network answers for each.
- Gate rows only, not a spiking result.
