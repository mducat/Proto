# Experiment L09: branching between learned successors (`l09_lif_branching.py`)

As experiment 05, on L06's competitive core. Paths A B D and A C D are trained for 40 trials in a ratio
(C's path last in each block), 100 ms per step and 50 ms between steps, then 800 ms of silence. A is
then cued 10 times in each agent with learning off, 1.5 s apart, and the path is the order in which
assemblies become the most active one. "Mixed" is the share of agents that took both paths in their 10
cues; "clean" is the share of cues giving exactly `A B D` or `A C D`. The slower STDP rate was picked on
one network of 8 replicas (seed 0); results use 4 networks (seeds 1000 to 1003) of 5 replicas, 20
agents and 200 cues per condition.

- **With L06's STDP, training frequency is forgotten.** Each pairing moves a link by 3% of its maximum,
  so A→B and A→C both reach their maximum (0.20 mV) whatever the ratio. 1:1, 3:1 and 9:1 give nearly
  the same result, B in about half the cues, and every agent takes both paths. The noise is drawn the
  same way in each, since it depends only on the time simulated, so once the links are equal so is the
  rest.
- **With an STDP six times slower, frequency makes a habit, and the choice is a distribution.**

  | STDP | Ratio | Takes B | Mixed | Clean | A→B | A→C |
  |---|---:|---:|---:|---:|---:|---:|
  | L06 (3%) | 1:1, 3:1, 9:1 | 0.53 | 1.00 | 0.61 | 0.20 | 0.20 |
  | Slower (0.5%) | 1:1 | 0.54 | 1.00 | 0.61 | 0.20 | 0.20 |
  | Slower (0.5%) | 3:1 | 0.90 | 0.55 | 0.89 | 0.20 | 0.17 |
  | Slower (0.5%) | 9:1 | 1.00 | 0.00 | 1.00 | 0.20 | 0.06 |

  At 3:1, 90% of cues take the frequent path and 11 of 20 agents sometimes take the other. In
  experiment 05 a 3:1 history gave 100% of one path, with no distribution at any noise. At 1:1 many cues
  pass through both middle steps (`A C B C D`, 17 of 200), so only 61% are clean.
- **Steering by inhibitory weights works at 1:1 and fails against a strong habit.**

  | Condition (slower STDP) | Takes B | Mixed | Clean | Most common |
  |---|---:|---:|---:|---|
  | 1:1, C suppressed (2.0) | 0.82 | 0.85 | 0.81 | `ABD` 162, `ACBD` 33 |
  | 1:1, B protected (0) | 0.83 | 0.75 | 0.82 | `ABD` 164, `ACBD` 35 |
  | 3:1, C protected (0) | 0.77 | 0.60 | 0.19 | `ABCD` 154, `ACD` 38 |
  | 9:1, C protected (0) | 1.00 | 0.00 | 0.99 | `ABD` 199 |
  | 9:1, B suppressed (3.0) | 1.00 | 0.00 | 1.00 | `ABD` 200 |

  At 3:1, protecting C adds it after B (`A B C D`) more than it replaces B, since a protected assembly
  receives no shared inhibition. At 9:1 neither protecting C nor suppressing B changes the path. In
  experiment 05 a strong habit could be blocked but not redirected; here it can't even be blocked by a
  weight of 3.
- **The slower STDP costs chain learning.** Chains A B C D E with 50 ms pauses are exact in every agent
  from 10 trials (L06: from 2). With 200 ms pauses they are never learned in 20 trials: fewer spike
  pairs reach across the longer pause, and at 0.5% per pairing the link doesn't grow enough. A single
  learning rate can't give both one-trial chains and a memory of frequency.
