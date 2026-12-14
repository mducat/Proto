# Experiment L72: a conclusion stored (`experiments/lif/10_questions/l72_stored_conclusion/`)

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

## The decoding of the token reached, by a count

lib/map decodes the address read from a store by giving each identity 10 for each of its units and taking 2 back
for each unit outside it. Every link a token holds then lowers every read of it: three links read back, and with a
fourth the token is silent (below, `vetoed`). Here no unit outside counts, and a floor stands against the sum, so
that four of an identity's five units pass it whatever else the store holds (`reached_in floor`, three lines of
values). The floor was searched on the twelve search seeds (20 to 320, `results/tuning/l72_stored_conclusion.jsonl`:
under 60 a relation a token lacks reads a token and the climbs are lost; over 120 true links are; 100 kept) and
confirmed once on the eight validation seeds (the name on a token of four links 0.00 to 1.00, its old fact 0.12 to
1.00; the other cases within their errors). It is in this experiment only, not in the library.

## Results (40 report seeds, GPU, `results/l72_stored_conclusion_gpu.txt`; mean ± standard error over seeds)

| condition | links held | before | derive | after | kept |
|---|---|---|---|---|---|
| stored | 1 | 0.00 ± 0.00 | 0.78 ± 0.07 | 0.75 ± 0.07 | 0.62 ± 0.08 |
| stored | 2 | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.82 ± 0.06 | 0.93 ± 0.04 |
| stored | 3 | 0.00 ± 0.00 | 0.82 ± 0.06 | 0.85 ± 0.06 | 0.88 ± 0.05 |
| no store | 1 | 0.00 ± 0.00 | 0.78 ± 0.07 | 0.00 ± 0.00 | 0.90 ± 0.05 |
| no store | 2 | 0.00 ± 0.00 | 0.80 ± 0.06 | 0.00 ± 0.00 | 0.90 ± 0.05 |
| no store | 3 | 0.00 ± 0.00 | 0.90 ± 0.05 | 0.00 ± 0.00 | 0.93 ± 0.04 |
| vetoed | 1 | 0.00 ± 0.00 | 0.88 ± 0.05 | 0.85 ± 0.06 | 0.93 ± 0.04 |
| vetoed | 2 | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.85 ± 0.06 | 0.90 ± 0.05 |
| vetoed | 3 | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.33 ± 0.07 | 0.35 ± 0.08 |

- The name asked alone gives the answer about as often as the question did (0.75, 0.82, 0.85 against 0.78, 0.85,
  0.82), and never before the question or without the writing.
- **Three links a token is no longer the limit.** On a token that held three links, the fourth is read back 0.85
  and the fact held before 0.88; with lib/map's decoding 0.33 and 0.35.
- **The count costs the climbs.** door 2's questions rest on a relation asked reaching nothing, so that the search
  goes up: the question is followed 0.78 against 0.88, and after the writing its inherited fact is read 0.62
  against 0.93 (0.90 with nothing written: with two links in its store a relation door 2 lacks reads a token more
  often). A count reads more of what is not there than a veto; one floor does not give both.

The report seeds were run twice: with lib/map's decoding (the first table of this file's history, now the `vetoed`
lines, which the second run gave again number for number), then with the count, after its search and its
confirmation on other seeds. Not checked on Brian2.

### A prediction: a question answered once is answered faster the next time, whatever its length

Time from the start of the loop to its end (wrong answers included: a loop that ended):

| | the question | its name, after | its name, nothing stored |
|---|---|---|---|
| door 1 (two relations, no climb) | 1683 ± 22 ms | 863 ± 4 ms | 2418 ± 72 ms |
| door 2 (two relations, three climbs) | 3953 ± 39 ms | 1182 ± 104 ms | 2451 ± 31 ms |

After one answer the time no longer depends on the length of the chain: one step, 0.86 s when it is read at once.
Without the store the name costs more than the question (the search climbs to the top and finds nothing).

### A prediction: how many facts one entity holds, and how the limit fails

With lib/map's decoding a token holds three links, and a fourth makes all of them unreadable: the loss is of the
token, not of the new link (traced on a tuning seed: the store is written whole, twenty units, and no read of it
decodes). The veto's weight alone does not move the limit without losing the climbs (search seeds, weight 2 as
written, 1.5, 1.0: the name on four links 0.33, 0.92, 0.83; the question with climbs 1.00, 0.58, 0.08). With the
count a fourth link costs nothing here, and the cost moves to what is absent: a relation an entity lacks is read as
a link more often the more links it holds. Either way the circuit predicts that an entity loaded with facts is
where errors come from, sharply and on everything it holds under a veto, by false answers to what it does not hold
under a count. Where the count's own limit is (five links, six) was not measured.

## Limits

- One instance at a time: the conclusion is stored for the individual asked, not as a rule for its type. A rule
  proper (a relation defined once as a program of two, then applied to any individual) is the next step.
- The name is told by the protocol, and is a single spare relation: two conclusions on one token under one name
  would superpose (one-to-many, L76).
- A wrong answer is stored like a right one; nothing checks a conclusion.
- No link back is written (the answer's token does not point to the home token).
- The writing lasts until the protocol clears the question (500 ms after the loop's end).
- About one question in six is lost before any storing (more than L70 and L71 on the questions with climbs: the
  count), not traced.
