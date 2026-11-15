# Experiment L24: walls and a larger grid, with a wave from the goal (`l24_lif_walls.py`)

The planner of L23 chose moves from a value per place, spread backward from the goal. On a grid of 3 by 3 it
reached every goal. But its value falls geometrically with the distance: on a larger grid, places far from
the goal are alike. Here the grid is larger and has walls, and the distance is carried by the order in which
a wave reaches the places, not by a rate.

## The world

A grid of 5 by 5: 25 places, four moves (up, down, left, right). Two walls remove transitions:
- one between columns 1 and 2 on rows 0 to 3, with a gap on row 4;
- one between rows 2 and 3 on columns 2 and 3.

Each seed draws a start and a goal at least 4 moves apart. Over the 20 seeds, the shortest paths run from 4
to 14 moves (7.65 on average), and 16 of the 20 are longer than the straight distance: they go around a wall.

## The circuit (`motifs.wave_pointers`, with `motifs.move_chooser` and `motifs.position_register`)

- **A wave from the goal.** Each place is a latch (L19), set by the goal input at its place and by the places
  it leads to (slow synapses, 0.25 mV). Once the goal is on, its latch turns on, then its neighbours', and
  so on: a wave that spreads backward along the transitions that exist, about 65 ms a step, without fading,
  and around the walls.
- **A comparator per transition** (place, move, place reached). It is excited by the place reached (12 mV)
  and inhibited by the place (30 mV), so it fires only between the wave reaching the one and the other:
  when the move leads one step closer to the goal.
- **A pointer per transition.** The comparator sets it (20 mV); it is a latch of 40 neurons (recurrence
  0.7 mV, its own inhibition 4 and 12 mV) that holds after the wave has passed. The pointers that hold say,
  from each place, which moves are on a shortest path.
- **The chooser of L23** reads the pointers in place of the values. A preview node per transition passes
  its pointer while the place held releases it, through depressing synapses (use 0.3, recovery 300 ms,
  120 mV), since a pointer holds at anything from 36 to 181 Hz. The stay candidate reads the goal input at
  the place held: one is at the goal (10 mV). The selector's input is 12 mV and the go gates' hold 18 mV.
- **The position register** of L21 with gates (relay 7 mV), no clear.

The goal input stays on for the whole walk. The start is set for 200 ms through its "here" input, the wave
is given 1.2 s, then 16 steps of the clock of L23: go (200 ms), rest (200 ms), copy (200 ms), rest (300 ms).
Nothing in Python reads the network between steps.

## Conditions

| Condition | What changes |
|---|---|
| wave | as above |
| spread field | L23's value field (`value_field`, its settings of L23 B) in place of the wave and the pointers |
| no wave | the lesion of the projections between places: only the goal's neighbours are reached |
| no comparison | the lesion of the comparators' inhibition by the place: a pointer is set both ways |
| no pointer hold | the lesion of the pointers' recurrence: they fade once the wave has passed |

## Measures

Distances are shortest paths around the walls.
- **reached:** share of walks whose place held is the goal after some step;
- **steps:** steps to the goal over the shortest distance, over walks that reached it;
- **toward:** share of the steps before the goal is reached whose move, judged from the place held before,
  goes one place closer to the goal;
- **step:** share of steps whose place held after is where the chosen move leads from the place held before
  (no move should leave the place as it was);
- **lost:** share of steps after which no place is held;
- **stays:** share of the steps after the goal is reached whose place held is still the goal;
- **guide:** share of places from which the guide is right, in the 300 ms before the first step. For the
  wave, the pointers that hold (above 10 Hz) all lead one place closer and at least one does, and none
  holds at the goal. For the spread field, the most valuable option (a neighbour or the place itself) is
  one place closer, or at the goal the goal.

## Results

20 seeds, with standard errors over seeds. An empty cell has no walk to average.

| Condition | Reached | Steps | Toward | Step | Lost | Stays | Guide |
|---|---:|---:|---:|---:|---:|---:|---:|
| wave | 1.00 ± 0.00 | 1.01 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| spread field | 0.10 ± 0.07 | 1.25 ± 0.00 | 0.10 ± 0.05 | 0.96 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.77 ± 0.03 |
| no wave | 0.00 ± 0.00 | | 0.00 ± 0.00 | 0.94 ± 0.00 | 0.00 ± 0.00 | | 0.15 ± 0.01 |
| no comparison | 0.10 ± 0.07 | 2.88 ± 0.87 | 0.53 ± 0.03 | 0.97 ± 0.01 | 0.00 ± 0.00 | 0.12 ± 0.12 | 0.10 ± 0.01 |
| no pointer hold | 0.00 ± 0.00 | | 0.00 ± 0.00 | 0.95 ± 0.01 | 0.00 ± 0.00 | | 0.08 ± 0.02 |

## What it shows

- **The network finds its way around walls, given only the goal.** Every walk reaches the goal, in 1.01
  times the fewest steps, though most go around a wall and some take 14 moves; every move before the goal
  goes one place closer, and the network stays there once it arrives. Python gives the goal, the start and
  the clock.
- **The distance is in the order of the wave, not in a rate.** A wave of latches doesn't fade: it reached
  every place in the order of its distance (in probes, the first spike of each place came later for each
  step of distance, up to 12), at about 65 ms a step. The
  spread field of L23 fades. On this grid its best option is right from only 0.77 of places, and 0.10 of
  the walks reach the goal. In probes of the spread field alone, its rates fell to a plateau beyond 4 to
  5 steps, at every setting tried (tonic drive, spread, with and without a comparator that passes only from
  a stronger neighbour). The decrement per step shrinks with the rate unless the gain per step is exactly
  1, which loops make unstable.
- **The comparison is what makes the wave a guide.** Without the comparators' inhibition by the place, a
  pointer is set for every transition the wave crosses, both ways. The guide is then right from 0.10 of
  places, half the moves go toward the goal, and the walks wander (2.88 times the fewest steps for the 2 out
  of 20 that arrive).
- **The guide must outlast the wave.** Without the pointers' recurrence, they fade once the wave has
  passed: by the first step nothing is left to read, and no move is chosen. Without the spread between
  places, only the goal's neighbours are reached, and walks starting 4 moves away or more have no guide.
- **The pointers had to be read as on or off.** A pointer holds at whatever rate its latch settles to, from
  36 to 181 Hz. Read through fast synapses, strong pointers leaked through the preview gates of places not
  held, and their leaks added up in the selector, where every place's node for a move meets. Weak pointers
  didn't pass. Depressing synapses (L22) bound what a held input drives, so the reading depends little on
  the rate. This is the use L22 found no place for: a held input whose onset doesn't matter.
- **Many settings were needed, and each failed in its own way.** In probes:
  - the pointers didn't arm when the wave was fast;
  - small latches (20 neurons) faded within seconds;
  - stronger latches fired at 250 Hz and leaked;
  - more self-inhibition made them fragile again.
  The kept settings sit between these failures. The motifs work in bands of rates, and every composition
  so far has had to bring them back into those bands.

## Limits

- The places of the wave latch at about 300 Hz, far above a cortical rate. Raising their own inhibition
  brought them to 60 to 110 Hz, but fewer pointers were set and the guide was wrong from up to a third of
  places (in probes).
- One goal per walk: the wave and the pointers are cleared by a reset input, which wasn't used here, and
  clearing failed in probes, where places held by their neighbours outlasted it.
- The weights were found by hand on 2 to 12 seeds, then run on 20.
- Nothing is learned: the transitions, the wave's links, the comparators and the preview nodes are wired by
  hand, one per transition.
- The clock is given from outside, the inputs are steady, and the wave is given 1.2 s before the first move,
  enough for this grid.
- The wave is a known idea for planning in networks (Ponulak and Hopfield 2013, where the wave shapes
  synapses by STDP; here it sets latches). It is wired here, not found.
