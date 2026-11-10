# Experiment 08: an agent with needs in a small world (`e08_world.py`)

A hub (0) has three arms of three places, with food at 3, water at 6 and nothing at 9. The agent
wanders at random with no needs, then a need sets its goal's priority, and it walks the plan that
the goals accept. Parameters were picked on seeds 0 to 11 (`world_config`), and these results use
seeds 100 to 119. Where the numbers say "reached", a plan was followed to the resource.

- **A map forms from wandering.** After 1000 moves, no places have merged, all 18 steps between
  neighbours are known, and each resource is bound to its place (links of 0.95). At 100 moves
  those links are 0.30 and 0.40.
- **Latent learning works from the hub.** After exploring with no needs, a hungry agent reaches the
  food in 3 moves, the shortest path, in 17/20 cases, after 1.8 plans on average. The other 3 get stuck.
- **The need chooses the plan, from any start.** Share reaching the resource, one agent in turn:

  | Start | Food | Water |
  |---|---:|---:|
  | Hub (0) | 0.85 | 0.90 |
  | 2, next to the food | 0.90 | 0.90 |
  | 9, a dead end | 0.90 | 0.90 |

  Before experiment 09 the starts away from the hub did much worse (water from 2: 0.60, both
  needs from 9: 0.45), because a rejected plan lost trust in the hub that every other plan must pass
  through. `world_config` now blames only what follows the last open branch (experiment 09).
- **Controls, from the hub.** With no goals the first plan reaches food in 11/20. Goals that can't
  read the workspace, or no successor learning, give 0/20. No change of weights gives 10/20, no
  inhibition of return 6/20, and no extra share for rare successors 12/20.
- **Deliberating pays in a slow world, not in a fast one.** Over a life with needs that rise and kill
  when full:

  | Steps to a fatal need | Deliberates | First plan | Wanders |
  |---:|---:|---:|---:|
  | 40000 | 0.96 (0.95) | 0.34 (0.00) | 0.56 (0.15) |
  | 20000 | 0.66 (0.45) | 0.17 (0.00) | 0.14 (0.00) |
  | 10000 | 0.06 (0.00) | 0.06 (0.00) | 0.05 (0.00) |
  | 5000 | 0.04 (0.00) | 0.03 (0.00) | 0.03 (0.00) |

  These are mean shares of a 200000-step life, with the share of agents surviving it in brackets.
  An earlier version did worse than wandering at 40000 (0.31 against 0.56). Three changes reversed
  that: branch blame, goal priorities relative to the strongest need (otherwise a plan's support
  depended on how long the agent had waited, and could fail the vote just past `DECIDE_AT`), and
  ending a plan after 200 steps with no state held (`plan_quiet_steps`) instead of 10000, since
  thinking costs time that needs keep rising through. At 10000 steps or fewer nothing survives,
  because a decision takes thousands of steps.

Getting a map at all needed three additions. With successor drive on while perceiving, the reciprocal
links of a path walked both ways merged neighbouring places into assemblies that never let go, so
that drive is now off except during deliberation (`Mesh.recalling`). Plans then bounced between two
places, hence inhibition of return. And a rare successor had too little drive to ever be tried, even
with the habit suppressed, hence `successor_share_power`. These apply through `world_config` only.
Experiments 01 to 06 don't use deliberation, and experiment 07's output is unchanged.
