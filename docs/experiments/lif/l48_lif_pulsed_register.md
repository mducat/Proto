# Experiment L48: a register held in its synapses and read by pulses (`l48_lif_pulsed_register.py`)

L47 found the registers' self-excitation the fragile setting of L45's circuit: the goal and origin registers hold
from −5 % to +10 % of their 0.7, near the floor where an item stops holding itself by firing. This is a first step
toward the roadmap's working memory held by the synapses: a register that holds its item in the state of its
synapses, silent, and shows it when a pulse reads it (Mongillo, Barak and Tsodyks 2008). Here the register is
alone, not yet in L45's circuit, and on Brian2.

## The register (`motifs.pulsed_register`)

Written with `proto.lif.net` (`Net.pulsed_register`; L44's register for comparison, `Net.written_register`).
Four items of 40 neurons and one inhibitory population, as in the circuit's registers. Source k writes item k
(fast synapses, 20 mV). Each item's self-excitation is fast and **facilitating** (`excite(..., facilitate=...)`): a
synapse uses u x of its resource at a spike, u = U + z, and z grows at each spike (z += U (1 − u)) and decays back
to 0 over 1.5 s; x is used up and recovers over 200 ms. With U = 0.03, a synapse that has just carried a burst
transmits up to about 30 times what it does at rest. A **pulse** excites every item a little (6.5 mV, 50 ms, every
400 ms): the item whose synapses are facilitated ignites; the others stay below threshold. Its burst refreshes its
synapses, and the inhibitory population silences the rest.

Found on the tuning seeds (0 to 19), in a scratch search:
- **The use at rest decides.** With U = 0.2 (Mongillo's value), a facilitated synapse transmits at most five times
  more than at rest; the pulses fire the other items too, they facilitate in turn, and the item is lost on about
  half the pulses. U = 0.05 and 0.03 widen the gap between the facilitated item and the rest.
- **Two items held at once.** After an item is written over another, both ignite at each pulse: the register
  holds two items, as Mongillo's network does. Stronger inhibition does not separate them; it silences the item
  itself (w_ei 10: nothing is held).
- **Writing over an item takes about the facilitation's decay.** A write of 1.4 s, during which the old item gets
  no pulses and its facilitation decays while the new one's grows, lets the new one take the register (won B 0.88
  against 0.35 with 200 ms). A shorter decay (0.6 or 1 s) writes faster but holds worse.

## Conditions

| Condition | What changes |
|---|---|
| facilitating | the register as above |
| no facilitation | the lesion: the same synapses at the use at rest U, depressing only; a write leaves nothing |
| self-excitation | L44's register, as in L45's circuit: items held by slow self-excitation of 0.7, the same writes, no pulses |
| self-excitation pulsed | the same, given the pulses too |
| margins | the facilitating register's self-excitation (×0.5 to ×1.5) and pulses (×0.9, ×1.1); the self-excitation register's (×0.8 to ×1.2) |

## Trials

Each seed writes item A (1.4 s), holds it over 15 pulses (6 s), writes another item B over it (1.4 s), holds it
over 10 pulses, then skips 3 pulses (1.6 s with none) and gives 3 more. A and B are drawn from the seed.

## Measures

At each pulse (the 100 ms from its start), the held item **wins** if it fires above 10 Hz and twice as fast as
any other; another item **takes** the register if the reverse holds.

- **won A, won B**: share of the pulses won while A, then B, is held;
- **taken**: share of the pulses taken by another item, over all three holds;
- **held A, held B**: the held item first over the last two pulses of its hold (above 5 Hz);
- **after a gap**: the same after the 3 pulses skipped;
- **between**: the held item's rate between pulses (Hz), what holding costs in spikes.

## Results

40 report seeds (100 to 139) on Brian2, the reference, with standard errors over seeds.

| Condition | Won A | Won B | Taken | Held A | Held B | After a gap | Between (Hz) |
|---|---:|---:|---:|---:|---:|---:|---:|
| facilitating | 0.93 ± 0.02 | 0.85 ± 0.04 | 0.05 ± 0.01 | 0.95 ± 0.03 | 0.82 ± 0.06 | 0.85 ± 0.06 | 0.00 ± 0.00 |
| no facilitation | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| self-excitation | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 44.95 ± 0.58 |
| self-excitation pulsed | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 46.03 ± 0.60 |

The margins, scaled one at a time:

| Condition | Won A | Won B | Taken | Held A | Held B | After a gap | Between (Hz) |
|---|---:|---:|---:|---:|---:|---:|---:|
| facilitating, self-excitation ×0.5 | 0.75 ± 0.03 | 0.82 ± 0.03 | 0.00 ± 0.00 | 0.38 ± 0.08 | 0.62 ± 0.08 | 0.10 ± 0.05 | 0.00 ± 0.00 |
| facilitating, self-excitation ×0.75 | 0.92 ± 0.02 | 0.92 ± 0.02 | 0.02 ± 0.01 | 0.93 ± 0.04 | 0.90 ± 0.05 | 0.78 ± 0.07 | 0.00 ± 0.00 |
| facilitating, self-excitation ×1.25 | 0.88 ± 0.03 | 0.65 ± 0.05 | 0.08 ± 0.01 | 0.82 ± 0.06 | 0.70 ± 0.07 | 0.68 ± 0.07 | 0.00 ± 0.00 |
| facilitating, self-excitation ×1.5 | 0.77 ± 0.04 | 0.43 ± 0.05 | 0.11 ± 0.01 | 0.68 ± 0.07 | 0.60 ± 0.08 | 0.57 ± 0.08 | 0.00 ± 0.00 |
| facilitating, pulses ×0.9 | 0.88 ± 0.02 | 0.84 ± 0.03 | 0.03 ± 0.01 | 0.93 ± 0.04 | 0.88 ± 0.05 | 0.88 ± 0.05 | 0.00 ± 0.00 |
| facilitating, pulses ×1.1 | 0.91 ± 0.03 | 0.82 ± 0.04 | 0.05 ± 0.01 | 0.85 ± 0.06 | 0.88 ± 0.05 | 0.78 ± 0.07 | 0.00 ± 0.00 |
| self-excitation ×0.8 | 0.27 ± 0.04 | 0.31 ± 0.04 | 0.00 ± 0.00 | 0.10 ± 0.05 | 0.07 ± 0.04 | 0.07 ± 0.04 | 7.01 ± 1.02 |
| self-excitation ×0.9 | 0.95 ± 0.03 | 0.94 ± 0.03 | 0.00 ± 0.00 | 0.93 ± 0.04 | 0.88 ± 0.05 | 0.85 ± 0.06 | 34.63 ± 1.15 |
| self-excitation ×1.1 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 52.15 ± 0.68 |
| self-excitation ×1.2 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 60.44 ± 0.97 |

### On the GPU

The same 14 conditions and 40 seeds on the GPU (`L48_GPU=1`, 43 s against 4.5 min), with its own noise: none of
the 57 measures that vary differs from Brian2's by more than two standard errors of the difference; 39 fall within
Brian2's standard error. For instance, facilitating: won A 0.93 ± 0.02, won B 0.89 ± 0.03, held A 0.90 ± 0.05,
held B 0.95 ± 0.03 (Brian2 0.93, 0.85, 0.95, 0.82). The GPU's facilitating synapses can then be used for L45's
circuit (`docs/tools.md`).

## What it shows

- **The item is held in the synapses.** Between pulses the facilitating register is silent (0 Hz against 45 Hz
  for self-excitation), and at each pulse the item written last ignites: 0.93 of the pulses over 6 s. Without
  facilitation the same synapses hold nothing: the trace is the facilitation's, not a weak persistent firing.
- **It holds over a wider range, and fails gradually.** Its self-excitation can be scaled from ×0.75 to ×1.25
  with the item still held at the end on 0.70 to 0.93 of the seeds, and its pulses by ±10 %; even at ×0.5 and
  ×1.5 something is held (0.38 to 0.68). The self-excitation register, alone, drops from 0.93 at ×0.9 to 0.10 at
  ×0.8 (in L45's circuit it already fails at ×0.9: the circuit around it lifts its floor).
- **But it is less sure at its best, and slow to write.** As set it holds 0.95 of A and 0.82 of B, against 1.00
  for self-excitation, which also takes a new item at once; writing over an item here needs 1.4 s, about the
  facilitation's decay, or the register holds both. Too strong a self-excitation leaves the old item in place
  (won B 0.43 at ×1.5).
- **The trace outlives a few missed pulses**: after 1.6 s with none, the item comes back on 0.85 of the seeds.
- So the margin is bought with reliability and speed: the register trades a cliff for a slope.

## Limits

- **Alone, not in L45's circuit.** What reads the goal and the origin there (the wave, the comparators, the
  restore) reads a register firing all the time; with this one it would have to read at the pulses. Nothing here
  says how the circuit would fare.
- **The pulses come from outside**, at a fixed period, like the clock; and a write is a source held for 1.4 s.
- **One register of four items, on one task.** Holds of more than 6 s, more items, and items written in quick
  succession are not measured.
- **The settings were found by a search on the tuning seeds** (U, the self-excitation, the pulses, the write's
  length); the margins above are the report seeds'.
- Functional markers only (§9.3, §9.4).
