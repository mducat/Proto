# Experiment L83: a rule on kinds written from a few successes (`experiments/lif/08_tokens/l83_induced_rule/`)

From L69 on, a fact told of a kind serves for its things (a KEY opens a DOOR, so this key opens that door), and in
L81 the network itself writes what kind a thing is. But the rule on the kinds was always told. In L79 the network
finds by trying which thing opens a door and writes that fact, on that door: a fact about two individuals, of no
use for the next door. Here nothing is told of what opens what. The network opens doors by trying, and after one
or two successes it writes the rule itself, on the kind: DOOR `opened by` KEY, the link a rule told writes. A
door and a key it has never tried are then dealt with at once, with no search.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (links held in synapses, L80): 288,560 neurons, eighteen
tokens.

## The world

L81.2's ring of eight places round a centre. Three doors, three keys that look alike, a coin, each at its place.
Any key opens any door and stays in its lock: a key that has opened a door is no longer to be had. Two kinds are
shown once with their traits, KEY and DOOR, and nothing is told of them. The map, two doors, two keys and the coin
are shown and looked at, the keys and the coin in an order drawn; all three can be taken. Three episodes follow,
one door each: be at that door. The third door and the third key are shown only after the second episode.

## What the network does (`circuit.net`)

Until a door opens, everything is L79's and L81's. What is added:

- **Where a question with no answer ended says what is missing.** The way is shut; the question about the door
  (its name, then its definition: `opened by`, `at`) finds nothing on the door and climbs to its kind, by the
  `is a` link the network wrote when it looked at the door. With no rule, `opened by` reaches nothing on DOOR and
  the loop ends there with a relation still to ask: that token is kept as *where a fact was missing*
  (`fact_missing`). With a rule, the question goes on to KEY and ends there, `at` reaching nothing on a kind: that
  token is kept as *the kind to look for* (`sought`, L81.2). Which of the two it is, is read from the relation the
  first slot still holds.
- **With no kind to look for, anything that can be taken is tried** (L79's rule); with one, the things of that
  kind only (L81.2's call). In both cases not a thing this door refused, nor one that is used (`used`: it opened
  a door).
- **When a door opens, the kind of what opened it is read back from memory.** The world says `opened`; the door
  stores the thing tried under `opened by` (L79's fact, on the individual). Then, on a tick (`consider`), the port
  of the thing tried fires: its own links come on the layer, and its `is a` link, unpermuted, is the identity of
  its kind, decoded onto a register (`opener_kind`). Nothing is looked at again: the kind is the one the network
  wrote when it first looked at the thing.
- **The rule is written once the kind has opened a door before.** Each kind's token has a latch
  (`opened_before`), set at the end of a success by the kind in the register (`note_success`). On the tick
  between (`generalise`), if the kind in the register has opened before, its identity goes, permuted by the key
  of `opened by`, onto the layer the links are written from, and the token where the fact was missing opens its
  port. The link written is the one a rule told writes (L69): afterwards nothing tells a rule induced from a rule
  told. With `SUCCESSES = 1` the latch is not needed and the first success writes the rule.

Three ticks are the protocol's (`consider`, `generalise`, `note_success`, after `opened`), as `choose` and `take`
are in L81.2.

## Controls

- `no rule`: the port of the token where the fact was missing never opens for the rule (the lesion of what is
  added). Everything else runs: the kind is read back, the success counted.
- `after one`: the rule after one success (`SUCCESSES = 1`) against two as written (`after two`).
- `told` (extra): a KEY opens a DOOR shown with the kinds, as in L81.2; nothing is left to induce.

## Results (report seeds 100 to 139, GPU, `results/l83_induced_rule_gpu.txt`; mean ± standard error over seeds)

The report run again on 2026-12-11 with the base's losses fixed (below, "What was fixed"): 40 seeds, run once.

The three episodes, the share solved and the attempts when solved:

| condition | episode 1 | episode 2 | episode 3 |
|---|---|---|---|
| after two | 0.97 ± 0.02, 3.62 ± 0.15 | 0.97 ± 0.02, 4.28 ± 0.16 | 0.97 ± 0.02, 3.05 ± 0.05 |
| after one | 0.97 ± 0.02, 3.62 ± 0.15 | 1.00 ± 0.00, 3.00 ± 0.00 | 1.00 ± 0.00, 3.00 ± 0.00 |
| no rule | 0.97 ± 0.02, 3.62 ± 0.15 | 0.97 ± 0.02, 4.28 ± 0.16 | 1.00 ± 0.00, 4.95 ± 0.05 |
| told (extra) | 1.00 ± 0.00, 3.00 ± 0.00 | 1.00 ± 0.00, 3.00 ± 0.00 | 1.00 ± 0.00, 3.00 ± 0.00 |
| search with no repeat | 3.60 ± 0.15 | 4.30 ± 0.15 | 4.95 ± 0.05 |

The rule, asked of the kind itself after the second episode (DOOR, `opened by`: the token KEY), and the third
episode (a door and a key shown after the second episode; the coin was seen before that key on 39 seeds of 40,
where a search with no repeat fetches the coin first and takes five attempts):

| condition | rule read | third door in three attempts | coins fetched, episode 3 |
|---|---|---|---|
| after two | 0.95 ± 0.03 | 0.95 ± 0.03 | 0.03 ± 0.02 |
| after one | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 |
| no rule | 0.00 ± 0.00 | 0.03 ± 0.02 (the seed where the key is seen first) | 0.97 ± 0.02 |
| told (extra) | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 |

The second episode is solved in three attempts on 1.00 ± 0.00 of the seeds `after one` against 0.35 ± 0.08
`after two` (there, the seeds where the key left happens to be seen before the coin).

Questions (ms from the start of the loop to its end, `after two`): the goal 983 ± 1; the question that ends with
no answer on DOOR, no rule held, 2495 ± 12; the one that ends on KEY, by the rule, 3167 ± 11; where the thing
picked is, 971 ± 2. The network says it does not know on 1.00 ± 0.00 of the questions asked with the way shut,
and the thing picked is the one expected on 0.99 ± 0.00.

What is left: 4 questions failed of 595 `after two` (one episode lost on each of three seeds or on one seed three
times, the run's table does not say which; one call of the kind that nothing answers), 1 of 544 `after one`, 2 of
672 `no rule`, 0 of 520 `told`. Not traced. The crossing seed by seed (the rule against the successes the network
had) was not kept for this run: with 0.97 of the first two episodes solved and the rule read on 0.95 `after two`,
it is written on 38 seeds of the 38 or 39 where it is due.

**What was fixed (2026-12-10, L84's doc).** The base's losses had three causes, none of them in what this
experiment adds: a defect of the runner (a wait that looked back), wiring drawn link by link (a neuron that a veto
does not reach), and three timings of the call of the kind. They are fixed in this folder's `circuit.params` and
`circuit.protocol`. On tuning seeds 12 to 25, `after two` then solved the three episodes 14 times of 14 (0.79,
0.93, 0.86 before) with no question failed of 212. Signals rise about a tenth slower with even wiring (the goal
983 ms against 895).

### The report before the fixes (seeds 100 to 119, `results/l83_induced_rule_before_fixes_gpu.txt`)

The rule, asked of the kind itself after the second episode (DOOR, `opened by`: the token KEY), against the
successes the network had by then:

| condition | seeds where the rule is due | written and read there | written where not due |
|---|---|---|---|
| after two | 14 of 20 (two doors opened) | 13 of 14 | 0 of 6 |
| after one | 19 of 20 (one door opened at least) | 17 of 19 | 0 of 1 |
| no rule | none | | 0 of 20 |
| told (extra) | 20 of 20 | 20 of 20 | |

The third episode (a door and a key shown after the second episode; the coin was seen before that key on every
seed, so a search with no repeat fetches the coin first and takes five attempts):

| condition | solved | attempts when solved | search with no repeat, same seeds | in three attempts | coins fetched |
|---|---|---|---|---|---|
| after two | 0.65 ± 0.11 | 3.31 ± 0.21 | 5.00 ± 0.00 | 0.55 ± 0.11 | 0.15 ± 0.08 |
| after one | 0.60 ± 0.11 | 3.00 ± 0.00 | 4.83 ± 0.17 | 0.60 ± 0.11 | 0.00 ± 0.00 |
| no rule | 0.55 ± 0.11 | 5.00 ± 0.00 | 5.00 ± 0.00 | 0.00 ± 0.00 | 0.75 ± 0.10 |
| told (extra) | 0.70 ± 0.11 | 3.14 ± 0.14 | 4.86 ± 0.14 | 0.65 ± 0.11 | 0.15 ± 0.08 |

`after two`, by what the network had written: on the 13 seeds where the rule was read, the third door is opened
on 0.85 ± 0.10, each time in three attempts (the door, the key never tried, the door) and with no coin fetched;
on the 7 others (a door lost earlier, so one success or none) it is opened on 2, in five attempts.

The three episodes in turn, attempts when solved (and the share solved):

| condition | episode 1 | episode 2 | episode 3 |
|---|---|---|---|
| after two | 3.71 ± 0.24 (0.85 ± 0.08) | 4.38 ± 0.24 (0.80 ± 0.09) | 3.31 ± 0.21 (0.65 ± 0.11) |
| after one | 3.71 ± 0.24 (0.85 ± 0.08) | 3.00 ± 0.00 (0.70 ± 0.11) | 3.00 ± 0.00 (0.60 ± 0.11) |
| no rule | 3.71 ± 0.24 (0.85 ± 0.08) | 4.38 ± 0.24 (0.80 ± 0.09) | 5.00 ± 0.00 (0.55 ± 0.11) |
| told (extra) | 3.11 ± 0.11 (0.90 ± 0.07) | 3.00 ± 0.00 (0.75 ± 0.10) | 3.14 ± 0.14 (0.70 ± 0.11) |
| search with no repeat | 3.70 ± 0.22 | 4.40 ± 0.21 | 4.80 ± 0.14 |

The second episode is solved in three attempts on 0.70 ± 0.11 of the seeds `after one` against 0.25 ± 0.10
`after two` (there, the seeds where the key left happens to be seen before the coin).

Questions (ms from the start of the loop to its end, `after two`): the goal 895 ± 10; the question that ends with
no answer on DOOR, no rule held, 2499 ± 39; the one that ends on KEY, by the rule, 3083 ± 94; where the thing
picked is, 885 ± 11. The network says it does not know on 0.98 ± 0.01 of the questions asked with the way shut.

**The base loses episodes, in every condition alike.** An episode is solved 0.85, then 0.80, then 0.55 to 0.70
of the time, with the rule told as with the rule induced or none (`told`: 0.90, 0.75, 0.70), and all three on
0.45 to 0.55 of the seeds. These are L81.2's losses (0.75 solved there), met three times in a row: walks that do
not stop on a token (6 to 7 a condition), a call of the kind that nothing answers (`nothing to try`, 5 to 7 with
a rule), loops that do not end (2 to 3), and three seeds (101, 108, 112) where the thing picked is not the first
of its rule in every condition. None is traced here. On the twelve tuning seeds they were rarer (two episodes
lost of 36). What this experiment adds is to be read on the seeds where its premises hold: the rule written 13
times of 14 when two doors were opened, never otherwise, and used whenever it is there.

## Predictions

- **Generalisation is a step, not a slope.** Before the rule the cost of a door is that of a search among
  everything at hand (3.71 then 4.38 attempts, the search with no repeat to within its error); from the success
  that writes it, three attempts, the minimum, on every episode solved (`after one`: 3.00 ± 0.00 on episodes 2
  and 3; `after two`: 3.00 ± 0.00 on the 11 solved with the rule). The number of successes before the step is
  one parameter (a latch on the kind): one or two here, each giving its curve.
- **Without the rule, experience does not transfer.** Each door's fact is written on that door (L79) and the
  third door is searched as the first was: 5.00 ± 0.00 attempts, the coin fetched on 0.75 ± 0.10 of the seeds,
  never in three attempts. Two facts about individuals are no knowledge about a third.
- **A rule induced serves as a rule told.** Read from the kind 13 times of 14 when due (told: 20 of 20); the
  third door then opened in 3.00 attempts against 3.14 ± 0.14 told, the question it answers taking the same time
  (3083 ± 94 ms against 3152 ± 75 told).
- **Knowing the rule makes the question longer, and the search shorter.** With no rule the question ends one
  step earlier, on DOOR (2499 ± 39 ms); with the rule it goes on to KEY (3083 ± 94 ms, about 600 ms more, one
  step of the loop). What is saved is two attempts of about 25 s each. Both ends are "not known", with different
  contents: what opens a door is not known, or where a key is.
- **The rule is written where the question failed.** No part of the circuit names DOOR: the rule goes to the
  token the last unanswered question ended on with `opened by` still to ask, which is the door's kind because
  the question climbed there. The same success in a world where the door has no kind would leave only L79's
  fact (not run).
- **What a thing is, is read from memory, not seen again.** The kind of the key that worked comes from its own
  `is a` link, read 0.2 s after the door opened; with the deduction of L81 lesioned there would be no kind to
  generalise over (not run here: L81's `no deduction` already leaves every thing without a kind).

Against human few-shot generalisation, what can be said and what cannot: people often generalise a relation
between kinds from one or two instances, and a second, different instance is what classically turns a solved
case into a schema (see Positioning); the step after one or two successes, and the absence of transfer without
an abstraction, are of that shape. But nothing here is graded (a rule is there or not, held with no confidence),
nothing weighs a counter-example, and the number of successes needed is set by hand, not derived from the
alternatives the examples rule out, which is what the Bayesian accounts explain. No human data is fitted.

## How it was tuned, and what was traced

No value was searched; the weights are L81.2's and the libraries', the new parts take the values of the parts
they resemble (the register's floor is lib/kinds's reach floor, the ticks 150 to 200 ms as L81's `decide`).
Tuning seeds: one seed at first, then four on the three conditions, then twelve on `after two` (10 of 12 with the
rule written and the third door opened in three attempts; the two others lost an earlier episode in the base).
The report seeds were run once.

Traced on the tuning seeds, in the order met:

- *Two identities more that shared two units with a link read under another key*: a door's `at` link, read
  under `opened by`, reached the token of the door not yet shown, and the first question about a door never
  ended (seed 0). Two shared units reach a token, whatever the floor at three says (a floor of 27 for 22 changed
  nothing). The sixteen identities of the libraries share one unit at most under every pair of keys; 64 units do
  not hold eighteen such (26 pairs of units at best for each one added), so the two added were annealed against
  the links this experiment stores and the keys it reads them with.
- *The rule's question left ended*: asked of DOOR before the third door is shown, it left the loop ended and the
  token it started from writing (a conclusion is stored while the loop is ended): DOOR took the links of the
  things shown next, and the third key's own links were half written (seed 1). The question is let go before
  anything is shown.
- *A protocol's variable named as a population hides it* (`used`, `shown`): renamed.

Not traced: a slot that holds the definition's `opened by` again beside the name (tuning seed 11: the loop does
not end), and the base's losses above.

## Positioning

A rule over kinds obtained from a few instances is the subject of a large literature on human generalisation from
few examples (one-shot and few-shot concept learning, Lake, Salakhutdinov and Tenenbaum 2015; word learning as
Bayesian inference, where the breadth of the generalisation narrows with the number of consistent examples, Xu
and Tenenbaum 2007; overhypotheses, Kemp, Perfors and Tenenbaum 2007), and of the older work on learning
relational rules and schemas from examples by structure mapping (Gentner 1983; Gick and Holyoak 1983, where two
analogs induce a schema that one does not). Those models are probabilistic or symbolic. What is ours is narrow:
the rule is one link, written in spiking neurons by the same three-factor write as every fact, on the token the
failed question pointed at, and it is used by the loop of questions with no change. The count of successes is a
latch, not a posterior. These references are cited from memory and are to be checked before this is shown.

## Limits

- The world is built so that the rule is true (any key opens any door). A key that fails does nothing against the
  rule: no counter-example is weighed, and a rule once written is never taken back. In L81.2's world (two keys,
  one of which fits) the same rule would be written at the first success of a key and would still be useful (the
  search is among keys), but this was not run.
- The count is held on the kind of the opener, not on the pair of kinds: two successes of keys on two kinds of
  obstacles would write the rule on the second kind at its first success. One kind of obstacle here.
- The count is one latch: one success or two, not a number, and nothing graded (no rule held with less
  confidence after one success).
- The rule's place and its content are both read from the network's own `is a` links: a door of no kind gets no
  rule (the fact stays on the door, L79's), and a thing of no kind (the coin) cannot found one. Not run as
  conditions.
- The ticks that follow a success are the protocol's; the traits are given, localist and exact (L81; L82 reads
  them from images, not used here).
- Eighteen tokens need two identities more than the sixteen the libraries hold, and 64 units do not hold eighteen
  that are far apart under every pair of keys: the two added are far apart only for the links this experiment
  stores and reads (`circuit.consts`). The capacity of the identity code is met here.
- Not checked on Brian2 (owed before this is shown, as L79 to L81).
