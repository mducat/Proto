# Experiment L10: goal units that evaluate, and a vote that chooses a plan (`l10_lif_goals_vote.py`)

As experiments 06 and 07, on L06's competitive core with L09's slower STDP. Paths A B D and A C E are
trained for 40 trials in a ratio, 100 ms per step with 50 ms between steps. Goal units
(`LIFConfig.goals`) are small populations of 20 LIF neurons outside the mesh, each excited by every
neuron of the assembly it wants and sending nothing back; which assembly is given by hand, as in
experiment 06. They have no noise and no random connections, so they draw nothing from the generator
and a network runs exactly as without them. A goal's voice is its peak smoothed rate during a plan,
divided by 30 Hz and capped at 1. The voice scale and the trust weights were picked on one network of
8 replicas (seed 0); results use 4 networks (seeds 1000 to 1003) of 5 replicas, 20 agents per
condition.

- **Goals evaluate (06).** With paths trained 1:1, over 6 plans per agent, goal D gives 1.00 at the end
  of `A B D` (24 plans) and 0.00 at the end of `A C E` (44 plans), and goal E the reverse. Before a plan
  reaches its last step both give 0.00: as in experiment 06, a goal is silent until the plan has
  reached it. The other plans pass through both middle steps (`A C B C E` and `A B C E`, 11 each). In
  all 20 agents the network's spikes are identical with and without goals.
- **A vote can overrule a habit (07).** A cue on A unrolls a plan with learning off; support is the sum
  of each goal's voice times its priority, and at 0.8 or above the plan is accepted. Otherwise the
  assemblies the plan reached (except A) lose trust (inhibitory weight 3), the others gain it (weight
  0), and the cue comes back, for at most 6 attempts. This loop is written by hand, as in experiment 07.

  | Condition | Accepted `A B D` | Accepted `A C E` | None | Mean attempts | Accepted plans |
  |---|---:|---:|---:|---:|---|
  | 3:1, goal D | 1.00 | 0.00 | 0.00 | 1.0 | `ABD` 20 |
  | 3:1, goal E | 0.00 | 0.30 | 0.00 | 2.0 | `ABCE` 12, `ACE` 6, `ACBCE` 2 |
  | 3:1, no goals | 1.00 | 0.00 | 0.00 | 1.0 | `ABD` 20 |
  | 3:1, goals D 0.6 and E 1.0 | 0.00 | 0.30 | 0.00 | 2.0 | `ABCE` 12, `ACE` 6, `ACBCE` 2 |
  | 3:1, goals D 0.6 and E 0.6 | 0.00 | 0.00 | 1.00 | | |
  | 1:1, goal D | 0.90 | 0.00 | 0.00 | 1.8 | `ABD` 18, others 2 |
  | 9:1, goal E | 0.00 | 0.00 | 0.90 | 2.5 | `ABCE` 2 |
  | 3:1, goal E that reads nothing | 0.00 | 0.00 | 1.00 | | |

  Goal D accepts the habit at once. Goal E rejects it and accepts a plan ending in E on the second
  attempt in every agent, but only 6 of 20 are exactly `A C E`: the suppressed B still fires on the way
  (`A B C E`), because its trust weight lowers its inhibition without removing its learned drive from
  A. With priorities 0.6 and 1.0, only the plan that serves E passes; with 0.6 and 0.6 no plan reaches
  0.8 and every agent stays undecided, as in experiment 07. A goal that reads nothing accepts nothing.
- **A strong habit blocks deliberation.** At 9:1, goal E rejects `A B D` and 18 of 20 agents never
  accept a plan in 6 attempts: suppressing B doesn't redirect the cue. Experiment 07 found the same from
  5:1 up.
- **What is still written by hand.** The vote, the threshold, the retry, which assemblies lose and
  gain trust, and the reading of a goal's peak voice are all in the experiment's loop, not in the
  network. The goals themselves are given, as in the rate model. What the spiking core adds is that
  plans are drawn from a distribution (L09), so a 1:1 agent with goal D sometimes needs a second
  attempt (mean 1.8).
