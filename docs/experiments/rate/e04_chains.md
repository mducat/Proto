# Experiment 04: chains that follow learned links (`e04_chains.py`)

The target is a sequence such as "planning" -> "open door" -> "enter room", where each step is
its own coalition. When a state ignites within 100 steps of the previous one ending, a directed
successor link is strengthened. A successor receives input from the previous state's fatigue, so
the variable that ends one state also starts the next.

- **Learning.** After training on A B C D E, a brief cue on A gives exactly that sequence in no
  run at 2 trials or fewer, and in every run from 5 trials up.
- **Specificity.** After 20 trials, a cue on C gives `C D E`, a cue on E gives `E`, and a cue on
  an untrained concept gives only that concept. Nothing runs backward.
- **Controls.** With no successor drive, no successor learning or a shuffled training order,
  the exact chain appears in 0% of runs.
- **Long training.** Without link depression (weakening a link when only one of its units is
  active), no run succeeds at 50, 100 or 300 trials. With it, every run succeeds at all three.
- **Dependence on gain.** The default is 2.0, raised from 1.5 for branching (experiment 05). A gain
  of 2.0 or 2.5 works from 5 trials, 1.5 needs 10, and 1.25 or below never works.
- **No input.** At arousal 0.6 an untrained mesh forms no states. After training it forms a
  stream, and 59% of transitions are steps of the chain. At arousal 0.8 that share is 29% after
  training and 12% before. The changes made for branching (higher gain, relative drive) cost
  something here: at arousal 0.8 the share after training was 54% before them. Which of the two is
  responsible hasn't been tested.
- **Bound coalition in a chain.** With A+B bound and A+B -> C -> D trained, a cue on A alone gives
  `AB C D` in every run.
