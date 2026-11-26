# Experiment L20: a selector and a gated register (`l20_lif_select_register.py`)

The library of motifs (`proto.lif.motifs`, experiment L19) gets two more: one candidate out of several,
and a register written only while a gate is open. Inputs are populations of 20 neurons driven from outside
(25 mV is about 47 Hz). Every pair of neurons between two populations is joined with probability 0.5.

## A. Selector

Three inputs and an output of 40 neurons for each. An output is excited by its input (6 mV) and by itself
(slow synapses). All outputs excite one inhibitory population (20 neurons) that inhibits them all: a
winner-take-all.

| Condition | Self-excitation | Inhibition onto the outputs |
|---|---:|---:|
| selector | 0.4 mV | 4 and 8 mV |
| no competition | 0.4 mV | none (the lesion) |
| sticky | 0.6 mV | 4 and 8 mV |

Each trial drives the inputs for 500 ms (rates read after the first 100 ms), then 500 ms without input.
Trials, in this order: one input (25 mV); two (25, 22); three (25, 22, 20); three with the second the
strongest (22, 25, 20); three equal (25, 25, 25).
- **Winner:** the rate of the output of the strongest input, over the sum of the three.
- **Decided**, for equal inputs: share of seeds whose strongest output fires at least 3 times the next
  (and above 5 Hz).

20 seeds, with standard errors over seeds. Rates in Hz, outputs 0, 1, 2.

| Condition | Trial | Output 0 | Output 1 | Output 2 | Winner | Decided |
|---|---|---:|---:|---:|---:|---:|
| selector | one | 34.4 ± 0.6 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | two | 33.0 ± 0.8 | 1.5 ± 0.3 | 0.0 ± 0.0 | 0.95 ± 0.01 | |
| | three | 32.5 ± 0.5 | 1.4 ± 0.2 | 0.3 ± 0.0 | 0.95 ± 0.01 | |
| | three, second strongest | 1.6 ± 0.3 | 31.9 ± 0.9 | 0.3 ± 0.1 | 0.94 ± 0.01 | |
| | equal | 10.4 ± 1.5 | 12.4 ± 1.7 | 10.0 ± 1.5 | 0.32 ± 0.05 | 0.35 ± 0.11 |
| no competition | one | 167.8 ± 5.6 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | two | 331.3 ± 1.1 | 34.2 ± 5.6 | 0.0 ± 0.0 | 0.91 ± 0.01 | |
| | three | 331.6 ± 1.0 | 238.6 ± 30.8 | 2.1 ± 0.2 | 0.62 ± 0.04 | |
| | three, second strongest | 328.7 ± 1.1 | 304.0 ± 14.6 | 2.7 ± 0.2 | 0.47 ± 0.02 | |
| | equal | 331.6 ± 1.1 | 331.2 ± 1.1 | 165.1 ± 5.1 | 0.40 ± 0.00 | 0.00 ± 0.00 |
| sticky | one | 47.9 ± 0.7 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | two | 56.8 ± 0.8 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | three | 57.3 ± 0.8 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | three, second strongest | 52.5 ± 0.8 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.00 ± 0.00 | |
| | equal | 57.2 ± 0.8 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | 1.00 ± 0.00 |

## B. Register

Three sources and a gate. Each source has a **gated write**, an AND of the source and the gate (fast
synapses, 4 mV, the AND of L19). The writes set three **items** (40 neurons each; a write 32 mV,
self-excitation 0.6 mV), which compete as in the selector (4 and 8 mV).

Phases:
- idle (300 ms);
- write item 0: gate and source 0 on (200 ms);
- hold (500 ms);
- source 1 on with the gate off (300 ms);
- hold (300 ms);
- write item 1: gate and source 1 on (200 ms);
- hold (500 ms).

Rates after the first 100 ms of each phase:
- **0 held:** item 0 in the first hold;
- **1, gate off:** item 1 while source 1 is on and the gate off;
- **0 kept:** item 0 in the hold after that;
- **1 written:** item 1 in the last hold;
- **0 erased:** item 0 in the last hold.

| Condition | 0 held | 1, gate off | 0 kept | 1 written | 0 erased |
|---|---:|---:|---:|---:|---:|
| register | 36.2 ± 0.9 | 0.1 ± 0.0 | 29.4 ± 2.3 | 34.6 ± 1.6 | 0.0 ± 0.0 |
| no self-excitation | 0.0 ± 0.0 | 0.5 ± 0.1 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| no competition | 376.3 ± 1.1 | 0.7 ± 0.2 | 384.2 ± 1.0 | 376.6 ± 0.8 | 384.4 ± 0.9 |
| no gate | 0.0 ± 0.0 | 1.0 ± 0.3 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |

Numbers from the merged build of the circuits (`motifs.build_merged`, the default of `Bench`). The first build (one Brian2 object per population and projection, other random connections) gave the same picture, with differences of one to two standard errors.

## What it shows

- **The selector chooses the strongest input, and follows it.** With inputs of 25, 22 and 20 mV, the
  strongest output takes 0.94 to 0.95 of the activity, and when the second input becomes the strongest the
  winner changes with it (31.9 against 1.6 Hz). Without the competition every output fires near the ceiling
  and the strongest takes 0.47 to 0.62.
- **It doesn't decide between equal inputs.** With three equal inputs, the three outputs share the
  activity (about 10 Hz each), and one output dominates in only 0.35 of the seeds. A selector that breaks a
  tie needs more self-excitation.
- **With more self-excitation, it remembers instead.** The sticky selector decides every tie (1.00), but it
  keeps the first output it chose through every later trial, even when another input is the strongest
  (winner 0.00): the self-excitation that breaks a tie also holds the choice. Choosing and remembering pull
  against each other, as binding and moving on did in experiment 19.
- **The register is written only through its gate, and holds the last item.** Item 0, written, holds at
  36.2 Hz for 500 ms without input. Source 1 alone, with the gate closed, writes nothing (0.1 Hz) and item 0
  keeps its value (29.4). Opening the gate with source 1 writes item 1 (34.6 Hz in the hold after) and erases
  item 0 (0.0). Each part is needed:
  - without self-excitation nothing is held;
  - without competition the items run away to the ceiling and both are held;
  - without the gate's projections nothing is written.
- **This is the register the rate model lacked.** In experiment 23 a held drive kept the place one is at
  at a fifth of full activity and couldn't be written; here an item is held at a steady rate, replaced only
  through a gate, and the one before is erased by the competition.

## Limits

- The weights were found by hand, in sweeps on 3 to 4 seeds, then run on 20. The register needed a write
  far stronger (32 mV) than the self-excitation that holds an item, so that a new item can displace a held
  one; a gate that also excited the register's inhibition (to clear it while writing) stopped any item from
  holding, and was not kept (`w_clear`).
- The inputs are steady, and the motifs run alone, with no background activity or other circuits around.
- Nothing is learned: the motifs are wired by hand.
- The selector doesn't break ties, and the sticky one doesn't follow a change: no setting tested does both.
