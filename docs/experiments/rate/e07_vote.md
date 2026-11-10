# Experiment 07: a vote among goals chooses a plan (`e07_vote.py`)

A cue on A unrolls a plan with learning off, and goals vote on it: each goal's best voice during
the plan, weighted by its priority. At support 0.8 or above the plan is accepted. Otherwise units
in the plan lose trust (inhibitory weight +2), units outside it gain trust (weight × 0), and the
cue comes back, for at most 6 attempts. Paths A B D and A C E are trained, with A C E last.

- **A goal can overrule a habit.** At 3:1 for A B D, goal D accepts `A B D` at once. Goal E rejects
  it and accepts `A C E` on the second attempt, in 20/20 systems. At 1:1, A C E comes first
  because it was trained last, so goal E accepts it at once and goal D needs two attempts.
- **Without a goal the habit stands.** With no goals, the first plan is kept in 20/20 systems.
- **Priorities settle a conflict.** With goals D and E at 0.6 and 1.0, only `A C E` passes. At 1.0
  and 0.6, only `A B D` does.
- **The system can stay undecided.** With D and E both at 0.6, no plan reaches 0.8, and it alternates
  `A B D | A C E` until attempts run out in 16/20 systems. The other 4 stop at `A` on the sixth
  attempt, for a reason not yet understood. A goal no plan reaches (F) gives the same results.
- **Plans aren't compared.** With D and E both at 1.0, the habit is accepted first and the other plan
  is never tried. The first plan that passes wins.
- **Removing the habit isn't enough.** If rejection only adds inhibition to the plan, with no trust
  moved to other units, the system stops at `A` in 20/20 systems at 3:1. The weak alternative
  can only start when its own inhibition is lifted.
- **A strong habit blocks deliberation.** Goal E reaches `A C E` at 1:1 and 3:1. At 5:1, 7:1 and 9:1,
  every system gives `A B D | A` and stops, with no plan accepted.
- **A goal can be served by a middle step.** With A B D and A C D, which end the same way, goal C
  rejects `A B D` and accepts `A C D`, in 20/20 systems.
- **Controls.** Goals that can't read the workspace, or a shuffled goal, accept nothing (same results
  as goal F). With no change of weights, `A B D` repeats 6 times.
