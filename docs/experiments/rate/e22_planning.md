# Experiment 22: planning moves toward a goal (`e22_planning.py`)

Roadmap step 8 (§9.7), and the goals of §4. Experiments 18 to 21 asked the system to recite a cycle of
facts in order. That tests that an object can act in its other role, not that the system can use what it
knows. A more realistic test: plan a sequence of moves that leads to a place.

## The world

- **Six places** on a grid of 2 by 3, and **four moves**: up, down, left, right. All ten are objects of
  the sensory layer, learned alone first.
- **A transition** is "from place X, move M leads to place Y". It is lived in turn, as an agent lives it:
  - where it is (the source's area);
  - the move (a third area, the relation's);
  - where it arrives (the target's area);
  - each for 300 steps, with blanks of 80 steps between them.
- **The 14 transitions** of the grid are presented 10 times each, apart and in shuffled order. No path of
  two steps or more was ever lived as a sequence, so every plan is a composition.
- The moves are shared: "right" leads from X to Y and from W to Z. Only the place and the move together
  tell where one arrives.

All conditions have experiment 20's settled recall. A transition gets **one node over its three
copies**: a conjunction now spans up to four states (`conjunction_states`), and a node made since the
oldest of them ignited is extended rather than a new one made. On seed 0, the 14 transitions got 14
nodes, each binding exactly the place left, the move and the place reached.

## Conditions

| Condition | What changes |
|---|---|
| concepts and nodes | the design, the goal held while thinking |
| goal not held | the goal is not held |
| no nodes | the lesion of the nodes: only pairwise links bind a transition |
| no concepts | the lesion of the concepts: the place one arrives at is not the place one leaves |

**The goal is held as trust** (§3): while thinking, the inhibitory weight of the goal's copy in the
target's area and of its concept is 0.5 instead of 1.

## Questions

Without learning.

- **Transition:** cue a place (source's area) and a move (relation's area) at once. Is the place it leads
  to the first that comes up in the target's area?
- **Plan:** for each of the ordered pairs of places two steps or more apart (12 pairs on this grid), cue
  the start for 100 steps, then let the stream run for 3000 steps, the goal held. The plan is the moves in
  the order they come up (repeats in a row merged), carried out on the grid from the start:
  - **legal:** share of plans whose moves stay on the grid, up to the goal or the end;
  - **reached:** share of plans that reach the goal;
  - **chance:** share of random walks with the same number of legal moves that reach the goal;
  - **steps:** moves of a plan that reaches the goal, over the shortest path;
  - **moves:** moves in a plan.

## Results

20 seeds, with standard errors over seeds.

| Condition | Transition | Legal | Reached | Chance | Steps | Moves |
|---|---:|---:|---:|---:|---:|---:|
| concepts and nodes | 0.46 ± 0.03 | 0.72 ± 0.04 | 0.17 ± 0.02 | 0.29 ± 0.03 | 1.10 ± 0.06 | 3.21 ± 0.34 |
| goal not held | 0.46 ± 0.03 | 0.75 ± 0.05 | 0.23 ± 0.03 | 0.29 ± 0.04 | 1.11 ± 0.05 | 3.23 ± 0.42 |
| no nodes | 0.27 ± 0.01 | 0.73 ± 0.06 | 0.06 ± 0.01 | 0.27 ± 0.05 | 1.15 ± 0.09 | 3.52 ± 0.55 |
| no concepts | 0.56 ± 0.02 | 0.45 ± 0.04 | 0.23 ± 0.02 | 0.45 ± 0.02 | 1.22 ± 0.05 | 4.99 ± 0.22 |

## What it shows

- **The system doesn't plan.** Plans reach the goal less often than random walks of the same length:
  0.17 against 0.29 with concepts and nodes. Holding the goal doesn't help (0.23 without it). Recall does
  produce sequences of moves that mostly stay on the grid (legal 0.72), but they go where the stream
  goes, not toward the goal.
- **Learning is not the problem; recall is.** Every transition gets its node. But cued with a place and a
  move, the place it leads to comes first only 0.46 of the time. That is better than with pairwise links
  alone (0.27), so nodes do carry the binding, but far from what the nodes hold.
- **Shared moves make hubs, and recall falls into a sink.** A move belongs to three or four transitions,
  and its concept to all of them. On 8 seeds, the most common final state ends 0.54 ± 0.08 of the 14
  transition questions, whatever the cue (about 0.07 if they were spread). In the traces this sink holds a
  target, a move and the move's concept with a node, and recall reaches it from most cues. Without
  concepts, the transition question does better (0.56), but plans no longer stay on the grid (legal 0.45):
  concepts are what lets a place reached act as a place left, and also what makes the hubs.
- **Probes didn't find a setting that fixes it.** On 3 seeds, the transition question stayed between 0.26
  and 0.33 with the node's gain at 3 or 4, concepts competing at the default strength, or nodes tiring
  twice as fast.

So this experiment answers the question it was built for: holding a goal as trust, as tested, doesn't
steer recall, and recall itself is captured by the most connected content. A plan would need the goal to
act on which transition is recalled at each step, and the cue to keep the recall from falling into a hub:
a control over the stream, the work on goals proposed before the experiment.

## Limits

- One grid, small (six places), with a node per transition given by the conjunction rule.
- The goal is held one way (trust on its target copy and concept). Holding it as input was not tried:
  any input turns off the concepts' drive in thought.
- The plan is read from the moves of the states that come up, which counts moves recalled in passing, in
  any order. Steps is computed on the plans that reach the goal only, which are few.
- The sink was measured on 8 seeds, with the probes of other settings on 3.
- Experiment 20's settings are kept, including its hand choices.
