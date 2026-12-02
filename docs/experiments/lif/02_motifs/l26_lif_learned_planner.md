# Experiment L26: the planner's transitions, learned by exploring (`l26_lif_learned_planner.py`)

L24 plans around walls with a wave from the goal that sets pointers, and L25 learns the position register's
transitions. The wave's links were still wired by hand, one per transition. Of all the planner's wiring, only
what links a pair (place, move) to the place it leads to depends on the world:

- the register's node writes the place reached (learned in L25);
- the wave's comparator for the pair is excited by the place reached.

The rest belongs to the pair itself: its comparator is inhibited by its own place, sets its own pointer, and
the pointer is read while its own place is held. Here both links are learned in the same exploration, and the
network plans on what it learned.

## The world

L24's and L25's grid: 5 by 5, with walls. It has 100 pairs (place, move): 68 are transitions, and 32 run into
a wall or an edge.

## The circuit (`motifs.learning_wave`, `motifs.pointers`)

- **The register of L25** (`learning_position_register`), with its depressing gates (use 0.2, recovery
  50 ms, relay 62 mV).
- **The wave's places.** There is one latch per place, set by its goal. Each place holds by itself once set
  (recurrence 0.6): no neighbour keeps it on after the wave has passed, as in L24.
- **A comparator per pair (place, move), walls included.** Each has 20 neurons:
  - it excites its own place (the wave spreading back from where the move leads);
  - it is inhibited by its own place (30 mV), so it stops once its place is in the wave;
  - it is excited by the place reached through plastic synapses from every place, starting at 0 mV (the
    triplet rule of L25, with `a_plus` 0.5 in place of 0.05);
  - it is excited by its teacher, the register's node for the same pair (10 mV).
- **The pointers.** One latch per pair, set by its comparator (`pointers`), and read by L24's chooser through
  depressing synapses. The chooser's go gates release the register's nodes, as the moves given from outside
  do while exploring.
- **The explore mode.** An input given from outside while exploring inhibits every place of the wave (30 mV).
  Seeing a place (64 mV) then drives it while the place is seen, but sets no latch and starts no wave.

While a move is taken during exploration, the register's node of the place left fires the pair's comparator,
and the place reached, seen, drives its own place of the wave. The rule binds the place reached to the
comparator, as in L25 it binds the node to the place reached in the next register.

## Exploring and planning

**Exploring.** It is L25's: 400 random moves given from outside, on the clock of L21 with a clear. The place
reached is seen while the move is on and perceived after it. Learning is on only while a move is on and for
100 ms after. Explore mode is on.

The pointers and the chooser are silent while exploring. To save time, the exploring circuit leaves them out.
The planning circuit is the exploring one plus those parts, built from the same seed, so it has the same
synapses. The learned weights are copied into it synapse for synapse (`Bench.plastic_state`,
`Bench.load_plastic`).

**Planning.** Learning and explore mode are off. A start and a goal at least 4 moves apart are drawn.

| Phase | Duration | What happens |
|---|---|---|
| wave | 1200 ms | the goal input is on (and stays on) |
| start | 200 ms | the start is perceived |
| rest | 300 ms | the guide is measured here |
| then 16 steps | 850 ms each | clear (100 ms), rest (50), go (200: the chooser's choice takes the move in the register), rest (100), copy (200), rest (200) |

The start is perceived after the wave on purpose. While the start is being set, the register's nodes leak, and
through the teacher links they can fire comparators. By the time the wave has passed, each place inhibits its
own comparators, so the leak sets no pointer.

## Conditions

| Condition | What changes |
|---|---|
| learned | as above |
| wired | the same circuit with nothing explored: every transition's projections from the place reached, to the register's next place and to the comparator, set by hand at 12 mV |
| no learning | the same exploration with learning off |
| no teacher | the lesion of the register's nodes onto the comparators: nothing makes a comparator fire while exploring |
| no explore inhibition | the lesion of the explore input onto the wave's places: seeing a place sets its latch |
| short exploration | 100 moves in place of 400 |

## Measures

As in L24 (reached, steps, toward, step, lost, stays, guide; see `l24_lif_walls.md`), and:

- **map:** share of the 100 pairs whose comparator learned right.
  - For a transition, its strongest learned projection comes from the place the move leads to, and is above
    1 mV.
  - Into a wall or an edge, every projection stays below 1 mV.
- **register:** the same for the register's nodes (L25's map).

## Results

10 seeds, with standard errors over seeds. An empty cell has no walk to average. On "wired" the maps are
those of the weights set by hand.

| Condition | Reached | Steps | Toward | Step | Lost | Stays | Guide | Map | Register |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| learned | 0.70 ± 0.15 | 1.14 ± 0.07 | 0.68 ± 0.15 | 0.99 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.75 ± 0.09 | 0.91 ± 0.03 | 0.91 ± 0.03 |
| wired | 1.00 ± 0.00 | 1.03 ± 0.03 | 1.00 ± 0.00 | 0.98 ± 0.01 | 0.04 ± 0.04 | 0.93 ± 0.07 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no learning | 0.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | | 0.04 ± 0.00 | 0.32 ± 0.00 | 0.32 ± 0.00 |
| no teacher | 0.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | | 0.04 ± 0.00 | 0.32 ± 0.00 | 0.91 ± 0.03 |
| no explore inhibition | 0.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | | 0.05 ± 0.01 | 0.33 ± 0.00 | 0.91 ± 0.03 |
| short exploration | 0.30 ± 0.15 | 1.12 ± 0.12 | 0.29 ± 0.15 | 0.99 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.36 ± 0.10 | 0.62 ± 0.02 | 0.62 ± 0.02 |

A map of 0.32 is what nothing learned gives: the 32 pairs into a wall or an edge are right, and no transition
is.

### On the GPU

The same experiment on the GPU simulator (`proto.lif.sim.gpu`, `L26_GPU=1`): the 50 explorations as one network,
then the 60 walks as another, each copy with the synapses Brian2 draws for its seed and its own noise, the
learned weights carried over synapse for synapse. It takes 29.8 minutes against 4 hours 54. Every measure
falls within the standard errors of Brian2's table; the maps and the guide are the same to two decimals.

| Condition | Reached | Steps | Toward | Step | Lost | Stays | Guide | Map | Register |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| learned | 0.60 ± 0.16 | 1.10 ± 0.05 | 0.64 ± 0.14 | 0.98 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.75 ± 0.09 | 0.91 ± 0.03 | 0.91 ± 0.03 |
| wired | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no learning | 0.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | | 0.04 ± 0.00 | 0.32 ± 0.00 | 0.32 ± 0.00 |
| no teacher | 0.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | | 0.04 ± 0.00 | 0.32 ± 0.00 | 0.91 ± 0.03 |
| no explore inhibition | 0.00 ± 0.00 | | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | | 0.05 ± 0.01 | 0.33 ± 0.00 | 0.91 ± 0.03 |
| short exploration | 0.30 ± 0.15 | 1.08 ± 0.08 | 0.29 ± 0.15 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.36 ± 0.10 | 0.62 ± 0.02 | 0.62 ± 0.02 |

On "learned", 6 walks of 10 reach the goal against 7. Three of the failures are those of Brian2's run, pairs
never met: on seed 4 neither pair into the goal (traced: both weights 0), on seeds 5 and 9 neither move toward
the goal from the start. The fourth, seed 7, comes from a pointer too many: at place 17 the pair moving right
holds a pointer beside the one moving down, and the walk goes back and forth between 17 and 18.


## What it shows

- **The network plans on links it learned by exploring.**
  - After 400 moves, 0.91 of the wave's pairs are learned right, as many as the register's.
  - 7 walks out of 10 reach the goal, in 1.14 times the fewest steps; the wired planner reaches it every
    time, in 1.03.
  - The planner's moves are taken as chosen (step 0.99), and once at the goal it stays there (1.00).
- **The failures are pairs never met.** On every seed, the pointers were traced (`L26_TRACE`): for each place
  whose pointers are wrong, whether the moves toward the goal from it were met while exploring.
  - On the 3 seeds whose walk didn't reach the goal, the planner never moved:
    - on one, neither pair leading into the goal had been met, so the wave couldn't leave the goal;
    - on the other two, neither move toward the goal from the start had been met.
  - At places whose moves toward the goal were never met, the pointers follow the map learned, not the
    world's: some point along a longer way around the pairs not met.
  - Short exploration makes it worse: 100 moves give a map of 0.62 and 0.30 of walks reach the goal.
- **Some places hold more pointers than they should.** On 7 of the 10 seeds, at 1 to 3 places, a pair whose
  move doesn't lead closer holds a pointer beside the one that does. The wired planner holds none. The walks
  that reached the goal took longer (1.14 against 1.03). Why the learned weights let these pointers
  set wasn't examined; uneven weights, which change when the wave reaches each comparator, may be the
  reason.
- **Each part is needed.**
  - Without learning, the comparators learn nothing. No pointer is set, and the planner never moves.
  - Without the teacher, nothing makes a comparator fire while exploring, so its links aren't learned: map
    0.32, nothing. The register's own map is as in "learned" (0.91).
  - Without the explore inhibition, the wave learns nothing either (map 0.33). Seeing a place sets its latch,
    and the places that stay on inhibit their own comparators. That this is why nothing is learned is likely
    but wasn't checked.
- **The settings were found in probes, each against a failure.**
  - The places hold by themselves after the wave (recurrence 0.6): without it they faded, and the pointers
    set late were wrong.
  - The comparators' links potentiate 10 times faster than the register's (`a_plus` 0.5): at 0.05 a visit
    gave 0.1 to 0.5 mV, too little to carry the wave, and at 1.0 the wave cascaded.
  - While exploring, the places are inhibited (30 mV) less than the place seen excites them (64 mV).
    Without the inhibition, 98% of the places' spikes fell outside the moment they were seen: the wave ran
    while exploring. With the inhibition alone, the place seen was silenced too.
  - The teacher drives the comparators with no bias from the explore mode: a bias made every comparator
    potentiate.
  - The start is perceived after the wave, as above.
  - As in every composition so far, these settings keep the motifs in the bands of rates where they work.

## Limits

- **The world gives the answer.** While exploring, the place reached is shown, as in L25. What the network
  doesn't do is learn without being shown where it is.
- **Exploring is random, and given from outside.** Nothing drives the network toward pairs it hasn't met, and
  every failure comes from a pair never met. Exploring for what is unknown would be the next step.
- **What is given rather than learned:**
  - a comparator and a pointer for each pair (place, move) exist in advance;
  - the explore mode is an input from outside, as the clock's phases are;
  - the start is perceived after the wave, an order the experiment sets.
- **Exploring and planning run on two circuits.** The exploring circuit leaves out the pointers and the
  chooser, which are silent while exploring, and the learned weights are copied into the planning circuit.
  This saves time and changes nothing the exploration does, but it is not one network running throughout.
- **The two links learn at different rates.** The comparators potentiate 10 times faster than the register's
  nodes. One rule serves both, with two settings.
- **The settings were found by hand** on 4 to 6 seeds, all of which reached the goal. On 10 seeds, 3 did not:
  probes on so few seeds overestimate.
- **The full run takes about 5 hours** with Brian2, 30 minutes on the GPU (see `docs/tools.md`); it has 10
  seeds.
