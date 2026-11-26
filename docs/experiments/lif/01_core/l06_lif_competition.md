# Experiment L06: saturating assemblies that compete again (`l06_lif_competition.py`)

L05's saturating core holds states at about 30 Hz, but it lost selection, the first property of the
workspace (experiments 01 and L01): two assemblies driven together both stay on. With an open share of
0.6 per spike, recurrence is nearly saturated by about 12 Hz, so a losing assembly gets almost as much
recurrent input as the winner and inhibition can't separate them. Raising the shared inhibition alone
didn't help (at best both active 22% of the time, with a loser still at 8 Hz), nor did inputs below
threshold, since the onset excitation ignites both. Here each spike opens a smaller share (0.15) of a
higher ceiling (200 mV), so that recurrent input still grows with rate where states live, with stronger
shared inhibition (1.8 mV) and adaptation (7 mV) to keep states short (`competitive_config`). The
parameters were picked on one network of 8 replicas (seed 0); results use 4 networks (seeds 1000 to
1003) of 5 replicas, 20 agents per condition.

- **Selection is back.** Given two equal inputs of 25 mV, both assemblies are active together 15% of the
  active time, the winner firing at 55 Hz and the loser at 7.

  | Core | Both active | Winner (Hz) | Loser (Hz) |
  |---|---:|---:|---:|
  | Competitive | 0.15 | 55 | 7 |
  | L05 core | 0.99 | 43 | 36 |
  | L01 core | 0.14 | 49 | 6 |
  | Competitive, no shared inhibition | 0.96 | 56 | 54 |

- **The rate goes up again, a little.** After a 30 ms cue a state holds 169 ms at 43 Hz (L05: 144 ms
  at 31 Hz). End cells fire at 0.2 Hz during it and 122 Hz after it.
- **A new input takes over less readily.** While A holds alone, B replaces it in 20 of 20 runs after
  10 ms. Arriving just as A's input ends, B replaces it in 15 of 20 and only after 102 ms (L05: 20 of
  20 after 14 ms): the stronger recurrence that lets the winner win also defends it against the onset
  transient.
- **Chains are learned over a wider range of pauses.** Exact `A B C D E` from a cue on A:

  | Core | Pause | 1 trial | 2 | 5 | 10 | 20 | A→B | A→C |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | Competitive | 0 ms | 0.00 | 0.25 | 0.00 | 0.00 | 0.15 | 0.20 | 0.08 |
  | Competitive | 25 ms | 0.95 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.05 |
  | Competitive | 50 ms | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.01 |
  | Competitive | 100 ms | 0.80 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.00 |
  | Competitive | 200 ms | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 0.20 | 0.00 |
  | L05 core | 0 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.19 | 0.20 |
  | L05 core | 25 ms | 0.45 | 1.00 | 1.00 | 0.55 | 0.35 | 0.20 | 0.13 |
  | L05 core | 50 ms | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.03 |
  | L05 core | 100 ms | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.00 |
  | L05 core | 200 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.05 | 0.00 |

  From 25 to 100 ms every run is exact from the second trial, and 200 ms from the tenth. B→A and E→A
  stay at 0.00. After 20 trials with 50 ms pauses, cues on A, C, E and the untrained F give
  `A B C D E`, `C D E`, `E` and `F`, each in 20 of 20.
- **Steps that follow without a pause still aren't learned.** A cue on A gives `A B D E` in 8 of 20,
  `A B C E` in 6 and the exact chain in 3, and a cue on C gives `C E`: end cells still fire into the
  step after next.
- **No mechanism was added.** The change is three parameters of L05's saturating synapses and two
  existing weights. That a smaller share works better was reasoned from the loser's rate, then checked
  in a sweep, as was every value here.

Associations between assemblies that are active together, learned by the triplet rule (`association_max`
in `LIFConfig`), exist in `proto.lif` and have tests, but no experiment yet. On this core they bind two
concepts trained together (a cue on one brings the other), and at the rates needed for that they also
bind the successive steps of a chain, where states overlap briefly at each transition. That trade-off
is the next experiment.
