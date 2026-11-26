# Experiment L08: states with no input (`l08_lif_spontaneous.py`)

As experiment 03, on L06's competitive core: six unrelated assemblies, no stimuli and no training, for
4000 ms. Arousal is a uniform background drive to every excitatory neuron (`LIFConfig.arousal`), like a
neuromodulatory tone, with no onset transient. Noise is the membrane noise (4 mV by default). A state is
a single assembly active above 20 Hz for at least 20 ms; one that comes back within 30 ms is counted
once, since a held state's rate can dip briefly. "Cyclic" is the best share, over periods 2 to 6, of
states equal to the state that many places back. The grid was explored on one network of 8 replicas
(seed 0); results use 4 networks (seeds 1000 to 1003) of 5 replicas, 20 agents per condition.

| Arousal (mV) | Noise (mV) | States | Concepts reached | Immediate repeats | Share held | Cyclic | Two active |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 2 to 4 | 0.0 | 0.0 | | 0.00 | | 0.00 |
| 0 | 8 | 0.6 | 0.5 | | 0.02 | | 0.00 |
| 4 | 2 to 4 | 0.0 | 0.0 | | 0.00 | | 0.00 |
| 4 | 8 | 7.2 | 4.8 | 0.13 | 0.42 | 0.29 | 0.00 |
| 8 | 2 | 0.0 | 0.0 | | 0.00 | | 0.00 |
| 8 | 4 | 7.0 | 5.5 | 0.00 | 0.50 | 0.32 | 0.00 |
| 8 | 8 | 8.8 | 5.0 | 0.09 | 0.60 | 0.53 | 0.00 |
| 14 | 2 | 9.2 | 5.7 | 0.00 | 0.71 | 0.76 | 0.01 |
| 14 | 4 | 11.1 | 5.5 | 0.01 | 0.83 | 0.77 | 0.03 |
| 14 | 8 | 10.6 | 5.3 | 0.08 | 0.72 | 0.56 | 0.02 |
| 19 | 2 | 11.6 | 5.8 | 0.00 | 0.93 | 0.76 | 0.03 |
| 19 | 4 | 11.8 | 5.7 | 0.01 | 0.89 | 0.72 | 0.04 |
| 19 | 8 | 11.3 | 5.5 | 0.07 | 0.79 | 0.56 | 0.04 |

Controls at arousal 14 and noise 4: without adaptation one state holds the whole run (1 state, held
1.00); without shared inhibition assemblies come on together (two active 0.22 of the time) and single
states are rare (held 0.06).

- **A stream of states appears with arousal and noise.** Below a threshold that falls as noise rises
  (8 mV of arousal at noise 4, 4 mV at noise 8, between 8 and 14 at noise 2), nothing happens. Above it,
  about 7 to 12 states in 4 s, reaching 5 to 6 of the 6 assemblies, with almost no immediate repeat.
  Experiment 03 found the same kind of stream, and also needed the right arousal and noise.
- **The order is close to a cycle.** At higher arousal with little noise, three in four states repeat
  the state a fixed number of places back (`A E D C B A E D C B …`): the assembly that rested longest
  has recovered most from adaptation and wins next. More noise breaks the cycle in part (0.56 at
  noise 8). Experiment 03's streams also fell into loops. Unlike experiment 03, the stream doesn't
  disappear at the highest noise tried.
- **What it rests on.** Adaptation ends each state and inhibition keeps one at a time; both controls
  show it. Nothing was tuned for this experiment: the core is L06's, and only arousal was added.
- **Not shown.** The assemblies are unrelated and untrained, so this says nothing yet about what a
  stream would do with learned links or associations, which is what made experiment 03's stream
  appear in the first place.
