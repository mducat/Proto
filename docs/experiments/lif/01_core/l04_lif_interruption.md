# Experiment L04: a new input displaces a held state (`l04_lif_interruption.py`)

In L03 a new input couldn't replace a held state. Raising the input or the shared inhibition doesn't
help: a state being driven fires near 300 Hz, which keeps the shared inhibitory population saturated,
so extra input to it adds nothing. Here afferents answer the onset of an input more than its steady
part, as sensory afferents do. At onset they excite the assembly they drive (240 mV, decaying with
30 ms) and, through interneurons of their own, inhibit every excitatory neuron (120 mV): feedforward
inhibition (`interrupt_config`). The transient depends only on how much an input rises, so an input kept
on gives none, and nothing in it knows which state is held. Training waits 800 ms between trials, so that
E's end-cell burst doesn't reach the next trial's A.

- **A new input takes over.** When B arrives just as A's input ends, B replaces A in 20 of 20 runs, its
  state starting 15 ms after its onset; while A holds without input, in 20 of 20 after 11 ms. A 30 ms
  cue still ignites its assembly every time.

  | Condition | B after A's input | B while A holds | 30 ms cue ignites |
  |---|---:|---:|---:|
  | Onset transient | 1.00 (15 ms) | 1.00 (11 ms) | 1.00 |
  | None (L03 core) | 0.00 | 0.00 | 1.00 |
  | Feedforward inhibition only | 0.00 | 0.00 | 0.00 |
  | Onset excitation only | 1.00 (87 ms) | 1.00 (64 ms) | 1.00 |

  Feedforward inhibition alone silences everything, the new assembly included. Onset excitation alone
  does displace the held state, but it takes 60 to 90 ms.
- **Chains are learned with short pauses.** Exact `A B C D E` from a cue on A, by trials of training:

  | Condition | Pause | 1 trial | 2 | 5 | 10 | 20 | A→B | A→C |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | Onset transient | 0 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.30 | 0.11 |
  | Onset transient | 25 ms | 0.00 | 0.00 | 0.15 | 0.45 | 0.80 | 0.63 | 0.10 |
  | Onset transient | 50 ms | 0.40 | 0.95 | 1.00 | 1.00 | 1.00 | 0.76 | 0.05 |
  | Onset transient | 100 ms | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.79 | 0.01 |
  | Onset transient | 200 ms | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.80 | 0.00 |
  | None (L03 core) | 50 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.80 |
  | None (L03 core) | 100 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.31 | 0.66 |
  | None (L03 core) | 200 ms | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.80 | 0.00 |
  | Feedforward inhibition only | 50 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
  | Onset excitation only | 50 ms | 0.00 | 0.35 | 0.65 | 0.45 | 0.00 | 0.15 | 0.18 |

  The shortest pause that works falls from 200 to 50 ms. Without the transient, a short pause lets A
  hold through B's input, so A's end cells fire when C arrives and A→C is learned instead of A→B. E→A
  stays at 0.00 everywhere. After 20 trials with 50 ms pauses, cues on C, E and F give `C D E`, `E`
  and `F`, each in 20 of 20.
- **Steps still can't follow without a pause.** With no pause, every cue on A gives `A B` and A→B
  reaches only 0.30 mV. When B interrupts A, A's end cells burst while B is already firing, and the
  burst lasts about 100 ms, as long as a step. So spikes of B probably come before as well as after
  those of A's end cells, depression cancels part of the gain, and the burst also reaches C. This
  reading wasn't checked spike by spike.
- **The transients are very large.** 240 and 120 mV are far beyond the 20 mV between rest and
  threshold. A driven state fires near 300 Hz and its recurrent input, current-based, is about as
  large, so only something as large can displace it. Conductance-based synapses don't help, against
  what was expected; saturating recurrence does (L05).
- **Sparing end cells from the shared inhibition** was tried, so that an interrupted state's end cells
  would burst at once. They then fired into the next states and gave endless alternations
  (`ABCBCBC…`), so it was dropped.

Numbers are from a run on the Cython target; the first run, on NumPy, differed by at most 0.10 in a
share and 1 ms in a delay, except onset excitation alone with 50 ms pauses (0.05 0.25 0.70 0.40 0.05).
