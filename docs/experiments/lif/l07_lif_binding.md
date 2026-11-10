# Experiment L07: binding by co-activity, alongside chains (`l07_lif_binding.py`)

Experiment 02 bound two concepts presented together: trained A+B ignite as one state, and a cue on A
brings B. Here the cores of different assemblies are joined by associations, learned by the minimal
triplet rule of Pfister and Gerstner (2006), fitted to visual cortex: a postsynaptic spike potentiates
in proportion to recent presynaptic spikes times its own slower trace, so between independent neurons
potentiation wins only above about 19 Hz. No gate is coded. Successor links still leave the end cells,
as in L03 to L06. The core is L06's (`binding_config` adds the associations).

One network learns a chain A B C D E (100 ms per step) and a pair F+G presented together (150 ms),
interleaved, for 20 trials. H is never trained. Each test comes after 1.5 s of rest. The parameters
were picked on one network of 8 replicas (seed 0); results use 4 networks (seeds 1000 to 1003) of 5
replicas, 20 agents per condition.

Getting here needed one more mechanism. With associations acting as plain pulses, bound assemblies drove
each other to the refractory limit (430 Hz), then, adapted, stayed silent at the next presentation, on
alternate trials. Input through associations now saturates toward a ceiling (80 mV), as postsynaptic
receptors do (`association_ceiling`). Below a ceiling of about 40 mV two bound assemblies still compete
and binding fails: the ceiling has to be of the order of an assembly's own recurrence.

- **Binding works, and leaves the chain intact.** Shares of 20 agents:

  | Condition | Exact chain | F+G as one state | Cue on F gives F+G | F+H give one winner | Cue on H gives H |
  |---|---:|---:|---:|---:|---:|
  | Associations, 200 ms pauses | 1.00 | 1.00 | 0.90 | 0.85 | 1.00 |
  | No associations, 200 ms pauses | 1.00 | 0.35 | 0.00 | 0.80 | 1.00 |
  | Associations, 50 ms pauses | 1.00 | 1.00 | 0.95 | 0.85 | 1.00 |
  | No associations, 50 ms pauses | 1.00 | 0.45 | 0.00 | 0.70 | 1.00 |
  | Associations, staggered pair | 1.00 | 0.00 | 0.00 | 0.70 | 1.00 |

  Associations F→G and G→F reach 7.6 and 7.7 mV, near their maximum of 8. Without them, F and G
  compete and a cue on F never brings G. The untrained H stays alone, and F+H give one winner about as
  often as without associations.
- **Successive steps are associated too.** A→B reaches 2.5 mV with 200 ms pauses and 8.0 with 50 ms,
  where each step arrives while the previous one still holds: what is active together binds, whichever
  way it came to be. The chain is still read exactly in 20 of 20, and on the tuning network (200 ms
  pauses) two assemblies were active together 3% of the time, in brief transitions such as `A AB B`.
  That overlap was not measured with 50 ms pauses, where A→B is at its maximum, and the read of a chain
  gives only the order of the most active assembly, so steps that merged partly would not show.
- **A staggered pair doesn't bind.** With F alone for 50 ms, then F and G, G's onset transient
  displaces F instead of joining it (F→G 0.00, G→F 0.21 mV). In experiment 02 staggered input bound at
  every strength tried. Here the mechanism that lets a new input interrupt a held state, which chains
  need, prevents it.
- **Binding needs strong co-activity.** Training F+G at different strengths:

  | Strength (mV) | Rate during training (Hz) | F→G (mV) | Cue on F gives F+G |
  |---:|---:|---:|---:|
  | 10 | 26 | 0.16 | 0.00 |
  | 14 | 49 | 4.11 | 0.20 |
  | 18 | 51 | 4.65 | 0.20 |
  | 22 | 77 | 7.66 | 1.00 |
  | 25 | 89 | 7.66 | 0.95 |

  At 26 Hz, close to the rule's crossover, almost nothing is learned. The gate of experiment 02 (links
  form only during a state) appears here as a graded dependence on rate, from the rule, not from code.
  Whether the 10 mV input ignited a state wasn't read separately: with the onset transient even weak
  inputs briefly fire their assembly.
- **Recall depends on what came before.** A bound state fires hard, near 230 Hz at its peak, and the
  adaptation it leaves takes about 1.5 s to fade. On the tuning network a cue on F gave F+G in 8 of 8
  after 1.5 s or 3 s of rest, but often F alone after 200 or 600 ms, especially just after another
  recall. Rates in a bound state are far above L06's 43 Hz.
