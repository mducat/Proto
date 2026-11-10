# Experiment L01: ignition, selection, succession (`l01_lif_workspace.py`)

Two concepts, the same three questions as experiment 01. Numbers are from a run on the Cython
target; the first run, on NumPy, differed by at most a few units (146 ms states instead of 137).

- **Selection.** Given two equal stimuli, bin by bin, the momentary winner fires at 44 Hz and the loser
  at 3, and both are active 5% of the time. Without inhibition both fire at about 430 Hz.
- **Succession.** Under two sustained stimuli for 3000 ms, about 17 states of 137 ms alternate, with
  some state held 83% of the time. Durations vary (coefficient of variation 0.76), unlike the rate
  model's regular alternation. Without adaptation one state is pinned for the whole run, as in the
  rate model. Without inhibition both assemblies stay on.
- **Ignition is all or none during input, but barely outlasts it.** During a 30 ms pulse the rate rises
  with strength (15 Hz at 20 mV, 54 at 25), and above 20 mV the assembly is read as a state. It stays
  active only 14 to 22 ms after the pulse. Without recurrent synapses the rate stays lower (9 and 21 Hz)
  and nothing is read as a state.

**A trade-off between holding a state and moving on.** A first tuning, with weaker inhibition (0.8
instead of 1.8), gave a state that held 70 to 90 ms after a pulse, but at 100 to 150 Hz, and it couldn't
learn chains: while one assembly held on, the next stimulus couldn't take over, so training showed
A, C, E instead of A B C D E. Every setting tried since then either holds a state well over 100 ms after
a pulse or learns chains, not both (recurrence up to 1.6 mV, inhibition up to 2.8, adaptation up to
3.0). Input that also drives the inhibitory neurons (feedforward inhibition) didn't help: too weak, it
ended nothing; strong enough, nothing ignited. The default `LIFConfig` favours chains. Experiment L03
resolves the tension by giving each assembly end cells.
