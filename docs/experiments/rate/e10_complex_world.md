# Experiment 10: a larger world that changes (`e10_complex_world.py`)

19 places: a corridor 0 to 7 with food at 7, a branch to water at 10, a dead end at 13, and a longer
second route to the food from 2 through 14 to 18 (7 moves from 3, against 4 by the corridor).
Agents explore 3000 moves, except where stated. The rules were traced on seeds 0 to 11, and these
results use seeds 600 to 619.

- **Reaching.** With one decision, from five far starts, 0.95 reach the resource after 1500 moves
  and 0.93 after 3000. With the default forgetting of links (`link_decay` 1e-5), 0.61 and 0.65:
  water at the end of a branch is visited rarely, and its link fades between visits below what
  recall needs. This world uses 2e-6.
- **Life.** Mean share of 200000 steps lived (share surviving):

  | Condition | Fatal after 40000 | 20000 | 10000 |
  |---|---:|---:|---:|
  | Deliberates | 0.91 (0.85) | 0.15 (0.00) | 0.06 (0.00) |
  | Plans run on past their verdict | 0.93 (0.90) | 0.19 (0.00) | 0.06 (0.00) |
  | No pause after a decision with no move | 0.92 (0.90) | 0.15 (0.00) | 0.06 (0.00) |
  | Goals judge the state a plan starts from | 0.91 (0.85) | 0.15 (0.00) | 0.06 (0.00) |
  | Link decay 1e-5 | 0.69 (0.60) | 0.18 (0.00) | 0.07 (0.00) |
  | First plan, no goals | 0.25 (0.00) | 0.13 (0.00) | 0.05 (0.00) |
  | Wanders | 0.27 (0.00) | 0.11 (0.00) | 0.05 (0.00) |

  In this world wandering is no longer enough: no wandering agent survives the slow world, against
  85% deliberating. As in experiment 08, nothing survives a faster world. Of the rules below, only
  slower forgetting of links changes life without danger.
- **Cut path.** With 5-6 cut, a hungry agent at 4 reaches the food within 6 decisions in 19/20 cases,
  in 9.2 moves (the way round is 8), after 3.9 plans. When it doesn't forget a path it found missing,
  12/20, after 4.7 plans.
- **Moved resource: not solved.** With water moved from 10 to 13, agents live 0.27 and none survive,
  whether or not they forget the missing resource (0.28). Nothing leads the agent to the new place:
  it has no directed search, and a random walk between the two takes about 320 moves, some 96000
  steps, more than a need allows.
- **Danger in one decision.** Place 5 harms the agent (+0.3 to every need). Hungry at 3, with an
  aversion of 0.3 or 1.0, 20/20 reach the food by the long route (7.0 moves) and none enter the
  danger. At 0.1 or 0, 35% take the short way through it. If plans run on past their verdict, 0/20
  reach the food at aversion 1.0: the danger met after the food cancels the vote.
- **Danger over a life: better, not solved.** At aversion 0.3 or 1.0 agents live 0.33 and 1 in 20
  survives, against 0.27 at 0.1 or 0. If goals also judge the state a plan starts from, they live 0.12
  and none survive. Agents still enter the danger about 3 times per life, by wandering.

Six rules were added for this world, all written by hand after a trace, and all only in
`large_world_config`, not `world_config`:

- **A plan stops at its verdict** (`plan_stops_at_verdict`): once accepted, or at a state voted against
  by at least `plan_veto`. It is needed for danger and changes nothing in life without it.
- **Goals listen only after the state a plan starts from** (`plan_judges_start=False`). That state is
  the place the agent stands on, so it says where a plan begins, not what it proposes. When the goals
  judged it, an agent deciding on the danger voted against its own starting place, the plan stopped
  there at once, and nothing was left to reject, so it never had a plan and wandered back into the
  danger. Found with the viewer on seed 500. When the start state ends, the goals' voices and peaks are
  reset (`GoalUnits.silence`).
- **Forgetting returns the budget** (`Mesh.forget_successors`). A path or resource found missing is
  erased, and the outgoing successor budget goes back to the other successors. Before, erasing a path
  lowered the drive to every remaining one, and agents got stuck.
- **A pause after a decision with no move** (`rethink_moves`, 10 moves of wandering). It was meant to
  save thinking, and makes no measurable difference.
- **Slower forgetting of links** (`link_decay` 2e-6), as above.
- **A thought isn't learned as what preceded the next place.** After deciding, the recorder forgets
  its states. Without this, the plan's last state was still recent when the agent set off, and the
  first place it perceived was linked to it, which taught impossible paths such as `7→9`. On the
  tuning seeds, 16% of plans then contained a jump and 0.76 reached their target, against none and 0.98
  after. This is a switch set by hand, like `Mesh.recalling` (known problem 11). Experiments 08 and 09
  give the same numbers with and without it.

Three earlier runs, on seeds that are now seen, showed what was wrong. Without these rules (seeds 300
to 319), deliberating lived 0.46 (0.30) in the slow world, and the danger task was met in 2/20
cases at aversion 1.0. With them but before the recorder fix (seeds 400 to 419), stopping at the
verdict lived 0.71 (0.25) against 0.98 (0.95) for plans that run on, which led to that fix. With
every rule except the start rule (seeds 500 to 519), deliberating lived 0.92 (0.90), and in the danger
world 0.12 with no survivor at aversion 0.3 or 1.0, against 0.20 at 0.1 or 0, which led to that rule.
On the tuning seeds it raised life with danger from 0.21 to 0.34 and left life without danger at 0.94.
