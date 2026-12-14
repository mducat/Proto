# Experiment L71: a question told in order (`experiments/lif/10_questions/l71_told_order/`)

In L70 each relation of a question was told with its place (`place[s]`): the protocol did the ordering. Here only
the relations are told, one after the other, and the network files them: the order of the steps is the order of the
telling. Built on L70's circuit and world, with one token more; 261k neurons.

## The world

L70's (two keys, two doors, the types KEY, DOOR and THING, things kept in a room, key A belonging to a person who is
at a house), and the room belongs to its keeper. Eleven tokens, 21 showings.

## The circuit, added to L70's

- **A word is being told** (`saying`): any relation's input.
- **Full.** A slot that holds a word is marked full (`full`) once the word is over (`told = filled & !saying`), in
  the silence that follows it (300 ms here).
- **The target.** A word goes to the first slot not yet full (a veto from the slots before it that are not full).
  A slot is not full while its word is told, so one word fills one slot; the next word finds the next slot.

Ten lines. Two defects found on the tuning seeds. The mark was first written through a gate (the slot filled as
the source, the silence as the opener): it was written during the word, and the word went on into the next slot;
it is now a veto (`filled & !saying`). And the relation a slot may ask (`due`), taken through a gate opened for the
head slot as in L70, leaked from the slot behind: the second word was asked first (the same two words in the other
order: 0.67 on twelve tuning seeds, 0.92 after); it is now a veto from the slots before that are still filled. L70
has the gate still (its table was not run again).

## Questions

From an individual's object: `one` (key A opens: door 1); `two` (key A belongs to, at: the house); `swapped` (key A
at, belongs to: the keeper; the same two words as `two` in the other order, and the first step climbs twice, a key
is a thing and things are kept in the room); `two up` (key B opens, at; door 1 opened by, at: the room); `three`
(door 1 opened by, belongs to, at: the house).

Conditions: `told`; `one slot` (no slot is marked full, so every word goes to the first slot: the lesion of what L71
adds). Extra, not run: `one key`.

## Results (40 report seeds, GPU, `results/l71_told_order_gpu.txt`; mean ± standard error over seeds)

| condition | one | two | swapped | two up | three |
|---|---|---|---|---|---|
| told | 0.85 ± 0.06 | 0.93 ± 0.04 | 0.85 ± 0.06 | 0.88 ± 0.04 | 0.90 ± 0.05 |
| one slot | 0.97 ± 0.02 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |

- The same two words give two answers by their order alone (0.93 and 0.85), with nothing that says their place.
  With every word in one slot, no question of more than one relation is answered.
- Nothing is lost against L70, where the places were given (two 0.93, three 0.85, a climb in each step 0.82).
- The question of one relation is the lowest of the table (0.85; 0.90 in L70, 1.00 on the twelve tuning seeds, 0.97
  under the lesion on the same seeds): 6 of 40 lost, not traced. A loop that did not end is 9 of the 29 lost.

The report seeds were run once. Not checked on Brian2. No value searched.

### A prediction: the time to answer grows with the number of relations, by a constant step

Time from the start of the loop to its end, questions with no climb:

| relations | 1 | 2 | 3 |
|---|---|---|---|
| ms | 853 ± 6 | 1571 ± 6 | 2321 ± 7 |

About 735 ms a relation after the first, with little spread across seeds. As in L70; the telling adds 500 ms a
word before the loop starts (200 ms of word, 300 ms of silence), which the protocol sets.

## Limits

- A word needs a silence after it (300 ms here; 100 ms, L70's rhythm, wrote the second word into the first slot
  too). The shortest silence that works was not measured.
- Three slots; a fourth word is lost. The same relation twice in a row and a relation followed by its inverse are
  not possible, as in L70.
- One question in eight is lost (29 of 240), a third of them loops that did not end; not traced.
