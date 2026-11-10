# Experiment L02: chains learned by STDP (`l02_lif_chains.py`)

Six concepts. A B C D E is shown in order, each for 100 ms, then 400 ms of silence. F is never shown.
Recall is a 30 ms cue with learning off. The sequence read is the order in which assemblies become the
most active one.

| Condition | 1 trial | 2 | 5 | 10 | 20 |
|---|---:|---:|---:|---:|---:|
| Intact | 0.00 | 0.00 | 0.00 | 0.85 | 0.70 |
| No STDP | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Order shuffled on every trial | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Links as fast as other excitation (20 ms) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Share of cues on A that give exactly A B C D E. Numbers are from a run on the Cython target; the first
run, on NumPy, gave 0.90 at 10 trials, and `C D E` in 13 of 20 from a cue on C.

- **Direction comes from spike timing.** After 20 trials, A→B is 0.38 mV, B→A 0.00, A→C 0.03 and A→F 0.00.
  Nothing in the code knows the order of states or a window between them, unlike the rate model's
  successor rule and `successor_window`.
- **Specificity.** A cue on C gives `C D E` in 10 of 20 and `C D E D` in 7, a cue on E gives `E` in 17,
  and the untrained F gives `F` in 17. Nothing runs backward from the start of a chain.
- **The slow link synapse is what carries a state into the next.** With links as fast as other
  excitation, A→B still grows (0.28 mV), but no cue ever goes past its own assembly. While A is active,
  its drive to B and the inhibition it causes both grow with its rate, so B can't win. When A ends, fast
  inhibition goes at once and the slow drive to B remains. In the rate model a successor's drive came
  from the previous state's adaptation, which was written for that purpose.
- **Not settled.** Longer training does worse (0.70 at 20 trials against 0.85 at 10), and transitions
  overlap: two assemblies are active together 30% of the active time. Getting here also took a search
  in which strong links merged several steps into one state that never ended, the problem link
  depression solved in the rate model. A presynaptic depression tried for it here didn't help and was
  removed.
