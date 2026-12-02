# Experiment L25: the position register's transitions, learned by exploring (`l25_lif_learned_transitions.py`)

In L21 to L24, each transition (place, move, place reached) of the position register is a node wired by hand
to the place it reaches. Here the nodes exist, one per pair (place, move) and walls included, but what they
write is learned. Their projections to the next register start at 0. They are learned by a spike-timing rule
while the network explores the grid of L24.

## The world

L24's grid: 5 by 5, with walls. That gives 100 pairs (place, move): 80 are transitions, and 20 run into a
wall or an edge, where the move leaves the place as it was.

## The circuit (`motifs.learning_position_register`, `motifs.plastic`)

- **The position register of L21.** It is a master-slave pair of registers: the current place and the next
  one. It has gates by disinhibition and a clear of the next register.
- **A node per pair (place, move).** Each is a gate that the current place opens when the move is on. It
  projects to every place of the next register through plastic synapses that start at 0 mV.
- **The rule.** The plastic synapses follow the minimal triplet rule (Pfister and Gerstner 2006; the time
  constants of the core's associations).
  - A postsynaptic spike potentiates in proportion to recent presynaptic spikes times its own slower trace.
  - A presynaptic spike depresses in proportion to recent postsynaptic spikes.
  - Weights stay between 0 and 24 mV.
  - So two populations that fire together bind, and one that fires alone leaves the weight as it is.
- **Gates read the places through depressing synapses.** This applies to the nodes and to the copy gates
  (use 0.2, recovery 50 ms, relay 62 mV), as the chooser reads the pointers in L24. A place held long and
  firing fast can then neither open a gate alone nor run away through it.
- **Holds stronger than in L21.** The gates are held by 16 mV and released by 16 mV, and the copy writes
  with 20 mV.

## Exploring and testing

**Exploring.** First the start is perceived: its "here" input is on for 200 ms, then 300 ms of rest. Then
come 400 random moves, given from outside, each one step of the clock of L21 (850 ms in all):

| Phase | Duration | What happens |
|---|---|---|
| clear | 100 ms | the next register is cleared |
| rest | 50 ms | |
| move | 200 ms | from 50 ms on, the place reached is seen: its "see" input drives that place in the next register |
| rest | 100 ms | |
| perception | 200 ms | the place reached is perceived: its "here" input sets the current register, in place of the copy |
| rest | 200 ms | |

The plastic synapses learn only during the move and the 100 ms after it. This is a gate on plasticity that
comes from the clock, as the phases do. Into a wall nothing new is seen and nothing is perceived, so the node
binds to nothing.

**Testing.** Learning is off. A start is drawn anew and perceived, so that the walk doesn't keep to the
places explored last. Then come 16 random moves with no perception, on the clock of L21 (clear, move, copy).
Nothing in Python reads the network between steps.

## Conditions

| Condition | What changes |
|---|---|
| learned | as above |
| wired | L21's register with the clear, wired by hand: the reference, nothing explored |
| no learning | the same exploration with learning off: the projections stay at 0 |
| no clear | the exploration without the clear: the next register may still hold the place left when the move starts |
| no depression | the lesion of the depressing synapses: the gates read the places through plain synapses (relay 7 mV), as in L21 |
| short exploration | 100 moves in place of 400 |

## Measures

- **path:** share of test steps after which the place held is the true place.
- **step:** share of test steps after which the place held is where the move leads from the place held before.
- **known:** the same as step, counted only over moves whose pair was learned right and doesn't run into a
  wall.
- **lost:** share of steps after which no place is held.
- **walls:** step, counted over moves into a wall.
- **map:** share of the 100 pairs learned right, from the mean weights.
  - For a transition, the strongest projection goes to the place the move leads to, and is above 1 mV.
  - Into a wall, every projection stays below 1 mV.
- **seen:** share of the 100 pairs met while exploring.

## Results

10 seeds, with standard errors over seeds. An empty cell has nothing to average.

| Condition | Path | Step | Known | Lost | Walls | Map | Seen |
|---|---:|---:|---:|---:|---:|---:|---:|
| learned | 0.87 ± 0.09 | 0.96 ± 0.03 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.93 ± 0.03 | 0.87 ± 0.04 |
| wired | 0.96 ± 0.04 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.04 ± 0.04 | 1.00 ± 0.00 | | 0.00 ± 0.00 |
| no learning | 0.17 ± 0.03 | 0.25 ± 0.06 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.32 ± 0.00 | 0.87 ± 0.04 |
| no clear | 0.87 ± 0.09 | 0.96 ± 0.03 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.67 ± 0.02 | 0.87 ± 0.04 |
| no depression | 0.49 ± 0.14 | 0.74 ± 0.09 | 0.78 ± 0.11 | 0.13 ± 0.09 | 0.97 ± 0.02 | 0.84 ± 0.04 | 0.87 ± 0.04 |
| short exploration | 0.38 ± 0.13 | 0.59 ± 0.11 | 1.00 ± 0.00 | 0.04 ± 0.04 | 0.90 ± 0.10 | 0.62 ± 0.02 | 0.43 ± 0.03 |

### On the GPU

The same experiment on the GPU simulator (`proto.lif.sim.gpu`, `L25_GPU=1`): every condition and seed as one
network of 60 copies, each with the synapses Brian2 draws for its seed and its own noise. It takes 30.5
minutes against 3 hours 55. Every measure falls within the standard errors of Brian2's table; on one seed of
"learned" the register lost its place during the walk (lost 0.07 ± 0.07, against 0.00 ± 0.00).

| Condition | Path | Step | Known | Lost | Walls | Map | Seen |
|---|---:|---:|---:|---:|---:|---:|---:|
| learned | 0.80 ± 0.10 | 0.94 ± 0.03 | 0.95 ± 0.05 | 0.07 ± 0.07 | 1.00 ± 0.00 | 0.93 ± 0.03 | 0.87 ± 0.04 |
| wired | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | | 0.00 ± 0.00 |
| no learning | 0.17 ± 0.03 | 0.25 ± 0.06 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.32 ± 0.00 | 0.87 ± 0.04 |
| no clear | 0.87 ± 0.09 | 0.96 ± 0.03 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.67 ± 0.02 | 0.87 ± 0.04 |
| no depression | 0.52 ± 0.15 | 0.73 ± 0.10 | 0.77 ± 0.13 | 0.09 ± 0.09 | 0.97 ± 0.02 | 0.81 ± 0.05 | 0.87 ± 0.04 |
| short exploration | 0.38 ± 0.13 | 0.62 ± 0.10 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.62 ± 0.02 | 0.43 ± 0.03 |

## What it shows

- **The register learns where the moves lead, from exploring.**
  - After 400 moves, 0.93 of the 100 pairs are learned right, and 0.96 of the test steps go where the move
    leads. The wired register gets 0.99.
  - Every move whose pair was learned goes right (1.00), and no learned pair runs into a wall.
  - The errors that are left are pairs not met while exploring: 0.87 of the pairs were seen.
  - Without learning, the register keeps its place: only the moves into walls are right, and 0.25 of steps.
- **What isn't explored isn't known.** After 100 moves, 0.43 of pairs have been met and 0.62 are right; 0.59
  of steps go right. A pair that was met was learned right (known 1.00).
- **The learned map had to be kept out of a loop.**
  - With plain gates, as in L21, 0.74 of steps go right, and on some seeds the register stops moving.
  - In a probe of such a seed, one place of the current register fired at 350 Hz. Three places of the next
    register held above 200 Hz through the clear, and the nodes of that place had learned to write the place
    itself (12.7 mV).
  - Once learned weights make the next register fire fast, the gates leak. A place then feeds itself through
    its nodes, the next register and the copy, and the rule binds that loop while exploring.
  - Depressing synapses bound what a held place drives into its gates, as for the pointers of L24. With
    them, no loop was learned on the seeds probed.
- **The clear's lesion lowers the map but not the walk.**
  - Without the clear, 0.67 of pairs are right by the measure of the map, against 0.93, yet the walk is the
    same: 0.96 of steps are right.
  - Why the map's errors don't reach the walk wasn't examined.
  - The map is judged from mean weights per pair of populations, which may not be what drives the next
    register.
- **Several settings were found in probes, each against a runaway.**
  - Learning only while a move is on: plasticity during the copy learned loops that stay on a place.
  - Nothing learned into walls: a learned "stay" closed a loop through the copy.
  - Perception in place of the copy while exploring: the current register got stuck.
  - Stronger holds on the gates.
  - The depressing gates.
  - The motifs work in bands of rates, and, as in every composition so far, these settings bring them back
    into those bands.

## Limits

- **The world gives the answer.** While exploring, the place reached is perceived and drives the next
  register: the rule binds a node to a place it is shown, as in supervised learning. What the network
  doesn't do is learn without being shown where it is.
- **What is given rather than learned:**
  - the node for each pair (place, move) exists in advance, a conjunction ready for each pair it could meet;
  - the clock and the gate on plasticity are given from outside.
- **The learned weights are weaker than the wired ones.** They come to about 10 mV, against 24 mV wired, and
  vary with how often a pair was met.
- **The settings were found by hand** on 3 to 8 seeds, then run on 10. The full run takes about 4 hours (see
  `docs/tools.md`), which is why it has 10 seeds and not 20.
- **Only the register's transitions are learned.** The wave, its comparators and the chooser of L24 are still
  wired by hand, one per transition.
