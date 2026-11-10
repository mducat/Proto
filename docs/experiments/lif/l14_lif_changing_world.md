# Experiment L14: a larger world that changes, for the spiking agent (`l14_lif_changing_world.py`)

Experiment 10 on the agent of L11 to L13: 19 places, a corridor 0 to 7 with food at 7, a branch to
water at 10, a dead end at 13, and a longer route to the food from 2 through 14 to 18. Each agent
explores for 1500 moves and is kept, and every condition starts from that state. A separately explored
agent is used for the world with danger. Life is 120 s, as in L12; 20 agents per condition, seeds 1400
to 1419.

Changes from L11 to L13, which use the old values and readings:

- **A cue of 100 ms and a reading 600 ms past the verdict** (30 and 300 before), chosen on seeds 0 to 3
  by tracing plans. A 30 ms cue often failed to displace what was running, and plans began elsewhere;
  over a longer corridor a goal can speak two steps early. On those seeds 5 of 20 decisions reached
  the resource before and 12 of 20 after.
- **Routes are read from the learned map** (`reads_map`), a step being possible where a link is at
  least half its maximum. L11 to L13 read them against the world's true paths.
- **With danger, what follows a verdict can't undo it.** A plan is judged up to the moment its support
  reaches the threshold, and from its second state on (the rate model's `plan_judges_start=False`).
- **Forgetting** erases a path found missing (`forget_path`, both ways) and a resource not found where
  a plan ended (`forget_resource`).

A first run on seeds 1300 to 1319 exposed the second and third of these as faults. With true paths in
the reading, a cut path never appeared in a plan and nothing was ever forgotten, so the rows with and
without forgetting were identical; and danger met after the food cancelled accepted plans (4/20 reached
the food at aversion 1.0, against 18/20 without aversion). Because of those fixes, the results below use
new seeds.

**A. Reaching, one decision from five far starts** (experiment 10: 0.95 after 1500 moves):

| Condition | 2, food | 2, water | 13, food | 10, food | 7, water | Mean | Plans used |
|---|---:|---:|---:|---:|---:|---:|---:|
| Intact | 0.50 | 0.70 | 0.50 | 0.40 | 0.35 | 0.49 | 2.5 |
| Goals ignored | 0.35 | 0.20 | 0.35 | 0.15 | 0.10 | 0.23 | 1.0 |
| Cue 30 ms, reading 300 ms | 0.50 | 0.35 | 0.20 | 0.20 | 0.25 | 0.30 | 2.8 |

**B. Life**, share of 120 s lived (share surviving):

| Condition | Fatal after 40 s | 20 s |
|---|---:|---:|
| Deliberates | 0.56 (0.10) | 0.27 (0.00) |
| First plan | 0.56 (0.15) | 0.20 (0.00) |
| Wanders | 0.62 (0.25) | 0.23 (0.00) |
| Cue 30 ms, reading 300 ms | 0.54 (0.10) | |

**C. Cut path** (5-6 cut, hungry at 4, up to 6 decisions): with forgetting 11/20 reach the food, in 9.5
moves after 11.4 plans, and 0.9 things are forgotten per agent; without it 6/20, in 9.0 moves after 8.7
plans. The way round is 8 moves. Experiment 10: 19/20 and 12/20.

**D. Moved resource** (water from 10 to 13, fatal after 40 s): 0.59 with forgetting, 0.57 without, and no
agent survives. As in experiment 10, this isn't solved: nothing leads the agent to the new place.

**E. Danger at 5** (+0.3 to every need), hungry at 3, up to 3 decisions, then over a life:

| Condition | Reach the food | Moves | Plans | Agents entering danger | Life (fatal 40 s) | Entered per life |
|---|---:|---:|---:|---:|---:|---:|
| Aversion 1.0 | 10/20 | 5.8 | 7.0 | 0.25 | 0.28 (0.00) | 1.8 |
| Aversion 0.3 | 10/20 | 5.8 | 7.0 | 0.25 | 0.28 (0.00) | 1.8 |
| Aversion 0 | 14/20 | 4.2 | 2.8 | 0.80 | 0.25 (0.00) | 2.0 |
| Aversion 1.0, plans run on | 7/20 | 5.3 | 9.8 | 0.20 | | |

- **Goals still matter for a decision**: 0.49 reached against 0.23 when they are ignored.
- **A larger world doesn't make deliberating pay here.** Experiment 10 lived 0.91 deliberating against
  0.27 wandering. Here wandering lives 0.62 and deliberating 0.56, so the suggestion in L12 that a larger
  world would reverse the order is not supported for this world and these fatal times. Deciding reaches
  the resource in only half the decisions, and takes 2.5 plans.
- **Forgetting helps with a cut path** (11/20 against 6/20), now that it acts at all.
- **Aversion works in one decision and not over a life.** Entering danger falls from 0.80 of agents to
  0.25, at some cost in reaching the food. Over a life agents still enter about twice, as in experiment
  10, where they enter by wandering; this wasn't traced here. Aversions 1.0 and 0.3 are identical since
  either brings a plan through danger under the acceptance threshold of 0.8.
- **A map isn't the problem.** In the probes on seeds 0 to 3, every link between neighbours is learned and
  each resource is bound to its place. What fails is the unrolling of a long plan: at a branch the
  successors alternate for a long time, and a plan often passes its goal or wanders into another arm.

Functional markers only (§9.3, §9.4). Running time: 2 h 10 min (Cython, one network per agent and map).
