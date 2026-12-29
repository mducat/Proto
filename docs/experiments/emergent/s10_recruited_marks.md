# Experiment S10: the agent's marks on cells nobody assigned (`experiments/emergent/s10_recruited_marks/`)

**State (2026-12-29): steps 1 and 2, two benches, each reported on 12 seeds not read (GPU; not checked on Brian2), all
bars passed. Step 1 (seeds 192 to 203): with the mark 24 kinds of 24 have their three things proposed in turn, each
once, and nothing is proposed when all are refuted; without it 0 of 24. Step 2 (seeds 204 to 215): which key opens a
store is found by trying for 24 stores of 24, in 1.79 ± 0.19 tries, no key proposed twice, and known afterwards
without a try (24 of 24); without the mark 11 of 24. The protocol paces both; the errand's agent does not carry the
mark yet.**

Chosen by Mathias on 2026-12-29 ("go pour les marques"). The wired agent (L119 to L131, `lib/agent/needs_suppose`)
keeps what it has supposed, seen refuted, believes and has looked at in states of each token's module: `listed`,
`trying`, `ruled_out`, the levels of doubt, one latch a token for each, and takes the next supposition by a line that
names every token before it. S03's tokens have no module: a token is some thirty cells of an area, recruited when a
thing is new. So a mark cannot be a latch beside the token; this experiment asks where it can be.

## The question (written before any run)

Can the network mark a token nobody placed, so that what it proposed and saw refuted is not proposed again and the
next thing of the kind is, until none is left? What does the mark cost in synapses given by the designer, and how many
things of a kind does it carry?

## The circuit

S03's store (`lib/emergent/recruited_tokens`, pinned), with two parts.

**The mark.** One population of 100 inhibitory cells, `ruled`, for all tokens. Its synapses onto the area of the
token where the network stands (`current`) start silent and are written on the cells that fire when the world says no
(`current <~ ruled when refuted cleared by new_question`, a bound synapse with the new option `inhibit`: nothing until
written, an inhibition after, until cleared). The cells of `ruled` fire while a proposal is made (`weighing`), so the
tokens marked are held back then, and only then: a marked token can still be shown and walked from. A new question
clears the marks.

**The things of a kind.** A fifth area of the store's sort, `kin`. A kind told for the first time recruits an
assembly there; each thing told to be one of the kind is written under it (`current <~ kin when write_kind`), while
the kind's other things are kept from answering (`scaled by filing`). Asked for the things of the kind in view
(`listing`), the kind's assembly lights them all, the store's own competition on `current` keeps one, and the mark
decides which are out of it.

**What was tried first and why it was left** (tuning seeds 0 to 7, three things a kind). The things of a kind were
first reached by the store's own links ("A is a K" written as a fact, asked backwards by `has`). The mark on the token
moved the proposal once, rarely twice: a kind's facts have the same two inputs on `link_back` (the kind shown, the
inverse relation), so their link assemblies share cells (30 to 58 of some 110 at the write, sometimes the held core),
and the store's link area brings back the same fact. Marking the fact's cells too gave 10 kinds of 16 with their three
things named in turn; where two facts shared a core, marking one took the other. Stronger exclusion of the cells
already used (four settings) broke the store (0.00 to 0.19). So one-to-many is not what the link areas hold: they
hold one fact for two inputs. As a prediction of the store: a relation that leads from one token to several is
recalled as one of them, the same each time.

**Two faults found on the way** (both by reading cells, `proto.lif.decode.record`).
- The no was written on cells of the kind's other things, which fire a little while the kind is lit: the kind's
  assembly is cleared before the world answers.
- The kind's assembly stayed lit while the next thing was met, so the thing in `current` at that moment (one of the
  kind) was tied to the new thing's token in `shown`: named as the new one ever after, and marked in its place. The
  kinds' area is cleared when a thing is met. With this, 16 kinds of 16.

## The bench (step 1)

Two kinds, `MEMBERS` things each (3), met in a drawn order, each told to be one of its kind. Then for each kind: a new
question; `MEMBERS` + 1 times, one of the kind is asked for, read, and refuted; then a new question and one more ask.

| measure | what it counts |
|---|---|
| `one` | proposals that name a thing of the kind asked (of the first `MEMBERS`) |
| `fresh` | ... and one not proposed before in the question |
| `covered` | kinds whose things were all proposed, each once, in `MEMBERS` proposals |
| `at_a_loss` | every thing refuted: nothing is named |
| `in_order` | of two proposals in a row, the first was told first (described, no bar) |
| `again` | after a new question, a thing of the kind is named |

Conditions: `marked`; `no mark` (the mark's synapses weigh nothing: the lesion of what the experiment adds);
`by chance` (S03's lesion of the store).

## Predictions and bars (written 2026-12-29, after the development on seeds 0 to 7, before seeds 8 to 19)

On seeds 0 to 7 (GPU), three things a kind: `marked` covers 16 kinds of 16, `fresh` 1.00, at a loss 16 of 16, again
0.94 to 1.00; `no mark` covers 0 of 16 (`fresh` 0.40: the same thing comes back); `by chance` `one` 0.17. With 2, 4
and 5 things a kind: 16, 15 and 11 kinds of 16.

Bars on the twelve tuning seeds not seen (8 to 19; 24 kinds), then unchanged on twelve report seeds not read:

1. `marked`, three things a kind: at least 21 kinds of 24 covered; `fresh` at least 0.90; at a loss at least 21 of 24;
   `again` at least 0.85.
2. `no mark`: at most 3 kinds of 24 covered, and `fresh` under 0.55 (the mark is what moves the proposal).
3. `by chance`: `one` under 0.30.

Predictions, no bar:
- **Capacity.** Kinds covered fall with the number of things of a kind: all at 2, fewer at 5 than at 3 (seeds 0 to 7:
  16, 16, 15, 11 of 16 at 2, 3, 4, 5). What goes wrong at 5 is expected to be a thing that does not come (the
  competition among what is left is slower with more marked) and a token outside the kind named when few are left.
- **Order.** Things are proposed more often than not in the order they were told (`in_order` over 0.5; 0.81 on seeds
  0 to 7): the first told is written while the kind's assembly is being recruited, by more cells.
- **How it fails.** A refused thing never comes back within a question (no repeat on seeds 0 to 7), and the network
  is at a loss by silence: no token named, rather than a wrong one.

## Tuning seeds 8 to 19 (2026-12-29, GPU; `results/s10_tune20.txt`, `results/s10_tune20b.txt`)

Twelve seeds no setting was chosen on, two kinds a seed, three things a kind. Means over seeds, ± standard error.

| condition | `one` | `fresh` | kinds covered | at a loss | `in_order` | `again` |
|---|---:|---:|---:|---:|---:|---:|
| `marked` | 0.99 ± 0.01 | 0.99 ± 0.01 | 23 of 24 (0.96 ± 0.04) | 24 of 24 | 0.81 ± 0.06 | 0.96 ± 0.04 |
| `no mark` | 0.96 ± 0.04 | 0.36 ± 0.03 | 0 of 24 | 0 of 24 | 0.04 ± 0.03 | 0.96 ± 0.04 |
| `by chance` | 0.14 ± 0.03 | 0.14 ± 0.03 | 0 of 24 | (24 of 24) | | 0.38 ± 0.07 |

- **Bar 1 passed** (21 kinds, `fresh` 0.90, at a loss 21, `again` 0.85), **bar 2 passed** (0 kinds, `fresh` 0.36),
  **bar 3 passed** (0.14). `by chance` is at a loss because its first proposal already names nothing or little.
- **What the lesion leaves**: without the mark the kind's things are still found (`one` 0.96) and the first proposal
  is the same; what is lost is only the move to the next (the same thing proposed three and four times).
- These are tuning seeds: a report on seeds not read is owed before any of it is shown as a result.

**Capacity** (`marked`, kinds covered; seeds 0 to 19, of which 0 to 7 were seen during the development):

| things of a kind | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|
| kinds covered | 40 of 40 | 39 of 40 | 37 of 40 | 30 of 40 |
| `in_order`, seeds 8 to 19 | 0.95 ± 0.03 (0 to 19) | 0.81 ± 0.06 | 0.67 ± 0.04, 0.72 ± 0.06 | 0.61 ± 0.08, 0.65 ± 0.05 |

(4 and 5 things were run in two batches of six seeds, for the machine's memory: one mean a batch.) As predicted,
fewer kinds are covered with five things than with three, and at 5 the faults seen on seeds 0 to 7 are a thing that
does not come and a token outside the kind named when one or two are left (the kind's own token, or a thing of the
other kind). The order of telling is kept more often than not, less with more things. A refused thing came back in no
question read.

**Innate share** (`python -m proto.lif.lang innate`): 21.9 % of the bench's 5.8 million synapses are given (78.1 %
start at zero and are written: 4.45 million bound, 80,000 balanced). The mark itself is 100 cells and two lines for
any number of tokens, where the wired agent has a latch and its lines for each token; the wired counterpart is not
counted yet (it has no bench of its own to compare with).

## Report, seeds 192 to 203 (2026-12-29, GPU; `results/s10_report.txt`)

Twelve seeds never read, the bars as written, one run. Means over seeds, ± standard error.

| condition | `one` | `fresh` | kinds covered | at a loss | `in_order` | `again` |
|---|---:|---:|---:|---:|---:|---:|
| `marked` | 1.00 ± 0.00 | 1.00 ± 0.00 | 24 of 24 | 24 of 24 | 0.92 ± 0.04 | 1.00 ± 0.00 |
| `no mark` | 1.00 ± 0.00 | 0.40 ± 0.02 | 0 of 24 | 0 of 24 | 0.10 ± 0.04 | 1.00 ± 0.00 |
| `by chance` | 0.06 ± 0.02 | 0.06 ± 0.02 | 0 of 24 | (24 of 24) | | 0.21 ± 0.07 |

The three bars are passed. Capacity on the same seeds (`marked`, two batches of six seeds): kinds covered 23, 24, 23
and 17 of 24 at 2, 3, 4 and 5 things a kind; `in_order` 0.92 ± 0.08 and 0.83 ± 0.17 at 2, 0.61 ± 0.07 and
0.78 ± 0.04 at 4, 0.68 ± 0.09 and 0.81 ± 0.05 at 5. The predictions hold but one: fewer kinds at five things than at
three, the order of telling kept more often than not, at a loss by silence (every batch 1.00); "all at 2" does not
(one kind of 24 missed at two things, not traced).

## Step 2: a fact found by trying (`2_by_trying`, 2026-12-29)

Decided by the coordinator on 2026-12-29 as the next step (the mark in the errand); this is its first half, on a bench
the protocol paces, before S09's errand carries it.

**The question.** Nobody tells which key opens a store. Can the network find it by proposing keys, with the mark
keeping it from the ones the world refused, write what it found as a fact of its store, and know it afterwards
without a try?

**The bench.** Step 1's circuit unchanged. `MEMBERS` keys (3) of one kind, two stores, each opened by one key the
world draws. The stores are first asked for their key (`before`: nothing should be named). Then for each store, after
a new question: a key is proposed; the protocol hears the token named (`wait until`), and answers as the world: a no
(the mark is written), or the store seen opened by the key, which is written as S03 writes a fact (`opened by`). At
most `MEMBERS` + 1 proposals. At the end each store is asked for its key (`known`).

| measure | what it counts |
|---|---|
| `before` | asked before any try, the store names no key |
| `found` | stores whose key was found |
| `tries` | proposals to the key, the stores where it was found |
| `repeats` | proposals of a key already refused for this store, a store |
| `known` | asked later, the store names its key at once |

**Predictions and bars (written after the development on tuning seeds 0 to 7, before seeds 8 to 19).** Seeds 0 to 7:
`marked` found 16 stores of 16, tries 2.06 ± 0.26, repeats 0, known 1.00, before 1.00; `no mark` found 0.38 ± 0.16,
repeats 1.81 ± 0.48; `by chance` known 0.00.

1. `marked`: at least 21 stores of 24 found; repeats at most 0.10 a store; `known` at least 0.85; `before` at least
   0.90.
2. `no mark`: found at most 0.60 (the first proposal is right one time in three; after a no the same key comes back).
3. `by chance`: `known` at most 0.20.

Predictions, no bar: with the mark the tries to the key are those of a search without repeats, (keys + 1) / 2 on
average: 2 with three keys, 3 with five; a store's key, once found, costs no try; without the mark the tries that
fail are repeats.

**Tuning seeds 8 to 19** (`results/s10b_tune20.txt`), then **report, seeds 204 to 215** (`results/s10b_report.txt`),
the bars as written, one run each. Two stores a seed; means over seeds, ± standard error.

| seeds | condition | `before` | `found` | `tries` | `repeats` | `known` |
|---|---|---:|---:|---:|---:|---:|
| 8 to 19 | `marked` | 1.00 ± 0.00 | 24 of 24 | 2.17 ± 0.13 | 0.00 ± 0.00 | 1.00 ± 0.00 |
| | `no mark` | 1.00 ± 0.00 | 0.33 ± 0.11 | 1.50 ± 0.26 | 2.08 ± 0.30 | 0.33 ± 0.11 |
| | `by chance` | 0.00 ± 0.00 | 0.29 ± 0.10 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.08 ± 0.06 |
| 204 to 215 | `marked` | 1.00 ± 0.00 | 24 of 24 | 1.79 ± 0.19 | 0.00 ± 0.00 | 1.00 ± 0.00 |
| | `no mark` | 1.00 ± 0.00 | 0.46 ± 0.11 | 1.00 ± 0.00 | 1.58 ± 0.33 | 0.46 ± 0.11 |
| | `by chance` | 0.00 ± 0.00 | 0.38 ± 0.11 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.17 ± 0.07 |

- **The three bars are passed on both sets.** With the mark every store's key is found, no key is proposed twice,
  and every store names its key afterwards with no try.
- **What the lesion leaves**: without the mark a key is found only when the first proposed is the right one (0.33 and
  0.46, one in three expected), and the other tries are the same key again (1.6 to 2.1 repeats a store). With the
  store lesioned a store names something before any try, the first proposal is right as often as by luck, and the
  key is not known after (0.08, 0.17).
- **Time, as predicted**: the tries are those of a search without repeats, (keys + 1) / 2: 2.17 ± 0.13 and
  1.79 ± 0.19 with three keys (2 expected); with five keys 2.75 ± 0.54 and 2.92 ± 0.40 (seeds 8 to 19, two batches
  of six), 3.17 ± 0.53 and 3.08 ± 0.54 (seeds 204 to 215), 3 expected, all stores found; a key once found costs no
  try (`known` 1.00; 0.92 ± 0.08 in one batch of five keys).
- The same circuit as step 1: nothing was changed or tuned for this step.

## Not yet

The mark in the errand (S09's agent, where the network paces the proposals and hears the world itself), the other marks (doubt that lasts across questions, what was looked at), the
innate share against the wired agent's `ruled_out`, a report, Brian2.
