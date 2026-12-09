# Experiment L81: a kind deduced from traits (`experiments/lif/08_tokens/l81_deduced_kind/`)

From L69 on, what is known of a kind serves for its individuals: a question about this key that the key's own
token cannot answer climbs by `is a` to KEY and reads the fact there. But `is a` was told, one link shown for
each thing. A reader can say the hierarchy is a table written by hand. Here nothing says what a thing is. A kind
is shown once with its traits; a thing is shown later and looked at; the network writes the thing's `is a` link
itself, to the kind whose traits the thing all has, and that link then serves as a link told does. Two steps, on
`lib/kinds` (new), itself on `lib/puzzle_synaptic` (links held in synapses, L80):

- **L81.1, questions** (`1_questions/`, 217,390 neurons): facts told of kinds, asked of things never said to be
  of a kind.
- **L81.2, a puzzle** (`2_puzzle/`, 266,770 neurons): L79's door that nothing is known to open, among things of
  which some look like keys. The network tries only those.

## How traits are given

A trait is an input line of the world, one population per trait (eight of them), on while the thing is looked at:
`examine` and the thing's three or four `trait[f]` lines fire for 400 ms after the thing was shown (`look_at`, in
the library's protocol). A kind is taught the same way with the line `kind` on. The traits are localist and
already extracted: no vision stands before them, and which traits a thing has is the protocol's draw. A stage
from pixels to this bus is designed on paper only (`docs/design/perception.md`).

## What the network does (`experiments/lib/kinds/circuit.net`)

- **A kind keeps its traits in synapses.** Each token has a population `resembles`. While a kind is taught, the
  synapses from the traits on onto its `resembles` are written (`<~`, the three-factor rule of L80: the trait,
  the population, the token's write signal). One showing, 400 ms.
- **A thing is matched whole.** Looked at, a thing's traits drive `resembles` of every kind through the synapses
  written; a floor lets through only a kind all of whose traits are there, and each trait seen also inhibits
  every `resembles` a little, so that sharing two traits of three stays under. The identity of the kind resembled
  comes on a shared bus (`kind_id`, under a second floor).
- **The link is written by the write every link uses.** `kind_id`, permuted by the key of `is a`, goes onto the
  layer the links are written from, and the token of the thing looked at opens its port: its synapses take
  `is a` to that kind, as a link shown is stored. Afterwards nothing tells a kind deduced from a kind told.
- **A thing that resembles no kind writes nothing** (`sorting = looked_at & recognised`).

Step 2 adds (`2_puzzle/circuit.net`):

- **The things of a kind can be called.** A thing sorted also keeps its kind's identity in synapses from
  `kind_id` onto a population `answers`: when a kind's identity is put on `kind_id`, its things fire.
- **What is sought is what the question ended on.** The way is shut; the question about the door climbs to its
  kind (deduced: a DOOR), reads there what opens a DOOR (a KEY), and `at` reaches nothing on a kind: the loop
  ends with no answer (L79's `not known`) on the token KEY. That token is kept (`sought`), its identity called,
  and the first thing that answers and that the door has not refused is taken as the one to try. The rest is
  L79's: where the thing is is asked, the agent walks there, takes it, goes back to the door; a door that opens
  writes the fact `opened by` on itself.

## Controls

- L81.1 `told`: `is a` shown for each thing, none looked at (L69's way; the comparison). `no deduction`: a thing
  looked at stores nothing (the lesion of what is added). `any trait` (extra): no floor under the match.
- L81.2 `anything takeable`: L79's rule, the first thing that can be taken and was not refused (the comparison).
  `no deduction`: as above.

## Results, L81.1 (report seeds 100 to 139, GPU, `results/l81_1_deduced_kind_questions_gpu.txt`; mean ± standard error over seeds)

Three kinds shown once (KEY, DOOR, COIN; COIN shares a trait with each of the two others), three facts told of
them (a KEY opens a DOOR, a DOOR is at the house, COINs are kept in the purse), six things looked at: two keys
(one with a trait more), a door, a coin, a thing with two of a key's three traits, a thing with traits of no
kind. Nine questions a seed.

| condition | own | inherited | two | other | partial |
|---|---|---|---|---|---|
| deduced | 1.00 ± 0.00 | 0.93 ± 0.02 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| told | 1.00 ± 0.00 | 0.99 ± 0.01 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no deduction | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |

`own`: a fact asked of the kind itself. `inherited`: a fact of the kind asked of a thing (four questions a
seed). `two`: two relations from a thing (what this key opens, and where that is). `other`: no answer said for a
coin asked what it opens and for the thing of no kind. `partial`: no answer said for the thing with two of a
key's three traits.

Time from the start of the loop to its end (ms):

| condition | own | inherited | two | other |
|---|---|---|---|---|
| deduced | 914 ± 6 | 1936 ± 23 | 2643 ± 13 | 1434 ± 12 |
| told | 911 ± 8 | 1979 ± 8 | 2629 ± 11 | 1444 ± 14 |
| no deduction | 914 ± 6 | 885 ± 11 | 919 ± 20 | 891 ± 13 |

Failures traced by the protocol's causes: `deduced`, 12 of 360 questions (6 with no cause found, 3 where the loop
did not end, 3 where an answer was taken as none); `told`, 2 of 360; `no deduction`, the 200 questions that need
the climb, all said not known. The 0.06 between `deduced` and `told` on `inherited` is not traced further.

`any trait` was run on four tuning seeds before the last corrections only (inherited 0.62, other 0.50): not a
reported number.

## Results, L81.2 (report seeds 100 to 139, GPU, `results/l81_2_deduced_kind_puzzle_gpu.txt`)

L79's ring of eight places round a centre; a door; four things each at its place, all of which can be taken: two
keys that look alike, one of which opens the door, and two coins that look alike, of no kind shown. Two kinds are
shown (KEY, DOOR) and one fact told: a KEY opens a DOOR. The door and the things are looked at.

| condition | solved | attempts | ideal, keys alone | ideal, all four | coins fetched | pick | not known said |
|---|---|---|---|---|---|---|---|
| by kind | 0.68 ± 0.07 | 3.81 ± 0.19 | 3.95 ± 0.16 | 5.80 ± 0.37 | 0.03 ± 0.02 | 0.86 ± 0.05 | 0.83 ± 0.05 |
| anything takeable | 0.75 ± 0.07 | 5.73 ± 0.45 | 3.95 ± 0.16 | 5.80 ± 0.37 | 0.78 ± 0.14 | 0.95 ± 0.04 | 0.86 ± 0.06 |
| no deduction | 0.00 ± 0.00 | | 3.95 ± 0.16 | 5.80 ± 0.37 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.97 ± 0.02 |

`solved`: the door opened within the attempts allowed (two more than a search with no repeat needs at most).
`attempts`: those it took when solved (a walk to the door, to a thing, back to the door: one each). `ideal`: a
search with no repeat in the order seen, among the keys alone and among everything that can be taken. `pick`:
the thing chosen is the first of the rule not yet refused. `not known said`: on the questions where no fact is
held.

The second episode, the same world again, run for `by kind` after an episode solved: solved 0.78 ± 0.08, each
time in three attempts (3.00 ± 0.00: the door, the key, the door), by the fact the network wrote on the door.
Both episodes: 0.53 ± 0.08.

Questions (ms from the start of the loop to its end): the goal 900 ± 7; the question that ends not known 3064 ±
43 (the name, its definition, the climb to DOOR, a KEY read there, `at` failing on a kind); the pick 880 ± 9.

The rate of episodes solved is not better by kind than by L79's rule (0.68 ± 0.07 against 0.75 ± 0.07, within
the noise), and well under the four tuning seeds (4 of 4). Of the 39 questions failed in `by kind`, 24 have no
cause found by the protocol's own causes (13 episodes not solved, 6 second episodes), 7 are a call nothing
answered, 8 are the base's (loop, wave, walk); `anything takeable` loses 10 episodes with no cause found too.
Not traced.

## Predictions

- **A link deduced costs what a link told costs.** A fact inherited by a link the network wrote takes 1936 ± 23 ms
  against 1979 ± 8 ms by a link told, and about 1 s more than a fact of the thing's own kind asked directly
  (914 ± 6 ms): the climb is one step of the loop whoever wrote the link.
- **The match is all or none.** A thing with two of a kind's three traits is not sorted (1.00), nor is a coin
  taken for a key by the trait it shares (1.00): no graded resemblance, no "almost a key". A trait more than the
  kind's does not prevent the match (key B, among the inherited questions). With no floor the boundary goes
  (tuning seeds).
- **Without the link nothing of the kind is reached** (0.00 of the inherited facts, each said not known in the
  time of a direct question, 885 ± 11 ms): what a thing is, here, is one link.
- **The search is among the things of the kind sought, not among what can be taken.** 3.81 ± 0.19 attempts
  when solved against 5.73 ± 0.45 by L79's rule, each at the ideal of its own set (3.95 and 5.80); a coin is
  fetched in 0.03 ± 0.02 episodes against 0.78 ± 0.14. The cost of not knowing which key grows with the number
  of keys, not with the number of things at hand.
- **Not knowing has a content**: the question does not just fail, it ends on the kind of what is missing (a
  KEY), in 3064 ± 43 ms, and that token is what the search is given. With no `is a` link the same question ends
  on the door and nothing answers (0.00 solved).
- **Once found, the fact is used directly**: three attempts in the second episode whenever it is solved.

## How it was tuned, and what was traced

Tuned by hand on four tuning seeds for each step; the report seeds were not used for tuning, with one exception
to state: the first run of L81.2 (`by kind` alone) went by mistake on the report seeds before any tuning (0.60 ±
0.08 solved). Its failures were then traced on the tuning seeds only, and no value was chosen from the report
seeds; the report above is the second run on them.

Traced in L81.1:

- *Two traits of three lit a kind at about 25 Hz in the whole circuit* (2 Hz in a bench of the match alone) and
  the link was written: each trait seen now inhibits `resembles`, and `kind_id` has its own floor.
- *A thing of no kind took two stray units of a link*: its port was open while nothing was on the layer. The port
  opens only when a kind is resembled.

Traced in L81.2 (each was a seed's failure; the four tuning seeds went from 1 solved of 4 to 4 of 4, and the
second episode from 0 to 4 of 4):

- *A second thing that looks like the first recruited two tokens*: `taken` rose while the thing was still shown
  (a leak lib/map already holds off by its weights). Held harder here.
- *Two keys picked at once*: both answer the call at the same instant, before the first can veto the second. The
  pick is a tick of its own (`take`), 150 ms after the call.
- *The door's fact written with units of the token still being read* when the door opened: the door's port
  waits for the read to end.
- *Three links in one store*: the door held `at`, `is a` and, once found, `opened by` in the same store, fifteen
  units of 64 and more, and `at` was no longer read (the second episode failed at its first question). `is a`
  is stored in the other store in this step. This is L74's law (three links a store at most) met by an
  individual that has a kind: a link to the kind is one of the three.

## The circuit as committed, and the one reported

The reports above were run with `lib/kinds` on `lib/puzzle_synaptic` as pinned at 7aef40b61062 (217,390 and
266,770 neurons). The library has since lost a store it did not need (a conclusion written under its one name
only), and `lib/kinds` is pinned at that version (a1e9881891dd): 193,360 and 242,740 neurons. On the four tuning
seeds the circuits as committed give the same: L81.1 inherited 0.94 ± 0.06 deduced, 0.94 ± 0.06 told, 0.00
lesioned; L81.2 `by kind` 4 of 4 solved, 4 of 4 second episodes in three attempts. The report seeds were not
run again.

## Positioning

Matching a thing against stored sets of features under a vigilance-like threshold is old (adaptive resonance,
Carpenter and Grossberg 1987; feature-comparison models of categorisation, Smith, Shoben and Rips 1974), and
one-shot storage in fast synapses is L80's borrowing (Fiebig and Lansner 2017; Frémaux and Gerstner 2016). What
is ours is the use: the outcome of the match is not an output label but a link written in the same store, by
the same write, as every other fact, so that the loop of questions (L69, L75) and the puzzle (L79) use it with
no change. These references are cited from memory and are to be checked before this is shown.

## Limits

- Traits are given, localist and exact; the look is paced by the protocol (when to look, for how long).
- The match is whole or nothing: no nearest kind, no typicality, no kind learned from several examples. Two
  kinds one of which has all the traits of the other would both be resembled (not tested).
- A kind must be shown before its things are looked at; a thing looked at before is not sorted afterwards.
- Three kinds, six things, sixteen tokens at most; not checked on Brian2 (owed before this is shown, as L79 and
  L80).
- L81.2's values (`ANSWER`, its floor, the hold of `taken`) were set once and not searched.
