# Experiment 25: the strength of inhibition on the loops (`e25_loop_inhibition.py`)

One of the two cheap tests the essay names (§6.3). The hypothesis: attention regulates the speed of feedback loops
through inhibition, so one parameter, the strength of inhibition on the loops, should move two measures together,
the duration of states and the looseness of the associations that follow.

## Setup

e04's chain A to E is learned in 20 trials at the default settings (F and G are never shown). After a rest, the
stream runs with no input for 4000 steps at arousal 0.8 (e04's part E), with the strength of inhibition set for that
run only (`InhibitoryLayer.strength`, 0.25 by default). Training is the same at every level, so only the loops'
inhibition differs while the stream unrolls.

Control: another parameter that changes how long a state holds, the strength of adaptation (`adaptation_strength`,
1.0 by default), set the same way. If the looseness follows the duration whichever parameter moves it, the two
measures move together through duration, not through inhibition as such.

Measures: *states*; *duration*, the mean steps a state holds; *along*, the share of transitions that are a step of
the chain (the tight associations); *loose*, the share that are neither a step of the chain nor a return to the
state before (to a distractor, a skip, or backward); *concepts*, the concepts reached, of 7.

## Results

20 seeds, means with standard errors.

| Inhibition | States | Duration | Along | Loose | Concepts |
|---|---:|---:|---:|---:|---:|
| 0.15 | 0.00 ± 0.00 | | | | 0.00 ± 0.00 |
| 0.20 | 16.50 ± 0.53 | 183.6 ± 3.0 | 0.42 ± 0.02 | 0.20 ± 0.04 | 2.00 ± 0.00 |
| 0.25 (default) | 19.00 ± 0.23 | 157.5 ± 0.7 | 0.29 ± 0.02 | 0.44 ± 0.03 | 3.20 ± 0.09 |
| 0.30 | 23.60 ± 0.13 | 138.9 ± 0.9 | 0.58 ± 0.01 | 0.21 ± 0.01 | 3.15 ± 0.08 |
| 0.35 | 23.80 ± 0.09 | 138.1 ± 0.8 | 0.60 ± 0.00 | 0.22 ± 0.01 | 3.10 ± 0.07 |

| Adaptation | States | Duration | Along | Loose | Concepts |
|---|---:|---:|---:|---:|---:|
| 0.70 | 14.15 ± 0.17 | 231.7 ± 1.0 | 0.44 ± 0.02 | 0.09 ± 0.01 | 2.15 ± 0.08 |
| 0.85 | 17.20 ± 0.20 | 186.9 ± 0.9 | 0.41 ± 0.01 | 0.18 ± 0.03 | 2.75 ± 0.12 |
| 1.00 (default) | 19.00 ± 0.23 | 157.5 ± 0.7 | 0.29 ± 0.02 | 0.44 ± 0.03 | 3.20 ± 0.09 |
| 1.15 | 22.50 ± 0.36 | 133.8 ± 0.8 | 0.44 ± 0.02 | 0.33 ± 0.02 | 3.45 ± 0.11 |
| 1.30 | 25.00 ± 0.23 | 115.8 ± 0.5 | 0.43 ± 0.01 | 0.44 ± 0.01 | 3.90 ± 0.07 |

The default's "along" (0.29) is e04's and e11's.

- **Inhibition moves the duration, not the looseness.** Stronger inhibition shortens states (184 to 138 steps from
  0.20 to 0.35, flat from 0.30), but the looseness is about 0.2 at every level but the default, where it peaks at
  0.44. The two measures don't move together, so the prediction is not met in this form. Below 0.20 the stream dies
  (no state at 0.15).
- **Adaptation moves both, the looseness with the shortening.** From 0.70 to 1.30 states shorten from 232 to 116
  steps, and the looseness rises from 0.09 to 0.44 (not monotonically: 0.33 at 1.15) while the stream reaches more
  concepts (2.15 to 3.90). In this model, shorter states loosen the associations when adaptation shortens them, not
  when inhibition does.
- **The default sits at a peak of looseness under inhibition.** The tight associations are fewest there (0.29) and
  more numerous on either side (0.42, 0.58). This peak was not traced; e11 found a similar non-monotonic effect of
  the recorder's feedback on the same measure.

## Limits

- One inhibition for the whole mesh: "inhibition on the loops" is read as the global feedback inhibition, the only
  one the rate model has. An inhibition on the links' loops alone (the successor drive) is not separable here.
- Looseness is measured on one learned chain and two distractors; a richer mesh of associations would measure it
  better.
- The stream with no input only; under input, or with a cue, the effect may differ.
