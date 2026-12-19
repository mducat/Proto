# Experiment G07: where the target is, told by another (`experiments/gate/g07_target_told/`)

G04's world (a ring of twelve places, a box two pushes from its target) and two agents, each G04's network, joined by
a channel of names (lib/spoken_names' two parts, copied into the circuit since that library stands on another base).
Both are shown the map. A is shown the target at its place and no box; B the box at its place, and the target alone
(what it looks like, with no place). A stays where it is and only answers; B pushes.

B's question where the target is ends with no place: B knows the target's look, not its place. B names the target
(the token found by content, read back as its object's pattern). A hears the name, which finds A's own token of the
target by content, as L103's names do; A's question `at` ends on the target's place, and A names that place. B hears
the place's name, which finds B's own token of that place, and keeps it as the target's place (G03's `keep_target`).
Then B pushes as in G04. What passes between the two is twice the name of a thing; each agent's tokens are its own.
The protocol sets the turns of the conversation.

One change to lib/spoken_names: the name said is that of the token chosen (`chosen`), not of the current token: B's
question with no answer leaves no current token, only the token found by content.

Control: "not heard" (the channel cut, HEARD 0, as in L103).

## Results (as its gates, the first 12 report seeds, `results/g07_target_told_gates.txt`; mean ± standard error over seeds)

| condition | solved | asked | told | kept | pushes | moves |
|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 2.00 ± 0.00 | 7.08 ± 0.62 |
| not heard | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.42 ± 0.15 | 4.67 ± 0.33 |

whole - not heard: +1.00 ± 0.00 on 12 seeds. Every exchange right (B names the target, A names its place, B keeps its
own token of that place), every box on its target in two pushes, the moves those of G04 (7.08 ± 0.62, the same seeds'
layouts). Without the channel A hears nothing, its question does not end, B keeps no target and pushes the box
nowhere useful. Developed on tuning seeds 0 to 5 (6 of 6), after two fixes of the protocol (each agent's `tonic` on;
the name said read once it has been said).

What it predicts:

- The exchange takes 2550 ms from B's name to the place kept, of which A's question 850 ms: asking another costs one
  of the other's questions and two names, about three of one's own questions.
- What is shared is what things look like, not tokens: A's and B's tokens of the same place are recruited in the same
  order here (both shown the same tour), but the name finds a token by content, so an order of its own for each would
  not change it (as in L103).

## Limits

- A answers only: the turns (who speaks, when the name heard is a request and when an answer) are the protocol's.
- One fact told (a place); the map itself is known to both.
- Gate rows only, not a spiking result.
