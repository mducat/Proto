# Experiment L81: a kind deduced from traits (`experiments/lif/08_tokens/l81_deduced_kind/`)

From L69 on, what is known of a kind serves for its individuals: a question about this key that the key's own
token cannot answer climbs by `is a` to KEY and reads the fact there. But `is a` was told, one link shown for
each thing. A reader can say the hierarchy is a table written by hand. Here nothing says what a thing is. A kind
is shown once with its traits; a thing is shown later and looked at; the network writes the thing's `is a` link
itself, to the kind whose traits the thing all has, and that link then serves as a link told does. Two steps, on
`lib/kinds` (new), itself on `lib/puzzle_synaptic` (links held in synapses, L80):

- **L81.1, questions** (`1_questions/`, 201,300 neurons): facts told of kinds, asked of things never said to be
  of a kind.
- **L81.2, a puzzle** (`2_puzzle/`, 254,280 neurons): L79's door that nothing is known to open, among things of
  which some look like keys. The network tries only those.

## How traits are given

A trait is an input line of the world, one population per trait (eight of them), on while the thing is looked at:
`examine` and the thing's three or four `trait[f]` lines fire for 400 ms after the thing was shown (`look_at`, in
the library's protocol). A kind is taught the same way with the line `kind` on. The traits are localist and
already extracted: no vision stands before them, and which traits a thing has is the protocol's draw. A stage
from pixels to this bus is designed on paper only (`docs/design/perception.md`).

## What the network does (`experiments/lib/kinds/circuit.net`)

- **A kind keeps its traits in synapses.** Each token has one small population per trait (`typical`). While a
  kind is taught, the population of each trait it is shown with fires, and the synapse onto it from the look
  itself (`examine`) is written (`<~`, the three-factor rule of L80: the look, the population, the token's write
  signal). One showing, 400 ms. Afterwards any look lights again, in every kind, the traits that kind was shown
  with.
- **A thing resembles a kind when it lacks none of its traits.** For each trait, `lacking` fires when the kind's
  trait is lit and the same trait is not seen; a kind none of whose traits is lacking is `complete`. A thing may
  have traits the kind does not. The kinds are read 150 ms into the look (`decide`), once the kinds' traits have
  come back, and the identity of the kind resembled comes on a shared bus (`kind_id`).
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
  looked at stores nothing (the lesion of what is added). `any trait` (extra): a lacking trait no longer counts.
- L81.2 `anything takeable`: L79's rule, the first thing that can be taken and was not refused (the comparison).
  `no deduction`: as above.

## Results, L81.1 (report seeds 100 to 139, GPU, `results/l81_1_deduced_kind_questions_gpu.txt`; mean ± standard error over seeds)

Three kinds shown once (KEY, DOOR, COIN; COIN shares a trait with each of the two others), three facts told of
them (a KEY opens a DOOR, a DOOR is at the house, COINs are kept in the purse), six things looked at: two keys
(one with a trait more), a door, a coin, a thing with two of a key's three traits, a thing with traits of no
kind. Nine questions a seed.

| condition | own | inherited | two | other | partial |
|---|---|---|---|---|---|
| deduced | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| told | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no deduction | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| any trait (extra, before the fixes) | 1.00 ± 0.00 | 0.59 ± 0.04 | 0.28 ± 0.07 | 0.70 ± 0.07 | 0.60 ± 0.08 |

`own`: a fact asked of the kind itself. `inherited`: a fact of the kind asked of a thing (four questions a
seed). `two`: two relations from a thing (what this key opens, and where that is). `other`: no answer said for a
coin asked what it opens and for the thing of no kind. `partial`: no answer said for the thing with two of a
key's three traits. `any trait`: a lacking trait no longer counts (the veto of `complete` lesioned), so a thing
resembles every kind it shares a trait with.

Time from the start of the loop to its end (ms):

| condition | own | inherited | two | other |
|---|---|---|---|---|
| deduced | 995 ± 3 | 2069 ± 2 | 2728 ± 5 | 1380 ± 11 |
| told | 995 ± 3 | 2069 ± 2 | 2731 ± 6 | 1398 ± 11 |
| no deduction | 995 ± 3 | 843 ± 2 | 845 ± 3 | 838 ± 3 |

Failures: `deduced`, 0 of 360 questions; `told`, 0 of 360; `no deduction`, the 200 questions that need the climb,
all said not known.

Both steps were run again on 2026-12-11 with what L84 traced (even wiring, the kind read for 150 ms, and for L81.2
the call of the kind and the take 250 ms into it; the runner's wait fixed): the tables are that run. The reports
before are kept (`results/l81_1_deduced_kind_questions_before_fixes_gpu.txt`,
`results/l81_2_deduced_kind_puzzle_before_fixes_gpu.txt`): there `inherited` was 0.99 ± 0.01 with 1 and 2 questions
failed, times about a tenth shorter (drawn wiring), and L81.2 solved 0.75 ± 0.07 by kind, 0.88 ± 0.05 by L79's rule.

## Results, L81.2 (report seeds 100 to 139, GPU, `results/l81_2_deduced_kind_puzzle_gpu.txt`)

L79's ring of eight places round a centre; a door; four things each at its place, all of which can be taken: two
keys that look alike, one of which opens the door, and two coins that look alike, of no kind shown. Two kinds are
shown (KEY, DOOR) and one fact told: a KEY opens a DOOR. The door and the things are looked at.

| condition | solved | attempts | ideal, keys alone | ideal, all four | coins fetched | pick | not known said |
|---|---|---|---|---|---|---|---|
| by kind | 1.00 ± 0.00 | 3.98 ± 0.17 | 3.95 ± 0.16 | 5.80 ± 0.37 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| anything takeable | 1.00 ± 0.00 | 5.83 ± 0.37 | 3.95 ± 0.16 | 5.80 ± 0.37 | 0.93 ± 0.13 | 1.00 ± 0.00 | 1.00 ± 0.00 |
| no deduction | 0.00 ± 0.00 | | 3.95 ± 0.16 | 5.80 ± 0.37 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.97 ± 0.02 |

`solved`: the door opened within the attempts allowed (two more than a search with no repeat needs at most).
`attempts`: those it took when solved (a walk to the door, to a thing, back to the door: one each). `ideal`: a
search with no repeat in the order seen, among the keys alone and among everything that can be taken. `pick`:
the thing chosen is the first of the rule not yet refused. `not known said`: on the questions where no fact is
held.

The second episode, the same world again, run for `by kind` after an episode solved: solved 1.00 ± 0.00, each
time in three attempts (3.00 ± 0.00: the door, the key, the door), by the fact the network wrote on the door.
Both episodes: 1.00 ± 0.00.

Questions (ms from the start of the loop to its end): the goal 986 ± 2; the question that ends not known 3176 ±
10 (the name, its definition, the climb to DOOR, a KEY read there, `at` failing on a kind); the pick 971 ± 3.

**Searching by kind solves as many episodes as L79's rule (every one, 40 of 40 each) and changes the search**:
3.98 ± 0.17 attempts against 5.83 ± 0.37, the ideal of each (3.95 ± 0.16 among the keys, 5.80 ± 0.37 among all
four), and no coin fetched against 0.93 ± 0.13 an episode. No question failed of 399 by kind, of 313 by L79's
rule. `no deduction` solved no episode of 40: the call of the kind has nothing to answer it (`nothing to try`, 39).
Before the fixes 10 episodes of 40 were lost by kind (7 a call of the kind that no key answered) and 5 by L79's
rule; they were the losses L84 traced, not a cost of searching by kind.

## Predictions

- **A link deduced costs what a link told costs, and serves as well.** A fact inherited by a link the network
  wrote is right 0.99 ± 0.01 of the time in 1991 ± 9 ms, by a link told 0.99 ± 0.01 in 1987 ± 9 ms; both about
  1.1 s more than a fact asked of the kind directly (913 ± 7 ms): the climb is one step of the loop whoever
  wrote the link.
- **The match is all or none, and it is a subset test.** A thing with two of a kind's three traits is not sorted
  (1.00), nor is a coin taken for a key by the trait it shares (1.00); a trait more than the kind's does not
  prevent the match (key B). No graded resemblance, no "almost a key". With the lacking trait no longer
  counted, a thing is sorted under every kind it shares a trait with, and the questions fall to 0.28 to 0.70.
- **Without the link nothing of the kind is reached** (0.00 of the inherited facts, each said not known in the
  time of a direct question, 885 ± 11 ms): what a thing is, here, is one link.
- **The search is among the things of the kind sought, not among what can be taken.** 3.87 ± 0.18 attempts
  when solved against 5.80 ± 0.40 by L79's rule, each at the ideal of its own set (3.95 and 5.80); a coin is
  fetched in none of the episodes against 0.95 ± 0.12 an episode. The cost of not knowing which key grows with
  the number of keys, not with the number of things at hand.
- **Not knowing has a content**: the question does not just fail, it ends on the kind of what is missing (a
  KEY), in 3056 ± 33 ms, and that token is what the search is given. With no `is a` link the same question ends
  on the door and nothing answers (0.03 solved).
- **Once found, the fact is used directly**: three attempts in the second episode whenever it is solved.
- **A link under one relation is a weak answer under another.** `is a` read under the key of the name gave two
  units of some token's identity often enough to reach it (2 seeds in 20): the reach now needs three units of
  five. This is the law already met for walls (a link of three units read as a weak one), here between two
  relations of one store.

## How it was tuned, and what was traced

Tuned by hand on the tuning seeds (four a step at first, then twenty for L81.2 and eight for L81.1); no value
was chosen from the report seeds. They were run three times, which is to be stated: once by mistake before any
tuning (L81.2 `by kind` alone, 0.60 ± 0.08 solved), once as a first report (L81.1 inherited 0.93 ± 0.02 deduced
against 0.99 told; L81.2 solved 0.68 ± 0.07 by kind against 0.75 ± 0.07, not known said 0.83), and, after the
losses of that report were reproduced and traced on twenty tuning seeds (8 episodes lost of 20, the same
families), as the report above.

Traced, in the order met:

- *A thing of no kind took two stray units of a link*: its port was open while nothing was on the layer. The port
  opens only when a kind is resembled.
- *A second thing that looks like the first recruited two tokens*: `taken` rose while the thing was still shown
  (a leak lib/map already holds off by its weights). Held harder in L81.2.
- *Two keys picked at once*: both answer the call at the same instant, before the first can veto the second. The
  pick is a tick of its own (`take`), 150 ms after the call.
- *The door's fact written with units of the token still being read* when the door opened: the door's port
  waits for the read to end.
- *Three links in one store*: the door held `at`, `is a` and, once found, `opened by` in the same store, fifteen
  units of 64 and more, and `at` was no longer read (the second episode failed at its first question). `is a`
  is stored in the other store in L81.2. This is L74's law (three links a store at most) met by an individual
  that has a kind: a link to the kind is one of the three.
- *The match as a sum against a floor was not all or none.* The first circuit summed the traits seen through
  synapses onto one population per kind, under a floor set between two traits and three. A whole match fired
  that population at 40 to 180 Hz depending on the kind (not input noise: twice the rate of the traits at half
  the weight gave the same; not the writing: a kind shown twice as long gave the same), 20 % more weight
  tripled the rate, and some keys were not sorted or sorted late. Replaced by the test above (no trait of the
  kind lacking): every whole match at 135 to 155 Hz on three seeds, every partial one silent. This closed the
  0.06 between `deduced` and `told` in L81.1.
- *A kind complete for 100 ms at the onset of a look*, before a trait that came back late was counted as
  lacking, and a link was written: the kinds are read on a tick 150 ms into the look (`decide`).
- *The look, held 400 ms as the source of the write, leaked onto two units of the layer*, which the open port
  took: the tick `decide` (100 ms) is the source.
- *The name asked of the door reached a place*: `is a` read under the name's key, two units in common with a
  token's identity (see the last prediction). The reach needs three units (`reached_in`, floor 22 against 12).

Not traced: the 7 calls no key answered on the report seeds; the base's losses (on the twenty tuning seeds, 4
episodes in the walk on the map, where the agent's token holds no move to follow after the wave, and 1 in the
loop, a slot not emptied after its step).

## The circuit as committed

`lib/kinds` on `lib/puzzle_synaptic` at a1e9881891dd: 201,300 neurons (L81.1) and 254,280 (L81.2). The reports
above were run on these circuits.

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
- L81.2's values (`ANSWER`, its floor, the hold of `taken`) and the reach floor were set once and not searched.
- A thing that has all the traits of two kinds resembles both (a kind whose traits are a part of another's): not
  tested, and both identities would be written as one link.
