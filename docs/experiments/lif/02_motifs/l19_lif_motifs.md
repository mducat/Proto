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
- **A bench** (`Bench`) runs a circuit alone, turns inputs on (25 mV of drive, about 47 Hz) or off, and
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
| fast | 3.0 | 0.0 ± 0.0 | 0.5 ± 0.1 | 0.5 ± 0.0 | 10.0 ± 0.3 | 17.3 ± 1.9 |
| fast | 4.0 | 0.0 ± 0.0 | 2.1 ± 0.2 | 2.1 ± 0.1 | 25.1 ± 0.5 | 10.6 ± 0.4 |
| fast | 5.0 | 0.0 ± 0.0 | 5.7 ± 0.3 | 5.7 ± 0.3 | 42.1 ± 0.7 | 6.6 ± 0.2 |
| fast | 6.0 | 0.0 ± 0.0 | 11.3 ± 0.5 | 10.6 ± 0.4 | 58.9 ± 0.8 | 4.9 ± 0.1 |
| slow | 0.2 | 0.0 ± 0.0 | 0.1 ± 0.0 | 0.2 ± 0.0 | 5.8 ± 0.3 | 26.7 ± 2.1 |
| slow | 0.3 | 0.0 ± 0.0 | 1.4 ± 0.1 | 1.9 ± 0.1 | 26.4 ± 0.6 | 14.8 ± 1.1 |
| slow | 0.4 | 0.0 ± 0.0 | 5.6 ± 0.3 | 7.6 ± 0.4 | 52.1 ± 0.8 | 7.0 ± 0.3 |
| slow | 0.5 | 0.0 ± 0.0 | 13.3 ± 0.6 | 17.3 ± 0.6 | 76.1 ± 1.0 | 4.4 ± 0.1 |
| slow, no block | 0.15 | 0.0 ± 0.0 | 0.3 ± 0.0 | 0.4 ± 0.0 | 7.6 ± 0.3 | 20.4 ± 2.3 |
| slow, no block | 0.2 | 0.0 ± 0.0 | 1.2 ± 0.1 | 1.7 ± 0.1 | 20.8 ± 0.5 | 12.8 ± 0.8 |
| slow, no block | 0.3 | 0.0 ± 0.0 | 7.3 ± 0.4 | 9.4 ± 0.4 | 53.8 ± 0.8 | 5.8 ± 0.2 |
| slow, no block | 0.4 | 0.0 ± 0.0 | 18.9 ± 0.6 | 23.5 ± 0.7 | 85.2 ± 1.0 | 3.6 ± 0.1 |
| slow, one input | 0.3 | 0.0 ± 0.0 | 1.4 ± 0.1 | 0.0 ± 0.0 | 1.3 ± 0.1 | 1.2 ± 0.2 |

## B. Latch

40 neurons with recurrent excitation and a small inhibitory population of their own (10 neurons, excited
by them, inhibiting them); a set input excites them, a reset input inhibits them. Phases: before (300 ms),
set (200 ms), held (1 s after the set ends), reset (200 ms), after (1 s). Rates in each phase after its first
100 ms.

| Condition | Before | Set | Held | Reset | After |
|---|---:|---:|---:|---:|---:|
| slow (recurrence 0.6 mV, feedback 4 and 8 mV) | 0.0 ± 0.0 | 86.2 ± 1.7 | 80.1 ± 3.6 | 0.1 ± 0.1 | 0.0 ± 0.0 |
| fast (recurrence 6 mV, feedback 3 and 4 mV) | 0.0 ± 0.0 | 292.5 ± 1.9 | 220.0 ± 10.4 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| slow, no recurrence | 0.0 ± 0.0 | 32.8 ± 0.6 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| slow, no feedback inhibition | 0.0 ± 0.0 | 266.4 ± 2.9 | 380.9 ± 0.8 | 348.2 ± 1.6 | 384.5 ± 0.8 |
| slow, no reset | 0.0 ± 0.0 | 84.1 ± 2.2 | 72.7 ± 3.3 | 75.1 ± 4.3 | 77.5 ± 4.5 |

Numbers from the merged build of the circuits (`motifs.build_merged`, the default of `Bench`). The first build (one Brian2 object per population and projection, other random connections) gave the same picture, with differences of one to two standard errors. The latch held at 69.0 ± 2.8 Hz with the first build.

## What it shows

- **An AND works, in every form.** With both inputs the output fires, with one it barely does, without
  either never: at about 25 Hz with both, the rate with one input is a tenth of it (fast, 4 mV) or less
  (slow, 0.3 mV). Lesioning one input's projection leaves the output at the rate of one input (1.3 Hz,
  selectivity 1.2): the conjunction needs both.
- **A sharper AND costs a weaker output.** Selectivity falls as the weight rises, in every form: from 17.3 to
  4.9 for fast synapses as the rate with both goes from 10 to 59 Hz. There is no weight that gives both a
  strong output and a high selectivity; a usable band is about 25 to 50 Hz with a selectivity of 6 to 13.
- **The magnesium block adds little here.** At matched output, slow synapses with the block are about as
  selective as without it (14.8 ± 1.1 at 26 Hz against 12.8 ± 0.8 at 21 Hz; 7.0 at 52 Hz against 5.8 at
  54 Hz), and as fast synapses (10.6 at 25 Hz). A likely reason, not checked: the inputs here are
  steady, and an input alone may depolarise the output enough to open part of the block itself. The
  block's advantage, if any, should show with inputs that come and go, which isn't tested.
- **A latch works with slow recurrence and its own inhibition.** Set for 200 ms, it fires on for the next
  second at 80 Hz, without input, and a reset stops it for good. Each part is needed:
  - without the recurrence it stops when the set does (0.0);
  - without its inhibition it runs away to the neurons' ceiling (381 Hz) and a reset can no longer stop it;
  - without the reset's projection it never stops (78 Hz after).
- **Fast recurrence holds too, but near the ceiling** (220 Hz, and more variable across seeds: ± 10.4). Slow
  recurrence gives a moderate rate that the latch's inhibition can bound, which is what the rate model's
  register lacked (experiment 23: the place it held stayed at a fifth of full activity).

## Limits

- The weights of each motif were found by hand, in sweeps on 3 to 4 seeds, then run on 20.
- The inputs are steady drives and the motifs run alone: no background activity, no shared inhibition with
  other motifs, no inputs that come and go.
- Nothing is learned: the motifs are wired by hand, like the areas of experiment 18. They say what the
  spiking core can do, not what forms in it.
- A latch holds one value; writing another means a reset then a set, driven from outside.
- The rates of the latch are high (80 Hz), against a few tens of Hz for a cortical persistent state.
