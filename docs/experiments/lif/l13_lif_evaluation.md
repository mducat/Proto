# Experiment L13: what goals evaluate and what a rejection blames, for the spiking agent (`l13_lif_evaluation.py`)

Experiment 09 on the agent of L11 and L12. Each of 20 new agents (seeds 1200 to 1219) explores for 600
moves and is kept; every rule starts from that same state (`LIFAgent.rollback`). "Peak" judges each
goal by its best voice during the plan, "last" by its best voice from the plan's last new state on.
A rejected plan blames every place, only its last place, or the places after its last open branch.
Plans stop at their verdict or when no place is active, as in L12; a plan judged on its last state
can't stop at a verdict, so it runs until quiet or for 2.5 s. No parameter was chosen here.

Reached is the mean share over 3 starts and 2 needs. Life is the mean share of 120 s lived with a need
fatal after 30 s or 20 s, the share of agents surviving in brackets.

| Evaluation | Blame | Plans at most | Reached | Plans used | Life, 30 s | Life, 20 s |
|---|---|---:|---:|---:|---:|---:|
| Peak | All | 6 | 0.70 | 2.4 | 0.79 (0.35) | 0.49 (0.05) |
| Peak | Last place | 6 | 0.72 | 2.3 | 0.78 (0.40) | 0.49 (0.05) |
| Peak | Last place | 12 | 0.73 | 3.0 | 0.81 (0.40) | 0.52 (0.05) |
| Peak | After the last branch | 6 | 0.68 | 2.3 | 0.82 (0.40) | 0.49 (0.05) |
| Last | All | 6 | 0.35 | 4.5 | 0.60 (0.15) | 0.35 (0.00) |
| Last | Last place | 6 | 0.25 | 5.0 | 0.65 (0.15) | 0.37 (0.00) |
| Last | Last place | 12 | 0.28 | 9.1 | 0.74 (0.15) | 0.48 (0.00) |
| Last | After the last branch | 6 | 0.23 | 5.0 | 0.64 (0.15) | 0.38 (0.00) |
| Wandering only | | | | | 0.92 (0.80) | 0.56 (0.20) |

- **Evaluation matters here, and blame doesn't: the reverse of experiment 09.** There, blame moved the
  share reached from 0.58 to 0.93 and evaluation cost 0.06 to 0.09. Here the four peak rows lie within
  0.05 of each other (0.68 to 0.73), about what 20 agents can't separate, and judging only the last
  state costs 0.35 to 0.47. With peak evaluation a decision uses about 2.3 plans, so blame acts only
  once or so per decision, which may be why its form hardly matters. That was not tested.
- **Why the last state fails was not traced.** Experiment 09 found that plans passing their goal and
  carrying on cost the last-state rule; a spiking plan runs on through its held states in the same way,
  but the plans of this experiment weren't inspected for it.
- **L11 and L12 repeat on new seeds.** Peak with branch blame reaches 0.68 (L11: 0.66), and blaming
  whole 0.70 (L11: 0.69). Over a life at 30 s it lives 0.82 against 0.92 for wandering (L12: 0.76
  against 0.87): wandering still does better than deciding, unlike experiment 09, where branch blame
  lived 0.82 and wandering 0.64.
- **Life doesn't follow the share reached.** Last-state rules that reach 0.23 to 0.35 still live 0.60
  to 0.74, since a failed decision leaves the agent wandering. Trying 12 plans instead of 6 under last
  evaluation lives longer (0.74 against 0.65), which hasn't been explained.

Functional markers only (§9.3, §9.4). Running time: 3 h 45 min (Cython, one network per agent).
