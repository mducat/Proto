# Experiment L17: needs weight the goals in the network (`l17_lif_need_weighted_goals.py`)

The second hand-written rule to move into the network, after the gate of L16 (which every condition here
uses). Until now the vote multiplied each goal's voice by its need's priority, the need over the strongest
need (`LIFAgent.priorities`). With `weighting="network"`:

- each need's units excite the goal units of its resource (`need_goal`, 0.25 mV per spike);
- the goal units read their assembly more weakly (`w_goal_weighted` 0.3 mV in place of 0.6);
- their biases are spread over 4 mV (`goal_spread`), so that how many of them fire grades the voice;
- the vote counts every goal for a need equally. Danger is still voted against by the agent.

**What the hand rule really was.** The 20 units of a goal are identical and noise-free, so they fire
together, and a single volley gives a full voice. Voices were all or nothing: of 320 recorded plans none
had a partial voice. Multiplying by the priority was therefore a threshold: a plan for a resource passed
if its need was at least 0.8 (`ACCEPT`) times the strongest need.

**Tuning, offline.** Goal units are deterministic and send nothing back, so their response can be
computed from recorded spikes. Plans were recorded from 8 tuning agents (seeds 1790 to 1797, 600 moves of
exploration, 20 plans each), and a simulation of the goal units reproduces the recorded voices in 319 of
320 plans. Two calibrations were run.

The first (`need_goal` 0.3, `w_goal_weighted` 0.25), chosen from 18 then 12 combinations on mean voices:

| Need | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.8 | 1.0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Plan reaches the resource | 0.00 | 0.21 | 0.58 | 0.84 | 0.93 | 0.97 | 0.99 |
| Plan doesn't | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.03 | 0.55 |

Its run accepted too few plans (below). Deliberation starts near a need of 0.57, where a mean voice of
0.9 hides plans below the threshold of 0.8. So the second (`need_goal` 0.25, `w_goal_weighted` 0.3,
the current one) was chosen on the share of plans whose voice passes 0.8:

| Need | 0 | 0.3 | 0.35 | 0.4 | 0.45 | 0.5 | 0.55 | 0.6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Plan reaches the resource | 0.04 | 0.45 | 0.72 | 0.82 | 0.90 | 0.94 | 0.95 | 0.98 |

Plans that don't reach the resource pass in at most 0.02 of cases up to a need of 0.9. The cost was
known in advance: weak needs (0.3 to 0.4) pass much more often than under the hand rule.

**The experiment.** Twenty agents (seeds 1700 to 1719) explore the hub world for 600 moves, then live
120 s with needs fatal after 30 s or 20 s, with the rules of L13 (peak evaluation, branch blame, 6 plans)
and routes read against true paths. Conditions:

- **hand**: the vote weighted by priorities (the reference);
- **equal**: the same agent, every goal for a need counted equally, with no input from the needs (does
  weighting matter at all?);
- **network**: the needs weight the goals in the network, explored again (identically: goal and need
  units draw nothing and send nothing back);
- **lesioned**: the network without `need_goal` (the control);
- **wanders**: never decides.

Following the roadmap, the rule is judged on decisions. Survival is reported too.

Second calibration (current), with standard errors over agents in every column:

| Fatal | Condition | Decisions | Accepted | Serving the strongest need | Reaching it | Life | Life less hand's | Alive |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 30 s | hand | 4.0 ± 0.6 | 0.73 ± 0.09 | 1.00 ± 0.00 | 0.55 ± 0.08 | 0.76 | | 0.40 |
| 30 s | equal | 5.6 ± 0.8 | 1.00 ± 0.00 | 0.32 ± 0.07 | 0.61 ± 0.08 | 0.71 | -0.05 ± 0.05 | 0.15 |
| 30 s | network | 3.1 ± 0.4 | 0.78 ± 0.08 | 0.71 ± 0.10 | 0.66 ± 0.08 | 0.64 | -0.12 ± 0.04 | 0.05 |
| 30 s | lesioned | 1.4 ± 0.2 | 0.40 ± 0.11 | 0.19 ± 0.12 | 0.78 ± 0.15 | 0.58 | -0.18 ± 0.06 | 0.05 |
| 30 s | wanders | 0 | | | | 0.86 | +0.10 ± 0.05 | 0.65 |
| 20 s | hand | 3.4 ± 0.6 | 0.88 ± 0.06 | 0.96 ± 0.03 | 0.52 ± 0.08 | 0.42 | | 0.00 |
| 20 s | equal | 3.9 ± 0.3 | 1.00 ± 0.00 | 0.38 ± 0.08 | 0.70 ± 0.06 | 0.34 | -0.08 ± 0.02 | 0.00 |
| 20 s | network | 2.1 ± 0.2 | 0.85 ± 0.07 | 0.77 ± 0.08 | 0.55 ± 0.08 | 0.33 | -0.09 ± 0.03 | 0.00 |
| 20 s | lesioned | 1.2 ± 0.2 | 0.25 ± 0.10 | 0.15 ± 0.10 | 0.65 ± 0.19 | 0.37 | -0.05 ± 0.03 | 0.00 |
| 20 s | wanders | 0 | | | | 0.54 | +0.12 ± 0.06 | 0.10 |

First calibration, for comparison (this run printed standard errors for life only):

| Fatal | Condition | Decisions | Accepted | Serving the strongest need | Reaching it | Life | Life less hand's | Alive |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 30 s | network | 2.5 | 0.51 | 0.96 | 0.68 | 0.62 | -0.14 ± 0.04 | 0.05 |
| 30 s | lesioned | 1.0 | 0.00 | | | 0.58 | -0.17 ± 0.05 | 0.05 |
| 20 s | network | 1.9 | 0.71 | 0.89 | 0.53 | 0.34 | -0.08 ± 0.03 | 0.00 |
| 20 s | lesioned | 1.0 | 0.00 | | | 0.39 | -0.03 ± 0.03 | 0.00 |

Hand, equal and wanders are the same agents and gave the same numbers in both runs.

Accepted is the share of deliberations that accepted a plan; serving the strongest need and reaching
it are shares of accepted plans (the plan's goal is the need that was strongest when deliberation began;
the route ends at that resource). Means over agents; life less hand's is the difference on the same
agent.

- **Weighting matters.** Without it (equal) every deliberation accepts its first plan that reaches any
  resource, and only 0.32 to 0.38 of them serve the strongest need. With priorities, 0.96 to 1.00 do.
- **Neither calibration matches the hand rule on both counts.** The first chose the need as well as the
  hand rule (0.89 to 0.96) but accepted too few plans (0.51 at 30 s). The second accepts as many as the
  hand rule (0.78 and 0.85 against 0.73 and 0.88) but serves the strongest need less often (0.71 and
  0.77): a goal for a weaker need now speaks too. Life is no better (-0.12 ± 0.04 at 30 s).
- **Why weights alone can't do it.** The hand rule is relative: a plan passes if its need is at least
  0.8 times the strongest need. A goal's voice in the network depends on its own need only, so no
  setting of the weights makes a need of 0.4 pass when it is the strongest and fail when another is at
  0.8. That needs competition between needs, such as inhibition between the need groups or between
  goal groups. That is the next thing to try, not a third calibration.
- **The control is weaker than in the first run.** With the stronger reading of the assembly, goals
  reach the threshold in 0.25 to 0.40 of deliberations with no input from the needs, and then serve
  the strongest need no more often than chance (0.15 to 0.19). So the needs still decide which need is
  served, but the reading alone now lets some plans through.
- **A failed deliberation is often fatal.** Six plans take about 24 s, during which a need fatal after
  30 s rises by about 0.8 (traced on one lesioned agent of the first run: deliberation began at a need
  of 0.59 and the agent died just after it ended). Accepting fewer plans costs life for this reason
  (known problem 10).
- As in L12 to L16, wandering lives longest in this world.

Functional markers only (§9.3, §9.4). Running time: 120 min, then 127 min (Cython, three explorations per agent).
