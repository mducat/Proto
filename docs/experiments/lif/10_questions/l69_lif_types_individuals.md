# Experiment L69: types and individuals (`experiments/lif/10_questions/l69_types_individuals/`)

Designed in `docs/design/types_and_individuals.md`; positioning in `docs/positioning.md`. A fact stored once on a
type is read for an individual that does not hold it; an individual's own fact wins; an individual shown once during
the test inherits at once; and the climb from individual to type is decided by the network, not named by the
protocol. Built on `lib/map_plan_shared` (L68's links, the binding shared), with no map: 223k neurons.

## The world

Nine tokens, each shown as an object of its own: three keys (A, B, C), two doors (1, 2), the types KEY, DOOR and
THING, and a box. Eight relations (L68's keys): `opens` / `opened by`, `at` / `holds`, `is a` (its link back, from a
type to its individuals, is not written: a type would hold several targets under one relation), two unused.

Written by lib/map's showing only, 17 showings: a key opens a door (KEY to DOOR); things are kept in the box (THING
to the box); KEY and DOOR are THINGs; key A is a KEY and opens door 1; door 1 is a DOOR; key B is a KEY; door 2 is a
DOOR. Key C is shown after the first seven questions, with `is a` KEY and nothing else.

## How the network climbs

Nothing was added to the circuit for it. A question gives an individual's object (its token is found by content) and
allows two relations: the one asked and `is a`. The walk's search (lib/tour_walk, L65) asks the allowed relations in
a fixed order of priority, and `is a` is the last: the relation asked is tried on the current token; if it reaches
a token, that is the answer; if its timer runs out, the relation is marked tried and `is a` is asked; the type
reached becomes the current token, where every relation is to try again. So an individual's own link wins because it
is asked first, a type's link is read when the individual has none, and a second level is climbed the same way. The
protocol turns the two relations on, waits for the relation asked to be taken or for the loop to give up, and reads
the answer. It does not know how many levels there are.

One line was added for a defect the map never showed (`tried[r] until moved`): the relation asked is always given up
before a climb, and its mark, cleared by the copy alone, lit again once the copy ended, so the relation was not asked
on the type (inherited 0.75 on six tuning seeds, 0.92 after).

## Questions

`own`: key A opens door 1; door 1 is opened by key A (no climb). `inherited`: key B opens a DOOR; door 2 is opened by
a KEY (one climb). `second`: where key B is kept, where door 1 is kept: the box (two climbs, the fact on THING).
`none`: what key A holds (no level holds it: three tokens tried, the loop gives up). `new`: what key C opens, a
DOOR, asked right after its single showing.

Conditions: `inherit`; `no climb` (`is a` not allowed: the lesion of the climb); `one key` (one permutation for every
relation).

## Results (40 report seeds, GPU, `results/l69_types_individuals_gpu.txt`; mean ± standard error over seeds)

| condition | own | inherited | second | none | new | wrong |
|---|---|---|---|---|---|---|
| inherit | 1.00 ± 0.00 | 0.91 ± 0.04 | 0.90 ± 0.04 | 0.80 ± 0.06 | 0.90 ± 0.05 | 0.03 ± 0.01 |
| no climb | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.95 ± 0.03 | 0.00 ± 0.00 | 0.02 ± 0.01 |
| one key | 0.40 ± 0.05 | 0.00 ± 0.00 | 0.05 ± 0.02 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.82 ± 0.02 |

- An individual's own fact is always read, with or without the climb allowed: the type's fact never replaces it.
- A fact on the type is read for an individual at 0.91, on the type's type at 0.90; without the climb, never.
- An individual shown once, during the test, answers from its type at 0.90.
- A question no level answers ends as none at 0.80 with the climb (0.95 without): three tokens to try in vain
  instead of one, and each is a chance to read a link that is not there.

### A prediction: the time to answer grows with the levels climbed

Time from the start of the loop to the relation taken, `inherit`, correct answers:

| climbs | 0 | 1 | 2 |
|---|---|---|---|
| ms | 396 ± 2 | 1503 ± 26 | 2638 ± 66 |

About 1.1 s per level, close to linear: each level costs the relation's timer (it must be given up), the `is a` step
and the copy of the type as the current token. The sign and the linearity are those of Collins and Quillian's
sentence verification times (1969), where a property stored higher in a hierarchy takes longer to verify; the size
is not (theirs is about 75 ms a level): the circuit's steps are slow (a timer of 250 ms, a copy of 300), and nothing
was tuned for speed. A second prediction of the mechanism, not measured against data: an exception costs nothing
(the individual's own link is read as fast as any own fact), and "no" answers are the slowest and the least sure.

Tuning seeds made it run (six, one fix); no value was searched; the report seeds were run once, in full. Not checked
on Brian2.

## Limits

- The first relation and the permission to climb come from the protocol; a question of several relations with a climb
  inside it was not asked.
- The priority between the relation and `is a` is the order of their indices, fixed in the circuit.
- A type holds no link to its individuals (one-to-many); "which keys are there" cannot be asked.
- Nine tokens, held in activity; the individuals do not look alike here (L68.1 has look-alikes, and no types): a key
  that looks like another cannot yet be linked to its type after its own facts, since it is not found again by its
  content.
- A program does all this exactly (`docs/positioning.md`); what the circuit adds is the cost of each step.
