# Experiment L12: a life with needs, for the spiking agent (`l12_lif_life.py`)

The life of experiment 08, for the agent of L11. After 600 moves of exploration each agent is kept
(`LIFAgent.snapshot`), and every condition lives 120 s of simulated time from that same state
(`LIFAgent.rollback`, which restores the network and the random state). Food and water needs start at
0, rise together, and kill when either reaches 1, after `fatal` ms without its resource. A move shows
the new place for 100 ms, then 50 ms of pause. At a need of 0.6 the agent decides, with priorities
relative to its strongest need, and walks the route; a decision that led nowhere is followed by 5
moves of wandering. Learning stays on.

One change from L11: a plan stops 300 ms after its verdict, or as soon as no place is active
(`stops_at_verdict`, off in L11, the counterpart of the rate model's `plan_stops_at_verdict`), since
thinking costs time that needs keep rising through. This and the fatal times were tried on seeds 0
to 3; the results use L11's agents, seeds 1100 to 1119.

Mean share of the life lived, with the share of agents surviving it in brackets:

| Fatal after | Deliberates | First plan | Wanders |
|---:|---:|---:|---:|
| 40 s | 0.92 (0.85) | 0.85 (0.70) | 0.95 (0.90) |
| 30 s | 0.76 (0.50) | 0.63 (0.25) | 0.87 (0.75) |
| 20 s | 0.36 (0.00) | 0.28 (0.00) | 0.44 (0.15) |
| 10 s | 0.13 (0.00) | 0.10 (0.00) | 0.14 (0.00) |

- **Listening to goals pays over taking the first plan**, at every fatal time (0.76 against 0.63 at
  30 s, 50% of agents surviving against 25%), as in experiment 08.
- **Wandering does better than deciding, at every fatal time.** This is the opposite of experiment 08,
  where deliberating lived 0.96 of a slow life and wandering 0.56. The world is small: a random walk
  from the hub reaches the end of a given arm in 45 moves on average (an exact count for this tree),
  about 7 s, and from one resource to the other in about 54 moves, 8 s. A decision takes 2 plans on
  average (L11), each a cue, a rest and an unroll of up to 4 s, and reaches the resource in 0.66 of
  cases. Before a need reaches 0.6 every condition wanders the same way, so deciding only replaces
  the last 40% of the time before a fatal need with something slower and less reliable than a walk.
  In experiment 08 time is counted in steps of the rate model and the world is the same, so the two
  tables are not on one time scale; the comparison holds for the order of the conditions only.
- **At 10 s nothing survives**, deliberating or not: a walk to one resource and on to the other takes
  longer than that on average.

What would make deciding pay here, not tested: decisions that take less simulated time, or deciding
earlier than 0.6. A larger world, tried in [L14](l14_lif_changing_world.md), did not reverse the order. Functional markers only (§9.3, §9.4).

Running time: 80 min (Cython, one network per agent, 12 lives each).
