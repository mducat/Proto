# The circuit's time and load predictions against human data

A first reading (2026-12-07), to say where the measures of L70 to L74 agree with known results in kind, where they
differ, and what the integrated demonstration should measure. The human figures below come from secondary sources
found by search, not from the papers themselves; each is marked. To check on the papers before any of this is shown. Searched again on 2026-12-17: Anderson's 1.19, 1.28, 1.30 s were found again, in a secondary source only; the 75 ms a level of Collins and Quillian was not found in any source read; neither paper has been read.

## What the circuit gives

| measure | value | from |
|---|---|---|
| time by relation of a question | 848, 1601, 2509 ms for one, two, three: about 830 ms a relation | L70 |
| time by climb (`is a`) | 3857 against 1611 ms with three climbs: about 750 ms a climb | L74 |
| a name computed, then retrieved | 2211 ± 48 ms, then 978 ± 62 ms, at the second ask | L73 |
| links a store reads | three; a fourth and the token is silent (0.33) | L72, L74 |

## 1. Hierarchies: Collins and Quillian (1969)

*Retrieval time from semantic memory*, J. Verbal Learning and Verbal Behavior 8, 240-247: sentences such as "a
canary is an animal" take longer to verify the more `is a` links lie between the two terms, read as a search up a
hierarchy where a property is stored once, at the highest node it holds for. The textbook slope is about 75 ms a
level (not found in the sources read; to check).

- **In kind, the same**: a property stored once at the type, inherited by a climb, and a time linear in the climbs.
- **In size, ten times slower**: 750 ms a climb. The step is the loop's (ask the relations allowed in turn, wait
  for one to reach a token, move), and its length is set by values of the circuit, not derived. What the circuit
  predicts is a ratio: a climb costs about what a relation of the question costs (0.9), since both are one turn of
  the same loop.
- **It inherits the model's known failure.** The distance effect was contested from 1973 on (Rips, Shoben and
  Smith, *Semantic distance and the verification of semantic relations*: time follows rated similarity and
  typicality, and can go against the hierarchy). The circuit has no typicality: every individual of a type climbs
  alike. A supervisor will raise this; the answer is that the claim is the mechanism (inheritance by a climb in
  spikes), not the hierarchy as a theory of semantic memory.

## 2. Automatization: Logan (1988), Rickard (1997)

Logan, *Toward an instance theory of automatization*, Psychological Review 95: each solution of a problem leaves an
instance; performance is automatic once a single-step retrieval of a past solution wins over the algorithm. The
theory gives the power-law speed-up of the mean and of the standard deviation, with one exponent. Rickard, *Bending
the power law* (JEP: General 126): the data fit better a shift of strategy item by item, from a procedure of several
steps to direct retrieval, each with its own power law.

- **In kind, the same**: retrieved where a conclusion is stored, computed where not, item by item, in one step
  against several (L73). Retrieval is tried first and the definition followed only when it reaches nothing, which
  is Rickard's exclusive choice rather than Logan's race.
- **Different**: one ask is enough and the gain is whole at the second (one stored link, all or none). No gradual
  speed-up within either strategy, so no power law: the circuit predicts a time distribution with two modes for an
  item, and the mean over items falling as the share of items already stored rises.
- **Checkable in our runs**: the speed-up is item-specific (asking the name for door 1 should not shorten the first
  ask for door 2), as in the human data. L73's runs hold it; not yet read out.

## 3. Load of an entity: the fan effect (Anderson, 1974)

*Retrieval of propositional information from long-term memory*, Cognitive Psychology 6, 451-474: the more facts are
learned about a concept, the longer a fact about it takes to recognize (1.19, 1.28, 1.30 s for one, two, three
facts a person, as a later paper reproduces the table; to check), with accuracy staying high.

- **Different in form.** The human cost is in time and graded; the circuit's is in accuracy and abrupt (three links
  a store read, the fourth silences the token). Whether the circuit's time grows with the links a store holds is
  not measured: the reads so far give the time of a loop, not of a read against the load.
- **What to measure in the integrated demonstration**: the time and the rate of one read against the number of
  links in its store (1, 2, 3) and in the other store. A time that grows with the links of the same store and not of
  the other would be a fan effect by relation, a prediction a program does not make; no growth would be a
  difference from the data to state.

## Reading

Two of the three agree in kind (a climb costs a step; computed then retrieved, by item), none in size, and the third
is open and may differ. The strongest is the second: retrieval tried first, then the procedure, with the stored
answer written by the same mechanism as a fact. The demonstration should report, with its rates: time by relations
and climbs, the first and second ask by item (and a second item's first ask), and one read against the load.
