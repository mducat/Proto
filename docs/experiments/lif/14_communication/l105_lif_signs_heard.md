# L105: signs heard, through a bank of filters

`experiments/lif/14_communication/l105_signs_heard/` (text form, on `lib/signs` with `SOUND = 1`).

**State (2026-12-15): a short report on the first twelve report seeds, 100 rounds (GPU,
`results/l105_signs_heard_gpu.txt`, rows in `.json`); checked on Brian2 on report seeds 100 to 107, every condition: no
measure differs by two standard errors.**

The fourth of the five steps (`docs/roadmap.md`). L104's agreement, with the signs carried by sound.

## The sound and the ear

Each of the eight signs drives a tone (350 to 3,000 Hz, evenly spaced on a log scale). The sound of a round is that
tone, 300 ms, with white noise at the condition's ratio of signal to noise. The ear's front is a model, in the
protocol, not neurons: sixteen filters from 250 to 4,000 Hz spaced as along a cochlea (Gaussian on a log scale, 0.12
octave), each band's energy giving an input of the listener a rate from 4 Hz (40 dB under the clean tone's peak, or
less) to 200 Hz. A tone lights three or four bands; noise lights them all, the high ones most (they are wider).

In the listener the bands compete (`heard = wta(band)`): the loudest band alone goes on, and it is the band's synapses
onto the objects that a success writes. Each tone has a loudest band of its own (the tones are 0.44 octave apart, the
bands 0.27), so the agreement is L104's, with a band for a sign.

## Conditions

`clean`, `noise 10 dB`, `noise 0 dB`, `noise -10 dB`, and `no sound` (the ear hears nothing).

## Short report (report seeds 100 to 111, 100 rounds, GPU)

| condition | first ten rounds | last ten rounds | all rounds | round settled | signs used in the last ten |
|---|---|---|---|---|---|
| clean | 0.30 ± 0.05 | 0.88 ± 0.06 | 0.69 ± 0.04 | 58.8 ± 6.0 (10 of 12) | 4.17 ± 0.27 |
| noise 10 dB | 0.31 ± 0.05 | 0.82 ± 0.05 | 0.67 ± 0.04 | 61.9 ± 6.3 (10 of 12) | 4.08 ± 0.29 |
| noise 0 dB | 0.22 ± 0.03 | 0.26 ± 0.04 | 0.20 ± 0.01 | | 5.58 ± 0.31 |
| noise -10 dB | 0.22 ± 0.03 | 0.26 ± 0.04 | 0.20 ± 0.01 | | 6.00 ± 0.25 |
| no sound | 0.18 ± 0.03 | 0.22 ± 0.03 | 0.20 ± 0.01 | | 3.75 ± 0.33 |

(Mean ± standard error over the twelve seeds; chance 0.20.) Clean, the sound does as well as L104's channel (0.84 ±
0.06 there). At 10 dB of noise the same seeds settle, most in the same round. At 0 dB nothing is agreed: no better
than no sound.

## Checked on Brian2 (report seeds 100 to 107, 2026-12-15)

`run L105 --full` without `--gpu`, `L105_N=8` (1 h 44; `results/l105_signs_heard_brian2.txt`, rows in `.json`), compared
seed by seed with the GPU report's rows (`crosscheck_rows.py`, `results/l105_signs_heard_crosscheck.txt`). 3,891 rounds
of 4,000 give the same outcome on both; 25 runs of 40 are identical. Brian2 - GPU, paired by seed, clean: last ten
rounds -0.012 ± 0.012, all rounds +0.006 ± 0.022, round settled -3.1 ± 2.5 (7 seeds); at 10 dB, -0.000 ± 0.042,
+0.001 ± 0.015, +3.2 ± 3.0 (6 seeds); no measure of the five conditions differs by two standard errors, and the gain
of clean over each other condition differs by at most 0.014 ± 0.024. The rounds that differ are where the filter
bank's loudest bands are close and the winner-take-all is near its threshold, so the two simulators' small numerical
differences can tip it; L104 and L106, without the ear, are the same to the round.

## How it was reached (tuning seeds 0 to 3)

- *As first written* the bands went on to the listener as they came. Clean, the agreement half worked (0.65 of the
  last ten rounds): a tone lights three or four bands and its neighbour shares some. With noise it failed at every
  level, in the same way at each: noise above the rate a synapse needs to be written (50 Hz) lit every band, so each
  success wrote every band onto one object.
- *The others' mean taken off each band* (a centre-surround matrix of `weights`): the noise was silenced at 10 dB
  (0.93) but clean was no better (0.70), and at 0 dB the tone went with it.
- *The loudest band alone* (`wta`): 0.93 clean, 0.72 at 10 dB on the four seeds; a gain of 6 or 10 mV instead of 20
  from the filters onto the bands did not help (0.78 / 0.55, 0.90 / 0.80). Kept as first written for the `wta`.

## Predictions

- *A threshold of signal to noise between 10 and 0 dB*, set by the loudest noise band against the tone's: noise in the
  wide high bands passes the tone's band first. White noise is the hardest for the high tones; a noise shaped as the
  filters are wide would move the threshold.
- *Two tones closer than a band apart would be one sign* (not tested: the eight tones are 1.6 bands apart).

## Limits

- *The ear's front is the protocol's*: filters and rates computed, not a cochlea in neurons; one rate a band for the
  whole tone, no spikes locked to the phase. L109 puts resonators and fibres that spike in their place.
- *A tone per sign*, given: what the speaker can make is fixed; no articulation is learnt.
- *One band a sign*: a sign made of several tones, or a sequence, is not here.
