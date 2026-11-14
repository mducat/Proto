# Experiment L23: choosing the move toward a goal, from motifs (`l23_lif_choose.py`)

The position register of L21, with the gates of L22, follows moves given from outside. Here the network
chooses them: the planner of experiment 22 (which failed in the rate model), built from motifs in the spiking
core. This is part A: the value of each place, which says how close it is to the goal, is given from outside.
Building it in the network from the goal is part B.

## The circuit (`motifs.move_chooser`, with `motifs.position_register`)

A grid of 3 by 3: nine places, four moves (up, down, left, right), 24 transitions.

- **A value field.** One population per place (20 neurons), driven from outside, faster the closer the place
  is to the goal: 32, 29, 26, 23 and 20 mV at distances 0 to 4, about 72, 62, 51, 40 and 29 Hz.
- **A preview node per transition** (place, move, place reached). It is a gate by disinhibition (L22): the
  value of the place reached excites the node (10 mV), and the node's hold is silenced only by the current
  place held in the register. From where one is, each move's node fires at the value of where it leads, and
  the nodes of every other place stay closed.
- **A selector** (L20; self-excitation 0.4 mV, inhibition 4 and 8 mV) with one output per move, excited by
  that move's preview nodes (8 mV): the most valuable move wins.
- **A stay candidate** in the selector, excited by a preview node per place that passes the value of the
  current place itself. Away from the goal, a neighbour is always worth more than the place one is at; at
  the goal no move leads anywhere better, so staying wins and nothing moves.
- **A go gate per move**, a gate released by the clock's go input, which passes the chosen move to the
  register only while the clock says to move. Stay has no go gate.
- **The position register** of L21 with gates (L22), no clear: the move writes the place reached into the
  next register, and the copy gate writes it into the current one.

The clock gives the phases: go (200 ms), rest (200 ms), copy (200 ms), rest (300 ms, in which the selector
settles on the next move). Nothing in Python reads the network between steps.

## The task

Each seed starts at a random place, with a random goal at least 2 moves away (Manhattan distance). The start
is set for 200 ms through its "here" input, then 500 ms of rest, and the network takes 8 steps.

## Conditions

| Condition | What changes |
|---|---|
| chooser | as above |
| flat field | every place at the same value (26 mV): the choice no longer knows the goal |
| no stay | the selector without its stay candidate |
| no hold | the lesion of the preview nodes' holds: every node passes its value wherever one is, and each move sums the values of all its targets |
| no competition | the lesion of the selector's inhibition |

## Measures

- **reached:** share of walks whose place held is the goal after some step;
- **steps:** steps to the goal over the shortest distance, over walks that reached it;
- **toward:** share of the steps before the goal is reached whose move, judged from the place held before,
  goes one place closer to the goal. The move is the go gate firing most in the go phase;
- **step:** share of steps whose place held after is where the move leads from the place held before (the
  register's work; no move should leave the place as it was);
- **lost:** share of steps after which no place is held;
- **stays:** share of the steps after the goal is reached whose place held is still the goal.

## Results

20 seeds, with standard errors over seeds. An empty cell has no walk to average (no walk reached the goal);
a value without a standard error comes from a single walk.

| Condition | Reached | Steps | Toward | Step | Lost | Stays |
|---|---:|---:|---:|---:|---:|---:|
| chooser | 1.00 ± 0.00 | 1.02 ± 0.02 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.01 ± 0.01 | 0.86 ± 0.06 |
| flat field | 0.10 ± 0.07 | 1.00 ± 0.00 | 0.24 ± 0.07 | 0.91 ± 0.03 | 0.00 ± 0.00 | 0.33 ± 0.17 |
| no stay | 1.00 ± 0.00 | 1.06 ± 0.03 | 1.00 ± 0.00 | 0.96 ± 0.02 | 0.00 ± 0.00 | 0.45 ± 0.02 |
| no hold | 0.00 ± 0.00 | | 0.26 ± 0.08 | 0.75 ± 0.07 | 0.00 ± 0.00 | |
| no competition | 0.00 ± 0.00 | | 0.90 ± 0.07 | 0.02 ± 0.02 | 0.96 ± 0.02 | |

With the first build of the circuits (one Brian2 object per population and projection, other random
connections), the chooser reached the goal in 0.95 ± 0.05 of the walks, in 1.07 ± 0.05 times the fewest
steps, with moves toward it 0.96 ± 0.04 of the time, and stayed there 0.94 ± 0.04 of the time; the
lesions gave the same picture.

## What it shows

- **The network goes to the goal and stops there.** In every walk the place held reaches the goal, in
  1.02 times the fewest steps; every move before it goes one place closer, and once there the place held
  stays the goal 0.86 of the time. The moves, the place and the stop are all in the network;
  Python gives the field, the start and the clock.
- **The errors left are of two kinds** (traces of seeds 12 to 19, first build). The register sometimes
  misses a move that the selector chose: the go gate fires but the place doesn't change, and the walk
  takes a step more. And in the one walk that failed then (seed 19, two places from the goal), the first
  move went sideways at a rate too low to be read, came back, and the network then stayed where it was for
  the rest of the walk: the stay candidate won away from the goal, where it should lose by one step of
  value. Leaving the goal after reaching it (stays 0.86) is the same margin seen from the other side.
- **The choice depends on where one is, through the gates.** Without the holds of the preview nodes, every
  node passes its value wherever one is, and each move sums the values of all the places it leads to from
  anywhere: the same move tends to win at every step, only 0.26 of the moves go toward the goal, and no
  walk reaches it. The gate by disinhibition of L22 is what reads the field from the current place.
- **The field is what points to the goal.** With every place at the same value, the moves go toward the goal
  0.24 of the time, and 0.10 of the walks reach it: with five equal candidates, stay often wins and nothing
  moves.
- **Stopping needs the stay candidate.** Without it, the walks reach the goal as often, but then the best
  move leads away from it and the next one back: the goal is held after only 0.45 of the steps that follow.
- **One move at a time needs the competition.** Without the selector's inhibition, the move toward the
  goal still fires most (0.90), but the other moves with value go too; several nodes write the next
  register at once, and the place is lost after 0.96 of the steps.
- **The field has to stay above the gates' threshold.** A first field (30 to 14 mV, 65 to 8 Hz)
  failed far from the goal: the gate's output has a threshold, and the values at distances 3 and 4 passed at
  about 3 Hz, too little for the selector. With the field raised (32 to 20 mV), every distance passes. A
  field with more places will need values that stay above that threshold, or a gain that grows with
  distance.
- **Ties are broken here, unlike in L20.** When the goal is diagonal, two moves are worth as much; the
  selector, which in L20 decided only 0.30 of equal inputs, chose one every time in the probes. A likely
  reason, not checked: the two preview nodes are never exactly equal, since their connections and the
  field's populations differ.

## Limits

- The field is given from outside, computed from the distances; part B builds it in the network.
- Stopping holds by one step of value. On a bench of three places in a line (the unit test), the chooser at
  the goal let stay win on 4 seeds out of 4, but on 3 out of 4 with the first build, where on the fourth the
  move back won and kept winning; in the walks, the goal is left after 0.14 of the steps that follow it.
- The weights were found by hand on 4 to 12 seeds (the relay 10 mV, the value 8 mV, the field), then run on
  20.
- The grid is small (nine places, distances up to 4); a larger one needs a field that stays above the
  gates' threshold far from the goal.
- The clock is given from outside, the inputs are steady, and nothing is learned: the transitions and the
  preview nodes are wired by hand.
- There are no obstacles: the field is the distance on an empty grid, so going toward higher value is always
  the shortest path. With walls, a field made from straight distances would lead into them.
