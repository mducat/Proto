# L109: signs heard, through a cochlea of spiking resonators

`experiments/lif/14_communication/l109_spiking_cochlea/` (text form, on `lib/signs` with `SOUND = 1`).

**State (2026-12-15): a short report on the first twelve report seeds, 100 rounds (GPU,
`results/l109_spiking_cochlea_gpu.txt`, rows in `.json`); not checked on Brian2.**

The third of the four steps asked for after L106 (`docs/roadmap.md`). L105's game, sounds and noise, draw for draw,
with the ear's front made of neurons that spike in place of filters that are computed.

## The ear

In L105 the ear's front was a computation: the energy of the sound's spectrum in each of sixteen bands, turned into a
rate. Here each band is a hair cell and twenty nerve fibres:

- *The hair cell resonates.* A damped oscillator at the band's frequency (250 to 4,000 Hz, as in L105), driven by the
  sound sample by sample, of quality 8 (its band is an eighth of its frequency wide): a tone at its frequency drives it
  to an amplitude of 1.
- *A fibre spikes on a phase.* It spikes when the oscillation rises through its threshold, unless it spiked less than
  its refractory time ago (4 to 6 ms, drawn a fibre). The thresholds of a band's fibres are spread evenly in dB from
  0.2 to 1 (14 dB), drawn once a seed. So a fibre's spikes are locked to the tone's phase, a cycle skipped now and
  then, and its rate is capped by its refractory time whatever the sound's level.
- *The band's input* to the listener is the mean rate of its fibres over the sound (300 ms), on while the sign is
  made, as in L105.

The resonators and the fibres are simulated beside the network, in the protocol (16,000 samples a second): the
network's simulator has no resonating neuron and takes no waveform, and it was not changed. What crosses into the
network is still one rate a band a round. The listener and the speaker are L105's (`heard = wta(band)`: the loudest
band alone goes on), and so are the rounds, the objects shown, the protocol's noise and the noise in the air (the same
draws), so a seed of L109 is the same game as that seed of L105 with another ear.

## Conditions

`clean`, `noise 10 dB`, `noise 0 dB`, `noise -10 dB`, `no sound`, as L105. With `--all`: `every band clean` and
`every band 10 dB` (the bands go on to the listener as they come, `LOUDEST = 0`, L105's first circuit), and
`wide 0 dB` (thresholds over 40 dB, from 0.01, instead of 14).

## Short report (report seeds 100 to 111, 100 rounds, GPU)

| condition | last ten rounds | L105, computed filters | L109 - L105, seed by seed | all rounds | round settled | bands lit a round |
|---|---|---|---|---|---|---|
| clean | 0.91 ± 0.05 | 0.88 ± 0.06 | +0.03 ± 0.02 | 0.73 ± 0.04 | 56.3 ± 4.7 (11 of 12) | 3.37 ± 0.06 |
| noise 10 dB | 0.91 ± 0.05 | 0.82 ± 0.05 | +0.09 ± 0.03 | 0.73 ± 0.04 | 56.3 ± 4.7 (11 of 12) | 8.30 ± 0.20 |
| noise 0 dB | 0.64 ± 0.09 | 0.26 ± 0.04 | +0.38 ± 0.09 | 0.54 ± 0.06 | 58.0 ± 7.6 (5 of 12) | 11.87 ± 0.18 |
| noise -10 dB | 0.26 ± 0.04 | 0.26 ± 0.04 | 0.00 ± 0.00 | 0.20 ± 0.01 | | 16.00 ± 0.00 |
| no sound | 0.22 ± 0.03 | 0.22 ± 0.03 | | 0.20 ± 0.01 | | 0 |
| every band, clean (extra) | 0.69 ± 0.07 | | | 0.53 ± 0.03 | 80.4 ± 5.2 (5 of 12) | 3.34 ± 0.04 |
| every band, 10 dB (extra) | 0.37 ± 0.06 | | | 0.35 ± 0.02 | | 8.43 ± 0.22 |
| wide, 0 dB (extra) | 0.26 ± 0.04 | | | 0.20 ± 0.01 | | 16.00 ± 0.00 |

(Mean ± standard error over the twelve seeds; chance 0.20. A band is lit when its fibres' rate passes 4 Hz.) Clean,
the spiking ear does as L105's filters did. At 10 dB every measure of every seed is the clean one's: noise lights
five more bands, and the loudest stays the same. At 0 dB, where L105 agreed on nothing, five seeds of
twelve settle and three have their last ten rounds right. At -10 dB nothing is agreed, as in L105.

## Predictions

- *The threshold of signal to noise is between 0 and -10 dB*, 10 dB lower than with L105's filters. Read as: a fibre's rate
  is capped by its refractory time, so a band's rate says how many of its fibres' thresholds are passed, and a tone
  passes them all in its band where noise of the same power passes part of them in the wide bands. With the
  thresholds spread over 40 dB instead of 14, the noise passes most of them everywhere and the gain is gone (0.26).
- *The tones lost first are the ones between two bands.* Measured on the ear alone (the protocol's cochlea, 6 draws
  of the fibres, 20 sounds a tone and a level), the share of sounds whose loudest band is the clean tone's: at 0 dB,
  1.00 for five tones of eight, 0.83 ± 0.17 and 0.75 ± 0.17 for two, and 0.51 ± 0.22 for the 3,000 Hz tone, which
  sits midway between the bands at 2,764 and 3,325 Hz (it is the one that fails at 10 dB too, 0.67 ± 0.21). At -10 dB
  the highest band is the loudest whatever the tone. So the network's losses at 0 dB are signs that change band
  from one round to the next, not signs unheard.
- *The competition between bands is still needed*: without it (every band on to the listener) the agreement is
  0.69 clean and 0.37 at 10 dB, as L105's first circuit.

## How it was reached

As first written; nothing was tuned on the network. The cochlea was tried alone first (a script, the rates of the
sixteen bands for three tones at four levels): with thresholds from 0.1 a low tone lit the high bands too (a resonator
of quality 8 answers a tone far below it at about an eighth of its full amplitude), so the lowest threshold was put
at 0.2. Eight tuning seeds, every condition, before the report: 0.89 ± 0.05 clean and at 10 dB, 0.59 ± 0.15 at 0 dB,
0.16 ± 0.05 at -10 dB.

## Limits

- *The cochlea is beside the network*, in the protocol: neurons that spike, but not simulated with the others, and one
  rate a band a round crosses over. The spikes' phase, which the fibres carry, is not used by the listener.
- *The comparison with L105 is not of spikes against rates alone*: L105's filters are Gaussian on a log scale and its
  rates follow the band's energy in dB over 40 dB; the resonators have long skirts and the fibres 14 dB. The run with
  thresholds over 40 dB says the range matters.
- *White noise and pure tones*, as L105; the tones and the bands are given.
- `lint` takes 86 minutes on this protocol (`docs/tech_debt.md`).
