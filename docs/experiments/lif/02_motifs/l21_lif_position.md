# Experiment L21: a position register composed of motifs (`l21_lif_position.py`)

Experiment 23 held the place one is at, in the rate model, with a drive moved by Python after each step, and
it held nothing. Here the register is the first composition of the motifs of L19 and L20, in the spiking
core, on the grid of experiment 22: six places (2 by 3), four moves (up, down, left, right), 14 transitions.

## The circuit (`motifs.position_register`)

- **Two registers** of one place out of six: the **current** place and the **next** one. Each is the item
  part of L20's register: populations of 40 neurons held by slow self-excitation (0.65 mV), with their own
  competition (4 and 8 mV).
- **A node per transition** (place, move, place reached): an AND of the current place and the move (2 and
  6 mV, fast synapses), which writes the place reached into the next register (24 mV).
- **A copy gate**: an AND of each next item and the gate writes the next place into the current register
  (as in L20's register).
- **A clear input** inhibits the next register (15 mV) before each move, so that a move into a wall (which
  has no node) should leave it empty and the copy write nothing.
- The current place is set from outside at the start, through a "here" input per place (perceiving where one
  is).

This is a master-slave register, as in a clocked flip-flop: the current place doesn't change while a move is
on, so a move can't be taken twice. The phases (clear, move, copy) are given from outside in a fixed order,
as a clock; nothing reads the network between steps. A first version with one register, where the nodes
wrote the current place directly, either took a move twice or lost the place (kept as a lesion).

## The task

Each seed starts at a random place (its "here" input for 200 ms, then 300 ms of rest) and takes 8 random
moves, walls included. A step:
- the clear for 100 ms, 50 ms of rest;
- the move for 200 ms, 200 ms of rest;
- the copy gate for 200 ms, 300 ms of rest.

The register is read in the last 150 ms of each step: the place held is the item firing most, if above 5 Hz.

## Conditions

| Condition | What changes |
|---|---|
| register | as above |
| no clear | the lesion of the clear's projections |
| one phase | the lesion of the next register: the nodes write the current register directly |
| no copy gate | the lesion of the copy gate's projections onto the copy ANDs |
| no competition | the lesion of the inhibition onto the items of both registers |
| no self-excitation | the lesion of the items' self-excitation in both registers |

## Measures

- **path:** share of steps after which the place held is the one the moves lead to from the start;
- **step:** share of steps whose place held after is where the move leads from the place held before. Each
  step is judged on its own, so that one error doesn't count again at every later step;
- **lost:** share of steps after which no place is held;
- **walls:** step, over moves into a wall;
- **held:** rate of the item held, when right on the path.

## Results

20 seeds, with standard errors over seeds.

| Condition | Path | Step | Lost | Walls | Held (Hz) |
|---|---:|---:|---:|---:|---:|
| register | 0.74 ± 0.08 | 0.93 ± 0.01 | 0.00 ± 0.00 | 0.82 ± 0.04 | 41.9 ± 0.6 |
| no clear | 0.71 ± 0.07 | 0.88 ± 0.03 | 0.03 ± 0.02 | 0.74 ± 0.06 | 42.5 ± 0.8 |
| one phase | 0.21 ± 0.05 | 0.44 ± 0.06 | 0.66 ± 0.06 | 1.00 ± 0.00 | 39.5 ± 1.1 |
| no copy gate | 0.25 ± 0.04 | 0.39 ± 0.05 | 0.06 ± 0.04 | 1.00 ± 0.00 | 39.6 ± 1.2 |
| no competition | 0.19 ± 0.04 | 0.34 ± 0.04 | 0.00 ± 0.00 | 0.69 ± 0.07 | 443.9 ± 0.3 |
| no self-excitation | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | |

Numbers from the merged build of the circuits (`motifs.build_merged`, the default of `Bench`). The first build (one Brian2 object per population and projection, other random connections) gave the same picture, with differences of one to two standard errors. With the first build, a step was right 0.90 ± 0.03 of the time with the clear and 0.89 ± 0.03 without it, and 0.59 ± 0.06 with one phase.

## What it shows

- **The register follows the moves, without Python between the steps.** A step is right 0.93 of the time,
  and the place is never lost (0.00). The place held fires at a steady 42 Hz. After 8 moves, 0.74 of
  the steps are still on the path: an error is kept, since the next steps start from the place held.
- **Two phases are needed.** With one register (the nodes writing the current place directly) a step is right
  0.44 of the time and the place is lost after two thirds of the steps: the place reached and the place the node reads
  compete while the move is on, and both often lose. The lesions of the copy gate (the place never moves),
  of the competition (every item runs away to the ceiling, 444 Hz) and of the self-excitation (nothing is
  held) each break it.
- **The errors come from nodes that fire on one input.** In traces on seed 0, a node fired without its move
  when the current place fired strongly just after being written (60 to 80 Hz), or without its place when the
  move's weight was high. The AND of L19 is selective in a band of input rates, and in a composition the
  rates leave that band. Moves into a wall are the most affected (0.82), since a spurious write is then the
  only write.
- **The clear helps little, if at all.** Emptying the next register before each move was meant to stop a wall
  from copying a stale place; with and without it, steps are right 0.93 and 0.88 of the time (0.90 and 0.89
  with the first build): a gap of one to two standard errors.
- **The composition is fragile.** The same weights gave 0.94 and 0.73 right on the path on the same 6 seeds,
  in probes that differed only by one more input population (which changes the random connections) and the
  clear phase. Weights balanced so that neither input alone could fire a node (1.4 to 1.6 and 4.5 to 5 mV)
  did worse (0.17 to 0.23).

## Limits

- The phases are a clock given from outside; the order is fixed and doesn't depend on the network.
- The weights were found by hand on 3 to 6 seeds, and the result depends on the random connections.
- The moves and the clock are inputs driven from outside, steady for 100 to 200 ms. Nothing chooses a move:
  this is the register a planner would use, not a planner.
- Nothing is learned: the transitions are wired by hand, one node each, as given.
