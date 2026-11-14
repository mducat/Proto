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
| selector | one | 35.8 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | two | 34.1 ± 0.8 | 1.1 ± 0.2 | 0.0 ± 0.0 | 0.97 ± 0.01 | |
| | three | 33.3 ± 0.6 | 1.2 ± 0.1 | 0.3 ± 0.0 | 0.96 ± 0.00 | |
| | three, second strongest | 1.4 ± 0.2 | 32.1 ± 0.7 | 0.3 ± 0.0 | 0.95 ± 0.01 | |
| | equal | 11.3 ± 1.5 | 11.1 ± 1.5 | 9.8 ± 1.5 | 0.35 ± 0.04 | 0.30 ± 0.11 |
| no competition | one | 173.4 ± 4.6 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | two | 331.1 ± 0.9 | 35.7 ± 4.7 | 0.0 ± 0.0 | 0.91 ± 0.01 | |
| | three | 331.3 ± 0.9 | 235.8 ± 32.8 | 2.6 ± 0.2 | 0.63 ± 0.05 | |
| | three, second strongest | 328.1 ± 1.0 | 299.6 ± 15.9 | 2.6 ± 0.3 | 0.47 ± 0.02 | |
| | equal | 331.1 ± 0.9 | 333.7 ± 1.1 | 169.8 ± 4.7 | 0.40 ± 0.00 | 0.00 ± 0.00 |
| sticky | one | 48.6 ± 0.7 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | two | 57.1 ± 0.9 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | three | 57.0 ± 1.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | |
| | three, second strongest | 52.4 ± 1.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.00 ± 0.00 | |
| | equal | 56.9 ± 0.9 | 0.0 ± 0.0 | 0.0 ± 0.0 | 1.00 ± 0.00 | 1.00 ± 0.00 |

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
| register | 37.5 ± 0.8 | 0.1 ± 0.1 | 33.0 ± 0.9 | 33.6 ± 2.0 | 0.0 ± 0.0 |
| no self-excitation | 0.0 ± 0.0 | 0.9 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| no competition | 379.1 ± 0.7 | 2.8 ± 2.2 | 386.9 ± 0.7 | 377.8 ± 1.2 | 386.9 ± 0.7 |
| no gate | 0.0 ± 0.0 | 2.1 ± 1.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |

## What it shows

- **The selector chooses the strongest input, and follows it.** With inputs of 25, 22 and 20 mV, the
  strongest output takes 0.95 to 0.97 of the activity, and when the second input becomes the strongest the
  winner changes with it (32.1 against 1.4 Hz). Without the competition every output fires near the ceiling
  and the strongest takes 0.47 to 0.63.
- **It doesn't decide between equal inputs.** With three equal inputs, the three outputs share the
  activity (about 10 Hz each), and one output dominates in only 0.30 of the seeds. A selector that breaks a
  tie needs more self-excitation.
- **With more self-excitation, it remembers instead.** The sticky selector decides every tie (1.00), but it
  keeps the first output it chose through every later trial, even when another input is the strongest
  (winner 0.00): the self-excitation that breaks a tie also holds the choice. Choosing and remembering pull
  against each other, as binding and moving on did in experiment 19.
- **The register is written only through its gate, and holds the last item.** Item 0, written, holds at
  37.5 Hz for 500 ms without input. Source 1 alone, with the gate closed, writes nothing (0.1 Hz) and item 0
  keeps its value (33.0). Opening the gate with source 1 writes item 1 (33.6 Hz in the hold after) and erases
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
