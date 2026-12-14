# Experiment L80: a token's links held in synapses (`experiments/lif/11_puzzles/l80_links_in_synapses/`)

Until here a token kept its links as activity: two stores of 64 latches (`link`, `link_b`), each latch with its
write gates and a gate to read it, 25 to 30 thousand of a token's 43 thousand neurons. L80 holds them in synapses
written in one go, and asks one thing: is anything lost? It is L75's session as it was written (its world, its
questions, its measures), on a library that differs from L75's by the store alone
(`experiments/lib/held_question_synaptic`), read against L75 on the same seeds, which draw the same worlds.

## The rule (`motifs.bind`, written `layer <~ port when writing cleared by wipe`)

A synapse starts at 0 and transmits nothing. At a spike of its source it takes its full weight if its two ends and
one neuron of a third population, the write signal, all fired within the last 20 ms: the source twice, the target
twice, the write signal once. So both ends must fire at 50 Hz or more while the write signal is on. A spike of a
fourth population (the clear) puts it back to 0. Nothing decays, and reading it (the source firing alone) leaves it
as it is. It is the same on both simulators (same weights and same spikes without noise, `tests/test_gpu.py`), and
circuits that hold no such synapse are bit-identical to what they were.

It is a fast Hebbian rule gated by a third factor, not short-term facilitation: the nearest relatives are fast
weights (von der Malsburg 1981; Hinton and Plaut 1987; Ba et al. 2016), a spiking working memory by fast Hebbian
plasticity (Fiebig and Lansner 2017) and three-factor rules (Frémaux and Gerstner 2016). What is ours is its use:
the synapses hold a permuted identity, written from a bus every token shares, and are read back through the
relation asked.

## The store (`experiments/lib/held_question_synaptic`)

- The pattern to store (the other token's identity permuted by the relation shown) appears on a **layer every token
  shares**: one layer per store and per pattern written at one time (the link on and the link back are written at
  once, by two tokens), four layers of 64 units in all.
- A token has two small populations, its **ports**: one fires while it writes a link on or a conclusion, the other
  while it writes a link back, both while it is read. A port's synapses onto the layers are the store.
- The write signal is the token's own (`storing`, `landing`, `closing`, as before).
- Read, the ports alone light on the layers the units they were written with, and the layers go onto the buses the
  question reads (`stored`, `stored_b`), held off outside a read.
- A token is not read while any token writes (`reading until writing_now`).

What the rest reads and what writes keep their names and their meaning, so the question, the slots, the conclusion
and the definition are lib/held_question's lines untouched. Still three links at most in a store: the limit is the
code's (five units of an identity among 64, permuted by a key), not the latches'.

173,520 neurons against 421,120 (lib/held_question): 22.5 thousand fewer per token.

## Results (tuning seeds, GPU, `results/l80_links_in_synapses_tuning_gpu.txt`; mean ± standard error over seeds)

The twenty tuning seeds:

| condition | one | two | three | up | up two | first 1 | again 1 | first 2 | again 2 | named | one more |
|---|---|---|---|---|---|---|---|---|---|---|---|
| whole | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.95 ± 0.05 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.95 ± 0.05 | 0.95 ± 0.05 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no store | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.95 ± 0.05 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.90 ± 0.07 | 0.95 ± 0.05 | 1.00 ± 0.00 | 1.00 ± 0.00 |

`before` (the name asked before its definition): 0.00 in both. In `whole`, 217 of the 220 questions with an answer
are right; lib/held_question gave 217 of 220 on the same twenty seeds (L75's session, commit b1e0fb4).

Time from the start of the loop to its end (ms):

| condition | one | two | three | up | up two | first 1 | again 1 | first 2 | again 2 | one more |
|---|---|---|---|---|---|---|---|---|---|---|
| whole | 873 ± 6 | 1628 ± 7 | 2398 ± 8 | 3663 ± 370 | 4133 ± 126 | 2198 ± 10 | 878 ± 6 | 2128 ± 68 | 865 ± 5 | 900 ± 5 |
| no store | 873 ± 6 | 1628 ± 7 | 2398 ± 8 | 3665 ± 370 | 4130 ± 126 | 2198 ± 10 | 2198 ± 13 | 2145 ± 43 | 2198 ± 13 | 883 ± 5 |

Seed by seed against L75 (the first eight tuning seeds, `whole`, the two run one after the other):

| | questions right | one | two | three | up | up two | first 1 | again 1 | neurons | wall time, 8 seeds |
|---|---|---|---|---|---|---|---|---|---|---|
| L75, latches | 87 of 88 | 900 ± 0 | 1644 ± 6 | 2450 ± 19 | 3181 ± 118 | 3888 ± 52 | 2219 ± 19 | 900 ± 0 | 421,120 | 18.6 min |
| L80, synapses | 88 of 88 | 869 ± 9 | 1619 ± 9 | 2406 ± 11 | 3238 ± 38 | 4031 ± 60 | 2181 ± 16 | 881 ± 9 | 173,520 | 5.1 min |

The wall times were taken on a GPU shared with another run (L79's report), so they are upper bounds and their
ratio, 3.6, is rough; the circuit is 2.4 times smaller.

Tuned on the tuning seeds, and only there: the report seeds have not been run, and nothing is checked on Brian2
(owed before this is shown, `docs/tech_debt.md`).

### Predictions

- **Nothing is lost by holding the links in synapses**: the same 217 of 220 on the same worlds, and the same
  times to within 50 ms a question up to three relations (873, 1628, 2398 ms against L75's 900, 1644, 2450 on
  its first eight tuning seeds).
- **A conclusion is a synapse too**: the answer of a question, stored under its name at the end, is retrieved in
  878 ± 6 ms where computing it took 2198 ± 10 ms; with nothing written at the end the second ask takes
  2198 ± 13 ms again. The gain is by item, as in L75 (door 2's first ask: 2128 ms).
- **A link is written faster than a latch is set** (bench): a move shown 80 ms leaves the link whole in synapses
  (on 1.00, back 1.00) where the latches hold almost no link on (0.03); at 40 ms a third of the links read.
- **Writing and reading exclude each other** (bench): the layers are shared, so a token read while another is
  written would give its links to the writer (every time, unguarded). The circuit holds reads off during a write:
  a question asked while a fact is shown waits for the end of the fact. The brain's version of this constraint is
  the separation of encoding and retrieval in the hippocampus (Hasselmo et al. 2002), cited as a parallel, not as
  a claim about the mechanism.
- **Capacity is unchanged**: three links a store, by the code. What the synapses change is the cost of a token
  (two ports instead of two stores of latches) and what a store is made of: 563 thousand synapses for eleven
  tokens, none of which needs activity to hold.

## What was traced on the way

- **Units that crept in.** With one spike of the target enough to write, a stray spike of a layer's neuron while a
  port fired fast (the 500 ms of `closing` at the end of each question) wrote all its synapses from that port;
  the neuron then fired with the port, and a unit came in neuron by neuron over the writes. On eight tuning seeds
  the name computed from its definition was lost on three (a link that was never told was read). The rule now
  asks two spikes of the target within the window, as it did of the source: 78 of 88 became 86 of 88.
- **A read that came too late.** The first version read through three relays (a guard, the port, the layer, a
  relay vetoed outside a read, then the bus): 60 to 70 ms from the ask to the bus, two relays more than a latch's
  read. The gates
  of the address still held open by the read before let the same answer through at once, weakly; the walk took it
  as an answer and ended the ask before the read came, on a climb asked of the same token twice in a row (the
  double climb lost on two seeds of eight). The guard is now on the read itself and the layers go straight onto
  the buses: 40 ms from the ask to the bus, 88 of 88.
- **A veto that outlasts its cause**: an OR at 240 Hz vetoing the buses at 120 mV kept them shut 60 ms after it
  fell silent. At 60 Hz the buses open within 20 ms.

## Limits

- Tuning seeds only (twenty), no report, no Brian2.
- The write signal reaches a synapse through one neuron of its population, chosen by the synapse's two ends; a
  sparse write signal would write in part (`docs/tech_debt.md`).
- A link shown under about 80 ms is written in part: a synapse is all or none, a link is not (bench: more wrong
  answers at 40 ms, 0.11 against 0.06).
- `lib/puzzle` (L76 to L79) is still on latches. Its swap needs one more write on the first layer
  (`proving & bound_fact`, L79) and `proving` among the signals that hold reads off.
- The tools that decode a store (`stored_map`, the triage of the walks) read latches, not weights.
