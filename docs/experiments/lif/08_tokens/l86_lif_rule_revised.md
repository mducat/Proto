# Experiment L86: a rule revised by a counter-example (`experiments/lif/08_tokens/l86_rule_revised/`)

**State (2026-12-11): a short report on the first twelve report seeds (GPU, `results/l86_rule_revised_gpu.txt`);
not checked on Brian2.** Before it, two tuning seeds for each condition.

L83 and L85 name the same limit: a rule, once written, is never put in doubt. Here a rule written too early is
contradicted by the world, and the network completes it. The first door opens to a KEY alone, and the network
writes DOOR `opened by` KEY at that opening. The second door needs a KEY **and** a CARD: the rule sends the network
to it with the key, the door stays shut, and the rule has to be given up for this door, the search taken up again,
and the rule written again with what opened the door.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): 289,080 neurons, eighteen tokens. L85's parts are
copied in (`docs/tech_debt.md`), with one more: the rule contradicted.

## The world

L85's: a ring of eight places round a centre, three doors, a key, a card and a coin (of no kind), each at its
place; once through a door the things go back to their places. The kinds KEY, CARD and DOOR are shown once with
their traits and nothing is told of what opens what. Door 1 opens to who holds the key; doors 2 and 3 need the key
and the card. The key and the coin are shown before the first episode (in an order drawn), the card after it, the
third door after the second episode. Three episodes, one door each.

## What the network does (`circuit.net`)

- **Episode 1, no rule.** The door bars the way, the question on DOOR finds no fact, things are tried in turn
  (L79). At the opening the kinds of everything in hand are read back from the things' own `is a` links (L85) and
  written on DOOR under `opened by`. One opening is enough here (L85 waits for two and keeps their intersection):
  the rule says KEY.
- **Episode 2, the rule contradicted.** The question ends on KEY, the key is fetched, the question asked again
  finds nothing lacking (`equipped`), and the door is tried. It stays shut. `said_equipped` (the network said
  nothing was lacking, for this door) with `blocked` (the world: the way is shut) sets `rule_short`, kept until
  the goal is let go. From then on `nothing_lacking` is silenced: the same question on DOOR ends "not known"
  (`doubt`) as when there is no rule, no kind is sought, and the things the door has not refused are tried in
  turn, the key kept in hand. The key is not let go and not fetched again: what the rule named is kept, the rule
  is treated as short, not as wrong.
- **The rule completed.** When the door opens the kinds in hand are read back as in episode 1 (KEY and CARD; the
  coin, fetched on the way, has no kind) and written on DOOR under `opened by` where the question had ended with
  nothing more to reach. The synapses of KEY's identity are there already; CARD's are added. The link then holds
  two identities, as L85's.
- **Episode 3.** As L85's third door: the key, the card, "nothing lacking", the door.

## Controls

- `revised`: as written.
- `no revision`: `rule_short` silences nothing. After the door stays shut the question still finds nothing
  lacking; the protocol ends the episode when it is said twice in a row. The rule stays KEY, and the third door
  fails the same way.

## Short report (report seeds 100 to 111, GPU)

| condition | doors opened, 1, 2, 3 | attempts, doors 1, 2, 3 | door tried with all the rule named, and shut (doors 2, 3) | coins fetched (doors 2, 3) | rule read after door 2 | questions failed |
|---|---|---|---|---|---|---|
| revised | 1.00 ± 0.00 each | 4.17 ± 0.30, 7.00 ± 0.00, 4.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00 | 0 of 254 |
| no revision | 1.00 ± 0.00, 0.00 ± 0.00, 0.08 ± 0.08 | 4.17 ± 0.30, none, 7.00 (one seed) | 1.00 ± 0.00, 1.08 ± 0.08 | 0.00 ± 0.00, 0.17 ± 0.11 | 1.00 ± 0.00 | 31 of 242 |

(Mean ± standard error over the twelve seeds.) `revised` is as on the tuning seeds, with no question failed: the
second door costs seven attempts on every seed, one of them the vain visit, and the third the minimum of four, the
card never fetched alone and no coin. Questions (ms): the goal 982 ± 2; no fact on DOOR 2475 ± 31; ending on a
kind 3197 ± 14; nothing lacking 2465 ± 32. `no revision`: the second door is opened on no seed and the third on
one of twelve; of its 31 failed questions 23 are the two doors themselves. On the seed that opens the third door,
and on a few others, the network said it did not know where "nothing lacking" was expected (`ready` 0.90 ± 0.07),
and fell back on the search: not traced.

## First runs (tuning seeds 0 and 1, GPU; `results/scratch`, not a report)

| condition | doors opened, 1, 2, 3 | attempts, doors 1, 2, 3 | door tried with all the rule named, and shut (doors 2, 3) | coins fetched (doors 2, 3) | rule read after door 2 | questions failed |
|---|---|---|---|---|---|---|
| revised | 1.00, 1.00, 1.00 ± 0.00 | 4.00 ± 1.00, 7.00 ± 0.00, 4.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 1.00 | 0 of 42 |
| no revision | 1.00, 0.00, 0.00 ± 0.00 | 4.00 ± 1.00, none, none | 1.00 ± 0.00, 1.00 ± 0.00 | 0.00, 0.00 | 1.00 | the two doors only, of 40 |

(Mean ± standard error over the two seeds.) `revised`: the second door takes seven attempts on both seeds (the
door, the key, the door shut to the rule, the coin, the door, the card, the door) and the third four, the
minimum, no coin fetched, never tried with one thing alone. Questions (ms): the goal 979 ± 4; no fact on DOOR
2500 ± 0; ending on a kind 3175 ± 8; nothing lacking 2525 ± 25.

To be stated as predictions once on report seeds:
- *What a counter-example costs.* The second door costs one vain visit and then the search over what is left: the
  thing the rule named is not tried again (it is in hand, and refused), so the cost is that of L79's search over
  the other things, here the coin before the card (the order seen). A learner that threw the rule away would
  fetch the key again; one that kept believing it stops (the control).
- *An early rule is paid once.* Writing after one opening gives a rule a door sooner than L85 (which waits for
  two), and a wrong one costs one vain visit at the first door that contradicts it.
- *The revision only adds.* The rule after revision is the union of what it named and what was in hand at the
  opening. A thing of a kind fetched by chance before the door opens would enter the rule and stay (L85's
  intersection is what removes it; the two are not combined here).

## What was traced

- *A place written into the rule* (seed 0, the first run): the door's opening is shown (`opened`, which holds
  back reading), then after a gap the kinds in hand are read (`consider`). In the gap the token the agent stands
  on was read again, its port was still open for the first 100 ms of `consider`, and its links came on the layer
  with the things' `is a` links: a place's token lit among the kinds held, and entered the rule (three
  identities). The rule then led to that place, and the third door was opened by search (7 attempts). `opened` is
  now held until the kinds are read (`circuit.protocol`). L85 has the same gap; there a kind must be in hand at
  two openings, which hides a token that comes once (`docs/tech_debt.md`).

## Limits

- Two tuning seeds for each condition; no report seeds, no Brian2.
- The revision adds and never removes: a rule that names too much (a kind in hand by chance) is not corrected,
  and a rule that is wrong rather than short (the door needs a CARD, the rule says KEY) would end naming both.
- `rule_short` is kept for the door in hand only (cleared with the goal): what is carried to the next door is the
  rule as written again, not that it was once wrong.
- One rule on DOOR for doors that differ: after the revision the first door, which a key alone opens, would be
  approached with both things. Doors of two kinds would need more tokens than the identity code holds (eighteen).
- The contradiction is read from the world's `blocked` after the network's own "nothing lacking"; a door tried
  before that (the first visit of each episode) contradicts nothing.
