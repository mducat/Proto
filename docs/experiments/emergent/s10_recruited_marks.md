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

## Step 3: the trial at the network's own pace (`3_own_pace`, 2026-12-29)

**The question.** In step 2 the protocol paced every step: it asked the store, called the kind, emptied the areas,
told the mark when to listen and wrote the fact. Does the same circuit find a fact by trying when the network paces all
of it and the world only answers? Here the protocol is the world: it puts the network before a store (`wants`, the
store's look), tries the key named when the network says one stands (`stands`, `offered`), then opens (`opened`, the
key seen in the lock) or says no (`refuted`). Nothing else.

**What was added.** Three clocks of beats (S09's `ring`), each started by a state and stopped by another:
`ask` (a want opens it: the store emptied, the store's look let in, `opened by` named, the token left read),
`attempt` (started when the store was asked and nothing opened, and again after each no: the kind called, its things
asked for, the marks heard, one thing left standing) and `note` (started when a key proposed has opened: the store, then
the key in the lock, the relation and a new link written). What the protocol drove in step 2 the clocks drive through
relays (S09's way for a need): the looks, the kind (a line of its own here, known by no look), the relations, the
links' `new` and `write` signals, `listing`, `weighing`. The mark, the kind's area and the store are step 2's.
The language took one change: `use ... without x` takes one input out of a declaration of several (`input a, b, x`)
and leaves the others, where it refused before (no circuit written used it; a test).

**A fault found on the way, and its law.** With a single fact written (`store A opened by key a`), another store asked
for its key named `a`: probed by hand, the relation alone lit the link, with nothing where the network stands. On step
2's circuit the same probe lights nothing. The relations went by relays of 20 neurons at twice the weight (S09's way),
where the inputs they stand for had 40: a relay fires at some 150 Hz where the input fired at 120, and S03's floor
under a link no longer held one input down. S09 has the same relays and does not show it: there every thing asked has a
fact, and the facts of a relation compete. A first repair (floor 4.0, token's weight 1.8) was what the bars below were
first run with; the repair kept gives the relations' relays the 40 neurons and the weights of S03, at S03's floor. The
prediction it leaves: a store with few facts gives a relation's only fact to things that have none as soon as one input
alone passes the floor, and the margin is narrow.
**Predictions and bars (written after the development on seeds 0 to 7, before seeds 8 to 19).**
1. *Found at its own pace.* `marked` finds the key for at least 0.9 of the stores, with `repeats` at most 0.1 a store.
2. *The mark does it.* `no mark` finds fewer, by more than 2 standard errors of the difference.
3. *Known after.* Wanted open again, the store names its key at once for at least 0.85 of the stores (`known`), and
   before any fact a store names nothing for at least 0.9 (`before`).
4. *Time is the number of tries.* A store takes a time that grows with the keys tried, each try a turn of the second
   clock (about 3.3 s); wanted open again it takes one question (about 3.2 s), not a search. Stated as a prediction of
   the circuit: the time to a fact found is linear in the tries, and a fact known costs one question whatever the
   number of keys.
The bars fail if any of 1 to 3 fails. A failure stays in this file.

Seeds 0 to 7 (GPU, three keys, two stores, development):

| condition | before | found | tries | repeats | known | seconds | seconds, known |
|---|---:|---:|---:|---:|---:|---:|---:|
| marked | 1.00 | 1.00 | 1.94 ± 0.20 | 0.00 | 0.94 ± 0.06 | 13.2 ± 0.7 | 3.4 ± 0.3 |
| no mark | 1.00 | 0.31 ± 0.13 | | 1.81 ± 0.39 | 0.31 ± 0.13 | 15.9 ± 1.0 | 12.0 ± 1.6 |
| by chance | 0.00 | 0.25 ± 0.13 | | 0.50 ± 0.19 | 0.31 ± 0.13 | 9.5 ± 0.5 | 7.7 ± 1.0 |
**Seeds 8 to 19, first run (`results/s10c_tune20.txt`): bar 3 missed.** `marked`: found 0.92 ± 0.06 (22 stores of 24),
repeats 0, before 0.96 ± 0.04, known 0.83 ± 0.07 (bar: 0.85); `no mark` found 0.33 ± 0.11. The losses read one by one:
a store's key not found twice because the state `asked` did not hold (it was set from a beat that the state itself
cuts short; the states that end a clock are now set from a signal that outlasts its beat, and the world's no lasts
400 ms instead of 200, so that the states it clears run down), and twice the other store's key named (the fault above,
of which the first repair left a part). With the repair kept, the same seeds (`results/s10c_tune20b.txt`, seen by then,
so indicative): found 0.96 ± 0.04, repeats 0, before 1.00, known 0.96 ± 0.04; `no mark` found 0.25 ± 0.10; `by chance`
found 0.29 ± 0.10 with nothing right before (0.00); five keys found 0.75 ± 0.17 and 0.83 ± 0.11 (six seeds each).

**Report, seeds 220 to 231 (never read; GPU, `results/s10c_report.txt`): bars 1 and 3 missed.**

| condition | before | found | tries | repeats | known | seconds | seconds, known |
|---|---:|---:|---:|---:|---:|---:|---:|
| marked | 1.00 | 0.83 ± 0.09 (20 of 24) | 1.77 ± 0.23 | 0.00 | 0.83 ± 0.09 | 12.9 ± 0.7 | 5.0 ± 1.0 |
| no mark | 1.00 | 0.54 ± 0.11 (13 of 24) | 1.67 ± 0.37 | 1.54 ± 0.30 | 0.50 ± 0.11 | 14.8 ± 0.9 | 10.1 ± 1.6 |
| by chance | 0.00 | 0.46 ± 0.11 | 1.00 | 0.00 | 0.46 ± 0.11 | 8.0 ± 0.3 | 5.3 ± 0.4 |
| marked, five keys (220 to 225) | 1.00 | 1.00 | 2.75 ± 0.25 | 0.00 | 1.00 | 16.0 ± 0.9 | 3.2 ± 0.0 |
| marked, five keys (226 to 231) | 1.00 | 0.83 ± 0.11 | 2.75 ± 0.36 | 0.00 | 0.83 ± 0.11 | 17.3 ± 0.5 | 6.2 ± 1.9 |

- Bar 1 (found at least 0.9): **missed**, 20 stores of 24. No key was proposed twice (repeats 0 over the 24 stores).
- Bar 2 (the mark does it): passed narrowly, 0.83 against 0.54, 2.1 standard errors of the difference. Without the
  mark a refused key comes back 1.5 times a store.
- Bar 3: `before` 1.00 passed; `known` 0.83 **missed** (bar 0.85). Every store whose key was found names it at once
  when wanted open again (20 of 20, none tried another key); the four misses are the four stores whose key was not
  found.
- The four stores not found (seeds 221 twice, 224, 225) behave alike: two keys proposed and refused, then nothing
  proposed, on both passes, and the key never proposed is the right one; three times of four it is the first key met,
  the one filed when the kind's own assembly is recruited. Read from the times and the counts, not from the cells: the
  key is not among the things its kind lights (step 1's `covered`, 23 or 24 of 24 there, where the kind was a look and
  not a line through a relay). Seed 12 of the tuning seeds shows the same on its timeline. Not repaired: the report
  seeds are read.
- Prediction 4, the time a store takes (the 20 stores found): 9.78 ± 0.01 s at one try (9 stores), 13.33 ± 0.02 s at
  two (6), 16.96 ± 0.04 s at three (5): 6.2 s plus 3.6 s a try, with no spread to speak of (the clocks are the
  network's). Wanted open again, a store whose key is known takes 3.17 ± 0.01 s (20 stores), whatever the tries it had
  taken to find: one question, no search.

**The loss repaired, and a second report (seeds 232 to 243, never read; `results/s10c_report2.txt`).** The cause was
in the showing, not in the circuit: when a key is filed under a kind that exists, the signal that asks for the kind's
things (`told_listing`) goes by a relay here and came 150 ms late, so that the kind's assembly was barely lit while the
key was written under it; the keys filed so could push out the first one. The protocol now starts that signal 150 ms
earlier, as it does for every other signal that goes by a relay. On the 20 tuning seeds: found 40 stores of 40, known
40 of 40, none proposed twice; five keys 12 of 12 (seeds 0 to 5). The same bars, on 12 new seeds:

| condition | before | found | tries | repeats | known | seconds | seconds, known |
|---|---:|---:|---:|---:|---:|---:|---:|
| marked | 1.00 | 0.96 ± 0.04 (23 of 24) | 1.71 ± 0.18 | 0.00 | 0.96 ± 0.04 | 12.5 ± 0.6 | 3.6 ± 0.5 |
| no mark | 1.00 | 0.50 ± 0.11 (12 of 24) | 1.11 ± 0.11 | 1.46 ± 0.32 | 0.50 ± 0.11 | 14.0 ± 0.9 | 10.5 ± 1.6 |
| by chance | 0.00 | 0.46 ± 0.11 | 1.00 | 0.00 | 0.46 ± 0.11 | 8.0 ± 0.2 | 5.3 ± 0.5 |
| marked, five keys (232 to 237) | 1.00 | 1.00 | 2.67 ± 0.54 | 0.00 | 1.00 | 15.7 ± 1.9 | 3.2 ± 0.0 |
| marked, five keys (238 to 243) | 1.00 | 1.00 | 3.33 ± 0.63 | 0.00 | 1.00 | 18.1 ± 2.3 | 3.2 ± 0.0 |

The three bars pass: found 0.96 with no key proposed twice; the mark's effect 0.46, 3.9 standard errors of the
difference; `before` 1.00 and `known` 0.96 (the one miss is the one store not found, untraced). Five keys: 24 stores of
24. The time a store takes, the 23 found: 9.79 ± 0.01 s at one try (12 stores), 13.35 ± 0.03 at two (5), 16.93 ± 0.02
at three (6): 6.2 s plus 3.6 s a try, as on the first report; a key known, 3.18 ± 0.01 s. Both reports stand: the
first is what the circuit gave with the showing's fault, the second with it repaired.
**Innate share** (`python -m proto.lif.lang innate S10.3:marked`): 6,537,320 synapses, 31.35 % innate (step 2: 21.69 %):
what the three clocks and the relays add is wired. No wired counterpart is counted.

No Brian2 check (owed, with steps 1 and 2).
## Not yet

The trial inside S09's errand (its needs, its body and its learned order of acts around these clocks), the other marks (doubt that lasts across questions, what was looked at), the
innate share against the wired agent's `ruled_out`, Brian2.
