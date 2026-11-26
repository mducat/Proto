# Experiment L23: choosing the move toward a goal, from motifs (`l23_lif_choose.py`)

The position register of L21, with the gates of L22, follows moves given from outside. Here the network
chooses them: the planner of experiment 22 (which failed in the rate model), built from motifs in the spiking
core. In part A the value of each place, which says how close it is to the goal, is given from outside; in
part B the network builds it from the goal alone.

## The circuit (`motifs.move_chooser`, `motifs.value_field`, with `motifs.position_register`)

A grid of 3 by 3: nine places, four moves (up, down, left, right), 24 transitions.

- **A value field.** One population per place (20 neurons), firing faster the closer the place is to the
  goal.
  - A, given: driven from outside, 32, 29, 26, 23 and 20 mV at distances 0 to 4, about 72, 62, 51, 40 and
    29 Hz.
  - B, built (`value_field`): each place is held near threshold by a tonic drive (14 mV); a goal input
    excites the goal's place (14 mV); and each place is excited by the places it leads to (1.3 mV, divided
    by its number of neighbours over 3, so that a place with more neighbours doesn't sum more of them). The
    goal's activity spreads backward along the transitions and falls with the distance: on seed 2, with
    the goal in a corner, about 145 Hz at the goal, 60 at distance 1, 37 to 43 at 2, 28 to 34 at 3, 24 to 30
    at 4. Only the goal is given, as an input on at its place.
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
  register only while the clock says to move. Stay has no go gate. Its hold is 18 mV (10 in the other
  gates), so that a move chosen strongly, near the goal, doesn't leak through it outside the go phase.
- **The position register** of L21 with gates (L22; relay 7 mV), no clear: the move writes the place
  reached into the next register, and the copy gate writes it into the current one.

The clock gives the phases: go (200 ms), rest (200 ms), copy (200 ms), rest (300 ms, in which the selector
settles on the next move). Nothing in Python reads the network between steps.

## The task

Each seed starts at a random place, with a random goal at least 2 moves away (Manhattan distance). The start
is set for 200 ms through its "here" input, then 500 ms of rest, and the network takes 8 steps.

## Conditions

| Part | Condition | What changes |
|---|---|---|
| A | chooser | as above, the field given |
| A | flat field | every place at the same value (26 mV): the choice no longer knows the goal |
| A | no stay | the selector without its stay candidate |
| A | no hold | the lesion of the preview nodes' holds: every node passes its value wherever one is, and each move sums the values of all its targets |
| A | no competition | the lesion of the selector's inhibition |
| B | field built | as above, the field built from the goal |
| B | no spread | the lesion of the spread between places: only the goal's place stands out |
| B | not normalised | the spread not divided by the number of neighbours |

## Measures

- **reached:** share of walks whose place held is the goal after some step;
- **steps:** steps to the goal over the shortest distance, over walks that reached it;
- **toward:** share of the steps before the goal is reached whose move, judged from the place held before,
  goes one place closer to the goal. The move is the go gate firing most in the go phase;
- **step:** share of steps whose place held after is where the move leads from the place held before (the
  register's work; no move should leave the place as it was);
- **lost:** share of steps after which no place is held;
- **stays:** share of the steps after the goal is reached whose place held is still the goal;
- **field:** share of places from which the most valuable option (a neighbour, or the place itself, at the
  field's rates in the 300 ms before the first step) is one place closer to the goal, or at the goal the
  goal itself. It says whether the field points the right way everywhere, whatever the chooser does with it.

## Results

20 seeds, with standard errors over seeds. An empty cell has no walk to average (no walk reached the goal);
a value without a standard error comes from a single walk.

| Part | Condition | Reached | Steps | Toward | Step | Lost | Stays | Field |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | chooser | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.00 ± 0.00 | 0.84 ± 0.06 | 1.00 ± 0.00 |
| A | flat field | 0.15 ± 0.08 | 1.33 ± 0.33 | 0.26 ± 0.07 | 0.91 ± 0.03 | 0.00 ± 0.00 | 0.28 ± 0.20 | 0.44 ± 0.05 |
| A | no stay | 1.00 ± 0.00 | 1.03 ± 0.02 | 1.00 ± 0.00 | 0.95 ± 0.02 | 0.00 ± 0.00 | 0.47 ± 0.02 | 1.00 ± 0.00 |
| A | no hold | 0.00 ± 0.00 | | 0.18 ± 0.05 | 0.82 ± 0.04 | 0.00 ± 0.00 | | 1.00 ± 0.00 |
| A | no competition | 0.05 ± 0.05 | 0.67 | 0.79 ± 0.09 | 0.08 ± 0.05 | 0.88 ± 0.06 | 0.50 | 1.00 ± 0.00 |
| B | field built | 1.00 ± 0.00 | 1.01 ± 0.01 | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| B | no spread | 0.25 ± 0.10 | 1.00 ± 0.00 | 0.12 ± 0.05 | 0.89 ± 0.02 | 0.06 ± 0.04 | 1.00 ± 0.00 | 0.72 ± 0.03 |
| B | not normalised | 1.00 ± 0.00 | 1.02 ± 0.02 | 1.00 ± 0.00 | 0.98 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |

The relay of 7 mV in the register and the hold of 18 mV in the go gates were set for part B (below); part A
ran first with 6 and 10 mV. Then, with the first build of the circuits (one Brian2 object per population
and projection, other random connections), the chooser reached the goal in 0.95 ± 0.05 of the walks, in
1.07 ± 0.05 times the fewest steps, and stayed there 0.94 ± 0.04 of the time; with the merged build, in
1.00 ± 0.00 of the walks, in 1.02 ± 0.02 times the fewest steps, staying 0.86 ± 0.06 of the time. The
lesions gave the same picture each time.

## What it shows

- **The network goes to the goal and stops there, given only the goal.** With the field built from the goal,
  every walk reaches it, in 1.01 times the fewest steps, 0.99 of the moves before it go one place closer,
  and once there the place held stays the goal at every step. The moves, the place, the value of each place
  and the stop are all in the network; Python gives the goal, the start and the clock.
- **The built field points the right way from every place.** Its best option is right from every place on
  every seed (field 1.00), although the drop is geometric: the values at distances 3 and 4 differ by a few
  Hz. The chooser needs only to compare a place's neighbours, one step closer or one step farther (two
  steps of value apart), and itself (one step).
- **The built field stops better than the given one.** At the goal it fires at about 145 Hz against 60 for
  its neighbours, where the given field put 72 against 62: stay wins with a wide margin (stays 1.00 against
  0.84).
- **The field comes from the spread.** Without the spread between places, only the goal's place stands out
  and the others sit at the tonic rate: from a neighbour of the goal the choice is right, from elsewhere it
  isn't (field 0.72, moves toward the goal 0.12), and 0.25 of the walks reach the goal.
- **Dividing by the number of neighbours isn't needed on this grid.** Without it the walks do as well. In
  probes with a stronger tonic drive (20 mV), the centre of the grid, which has four neighbours, gathered
  as much as places one step closer to the goal and the best option was wrong from one place in nine; at the
  settings kept, the field is right with and without the division.
- **The choice depends on where one is, through the gates** (part A). Without the holds of the preview
  nodes, every node passes its value wherever one is, and each move sums the values of all the places it
  leads to from anywhere: only 0.18 of the moves go toward the goal, and no walk reaches it.
- **The field is what points to the goal** (part A). With every place at the same value, the moves go
  toward the goal 0.26 of the time, and 0.15 of the walks reach it: with five equal candidates, stay often
  wins and nothing moves.
- **Stopping needs the stay candidate** (part A). Without it, the walks reach the goal as often, but then
  the best move leads away from it and the next one back: the goal is held after only 0.47 of the steps
  that follow.
- **One move at a time needs the competition** (part A). Without the selector's inhibition, the move toward
  the goal still fires most (0.79), but the other moves with value go too; several nodes write the next
  register at once, and the place is lost after 0.88 of the steps.
- **A strong value strained the composition.** With the built field, and the register and go gates of
  part A, the place was lost after 0.11 of the steps on 8 seeds. Traces showed the cause: near the goal,
  the selector fired at up to 113 Hz, its go gate leaked outside the go phase, and the node wrote the next
  register too weakly to displace the place held there before; both then died at the copy. A stronger hold
  in the go gates (18 mV) and a stronger relay in the register (7 mV) removed it. The motifs work in a band
  of rates, and a composition can push one out of it, as the ANDs of L21 were.
- **The field has to stay above the gates' threshold.** A first given field (30 to 14 mV, 65 to 8 Hz) failed
  far from the goal: the gate's output has a threshold, and the values at distances 3 and 4 passed at about
  3 Hz, too little for the selector. The tonic drive of the built field keeps every place above it.
- **Ties are broken here, unlike in L20.** When the goal is diagonal, two moves are worth as much; the
  selector, which in L20 decided only a third of equal inputs, chose one every time in the probes. A likely
  reason, not checked: the two preview nodes are never exactly equal, since their connections and the
  field's populations differ.

## Limits

- The grid is small (nine places, distances up to 4). The built field drops geometrically, so on a larger
  grid places far from the goal would differ by less than the noise; a field whose steps don't shrink with
  the distance isn't built here.
- There are no obstacles. On an empty grid, the field spread along the transitions is the distance, so
  going toward higher value is the shortest path. With walls, the same spread would follow the transitions
  that exist, and should go around them; this isn't tested.
- The weights were found by hand on 4 to 12 seeds (the relay 10 mV, the value 8 mV, the field, the go hold
  and the register's relay), then run on 20.
- Stopping with the given field holds by one step of value: on a bench of three places in a line (the unit
  test), stay won at the goal on 4 seeds out of 4, but on 3 out of 4 with the first build.
- The clock is given from outside, the inputs are steady, and nothing is learned: the transitions, the
  spread and the preview nodes are wired by hand.
