# Experiment 09: what goals evaluate and what a rejection blames (`e09_evaluation.py`)

Same world, with 20 new agents (seeds 200 to 219), comparing rules with a limit of 6 plans unless
stated. "Peak" takes each goal's best voice during the plan. "Last" takes its voice at the plan's
last new state, where it stops advancing. Reached is the mean share over 3 starts and 2 needs.

| Evaluation | Blame | Plans at most | Reached | Plans used | Life, slow world | Life, fast world |
|---|---|---:|---:|---:|---:|---:|
| Peak | All later states | 6 | 0.73 | 1.7 | 0.45 (0.15) | 0.07 |
| Peak | Last state | 6 | 0.58 | 3.8 | 0.49 (0.10) | 0.08 |
| Peak | Last state | 12 | 0.88 | 5.5 | 0.48 (0.10) | 0.09 |
| Peak | After the last branch | 6 | 0.93 | 2.0 | 0.82 (0.75) | 0.06 |
| Last | All later states | 6 | 0.63 | 1.8 | 0.45 (0.15) | 0.07 |
| Last | Last state | 6 | 0.48 | 4.2 | 0.49 (0.10) | 0.08 |
| Last | Last state | 12 | 0.78 | 6.4 | 0.48 (0.10) | 0.09 |
| Last | After the last branch | 6 | 0.85 | 2.4 | 0.82 (0.75) | 0.06 |
| Wandering only | | | | | 0.64 (0.35) | 0.06 |

Life is the mean share of 200000 steps lived, with a need fatal after 40000 (slow) or 10000 (fast)
steps, and the share of agents surviving in brackets. No one survives in the fast world.

- **Blame matters more than evaluation.** Blaming only what follows the last open branch gives the
  best share reached for the fewest plans, under either evaluation.
- **Evaluating only the last state costs 0.06 to 0.09.** Most of that is plans that pass their goal
  and carry on: for food from place 2, peak with branch blame gives 0.85 and last gives 0.35.
- **Blaming only the last state backs up along a plan.** It works like a search, but needs far more
  plans: the first arm takes three rejections to leave.
- **Only branch blame makes deliberating pay.** In the slow world it lives 0.82 (75% surviving)
  against 0.64 (35%) for wandering. Every other rule does worse than wandering (0.45 to 0.49). In the
  fast world every rule is within 0.03 of wandering. Peak and last give the same life shares to two
  decimals in every row, which hasn't been explained.
- **Life shares rose with the changes listed under experiment 08.** Before relative priorities and
  `plan_quiet_steps`, every rule lived 0.33 to 0.39 in the slow world, branch blame included.

`world_config` uses peak evaluation with branch blame since this experiment, and experiment 08 uses
those.
