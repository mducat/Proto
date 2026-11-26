# Experiment L18: needs compete before they reach the goals (`l18_lif_need_rivalry.py`)

The third hand-written rule to move into the network, after the gate (L16) and needs weighting goals
(L17). L17 left a problem: the hand rule is relative (a plan for a resource passes if its need is at
least 0.8 times the strongest need), and a goal's voice in the network depended on its own need only.
Of two calibrations, one served the strongest need (0.96) but accepted too few plans, the other accepted
enough but served a weaker need too often (0.71). L18 adds competition between the needs.

## The mechanism (`need_relay`)

- **A relay group per need** (20 neurons, no noise), excited by its need's units (1.5 mV per spike) and
  inhibited by the relays of the other needs (`relay_rivalry`, 1.0 mV per spike). Only the strongest
  need's relay fires; needs that are equal share.
- **The relays excite the goal units of their resource**, in place of the needs (the projection keeps
  the name `need_goal`), through **depressing synapses**: each spike uses half of a resource that recovers
  over 50 ms (`relay_use`, `relay_recovery`), with a weight of 2.0 mV. The drive then levels off as a
  relay's rate rises with its need.
- **The reading of the assembly** is L17's first (0.25 mV), which leaves a goal silent without its need.
- Relays and goal units send nothing back to the rest of the network, which runs exactly as before
  (reference spikes identical, 133 arrays).

## How it was found: four designs, offline

All tuning used plans recorded from L17's 8 tuning agents (seeds 1790 to 1797), replayed through
simulated goal units (L17's offline simulator, which matched the network in 319 of 320 plans). The
relays are deterministic, so they were simulated from the needs alone. Each design was scored against the
hand rule on 36 pairs of needs (the goal's own and the other one, at least one of them 0.55 or more,
where deliberations start), on 24 plans that reach the resource and 17 that don't (every eighth).

| Design | Agreement with the hand rule | Strongest need passes | Clearly weaker need passes | Plans that miss pass |
|---|---:|---:|---:|---:|
| L17's first calibration (no competition) | 0.785 | | | 0.06 |
| Each need inhibits the other needs' goals (0.1 mV) | 0.787 | | | 0.06 |
| Competing relays, plain synapses (0.25 mV) | 0.860 | 0.94 | 0.03 | 1.00 |
| Competing relays, plain synapses (0.15 mV) | 0.615 | 0.57 | 0.00 | 0.00 |
| Competing relays, depressing synapses (2.0 mV) | 0.891 | 0.96 | 0.00 | 0.00 |

"Clearly weaker" is a need under 0.8 of the other; "plans that miss" are plans that never reach the
resource, at a need of 0.6 or 0.9 and no rival.

- **Inhibiting the other needs' goals changed nothing** (0.787 against 0.785). Need units fire at 57 Hz at
  a need of 0.55 and 90 Hz at 0.9, too close for a difference between them to act as a relative
  threshold. Stronger need input (0.4 mV) made plans that miss pass every time.
- **Competing relays separate the needs**, but they fire faster than the needs (78 Hz at 0.55, 141 Hz at
  0.9), and with plain synapses a high need alone made a goal speak for any plan: no weight gave both a
  voice for the strongest need and silence for plans that miss.
- **Two ways of capping the relays' rate failed.** Adaptation lowered every rate and erased the
  contrast between rivals (a need of 0.6 against 0.9 passed like one against 0.7). A refractory period of
  15 ms made the inhibition arrive while the rival was refractory, and the competition disappeared.
- **Depressing synapses solved it.** The relays still compete freely, and the drive they pass on grows
  little with their rate. Weights of 1.6 to 2.5 mV all gave 0.96, 0.00 and 0.00; 2.0 was kept.
- **Where it differs from the hand rule: near ties.** The relays are a winner-take-all, stricter than
  the hand rule's margin: a need of 0.55 against 0.6, or 0.6 against 0.7, passes by hand and not here.
  The remaining disagreements (0.89 agreement) are all such cases.

A check in the network, before the run (seed 0, the goal's assembly stimulated or another one):

| Own need | Other need | Voice, plan reaches the resource | Voice, plan doesn't |
|---:|---:|---:|---:|
| 0.55 | 0 | 1.00 | 0.00 |
| 0.6 | 0.45 | 1.00 | 0.00 |
| 0.6 | 0.6 | 1.00 | 0.00 |
| 0.6 | 0.9 | 0.08 | 0.00 |
| 0.9 | 0 | 1.00 | 0.00 |

## The experiment

20 agents (seeds 1800 to 1819), explored for 600 moves in the hub world with the gate of L16, then
lives of 120 s with needs fatal after 30 s or 20 s, with the rules of L13. Conditions:

- **hand**: the vote weighted by priorities (the reference);
- **rivalry**: the needs weight the goals in the network, through competing relays;
- **no rivalry**: the same network with `relay_rivalry` lesioned (the control);
- **wanders**: never decides.

Following the roadmap, the rule is judged on decisions. Survival is reported too. Standard errors are
over agents (for the shares, over the agents that accepted a plan).

| Fatal | Condition | Decisions | Accepted | Serving the strongest need | Reaching it | Life | Life less hand's | Alive |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 30 s | hand | 3.5 ± 0.5 | 0.91 ± 0.05 | 0.97 ± 0.03 | 0.57 ± 0.07 | 0.65 | | 0.20 |
| 30 s | rivalry | 2.4 ± 0.2 | 0.79 ± 0.06 | 1.00 ± 0.00 | 0.62 ± 0.10 | 0.54 | -0.11 ± 0.04 | 0.05 |
| 30 s | no rivalry | 2.5 ± 0.2 | 0.79 ± 0.06 | 0.90 ± 0.04 | 0.69 ± 0.08 | 0.54 | -0.12 ± 0.04 | 0.05 |
| 30 s | wanders | 0 | | | | 0.87 | +0.22 ± 0.06 | 0.65 |
| 20 s | hand | 2.8 ± 0.6 | 0.84 ± 0.07 | 0.94 ± 0.06 | 0.39 ± 0.09 | 0.39 | | 0.00 |
| 20 s | rivalry | 1.8 ± 0.2 | 0.72 ± 0.08 | 0.94 ± 0.06 | 0.55 ± 0.11 | 0.33 | -0.06 ± 0.04 | 0.00 |
| 20 s | no rivalry | 1.8 ± 0.2 | 0.72 ± 0.08 | 0.86 ± 0.08 | 0.63 ± 0.11 | 0.33 | -0.06 ± 0.04 | 0.00 |
| 20 s | wanders | 0 | | | | 0.47 | +0.08 ± 0.05 | 0.10 |

The columns are those of L17: accepted is the share of deliberations that accepted a plan; serving the
strongest need and reaching it are shares of accepted plans.

- **With rivalry, accepted plans serve the strongest need as often as by hand** (1.00 ± 0.00 and
  0.94 ± 0.06, against 0.97 ± 0.03 and 0.94 ± 0.06). L17's first calibration had 0.96 and 0.89 with the
  same reading of the assembly, on other agents.
- **The lesion lowers only that share** (0.90 ± 0.04 and 0.86 ± 0.08). Decisions, acceptances and life
  are the same with and without rivalry: the competition decides which goal speaks, not whether one
  does. The effect is small because in most deliberations one need is clearly ahead, and then a weaker
  need's goal is silent in both networks.
- **More plans are accepted than with L17's first calibration** (0.79 and 0.72, against 0.51 and 0.71
  there), but fewer than by hand (0.91 ± 0.05 and 0.84 ± 0.07). Part of the gap is the near ties, where
  the relays are stricter than the hand rule's margin.
- **Fewer deliberations, and a shorter life.** The network agents start 2.4 deliberations against 3.5,
  and live 0.11 ± 0.04 less at 30 s, with or without rivalry. The cost belongs to the network's
  weighting, not to the competition. Wandering still outlives every deliberating agent in the hub
  world (+0.22 ± 0.06), as in L12 to L17.

Against the roadmap's criterion: the strongest need is served as by hand, which was the point of the
competition, with the lesion as control; acceptance is closer to the hand rule than in L17 but still
about 0.12 lower. Accepting is the next rule to move into the network.

Running time: about 122 min with Cython (three explorations per agent).
