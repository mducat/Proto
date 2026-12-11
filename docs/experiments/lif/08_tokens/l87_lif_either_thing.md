# Experiment L87: a door that opens to either of two things (`experiments/lif/08_tokens/l87_either_thing/`)

**State (2026-12-11): a short report on the first twelve report seeds (GPU, `results/l87_either_thing_gpu.txt`);
not checked on Brian2.** Before it, two tuning seeds for each condition.

L85's rule is a conjunction: a door needs a KEY **and** a CARD, and the rule is one link that holds both kinds.
Here a door opens to a KEY **or** a CARD. The two cannot be stored the same way, or the network would fetch both.
The alternative is written apart: a second link of DOOR, under a key of its own, which the question reads only
when a kind the rule names cannot be had. Whether what opened a door joins the rule or stands beside it is
decided by what was in hand: the door opened *without* a kind the rule names, so that kind was not needed.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): 302,300 neurons, eighteen tokens. L85's and L86's
parts are copied in (`docs/tech_debt.md`).

## The world

L85's ring of eight places round a centre, three doors, a key, a card and a coin (of no kind). Every door opens
to who holds a key or a card. The kinds KEY, CARD and DOOR are shown once with their traits; nothing is told of
what opens what. The card is shown after the first episode. Four episodes (the fourth is the first door again):

1. the key is there: the door is opened by trying, with the key;
2. the key is not at its place;
3. the key is not at its place;
4. the key is there again, and the card too.

## What the network does (`circuit.net`)

- **A thing found gone.** The agent goes for a thing and the world answers `missing` at its place. The thing's
  token keeps `gone` (until the goal is let go) and no longer answers a call or a search.
- **A kind that cannot be had.** A kind is sought, it is called, and at the tick a thing is taken no thing answers
  (`nobody`): the kind's token keeps `unavailable` for this door, and the rule's link no longer leads to it. The
  protocol reads `nobody` and asks the question again instead of starting a walk.
- **The alternative read.** While a kind is unavailable (`rule_fails`), asking `opened by` also reads the same
  token's second store under `ALT_KEY`. Only a kind that was in hand at an opening is reached that way.
- **The alternative written.** At an opening the kinds in hand are read back (L85). With no kind unavailable they
  are written under `opened by` (the rule, L83). With one unavailable they are written under `ALT_KEY`: the door
  opened without what the rule names.
- **Episode 2.** The question ends on KEY; the key's place is empty; KEY is called, nobody answers; the question,
  asked again, reads an alternative that is empty and ends "not known"; the coin, then the card are tried (L79).
  The door opens with the card in hand: CARD is written as the alternative.
- **Episode 3.** The key's place, empty; KEY called, nobody; the question now ends on CARD, by the alternative;
  the card is fetched, nothing is lacking, the door opens. Four attempts, no coin.
- **Episode 4.** The key is fetched, nothing is lacking (the alternative is not read), the door opens: three
  attempts, the card left where it is.

## Controls

- `either`: as written.
- `added`: what opened the door is added to the rule's own link whatever was in hand (L86's revision). The rule
  then reads KEY and CARD. Episode 3 goes the same way (KEY unavailable, CARD reached). In episode 4 both things
  are fetched: the same two kinds, stored together, are a conjunction.
- `no alternative`: nothing is written when the door opens without the rule's kind. Episode 3 is a search again.

## Short report (report seeds 100 to 111, GPU)

| condition | doors opened, 1 to 4 | attempts, episodes 1, 2, 3, 4 | things fetched, episodes 3, 4 | coins, episodes 2, 3 | questions failed |
|---|---|---|---|---|---|
| either | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08 | 4.00 ± 0.30, 6.00 ± 0.00, 4.17 ± 0.17, 3.00 ± 0.00 | 1.08 ± 0.08, 0.92 ± 0.08 | 1.00 ± 0.00, 0.08 ± 0.08 | 2 of 312 |
| added | 1.00 ± 0.00 each | 4.00 ± 0.30, 6.00 ± 0.00, 4.17 ± 0.17, 3.92 ± 0.08 | 1.08 ± 0.08, 1.92 ± 0.08 | 1.00 ± 0.00, 0.08 ± 0.08 | 2 of 326 |
| no alternative | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08 | 4.00 ± 0.30, 6.00 ± 0.00, 6.00 ± 0.00, 3.00 ± 0.00 | 2.00 ± 0.00, 1.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 1 of 326 |

(Mean ± standard error over the twelve seeds; attempts over the doors opened.) The two contrasts hold as on the
tuning seeds. With the key gone a second time (episode 3) the alternative is read and the card fetched at once:
4.17 ± 0.17 attempts against 6.00 ± 0.00 when it is not written. With the key back (episode 4) the key alone is
fetched, 0.92 ± 0.08 thing, against 1.92 ± 0.08 when the card was added to the rule's own link. Questions (ms,
`either`): the goal 982 ± 2; no fact on DOOR 2477 ± 16; ending on a kind 3172 ± 8; nothing lacking 2498 ± 25.
Not traced: on one seed of `either` the coin is fetched once in episode 3 (one question ended "not known" where
the alternative was expected), and the fourth door is not opened on one seed of `either` and of `no alternative`.

## First runs (tuning seeds 0 and 1, GPU; `results/scratch`, not a report)

| condition | doors opened, 1 to 4 | attempts, episodes 1, 2, 3, 4 | things fetched, episodes 3, 4 | coins, episodes 2, 3 | questions failed |
|---|---|---|---|---|---|
| either | 1.00 each ± 0.00 | 4.00 ± 1.00, 6.00 ± 0.00, 4.00 ± 0.00, 3.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 0 of 52 |
| added | 1.00 each ± 0.00 | 4.00 ± 1.00, 6.00 ± 0.00, 4.00 ± 0.00, 4.00 ± 0.00 | 1.00 ± 0.00, 2.00 ± 0.00 | 1.00 ± 0.00, 0.00 ± 0.00 | 0 of 54 |
| no alternative | 1.00 each ± 0.00 | 4.00 ± 1.00, 6.00 ± 0.00, 6.00 ± 0.00, 3.00 ± 0.00 | 2.00 ± 0.00, 1.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 54 |

(Mean ± standard error over the two seeds.) The two contrasts are where they were expected: with the key gone,
the alternative saves the search (4 attempts against 6, no coin); with both things there, one is fetched where
the conjunction fetches two (3 attempts against 4). Every call is read as answered or not as expected, and the
rule read after episode 2 is there in every condition. Questions (ms, `either`): the goal 986 ± 9; no fact on
DOOR 2479 ± 104; ending on a kind 3188 ± 4; nothing lacking 2563 ± 63.

To be stated as predictions once on report seeds:
- *The rule first, the alternative after a failure.* The alternative is not read until the rule's kind has been
  sought and not found: with the key gone, each episode pays one walk to the key's empty place before the card
  is fetched (4 attempts, where a learner that held the two as equals would take 3 half the time). The order of
  learning is kept in the order of trying.
- *Or and and differ by what was in hand.* The same two kinds give one thing fetched or two according to where
  the second was written, and that was decided at one opening by whether the first was in hand.
- *What is forgotten.* That the key is gone is kept for one door only: at the next door its place is visited
  again.

## What was traced (seed 0)

- *The rule half written.* The write was first gated by a conjunction on the tick itself (`generalise` and no
  kind unavailable); it rose late in a tick of 150 ms and the link was not whole. The identities are now sorted
  before the tick onto two buses (`rule_kinds`, `other_kinds`) and `generalise` gates them as before.
- *A population nothing reads is not seen by a wait.* `none_left`, read by the protocol alone, never made a wait
  end; the protocol reads `nobody`, which the circuit uses.
- *The alternative's key read a thing on the door itself.* `opened by` is asked on the door before its kind.
  The door's own links (`at`, the links back), read under `ALT_KEY`, gave three units of the card's token, which
  was reached: the card's place was answered with no rule, and stored as a conclusion. Now only a kind that was
  in hand at an opening is reached under that key (`not_named`).

## Limits

- Two tuning seeds for each condition; no report seeds, no Brian2.
- One alternative of one level: the rule, then what is beside it. A third way would be added to the alternative's
  link and read as a conjunction with the second.
- The alternative is read only after the rule's kind was called in vain: a card nearer than the key is not
  preferred.
- An alternative is written whenever a door opens with a kind of the rule unavailable, whatever opened it: a
  thing of a kind in hand by chance would enter it (L85's intersection over two openings is not applied here).
- `gone` is the world's word (`missing`), given at the place; the network does not see an empty place.
- With L86's revision this makes two readings of a rule that fails (it names too little; its thing is gone);
  they are in two experiments and not combined.
