# Experiment 02: binding different concepts (`e02_binding.py`)

A and B are co-presented during training. C and D never are.

- **Learning needs a state.** Links form only while a state is ignited (`plasticity_open` in
  `core/system.py`). This still allows a first binding, in two ways:
  - *Simultaneous input* works only in a window. After 2000 steps the A-B link is 0.43 at
    strength 0.8, 0.68 at 1.0, 1.00 at 1.2 to 1.75, and 0.00 at 2.0 and 3.0. Very strong
    simultaneous input never ignites, so it never binds. Without the gate, every strength
    from 1.2 up reaches 1.00.
  - *Staggered input* (A alone, then B arrives during the state) works at every tested strength
    from 1.5 up, including those where simultaneous input fails. It takes repetition: the link
    is 0.31 after 5 trials with no recall, and 1.00 after 20 trials with B recalled at 0.99.
    At strength 1.0 no link forms.
- **Binding.** Trained A+B ignite as one state in every run (coherence 1.00). Untrained C+D
  never do: one wins and the other falls to 0.02. With the old pattern-only measure, A+B stay
  active but never ignite (coherence 0.71).
- **Recall.** A cue of A alone brings B to 0.99 and into the state in every run. Untrained or
  never-paired concepts stay at 0.00.
- **Circularity removed.** Before the gate, sustained indiscriminate activity came to score as
  coherent. With inhibition removed and all four concepts driven, coherence now stays at 0.50
  (without the gate it climbs from 0.56 to 1.00). At strength 2.0 it reaches 0.67 with no state
  ever igniting (without the gate, 1.00 with 75% of units active). It is not fully gone at low
  strength: at 0.8 the system starts with one winner (coherence 0.98) and ends with 50% of units
  active at coherence 0.75, because concepts taking turns under sustained input slowly bind.
