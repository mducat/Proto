# Experiment 06: goal units that evaluate (`e06_goals.py`)

Paths A B D and A C E are trained 3:1. A cue on A gives the habit `A B D`, and protecting C gives
`A C E`, in all 20 systems. Goals are given by hand, sit outside the mesh, and only read the content
the workspace holds. Voices are read at the last step of each state.

- **Discrimination.** A goal's voice is 1.00 at the end of its own state and 0.00 on the others.
- **Different verdicts on one plan.** Goal D gives 1.00 at the end of `A B D` and 0.00 at the end of
  `A C E`, and goal E the reverse. The voices differ, but they are never opposed: a goal that isn't
  served gives 0, not a negative verdict, since the concepts are orthogonal.
- **Other goals.** A goal shared between D and E gives 0.71 at the end of either plan. A goal for F,
  which no plan reaches, stays at 0.00.
- **Controls.** With a shuffled goal pattern the voice stays within 0.02 of 0 on average. Goals that
  can't read the workspace stay at 0.00.
- **Non-interference.** Activity at every step is identical with and without goals in 20/20 systems,
  so goals only observe.
- **Goals say nothing before the end of a plan.** On B, the step that leads to D, goal D gives 0.00.
  At the branch point A, it can't tell the two paths apart.
