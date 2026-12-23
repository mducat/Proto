# Experiment S01: one column, four operators (`experiments/emergent/s01_one_column/`)

The first experiment of `docs/design/emergent_circuits.md`. In the network language each operator is a motif of its
own, with weights set by hand. Here one column, with one set of weights, has to be four of them: AND, gate by
disinhibition, latch and timer. Only its inputs and one drive differ. Its inhibition is not set by hand: it is learned.

## The column

80 excitatory cells (`pyr`) with sparse slow recurrence, and 20 cells of each of three inhibitory types: PV-like (fast
feedback), SOM-like, and VIP-like, which inhibit the SOM cells. Every input reaches `pyr` through the same
facilitating synapses. The modulator excites VIP, the stopper excites SOM.

**The tone**, a steady drive onto the SOM cells, picks the operator. No weight changes between them:

| Operator | Tone (mV) | What it does there |
|---|---|---|
| Latch | 0 | nothing holds `pyr` down: a pulse starts activity that the slow recurrence keeps, the stopper ends it |
| Timer | 14 | one input crosses only once its synapses have facilitated |
| AND | 17.6 | one input stays under, two cross |
| Gate | 58 | nothing crosses, unless the modulator silences SOM through VIP |

**The rule.** The two inhibitions onto `pyr` start at 0 and follow inhibitory plasticity (Vogels et al. 2011) for 80 s
of random inputs and random tones. The rule has a target rate for each type of cell: 39 Hz of `pyr` for PV (the rate
of a held state), 1.75 Hz for SOM (what a closed column leaks). The weights are then kept and the four benches run on
the same column, one after the other. They settle at 13.7 ± 0.3 mV (PV) and 10.3 ± 0.3 mV (SOM).

**The benches.** AND and latch: L19's (`tests/test_motifs.py`). Gate: L22's, since L19 and L20 have none of their own.
Timer: new, no earlier experiment tests one alone (silent for a 150 ms input; for a 1 s input silent for the first
150 ms, over 10 Hz in the last 300, silent after). The exact bounds are at the top of `circuit.protocol`.

**Controls.** `no plasticity`: the inhibition stays at 0. The motifs by hand, on the same inputs in the same run:
L19's AND and latch, L22's gate, each with its own weights, and a weak slow projection as timer, whose weight was
chosen on the search seeds. Also `frozen` (the learned weights' means given, no learning) and `strong start` (the
inhibition starts at 30 mV, too strong).

Values were chosen on tuning seeds 0 to 11 and checked once on 12 to 19 (all four motifs on 8 of 8).

## Results (GPU, 12 report seeds, 100 to 111; `results/s01_one_column_gpu.txt`; mean ± standard error over seeds)

Share of seeds on which a motif passes its bench:

| | AND | latch | gate | timer | all four |
|---|---|---|---|---|---|
| **column** | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | **1.00 ± 0.00** |
| no plasticity | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| motifs by hand | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.92 ± 0.08 | 0.92 ± 0.08 | |
| frozen | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| strong start | 0.00 ± 0.00 | 0.92 ± 0.08 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |

Rates (Hz):

| | one input | both | held | gate shut | gate open | timer, first 150 ms | timer, last 300 ms | timer's delay (ms) |
|---|---|---|---|---|---|---|---|---|
| column | 0.3 ± 0.1 | 22.7 ± 1.0 | 40.5 ± 0.4 | 0.0 ± 0.0 | 34.1 ± 0.5 | 0.3 ± 0.1 | 24.2 ± 1.1 | 396 ± 19 |
| no plasticity | 447.0 ± 0.3 | 449.5 ± 0.2 | 445.9 ± 0.3 | 450.9 ± 0.2 | 449.7 ± 0.2 | 447.0 ± 0.2 | 447.9 ± 0.2 | 50 ± 0 |
| motifs by hand | 2.6 ± 0.2 | 25.6 ± 0.6 | 85.6 ± 6.4 | 1.4 ± 0.3 | 41.3 ± 1.0 | 0.5 ± 0.1 | 19.0 ± 1.2 | 275 ± 14 |

With no plasticity the column runs away to 450 Hz. That control shows that inhibition is needed, which nobody doubts;
`frozen` is the one that says what learning adds, below.

### Each value moved by ±20 %, one at a time

| What moves | settings | all 12 seeds pass all four | runs passing all four |
|---|---|---|---|
| The column's weights and time constants, and the rule's values (plasticity on) | 28 | 23 | 0.98 (worst setting 0.83 ± 0.11) |
| The three tones (plasticity on) | 6 | 2 | 0.42 |

On the ten values the two share (20 settings), plasticity on against frozen: 0.971 ± 0.013 against 0.875 ± 0.029, a
difference of 0.096 ± 0.034 seed by seed. Every value of the 28 leaves each motif at 10 seeds of 12 or more; the five
settings that lose a seed or two are `W_IN` x0.8 (latch 0.83, timer 0.92), `W_REC` x0.8 (latch 0.92) and x1.2 (timer
0.92), `W_PYR_PV` x0.8 (AND 0.92, timer 0.92) and `W_PYR_SOM` x1.2 (timer 0.92). Frozen, the timer falls much lower:
0.17 ± 0.11 at `W_REC` x1.2, 0.42 ± 0.15 when the SOM inhibition itself is 20 % weaker. Learning makes up for the
change: with PV cells excited 20 % less, their inhibition settles at 17.5 mV instead of 13.7.

The tones are another matter:

| Tone | x0.8 | x0.9 | x1 | x1.1 | x1.2 |
|---|---|---|---|---|---|
| AND's: passes | 0.25 ± 0.13 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.83 ± 0.11 | 0.17 ± 0.11 |
| Timer's: passes | 0.08 ± 0.08 | 0.83 ± 0.11 | 1.00 ± 0.00 | 0.42 ± 0.15 | 0.00 ± 0.00 |

The gate's passes at both x0.8 and x1.2; the latch's is 0. The timer and the AND lie side by side on one scale (14 and
17.6 mV), so 20 % of either reaches the other's range or leaves both.

The motifs by hand, their own weights moved by the same ±20 %: the latch falls to 0.08 ± 0.08 (recurrence x1.2) and
0.33 ± 0.14 (`w_ei` x0.8), the gate to 0.00 (its drive x0.8) and 0.17 ± 0.11, the timer to 0.08 ± 0.08 and 0.25 ± 0.13;
the AND holds (0.92 at worst).

### On Brian2

The `column` condition on report seeds 100 to 107 (`results/s01_one_column_brian2.txt`): all four motifs on 8 seeds of 8,
as on the GPU. Brian2 less GPU, seed by seed: the learned weights -0.01 ± 0.04 mV (PV) and 0.02 ± 0.06 mV (SOM), both
inputs -1.4 ± 0.8 Hz, held 1.2 ± 0.8 Hz, the gate open -2.2 ± 0.9 Hz, the timer's delay 19 ± 39 ms. The gate open is
2.5 standard errors apart, the largest of the column's measures; it changes no verdict (31.8 Hz, the bound is 15).

### Against the criterion

"AND, gate, latch and timer each pass with no weight differing between them, and hold over ±20 % of each parameter."

- **Met**: the four motifs from one set of weights, on every report seed.
- **Nearly met**: ±20 % of each weight, time constant and rule value. 23 settings of 28 lose nothing; the others lose
  one or two seeds of 12.
- **Not met**: ±20 % of the tone, for the AND and the timer. If the tone counts as an input, as the regime does in the
  design, the criterion does not cover it; it is still the one value that has to be right within about 10 %.

## What it predicts

- **The delay grows with the tone.** One input crosses after 208 ± 8, 283 ± 13, 396 ± 19 and 630 ± 36 ms at 0.8, 0.9, 1
  and 1.1 times the timer's tone (at 1.1, on the 10 seeds that cross at all). A column does not have a delay, it has a
  range of them, set by the drive of its SOM cells.
- **The operators are ordered, and fail into their neighbours.** An AND whose SOM drive falls answers to one input
  alone (0.3 to 13.5 ± 2.1 Hz at x0.8); one whose drive rises misses both together (22.7 to 4.9 ± 1.3 Hz at x1.2).
- **Too much inhibition is unlearned slowly.** From 30 mV, 80 s of life leaves 27.3 and 22.8 mV: the AND and the timer
  are lost, the latch and the gate survive.

## What was tried

- **With plain synapses** on the inputs, AND, latch and gate passed on 12 tuning seeds of 12 but the timer on 8 or 9,
  and only within about ±5 % of its tone: with no slow variable, a late start is a near-critical ramp. Facilitation was
  put on every input rather than on a "timer" pathway.
- **A shorter life** (40 s, faster rule) left the SOM inhibition too variable from seed to seed (6.5 to 14.1 mV): all
  four on 8 tuning seeds of 12. 80 s at a slower rate gave 12 of 12.

## Limits

- The tones are given, by the protocol. What sets a column's tone from its history or its neighbours is the open part,
  and the next step if this line goes on: the ±10 % found here is what it would have to reach.
- The two target rates and the column's other weights were searched, for these four benches, on tuning seeds. What is
  learned is two mean inhibitions, not the whole column.
- One bench at a time, on one column, with learning off. Nothing shows that four columns with different tones work
  together, or that the operators survive if learning stays on during use.
- Not moved in the sweep: the neurons' constants (the same for all four types), the sizes, the connection
  probabilities, the frequency of each input in the life; nor two values at once. Moving the gate's tone moves its
  bench, not the range of tones lived.
- At the gate's tone the SOM cells fire at about 170 Hz, more than SOM cells do.
- The hand timer is a simple one, made for this bench. It shows that a motif by hand is as sensitive, not that none
  could be better.
- The ±20 % sweep and the controls were run on the GPU only.
