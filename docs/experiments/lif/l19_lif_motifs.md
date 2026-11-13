# Experiment L19: a library of motifs, AND and a latch (`l19_lif_motifs.py`)

The rate model's failures in experiments 19 to 23 each lacked one operation, and each was tested only inside
a whole task, where only the overall failure shows. The plan is a library of small circuits, each doing one
thing and tested alone with its lesions, then composed. This experiment gives the library its mechanics and
its first two motifs.

## The library (`proto.lif.motifs`)

- **Motifs are circuits.** A motif is a fragment of a `Circuit`: populations and projections, with no
  conditions, sequences or time steps. Circuits compose with `+`, which refuses a name used twice, and are
  lesioned with `Circuit.without`. Whatever a motif can't do stays visibly in Python, as the circuit's
  design intends.
- **A neuron of its own kind** (`circuit.MOTIF`), leaky integrate-and-fire with the core's parameters, and:
  - fast excitation (AMPA-like, 5 ms) and slow excitation (NMDA-like, 100 ms);
  - the slow one blocked by magnesium at rest and opened by depolarisation (Jahr and Stevens 1990), scaled
    so that a weight still means mV at threshold; `mg` 0 removes the block;
  - inhibition, and a drive set from outside for the inputs.
- **A bench** (`Bench`) runs a circuit alone, turns inputs on (25 mV of drive, about 30 Hz) or off, and
  reads each population's rate from its spikes.

Two inputs of 20 neurons are used throughout. Every pair of neurons between two populations is joined with
probability 0.5. A simulation of a motif takes seconds, against minutes or hours for an agent.

## A. AND

An output of 20 neurons that both inputs excite. Three forms:
- **fast:** fast synapses, the AND a threshold on the sum of the inputs;
- **slow:** slow synapses, with the magnesium block, which should make the input of one population weak
  at rest and that of two strong once the first has depolarised the neuron;
- **slow, no block:** the lesion of the block.

Rates of the output for each pair of inputs, in 400 ms after the first 100 ms. **Selectivity** is the rate
with both inputs over the larger rate with one. The last row lesions one input's projection.

20 seeds, with standard errors over seeds.

| Form | w (mV) | 00 | 10 | 01 | 11 | Selectivity |
|---|---:|---:|---:|---:|---:|---:|
| fast | 3.0 | 0.0 ± 0.0 | 0.5 ± 0.1 | 0.6 ± 0.1 | 10.1 ± 0.3 | 17.7 ± 2.0 |
| fast | 4.0 | 0.0 ± 0.0 | 2.0 ± 0.2 | 2.5 ± 0.2 | 25.1 ± 0.6 | 10.0 ± 0.5 |
| fast | 5.0 | 0.0 ± 0.0 | 5.8 ± 0.3 | 6.2 ± 0.3 | 42.3 ± 0.7 | 6.4 ± 0.3 |
| fast | 6.0 | 0.0 ± 0.0 | 11.3 ± 0.5 | 12.0 ± 0.5 | 59.4 ± 0.9 | 4.7 ± 0.1 |
| slow | 0.2 | 0.0 ± 0.0 | 0.1 ± 0.0 | 0.2 ± 0.0 | 5.8 ± 0.3 | 26.1 ± 3.0 |
| slow | 0.3 | 0.0 ± 0.0 | 1.2 ± 0.1 | 2.2 ± 0.1 | 26.8 ± 0.7 | 12.8 ± 0.9 |
| slow | 0.4 | 0.0 ± 0.0 | 5.3 ± 0.3 | 8.3 ± 0.4 | 52.6 ± 0.9 | 6.5 ± 0.3 |
| slow | 0.5 | 0.0 ± 0.0 | 12.9 ± 0.6 | 18.6 ± 0.8 | 77.1 ± 1.1 | 4.2 ± 0.1 |
| slow, no block | 0.15 | 0.0 ± 0.0 | 0.2 ± 0.0 | 0.5 ± 0.1 | 7.8 ± 0.3 | 16.7 ± 1.6 |
| slow, no block | 0.2 | 0.0 ± 0.0 | 1.0 ± 0.1 | 1.9 ± 0.1 | 21.4 ± 0.6 | 12.1 ± 1.1 |
| slow, no block | 0.3 | 0.0 ± 0.0 | 7.2 ± 0.4 | 10.4 ± 0.5 | 54.5 ± 1.0 | 5.4 ± 0.2 |
| slow, no block | 0.4 | 0.0 ± 0.0 | 18.4 ± 0.7 | 25.1 ± 0.9 | 85.8 ± 1.2 | 3.5 ± 0.1 |
| slow, one input | 0.3 | 0.0 ± 0.0 | 1.2 ± 0.1 | 0.0 ± 0.0 | 1.2 ± 0.1 | 1.1 ± 0.1 |

## B. Latch

40 neurons with recurrent excitation and a small inhibitory population of their own (10 neurons, excited
by them, inhibiting them); a set input excites them, a reset input inhibits them. Phases: before (300 ms),
set (200 ms), held (1 s after the set ends), reset (200 ms), after (1 s). Rates in each phase after its first
100 ms.

| Condition | Before | Set | Held | Reset | After |
|---|---:|---:|---:|---:|---:|
| slow (recurrence 0.6 mV, feedback 4 and 8 mV) | 0.0 ± 0.0 | 82.0 ± 1.8 | 69.0 ± 2.8 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| fast (recurrence 6 mV, feedback 3 and 4 mV) | 0.0 ± 0.0 | 289.0 ± 1.9 | 204.6 ± 13.9 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| slow, no recurrence | 0.0 ± 0.0 | 31.9 ± 0.6 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| slow, no feedback inhibition | 0.0 ± 0.0 | 264.6 ± 2.4 | 380.4 ± 0.7 | 346.1 ± 1.7 | 384.0 ± 0.7 |
| slow, no reset | 0.0 ± 0.0 | 85.2 ± 2.1 | 81.1 ± 4.9 | 85.8 ± 6.1 | 86.7 ± 6.6 |

## What it shows

- **An AND works, in every form.** With both inputs the output fires, with one it barely does, without
  either never: at about 25 Hz with both, the rate with one input is a tenth of it (fast, 4 mV) or less
  (slow, 0.3 mV). Lesioning one input's projection leaves the output at the rate of one input (1.2 Hz,
  selectivity 1.1): the conjunction needs both.
- **A sharper AND costs a weaker output.** Selectivity falls as the weight rises, in every form: from 17.7 to
  4.7 for fast synapses as the rate with both goes from 10 to 59 Hz. There is no weight that gives both a
  strong output and a high selectivity; a usable band is about 25 to 50 Hz with a selectivity of 6 to 13.
- **The magnesium block adds little here.** At matched output, slow synapses with the block are about as
  selective as without it (12.8 ± 0.9 at 27 Hz against 12.1 ± 1.1 at 21 Hz; 6.5 at 53 Hz against 5.4 at
  55 Hz), and as fast synapses (10.0 at 25 Hz). A likely reason, not checked: the inputs here are
  steady, and an input alone may depolarise the output enough to open part of the block itself. The
  block's advantage, if any, should show with inputs that come and go, which isn't tested.
- **A latch works with slow recurrence and its own inhibition.** Set for 200 ms, it fires on for the next
  second at 69 Hz, without input, and a reset stops it for good. Each part is needed:
  - without the recurrence it stops when the set does (0.0);
  - without its inhibition it runs away to the neurons' ceiling (380 Hz) and a reset can no longer stop it;
  - without the reset's projection it never stops (87 Hz after).
- **Fast recurrence holds too, but near the ceiling** (205 Hz, and more variable across seeds: ± 13.9). Slow
  recurrence gives a moderate rate that the latch's inhibition can bound, which is what the rate model's
  register lacked (experiment 23: the place it held stayed at a fifth of full activity).

## Limits

- The weights of each motif were found by hand, in sweeps on 3 to 4 seeds, then run on 20.
- The inputs are steady drives and the motifs run alone: no background activity, no shared inhibition with
  other motifs, no inputs that come and go.
- Nothing is learned: the motifs are wired by hand, like the areas of experiment 18. They say what the
  spiking core can do, not what forms in it.
- A latch holds one value; writing another means a reset then a set, driven from outside.
- The rates of the latch are high (69 Hz), against a few tens of Hz for a cortical persistent state.
