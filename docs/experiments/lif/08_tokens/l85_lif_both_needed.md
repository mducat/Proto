# Experiment L85: a door that needs two things (`experiments/lif/08_tokens/l85_both_needed/`)

**State (2026-12-11): a short report on the first 12 report seeds (100 to 111, GPU, `results/l85_both_needed_gpu.txt`),
after eight tuning seeds; not checked on Brian2.**

In L83 the network writes a rule on kinds from a few successes: DOOR `opened by` KEY. One thing opens a door there.
Here a door has a condition: it opens to who holds a KEY **and** a CARD, and stays shut to one of the two alone.
Nothing is told of what opens what. The rule the network writes must name both kinds, and using it must mean
fetching both before the door is tried.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): 288,900 neurons, eighteen tokens. L83's parts are
copied in (`docs/tech_debt.md`).

## The world

L83's ring of eight places round a centre. Three kinds are shown once with their traits (KEY, CARD, DOOR; three
traits each, of ten). Three doors, a key, a card and a coin (which shares a trait with a key and one with a card,
and is of no kind), each at its place; all three things can be taken, and are seen in an order drawn. A door opens
when the agent stands at it holding the key and the card; once through, the things go back to their places. Three
episodes, one door each; the third door is shown only after the second episode.

The things go back rather than stay in the lock (L83) because the session is already at eighteen tokens, where the
identity code is full (L83's doc): a second key and a second card would be two tokens too many.

## What the network does (`circuit.net`)

Until a door opens, everything is L79's search: a thing is fetched, the door tried with it, the thing kept in hand
(`refused`: in hand, and the way still shut), the next one fetched. What is added:

- **The kinds in hand when the door opened, read back at once.** On the tick `consider`, the ports of everything
  fetched for this door fire together; their `is a` links come on the layer superposed, and each kind whose
  identity is there whole is latched (`opened_with`). The coin has no such link and adds nothing.
- **The rule is the kinds in hand at this opening and at one before** (`backed = opened_before & opened_with`):
  what one opening had by chance is left out. Their identities go together, permuted by the key of `opened by`,
  onto the layer links are written from, and the token where the fact was missing (DOOR, as in L83) opens its
  port: one link that holds two identities.
- **Read, the link reaches two tokens; the first shown is taken** (`claim`, `outranked`), so the question about
  the next door ends on KEY, with its place to ask: the key is fetched (L81.2's call of the kind).
- **A kind whose thing is in hand is no longer reached** (`provided`, set when the world says the thing sought is
  held; it holds off that token's relay of the address). One thing fetched does not let go of the obstacle
  (`resolved until kind_sought`): the question about the door is asked again, and the same link now reaches CARD.
- **With every kind provided the question reaches nothing more** and ends on DOOR with `opened by` still to ask,
  as it does with no rule; but something is provided, so this end is not "not known": the network says
  `equipped` in place of `doubt`, lets go of the obstacle, and the goal is asked. Only then is the door tried.

L79's fact on the door itself (which thing opened it) is not written here: two things' identities beside the
door's `at` crowd its store, and the fact serves no later question.

## Controls

- `one kind`: only the thing fetched last is considered (L83's rule). The rule names one kind; the agent comes to
  the third door with that thing alone, the door stays shut, and nothing more is fetched.
- `no rule`: the port of the token where the fact was missing never opens for the rule.
- `after one` (extra): the rule after one opening.

That one of the two alone does not open a door is the world's rule; each run counts the times the door was tried
so (`alone_e`).

## Short report (report seeds 100 to 111, GPU)

(Mean ± standard error over the twelve seeds.)

| condition | doors opened, 1, 2, 3 | attempts, doors 1, 2, 3 | third door in four attempts | third door tried with one thing alone | coins fetched, door 3 | questions failed |
|---|---|---|---|---|---|---|
| both | 1.00, 1.00, 1.00 ± 0.00 | 6.33 ± 0.28, 6.33 ± 0.28, 4.25 ± 0.25 | 0.92 ± 0.08 | 0.17 ± 0.17 | 0.08 ± 0.08 | 4 of 262 |
| one kind | 1.00, 1.00, 0.08 ± 0.08 | 6.33 ± 0.28, 6.33 ± 0.28, 7 (one seed) | 0.00 | 1.08 ± 0.08 | 0.08 ± 0.08 | 16 of 273 |
| no rule | 1.00, 1.00, 1.00 ± 0.00 | 6.33 ± 0.28, 6.33 ± 0.28, 6.33 ± 0.28 | 0.00 | 1.50 ± 0.15 | 0.67 ± 0.14 | 0 of 276 |

The first two doors cost what a search with no repeat costs on each seed (5 attempts when the key and the card are
seen before the coin, 7 otherwise: `search` equals `attempts` on the 36 runs). With the rule of two kinds the third
door is opened on the 12 seeds, in four attempts on 11; with a rule of one kind it stays shut on 11; with no rule
it is opened by the same search as the first two (6.33 against 4.25 attempts). The rule is read after the second
door on every seed of every condition that writes one.
One seed of `both` takes seven attempts at the third door, tries it twice with one thing and fetches the coin; in
that condition one "nothing lacking" and three "not known" are not what was expected (4 questions of 262, no
cause found by the triage). The same count in `one kind` (one "nothing lacking", four "not known", and the one
seed that opens the third door, in seven attempts) says it is the same seed in both: read from the measures, the
question that should have ended "nothing lacking" ended "not known", and the network went back to trying what the
door had not refused, which opens the door all the same. Not traced on the network (the run kept no rows).
Questions (ms, `both`): the goal 985 ± 1; no fact on DOOR 2514 ± 11; ending on a kind 3019 ± 154; nothing lacking
2582 ± 63.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

Seeds 0 to 7 for `both`, seed 0 for the controls:

| condition | seeds | doors opened | attempts, doors 1, 2, 3 | third door tried with one thing alone | questions failed |
|---|---|---|---|---|---|
| both | 0 to 7 | 3 of 3 on the eight | 5.50 ± 0.33, 5.50 ± 0.33, 4.00 ± 0.00 | never | 0 of 160 |
| no rule | 0 | 3 of 3 | 5, 5, 5 | once | 0 of 19 |
| one kind | 0 | 2 of 3 | 5, 5, not opened | once, then given up | the third door only |

(Mean ± standard error over the seeds.) A search with no repeat takes five attempts when the key and the card are
seen before the coin (the door, a thing, the door, a thing, the door: six seeds of the eight) and seven when the
coin comes before the second of the two (two seeds: the coin is then in hand when the door opens, and is left out
of the rule, being of no kind). `both`: the first two doors cost what that search costs on every seed; the rule is
read after the second door on the eight seeds; the third door is opened in four attempts, the minimum (the door,
the key, the card, the door), on the eight, no coin fetched, each kind sought said "not known" and the end "nothing
lacking" said once. `one kind`: the rule names one kind, its thing is fetched, the network says nothing is
lacking, the door stays shut, it says so again, and the episode ends there (the walk from the door to the door
does not stop on a token).
Questions (ms, `both`, seeds 2 to 7, mean and standard error over the seeds): the goal 985 ± 4; no fact on DOOR
2483 ± 35; ending on a kind 3196 ± 25; nothing lacking 2400 ± 71.

To be stated as predictions once measured on report seeds: the cost of a door falls from a search to the number of
things the rule names plus two walks; the door is never tried with a part of what the rule names; the question
that finds nothing lacking takes the time of the one that finds no rule (it ends the same way, on DOOR: 2400 ± 71
against 2483 ± 35 ms here); a rule that names one kind of two fails in a way a search does not (it stops, where the
search goes on and opens the door).

## What was traced

- *The kind sought lit again after it was let go* (seed 0, the first run): `sought` was cleared by the 200 ms of
  `recall` (L83's line), fell silent and came back 150 ms later by its slow recurrence. With the key in hand and
  CARD sought, KEY was sought too: both kinds were called at once, three doors answered the call beside the two
  things (ten units on `kind_id`, two of them DOOR's), a door was picked; and at the end the obstacle was not let
  go, since a kind was still sought. `sought` is now cleared by `clear_wave` too (400 ms, at the next question's
  start). L83 and L84.2 hold the same line; there one kind only is ever sought, so it changed nothing seen.

## Limits

- A short report (12 report seeds), no Brian2. One seed of the 12 falls back to the search at the third door (not traced).
- The distractor is of no kind, so it cannot enter a rule; the intersection over two openings, which would leave
  out a distractor that has a kind, is not put to the test. A nineteenth token does not fit the identity code.
- Which kinds may be reached together is tied to `opened_before`: a rule told (L69) with two kinds would not be
  read by this circuit.
- If the read of the rule fails with one kind provided, the end is taken for "nothing lacking" and the door is
  tried with one thing.
- A conjunction only: no "A or B", no "A and not B"; no counter-example is weighed (L83's limit).
- The ticks after an opening are the protocol's; traits are given (L81).
