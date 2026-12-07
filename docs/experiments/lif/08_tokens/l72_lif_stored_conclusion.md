# Experiment L72: a conclusion stored (`experiments/lif/08_tokens/l72_stored_conclusion/`)

Until here a question left nothing behind: asked twice, it was walked twice. Here the answer a question reaches is
kept: the token the question started from stores a link to the token it ended on, under a name told with the
question, by the same writing the map's links use. The name asked afterwards is one step. A chain of relations
followed once has become a fact (the roadmap's "a rule applied and its conclusion stored", on one instance at a
time). Built on L71's circuit and world; 314k neurons.

## The circuit, added to L71's

- **The name** (`name[r]`, held in `named`): a relation no fact uses (`new`: the key of `instances`, which a type
  never stores), told before the question.
- **Home**: the token the question started from, marked at `start`.
- **Concluded**: the loop has ended (`dead`) with every slot emptied, so the current token is an answer. A loop that
  ends on a step it could not take concludes nothing.
- **The writing.** Once concluded, the identity of the current token, permuted by the name's key, is put on a bus,
  and the home token writes it into its link store, as a link shown is written. It lasts until the next question
  is cleared (500 ms here).

Twelve lines. One defect found on the tuning seeds: written first with gates (a held source, an opener), the name
leaked onto the bus all along the walk and the end of the loop opened every token's writing; ten tokens wrote, and
the old links were lost (a fact asked again 0.50). The conditions are now vetoes (`home & !busy`, `named & !busy`),
and the one gate left, on the bus, has a strong hold.

## Questions

For each of three starting objects, in this order, by the number of links their token held before:

| links held | object | the question, told with the name | answer |
|---|---|---|---|
| 1 | door 2 | opened by, at (a climb, then two: a door is opened by a key, things are kept in the room) | the room |
| 2 | door 1 | opened by, belongs to | the person |
| 3 | key A | belongs to, at | the house |

`before`: the name asked alone, before the question (the rate of reading the answer; nothing is there to find).
`derive`: the question with the name. `after`: the name asked alone, one step. `kept`: a fact the token held or
inherited before, asked again (door 2 opened by: a KEY, by a climb; door 1 opened by: key A; key A opens: door 1).

Conditions: `stored`; `no store` (nothing is written at the end of a question: the lesion of what L72 adds). Extra,
not run: `one key`.

## Results (40 report seeds, GPU, `results/l72_stored_conclusion_gpu.txt`; mean ± standard error over seeds)

| condition | links held | before | derive | after | kept |
|---|---|---|---|---|---|
| stored | 1 | 0.00 ± 0.00 | 0.88 ± 0.05 | 0.85 ± 0.06 | 0.93 ± 0.04 |
| stored | 2 | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.85 ± 0.06 | 0.90 ± 0.05 |
| stored | 3 | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.33 ± 0.07 | 0.35 ± 0.08 |
| no store | 1 | 0.00 ± 0.00 | 0.88 ± 0.05 | 0.00 ± 0.00 | 0.93 ± 0.04 |
| no store | 2 | 0.00 ± 0.00 | 0.88 ± 0.05 | 0.00 ± 0.00 | 0.97 ± 0.02 |
| no store | 3 | 0.00 ± 0.00 | 0.90 ± 0.05 | 0.00 ± 0.00 | 0.95 ± 0.03 |

- On a token that held one or two links, the name asked alone gives the answer as often as the question did (0.85
  against 0.88 and 0.85), and never before the question or without the writing. What the token held before is
  still read (0.93 and 0.90, against 0.93 and 0.97 without the writing).
- The report seeds were run once. Not checked on Brian2. No value searched.

### A prediction: a question answered once is answered faster the next time, whatever its length

Time from the start of the loop to its end (wrong answers included: a loop that ended):

| | the question | its name, after | its name, nothing stored |
|---|---|---|---|
| door 1 (two relations, no climb) | 1619 ± 20 ms | 964 ± 67 ms | 2478 ± 36 ms |
| door 2 (two relations, three climbs) | 3788 ± 73 ms | 924 ± 55 ms | 2311 ± 77 ms |

After one answer the time no longer depends on the length of the chain: about 0.95 s, one step. Without the store
the name costs more than the question (the search climbs to the top and finds nothing).

### A prediction: a token holds three links; a fourth makes all of them unreadable

The same writing on a token that already held three links (key A: `is a`, belongs to, opens) is read back 0.33 of
the time, and the fact it held before 0.35 (0.95 without the writing). The loss is not of the new link alone: it is
of the token. Traced on a tuning seed: the store is written whole (its five units, twenty with the others), but the
read of twenty units through any key no longer decodes to an identity (`reached` stays silent for the new relation
and for `opens`), since the decoding's veto counts the units outside the identity it reads, and fifteen are too
many. Three links a token is what lib/map was tuned to read back (L67). So the circuit predicts a sharp limit on
the facts one entity holds, with catastrophic and not graded loss past it, and that a conclusion stored on a
loaded entity costs it what it knew. The limit trades against reading nothing where no link is. The veto's weight (`MAP_VETO`, 2 as written) tried on
the twelve search seeds (`python -m proto.lif.lang tune`, kept in `results/tuning/l72_stored_conclusion.jsonl`):

| veto | name after, 3 links held | old fact, 3 links held | question with climbs (door 2) | its old fact |
|---|---|---|---|---|
| 2 (as written) | 0.33 ± 0.14 | 0.17 ± 0.11 | 1.00 ± 0.00 | 0.92 ± 0.08 |
| 1.5 | 0.92 ± 0.08 | 0.92 ± 0.08 | 0.58 ± 0.15 | 0.25 ± 0.13 |
| 1.0 | 0.83 ± 0.11 | 0.92 ± 0.08 | 0.08 ± 0.08 | 0.33 ± 0.14 |

A weaker veto reads four links, and then reads a link where a token has none: the climbs, which rest on a relation
asked reaching nothing, are lost. No value does both, so the value as written is kept. Raising the limit (a
decoding whose veto follows the number of units read, a second store a token) is a design question, with L76's
one-to-many relations.

## Limits

- One instance at a time: the conclusion is stored for the individual asked, not as a rule for its type. A rule
  proper (a relation defined once as a program of two, then applied to any individual) is the next step.
- The name is told by the protocol, and is a single spare relation: two conclusions on one token under one name
  would superpose (one-to-many, L76).
- A wrong answer is stored like a right one; nothing checks a conclusion.
- No link back is written (the answer's token does not point to the home token).
- The writing lasts until the protocol clears the question (500 ms after the loop's end).
- About one question in eight is lost before any storing (as L70 and L71), not traced.
