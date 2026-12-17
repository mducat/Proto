# Experiment L122: relations not named (`experiments/lif/16_relations/l122_relations_unnamed/`)

**State (2026-12-17): run and reported on the 12 report seeds (GPU, `results/l122_relations_unnamed.txt`). With no
relation named, 132 questions of 132 are right, as with the relations named (132 of 132), and each of the five
relations has a way of its own on every seed; with the ways writing no synapse, 12 of 132 (the questions whose answer
is nothing). Not checked against Brian2 as a whole (its new part alone was: the bench below).**
In every experiment from L62 on, the protocol names the relation of each link: the input `relation[r]` beside the
thing shown, `say[r]` for a word of a question, r an index whose key (a permutation of identities, L62) was assigned
in advance. The network binds, stores, chains and infers with relations, but it is given which relation is which.
Here it is given none. The keys are there, anonymous; the world gives only how two things stand to each other, as
sensory evidence that is never twice the same, and the network decides which of its keys a link goes under.

## What the world gives (`circuit.protocol`)

Four things at the corners of a square and two kinds, six tokens. Beside a thing shown, and as each word of a
question, a pattern on `how`:

- **A displacement.** A ring of 24 cells tuned to directions 15 degrees apart; a displacement lights the five cells
  round its direction. The direction is drawn at every showing and every word within 15 degrees of east, north, west
  or south, so two examples of one relation share three to five cells, and examples of two relations one at most.
- **`is a`.** Five other cells (what is noticed between two things with no displacement), one of them missing half
  the time.

Nothing says there are five relations, nor which examples go together. The facts: the square walked round one way
then the other (each side in both directions, eight links), and each thing shown with its kind (four links). The
square's symmetry, the objects and whether a kind is met before the walk are the seed's, so the order in which the
relations are first met, and so the key each gets, differs from seed to seed.

## What is added (`circuit.net`, three parts on `lib/held_question_synaptic`, L80's network)

- **A way** (seven of them, a module): a key with no relation yet. `strange` fires some tens of ms into a pattern
  that no way has answered. The first free way then starts `taking`: it fires, and its synapses from the cells lit
  are written (`<~`, as a kind keeps its traits in L81). From then on those synapses alone fire it when enough of the
  pattern comes back (`knows`, against a floor), and one way at a time answers (`called`, a winner-take-all).
- **The way that answers is the relation.** With a thing in view it drives the library's `relation` (a link is
  written under its key); with none in view it drives `say` (a word of a question goes into a slot).
- Tokens, links in synapses, questions held in slots and followed: unchanged.

Taken out of the library: the links back and the move back (`bound_back`, `came`), which need each relation's
converse known in advance (the table `INV`). The converse of a link is here a fact of its own, seen by walking back.
The climb by `is a` that needs no word (L69) is wired to key 7, which no way takes: `is a` is here a relation like
another, asked by its word.

What the protocol still does: it shows, paces the showings and the words, and starts the question. What the network
does: it decides that a pattern is new or which known one it is, and from that everything the relation's index did.

## Questions and measures

- *one*: one displacement from a thing, each of the four directions once. *kind*: `is a` from a thing.
- *two*: two displacements to the opposite corner, by one side and by the other (the same answer by two ways).
- *mixed*: one or two displacements, then `is a` (the kind of the thing reached).
- *edge*: a displacement that leads nowhere from that thing: no answer.
- Read at every showing and word, the way that answers: *same way* (the share answered by the way that first
  answered their relation), *apart* (each of the five relations has a way of its own), *ways* (how many answered
  something).
- With nothing more asked: patterns 15 to 60 degrees from the first example of one direction toward the next,
  *kept 15* to *kept 60* (still answered by that direction's way), *new 45*.

Controls: **named** (the protocol names the relations as in L80, `how` never on: what the result is stated against);
**not kept** (a way writes no synapse: the lesion of what is added; every pattern is strange each time, the ways
run out and no word reaches a slot). On the `extra` line: **one way** (one way answers every pattern: one key for
every relation, L62's control).

## The part alone, on Brian2 (`experiments/bench/ways_taken`; tuning seeds 0 to 3; run before the experiment)

The three parts above cut out of the circuit (4,400 neurons), patterns shown one after the other: the first example
of each relation, then each relation again at every shift and with every cell missing, then every direction 30, 45
and 60 degrees from its first example.

| synapse written (mV) | first | again | at 30° | at 45° | at 60° | ms first | ms again |
|---|---|---|---|---|---|---|---|
| 16 | 1.00 ± 0.00 | 0.92 ± 0.03 | 0.34 ± 0.06 | 0.00 ± 0.00 | 0.00 ± 0.00 | 82 ± 2 | 47 ± 2 |
| 20 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.75 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 | 82 ± 2 | 37 ± 0 |
| **24** (as written) | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.78 ± 0.03 | 0.16 ± 0.08 | 0.00 ± 0.00 | 82 ± 2 | 32 ± 1 |
| 30 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.84 ± 0.06 | 0.34 ± 0.08 | 0.00 ± 0.00 | 82 ± 2 | 28 ± 0 |
| 36 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.88 ± 0.05 | 0.41 ± 0.03 | 0.00 ± 0.00 | 82 ± 2 | 24 ± 0 |

Mean ± standard error over four seeds; *first*: 20 relations, *again*: 72 examples. A relation never met is taken by
a free way 82 ms into its pattern, one met before is answered in 32 ms. What the way drives in the library fires at
51 ± 2 Hz for a link and 100 ± 3 Hz for a word (47 and 100 Hz when the protocol names the relation), and no word is
driven while a thing is in view (0 Hz). The values were not searched: the first ones tried, but for the two weights
onto the library, set on the rates read here. The written synapse holds from 20 to 36 mV (every example
answered by its relation's way) and loses examples at 16: stronger, the category is wider.

## Results (12 report seeds, 100 to 111; GPU)

| | one | kind | two | mixed | edge | ms one | ms two | same way | apart | ways |
|---|---|---|---|---|---|---|---|---|---|---|
| **taken** | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 878 ± 4 | 1627 ± 9 | 1.00 ± 0.00 | 1.00 ± 0.00 | 5.00 ± 0.00 |
| named | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 878 ± 4 | 1638 ± 6 | | | |
| not kept | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | | | 0.00 ± 0.00 | 0.50 ± 0.15 | 7.00 ± 0.00 |

Mean ± standard error over the seeds; 132 questions a condition (48 *one*, 24 *kind*, 24 *two*, 24 *mixed*, 12
*edge*). The run stopped at 12 of its 40 seeds, the contrast established (*one*: taken − not kept = +1.00 ± 0.00,
paired). The same on the 12 tuning seeds (132 of 132, 132 of 132, 12 of 132): nothing was changed between the first
seed run and the report. With no synapse written every pattern is strange each time: the seven ways are spent on the
first seven patterns and no word reaches a slot, so nothing is answered, which is right only where nothing was to
be (*edge*).

| pattern's distance from the first example | 15° | 30° | 45° | 60° |
|---|---|---|---|---|
| still answered by that relation's way | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.25 ± 0.13 | 0.00 ± 0.00 |

One probe of each a seed, 12 seeds (tuning seeds: 1.00, 0.83 ± 0.11, 0.17 ± 0.11, 0.00). At 45 degrees a spare way
takes the pattern as a new relation 0.25 ± 0.13 of the time; the rest are answered by the neighbouring direction's
way or by none.

## Predictions

- **A relation is a category round its first example.** The way keeps the first example met and nothing after it: a
  pattern 30 degrees from it is still the relation, one at 45 degrees one time in four, one at 60 never. The boundary
  follows the first example, not the direction's true axis, and does not move with later examples; past it, a
  pattern is the neighbouring relation or a relation of its own (a spare way takes it), never a weak case of the first.
- **Recognising is faster than taking** (32 ms against 82 ms on the bench): a link under a relation never met is
  written later in its showing than one under a known relation.
- **A question takes no longer than with the relations named** (*ms one* 878 ± 4 against 878 ± 4, *ms two*
  1627 ± 9 against 1638 ± 6): once taken, a relation costs what a wired one costs.
- **Which key a relation has is an accident of the order it was met in**, and nothing downstream depends on it: the
  symmetry of the world and the moment a kind is first shown change the keys from seed to seed, not the answers.
## Limits

- A small world: four things, two kinds, five relations, every relation's first example a clean one (within 15
  degrees of its axis). Nothing is known of a first example that is ambiguous, nor of more relations than ways.
- The evidence is the world's: the ring of directions and the cells of `is a` are inputs, and two relations are far
  apart on them by construction. The network finds how many relations there are and which examples go together; it
  does not find what makes a displacement a displacement.
- A way never forgets nor moves: a first example at the edge of its relation gives a category off its axis, and an
  example past it would take a spare way (a relation split in two). Two spare ways here.
- A relation's converse is not known: `west` is to the network a relation unrelated to `east`. Nor is anything known
  of what a relation lets infer (that facts of a kind hold for its things). These are the next steps (roadmap).
- A token holds three links at most in a store (L74), and the store of a way is its key's parity: here a thing has
  three links in all.
