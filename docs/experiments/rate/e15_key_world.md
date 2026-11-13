# Experiment 15: a world where wandering fails (`e15_key_world.py`)

Roadmap step 5, for claim C10 (§9.10). In the hub world a random walk finds food and water often enough
to live, and in the spiking core it outlives deliberating (L12 to L14, L16). Until the task requires
plans, progress in deliberation can't be measured by survival.

**The world** (`proto.worlds.places.key_world`). The same hub, with food and water behind doors and a key at
the end of the third arm:

```
     3 (food) ][ 2 - 1 - 0 - 4 - 5 ][ 6 (water)
                         |
                         7 - 8 - 9 (key)
```

Entering 9 gives a key (one at most). A key opens one door once, from outside, and the way back is
always open. So every meal needs a trip to the key first. A world with state tells the agent's moves
through a new hook, `PlaceWorld.enter`, which does nothing in the other worlds.

**Walkers.** Simulated on the graph with the agent's timing (a move is 300 steps of travel and
perception), lives of at most 200 000 steps, needs rising together from 0, fatal at 1 and reset by
their resource, as in experiment 08. A walk needs no mesh, so the cognitive system isn't run.

- **wanders**: a random walk, in the hub world and in the key world;
- **knows**: an agent that knows the world, key and doors included. From a need of 0.6 (`DECIDE_AT`)
  it takes the shortest way to the resource most needed, through the key if it must, and thinking
  costs it nothing. It is an upper bound for any deliberation, and the control that shows the world
  can be lived in.

100 walkers per condition; means with standard errors.

| Fatal after (steps) | Condition | Life | Alive | Meals |
|---:|---|---:|---:|---:|
| 40 000 | hub, wanders | 0.55 ± 0.03 | 0.20 ± 0.04 | 40.2 ± 2.7 |
| 40 000 | key, wanders | 0.22 ± 0.01 | 0.00 ± 0.00 | 1.8 ± 0.1 |
| 40 000 | key, knows | 1.00 ± 0.00 | 1.00 ± 0.00 | 16.3 ± 0.1 |
| 40 000 | hub, knows | 1.00 ± 0.00 | 1.00 ± 0.00 | 80.6 ± 1.3 |
| 20 000 | hub, wanders | 0.16 ± 0.01 | 0.00 ± 0.00 | 11.2 ± 0.9 |
| 20 000 | key, wanders | 0.10 ± 0.00 | 0.00 ± 0.00 | 0.8 ± 0.1 |
| 20 000 | key, knows | 1.00 ± 0.00 | 1.00 ± 0.00 | 27.0 ± 0.1 |
| 20 000 | hub, knows | 1.00 ± 0.00 | 1.00 ± 0.00 | 98.5 ± 1.2 |
| 10 000 | hub, wanders | 0.06 ± 0.00 | 0.00 ± 0.00 | 4.3 ± 0.4 |
| 10 000 | key, wanders | 0.05 ± 0.00 | 0.00 ± 0.00 | 0.3 ± 0.0 |
| 10 000 | key, knows | 0.16 ± 0.03 | 0.11 ± 0.03 | 5.8 ± 1.4 |
| 10 000 | hub, knows | 1.00 ± 0.00 | 1.00 ± 0.00 | 121.8 ± 0.9 |
| 5 000 | hub, wanders | 0.03 ± 0.00 | 0.00 ± 0.00 | 1.6 ± 0.2 |
| 5 000 | key, wanders | 0.03 ± 0.00 | 0.00 ± 0.00 | 0.1 ± 0.0 |
| 5 000 | key, knows | 0.03 ± 0.00 | 0.00 ± 0.00 | 0.3 ± 0.1 |
| 5 000 | hub, knows | 0.44 ± 0.05 | 0.43 ± 0.05 | 63.5 ± 7.2 |

- **Wandering fails here.** With a need fatal after 40 000 steps a random walk lives 0.22 of its life
  in the key world against 0.55 in the hub world, and none survives (0.20 in the hub world). It eats
  1.8 times in a life against 40.
- **Plans succeed.** Knowing the way, an agent lives every life to the end at 40 000 and 20 000
  steps. So the step's criterion is met at those two rates, and they are the ones to use.
- **Faster than 20 000 steps the world is too hard for anyone.** A meal costs a trip to the key and
  back, about 12 moves or 3 600 steps from the hub, and both needs rise together.
- Knowing the way, an agent eats less often in the key world at 40 000 than at 20 000 steps (16 against
  27 meals): it acts only from a need of 0.6, and a slow world reaches it less often.

**Limits.** These are walks on the graph, not the cognitive system: the agent's own wandering is the
same walk plus the time a deliberation takes, which only shortens its life. The deliberating agent can't
use this world yet. It has no goal for the key, and when a planned step meets a closed door it erases
that path from its map (`Agent.forget_path`), as it does for a cut path in experiment 10. Using a key
needs a goal that serves another goal, which goals can't express (known problem 6).

Functional markers only (§9.3, §9.4). Running time: 5 s.
