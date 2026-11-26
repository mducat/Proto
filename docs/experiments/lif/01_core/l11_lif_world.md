# Experiment L11: an agent with a spiking core in a small world (`l11_lif_world.py`)

As experiment 08: a hub (0) with three arms of three places, food at 3, water at 6, nothing at 9.
Each place is an assembly of L07's binding core, and so are food and water (`proto.lif.agent`). The
agent wanders at random for 600 moves, each showing the new place for 100 ms, with its resource if it
has one, then 50 ms of pause, with learning on. A need sets the priority of its goal unit, and deciding
is the vote of L10. "Reached" means that walking the accepted plan ends at the resource. Each agent is
its own network, since agents walk different paths.

Making the agent work took several rules, each found by tracing failures on seeds 0 to 7:

- **Assemblies come in two groups** (`association_groups`): places, and resources. Associations form
  only between groups and successor links only within one. With associations between places, a walk
  that passes the same places again and again bound neighbours into one another and plans jumped
  between places that aren't neighbours; with links into resources, a goal spoke as soon as the place
  before the resource came on.
- **An accepted plan is read back from its goal.** At the hub the three arms take turns for a while
  (`0 1 4 1 4 5 6`) before one wins, so a plan read forward often follows the arm that lost. The plan
  is cut 300 ms after its goal spoke loudest, then read back from the last place in it that the agent
  associates most with what the goal wants, each earlier state that neighbours the last place found
  being the step before. The walk stops where the resource is found.
- **Blame and trust** follow experiment 09: after a rejected plan, the places after its last branch
  point are suppressed (inhibitory weight 6) and the others protected (weight 0.5). A branch point is
  read from the agent's own links.

All of this is written by hand, as the rate model's `Agent.follow` and blame are. One more rule, a
switch letting links transmit only while a plan unrolls (`LIFCore.set_link_gain`, like the rate model's
`Mesh.recalling`), was used during tuning. A first run on seeds 1000 to 1019 found it did worse than
links that always transmit (0.42 against 0.75 reaching, and in only 60 to 65% of agents was each
resource associated most with its own place, against all of them). Without link input the next place
displaces the last more slowly, so a resource binds to the place before its own. Links now always
transmit, and the switch is a control. Because that choice was made on seeds 1000 to 1019, the results
below use new seeds, 1100 to 1119, 20 agents per condition.

- **The map forms.** In every agent all 18 steps between neighbours are learned (links at least half
  their maximum), and no link joins places that aren't neighbours. Food is associated most with
  place 3 in 20 of 20 agents, water with place 6 in 19.
- **The need chooses the plan, and goals matter.** Share of decisions that reach the resource:

  | Condition | 0, food | 0, water | 2, food | 2, water | 9, food | 9, water | All | Plans used |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | Intact | 0.70 | 0.90 | 0.95 | 0.50 | 0.40 | 0.50 | 0.66 | 2.1 |
  | Goals ignored (first plan) | 0.55 | 0.25 | 0.75 | 0.40 | 0.10 | 0.45 | 0.42 | 1.0 |
  | Goals that read nothing | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 6.0 |
  | A rejected plan blamed whole | 0.85 | 0.85 | 0.90 | 0.60 | 0.55 | 0.40 | 0.69 | 2.4 |
  | No STDP | 0.00 | 0.00 | 0.55 | 0.00 | 0.00 | 0.00 | 0.09 | 4.9 |
  | Links gated | 0.50 | 0.55 | 0.55 | 0.40 | 0.30 | 0.50 | 0.47 | 1.9 |

  Experiment 08 reached the resource in 0.85 to 0.90 of cases from every start. Here 0.66 overall:
  well from the hub and next to the food, poorly from the dead end at 9 and toward the far resource.
- **Branch blame doesn't help here.** Blaming a rejected plan whole does as well (0.69). In experiment
  09 it was what made deliberating pay, because blaming the hub blocked every later plan; here the
  protected weight of 0.5, rather than 0, may keep the hub usable. That was not tested separately.
- **Without STDP a little is still reached**, from 2 for food (0.55): with no links the cue on 2 holds,
  2 is associated a little with food, which is associated with 3, so the plan goes 2, food, 3 through
  associations alone.
- **Not done here.** The life with needs that rise and kill, and the comparison with wandering, are in
  [L12](l12_lif_life.md), experiment 09 in [L13](l13_lif_evaluation.md); experiment 10 in [L14](l14_lif_changing_world.md). A decision takes 2 to 6 plans of 4 s each of
  simulated time, about 1.5 min of computing on one core.
