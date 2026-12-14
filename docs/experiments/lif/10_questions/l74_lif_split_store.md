# Experiment L74: more than three links a token (`experiments/lif/10_questions/l74_split_store/`)

A token read back three links and was silent with a fourth (L72, `vetoed`: 0.33). L72 changed the decoding (a count
against a floor), which read the fourth link and lost the climbs, and which L73 could not use. Here the decoding is
lib/map's, unchanged, and the store is divided: each token keeps the links of the relations of even index in one
store and those of odd index in another. A read puts both stores of the token chosen on two buses and takes its
relation's. L72's circuit, world and questions; 445k neurons (L72: 314k).

## Why the store and not the decoding

Measured on L72's circuit (one seed, `rates`): the relay of the token reached answers to about 10 I - 3 O against a
threshold near 1300, with I the summed rate of the address units inside its identity and O that of the units
outside. Identities are five units in 64 and a link stored with one key and read with another shares one unit at
most with any identity. A store of n links read with one relation gives its true link five units in 5n lit: the
share of the input inside the identity is 1/n, and a relation the token lacks gives any identity one unit in five of
each link, a share of about 1/4 at most. With n = 4 the true link looks like what is not there. No weight on O moves
this, and a floor on I alone (L72's count) fails because the rate of a unit varies between reads (70 to 320 Hz) more
than the two cases differ. So a linear decoding of these identities separates up to three links a store; the fix is
fewer links a store.

## The circuit

lib/map_plan_shared with its `bound`, `bound_back` and `stored` taken out (`without`) and written twice: two buses
for the identity to write, a second store `link_b` a token, two buses for the stores read; `STORE_OF[q]` gives the
store of relation q (`q % 2`: a relation and its inverse differ, so the two links of a pair of tokens fall in
different stores of each). Nothing else is added to L72's lines, and nothing was tuned: the second store takes the
values of the first.

Conditions: `split`; `one store` (every relation in the first store: lib/map's, the comparison). Extra: `one key`.

## Results (40 report seeds, GPU, `results/l74_split_store_gpu.txt`; mean ± standard error over seeds)

Questions as in L72 (`derive`: a question of two relations told with a name; `after`: the name asked alone, a link
more on the token; `kept`: a fact the token held before, asked again), by the number of links the token held before.

| condition | links held | before | derive | after | kept |
|---|---|---|---|---|---|
| split | 1 | 0.00 ± 0.00 | 0.88 ± 0.05 | 0.90 ± 0.05 | 0.85 ± 0.06 |
| split | 2 | 0.03 ± 0.02 | 0.93 ± 0.04 | 0.93 ± 0.04 | 0.95 ± 0.03 |
| split | 3 | 0.00 ± 0.00 | 0.95 ± 0.03 | 0.90 ± 0.05 | 0.97 ± 0.02 |
| one store | 1 | 0.00 ± 0.00 | 0.88 ± 0.05 | 0.85 ± 0.06 | 0.93 ± 0.04 |
| one store | 2 | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.85 ± 0.06 | 0.90 ± 0.05 |
| one store | 3 | 0.00 ± 0.00 | 0.85 ± 0.06 | 0.33 ± 0.07 | 0.35 ± 0.08 |

- **The fourth link is read**: 0.90 ± 0.05 against 0.33 ± 0.07, and the fact held before 0.97 ± 0.02 against 0.35.
- **The climbs are kept**: the question that rests on three climbs is followed 0.88 in both conditions (the count of
  L72: 0.78), and its inherited fact is read 0.85 after the writing.
- `one store` gives L72's `vetoed` lines again, number for number on its last line (0.33, 0.35).

The report seeds were run once, after one run on the twelve search seeds that changed nothing. Not checked on
Brian2.

### A prediction: what a token can hold is three links a store, and stores are paid in neurons

Errors against the number of links a store holds: none added up to three, then the token is silent (0.33 at four).
The limit is by store, not by token: a token whose seven relations fall in two stores holds six links, at 131k
neurons more for eleven tokens (about 12k a token for a store, its write gates and its bus). A network that must
hold more facts about one thing pays in stores, or in tokens for the same thing; which relations share a store is
then a prediction of which facts interfere (here `opens`, `at`, `belongs to` and the name together; their inverses
together).

Times, from the start of the loop to its end, are L72's: a question of two relations 1611 ± 20 ms, its name
afterwards 875 ± 38 ms; with three climbs 3857 ± 47 ms, then 959 ± 66 ms.

## Limits

- Six links a token here; a seventh in one store fails as the fourth did. More stores are more neurons.
- The stores are assigned by the parity of the relation's index, by hand.
- About one question in ten is still lost in every column, as in L70 to L73 (not traced).
