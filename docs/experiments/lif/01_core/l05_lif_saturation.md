# Experiment L05: saturating recurrence, states held at low rates (`l05_lif_saturation.py`)

In L03 and L04 a held state fires at 240 to 330 Hz. Conductance-based synapses (`synapses =
"conductance"`, scaled so that a weight means the same mV at threshold) were tried first and change
nothing: on 6 seeds a held state fired at 313 to 321 Hz, and a takeover still needed transients of
120 and 240 mV. In a LIF neuron the rate of a held state is set by how strong recurrence is against
the refractory period, not by reversal potentials. What was missing is a limit on recurrent input.
Here each spike opens a share (0.6) of its neuron's free recurrent synapses, which close with 100 ms,
as NMDA synapses do (Wang 1999): recurrent input tops out at 55 mV instead of growing with the rate.
Adaptation was raised to 3 mV per spike so that a state still ends. End cells were tuned again for the
lower rates: a slow synapse of 70 ms instead of 100, so that their burst doesn't outlast a step, and an
adaptation of their own (3 mV per spike, 300 ms), so that each bursts once when its state ends instead
of again at the next input. Onset transients are 40 and 80 mV, and links reach at most 0.2 mV
(`saturating_config`). The parameters were picked on networks with seeds 0 and 1; results use 4
networks (seeds 1000 to 1003) of 5 replicas, 20 agents per condition.

- **States hold at low rates.** After a 30 ms cue the assembly holds about 144 ms at 31 Hz, against
  197 ms at 257 Hz for the L04 core (213 ms at 35 Hz without the onset transient, whose excitation
  takes the first 30 ms to 137 Hz). End cells fire at 0.3 Hz during the state and 56 Hz after it.
- **Onset transients three times smaller displace a held state.**

  | Condition | B after A's input | B while A holds |
  |---|---:|---:|
  | Saturating, onset 40/80 mV | 1.00 (14 ms) | 1.00 (3 ms) |
  | Saturating, onset 20/40 mV | 0.95 (24 ms) | 1.00 (10 ms) |
  | Saturating, onset 10/20 mV | 0.00 | 1.00 (14 ms) |
  | Saturating, no onset transient | 0.25 (158 ms) | 0.00 |
  | L04 core, onset 40/80 mV | 0.00 | 0.95 (81 ms) |
  | L04 core, onset 120/240 mV | 1.00 (16 ms) | 1.00 (11 ms) |

- **Chains are exact with 50 ms pauses, and the controls fail.** Exact `A B C D E` from a cue on A:

  | Condition | Pause | 1 trial | 2 | 5 | 10 | 20 | A→B | A→C |
  |---|---:|---:|---:|---:|---:|---:|---:|---:|
  | Saturating | 0 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.19 | 0.20 |
  | Saturating | 25 ms | 0.45 | 1.00 | 1.00 | 0.55 | 0.35 | 0.20 | 0.13 |
  | Saturating | 50 ms | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.03 |
  | Saturating | 100 ms | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.00 |
  | Saturating | 200 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.05 | 0.00 |
  | End cells don't adapt | 50 ms | 0.00 | 0.10 | 0.05 | 0.55 | 0.00 | 0.20 | 0.19 |
  | Links up to 0.8 mV | 50 ms | 1.00 | 1.00 | 1.00 | 0.10 | 0.05 | 0.80 | 0.26 |
  | No onset transient | 50 ms | 0.05 | 1.00 | 1.00 | 1.00 | 1.00 | 0.20 | 0.02 |
  | No STDP | 50 ms | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

  B→A and E→A stay at 0.00 everywhere. After 20 trials with 50 ms pauses, cues on A, C, E and the
  untrained F give `A B C D E`, `C D E`, `E` and `F`, each in 20 of 20. End cells that don't adapt
  learn A→C as well as A→B and give `A B C B C B C E`. Links as strong as in L03 learn the chain, then
  bring A→C up and lose it after 10 trials.
- **Only a narrow range of pauses works.** 50 ms works from the first trial and 100 ms from the second.
  With 200 ms, the pause that L03 needed, nothing is learned (A→B 0.05 mV): A's state and its end-cell
  burst are over before B arrives, since states are shorter and the burst now ends by adaptation. With
  no pause, A's end cells fire into C as well, and the cue gives `A C B E`. So chains are learned only
  when the next item arrives within about 50 to 100 ms of the end of an item's input.
- **The onset transient is not what makes chains work here.** Without it, chains with 50 ms pauses are
  exact from the second trial on. On this core a held state ends soon enough after its input, at low
  rate, that B often takes over without help (1 in 4 runs at 158 ms). The transient matters for a held
  state interrupted by a new input, which L03's core couldn't do at all.
- **What is still large.** 40 and 80 mV remain above the 20 mV between rest and threshold, and only
  recurrence saturates: excitation through links and from the onset is still current-based. Holding
  times differ with and without the onset transient (144 against 213 ms), because the feedforward
  inhibition of the cue's own onset weakens its ignition. Conductance-based synapses are kept as an
  option (`LIFConfig.synapses`) but used by no experiment.
- **Selection is lost (found in L06).** Two assemblies driven together both stay on, 99% of the
  active time, because recurrence is nearly saturated by about 12 Hz. Experiment L06 restores it.
