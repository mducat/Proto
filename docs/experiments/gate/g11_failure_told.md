# Experiment G11: a failure told (`experiments/gate/g11_failure_told/`)

Two agents, each G09's network, joined by a channel of names (G07's parts), on the same world: G08's grid of three
rows of four, a box whose way bends, and a place too narrow for the box that no map tells, set where A's first push
would take the box. Both are shown the same map, the box and the target.

A pushes first: refused once, it marks the place and brings its box round it (G09). Then A recalls the place it
marked (`recall_closed`: the marked token made the current one) and names it. B hears the name, which finds B's own
token of that place by content, and marks it as if it had been refused there itself (`note_refused`). B then pushes
its own box on the same layout from the same start: from its first aim, its waves from the target are shut at that
place. The mark is no longer cleared by a new goal (`clear_goal`): what was learnt of the world outlives the task.

Control: "not heard" (the channel cut: B finds the place as A did, by a refusal).

## Results (as its gates, the first 12 report seeds, `results/g11_failure_told_gates.txt`; mean ± standard error over seeds)

| condition | solved A | solved B | told | marked | refusals A | refusals B | moves A | moves B |
|---|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 8.00 ± 0.52 | 6.83 ± 0.52 |
| not heard | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 8.00 ± 0.52 | 8.00 ± 0.52 |

refusals of B, whole - not heard: -1.00 ± 0.00 on 12 seeds. Every place named right by A and marked right by B; B was
never refused, where without the word it was refused once each time, as A was. Developed on tuning seeds 0 to 3,
after one fix: the mark was cleared by the new goal at the start of B's task.

What it predicts:

- A word saves the act that would have taught the same thing: B's moves drop by those of the refused attempt (6.83 ±
  0.52 against 8.00 ± 0.52, the same layouts), and B's way is the one A found after its failure.
- What is passed on is a place, not an instruction: B plans with it as with its own experience (the same mark, the
  same shut waves), so a fact learnt by one is used by the other's own planning.

## Limits

- B's layout is A's: the narrow place lies on B's first plan because A's lay there. A word about a place B would not
  meet changes nothing (not tested).
- The turns of the exchange are the protocol's.
- Gate rows only, not a spiking result.
