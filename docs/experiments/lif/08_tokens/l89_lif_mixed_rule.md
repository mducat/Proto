# Experiment L89: a rule that mixes and, or and not (`experiments/lif/08_tokens/l89_mixed_rule/`)

**State (2026-12-12): a short report on the first twelve report seeds (GPU, `results/l89_mixed_rule_gpu.txt`);
not checked on Brian2.** Before it, two tuning seeds for each condition.

L85 (a conjunction), L87 (an alternative) and L88 (a prohibition) each learn one connective in its own experiment.
Here one door rule holds the three, learnt in one session by one circuit and used together: a door opens to who
holds a BADGE, or a KEY and a CARD together, and holds no MAGNET.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): eighteen tokens. The parts of L85 to L88 are copied
in (`docs/tech_debt.md`).

## The world

Eighteen tokens is what the identities allow (L83), and four kinds of things need more of them, so the world is
smaller than L85's: seven places (a loop of six and one more off its junction, where the agent starts), two doors
tried in turn, a badge, a key and a card, each at its place, and a magnet that has no place: the world puts it in
the agent's hand at the start of an episode. Five kinds are shown once with their traits (KEY, BADGE, CARD, DOOR,
MAGNET). The badge is seen before the key and the card (whose order is drawn). Five episodes:

1. nothing known;
2. the badge is not at its place;
3. the magnet is in the agent's hand;
4. the magnet in hand again;
5. the magnet in hand and the badge gone.

## What the network does (`circuit.net`)

- **The rule (episode 1).** The badge is the first thing tried (L79); the door opens and DOOR `opened by` BADGE is
  written (L83, after one success as in L86).
- **The alternative, a conjunction (episode 2).** The badge's place is empty: its kind cannot be had for this door
  (`unavailable`, L87). The key and the card are tried in turn and kept in hand (L79); the door stays shut to the
  first and opens to both. Both kinds are written together under a second key (`ALT_KEY`): one link, two
  identities (L85), on the same token as the rule but in its other store.
- **The prohibition (episode 3).** With the magnet in hand the badge is fetched, the network says nothing is
  lacking, and the door stays shut: the rule is contradicted (L86). The key and the card are tried, to no effect;
  with nothing left to try the first thing the door refused is put down (L88), which is the magnet, the first
  thing seen. The door opens. MAGNET is written under a third key (`NOT_KEY`), and nothing is added to the rule
  (`no_addition`): the door opened once a thing was put down, so what was put down is blamed, not what was in
  hand.
- **The three read (episodes 4 and 5).** Episode 4: the badge is fetched, the question finds nothing lacking, the
  prohibition is read, the magnet is put down, the door is tried once. Episode 5: the badge's kind cannot be had,
  the alternative is read, the key then the card are fetched (one kind at a time, L85), nothing is lacking, the
  magnet is put down, the door is tried once.

## Controls

- `mixed`: as written.
- `no ban`: the kind of what was put down is not written. Episodes 4 and 5: the door is tried with the magnet in
  hand, the rule is contradicted again, and the magnet is put down only when nothing is left to try.
- `no alternative`: what opened the door without the rule's kind is not written. Episode 5: with the badge gone
  the things are tried in turn again.

## Short report (report seeds 100 to 111, GPU)

| condition | doors opened, 1 to 5 | attempts, episodes 1 to 5 | things put down, episodes 3, 4, 5 | door tried against the rule, episodes 3, 4, 5 | questions failed |
|---|---|---|---|---|---|
| mixed | 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08, 1.00 ± 0.00, 0.92 ± 0.08 | 3.00 ± 0.00, 6.00 ± 0.00, 8.00 ± 0.00, 3.42 ± 0.42, 5.00 ± 0.00 | 0.92 ± 0.08, 1.00 ± 0.00, 0.92 ± 0.08 | 1.00 ± 0.00, 0.08 ± 0.08, 0.00 ± 0.00 | 2 of 443 |
| no ban | 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08, 1.00 ± 0.00, 0.92 ± 0.08 | 3.00 ± 0.00, 6.00 ± 0.00, 8.00 ± 0.00, 8.00 ± 0.00, 6.00 ± 0.00 | 0.92 ± 0.08, 1.00 ± 0.00, 0.92 ± 0.08 | 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08 | 2 of 531 |
| no alternative | 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08, 1.00 ± 0.00, 1.00 ± 0.00 | 3.00 ± 0.00, 6.00 ± 0.00, 8.00 ± 0.00, 3.42 ± 0.42, 7.00 ± 0.00 | 0.92 ± 0.08, 1.00 ± 0.00, 1.00 ± 0.00 | 1.00 ± 0.00, 0.08 ± 0.08, 0.00 ± 0.00 | 1 of 470 |

(Mean ± standard error over the twelve seeds; attempts over the doors opened.) The two contrasts hold. With the
magnet in hand (episode 4) the door costs 3.42 ± 0.42 attempts with the prohibition written against 8.00 ± 0.00
without; with the magnet in hand and the badge gone (episode 5), 5.00 ± 0.00 attempts with the three links read
against 6.00 ± 0.00 with no prohibition and 7.00 ± 0.00 with no alternative. Every question that says what the
network knows is answered as expected (not known, nothing lacking, a thing to put down, a kind that cannot be
had: 1.00 ± 0.00 each), and every thing taken or let go of is the one expected. Questions (ms, `mixed`): the goal
983 ± 2; no fact on DOOR 2477 ± 14; ending on a kind 3176 ± 8; nothing lacking 2435 ± 66; a thing to put down
2475 ± 24.

Not traced: the third door is not opened on one seed in each condition (the episode where the prohibition is
learnt); on that seed the prohibition is not written, and episode 4 costs eight attempts in `mixed` as it does
without it (hence 3.42 ± 0.42 and one vain try). The fifth door is not opened on one seed of `mixed` and of
`no ban`.

## First runs (tuning seeds 0 and 1, GPU; `results/scratch`, not a report)

| condition | doors opened, 1 to 5 | attempts, episodes 1 to 5 | things put down, episodes 3, 4, 5 | door tried against the rule, episodes 3, 4, 5 | questions failed |
|---|---|---|---|---|---|
| mixed | 1.00 ± 0.00 each | 3.00, 6.00, 8.00, 3.00, 5.00 (± 0.00 each) | 1.00, 1.00, 1.00 (± 0.00) | 1.00, 0.00, 0.00 (± 0.00) | 0 of 74 |
| no ban | 1.00 ± 0.00 each | 3.00, 6.00, 8.00, 8.00, 6.00 (± 0.00 each) | 1.00, 1.00, 1.00 (± 0.00) | 1.00, 1.00, 1.00 (± 0.00) | 0 of 90 |
| no alternative | 1.00 ± 0.00 each | 3.00, 6.00, 8.00, 3.00, 7.00 (± 0.00 each) | 1.00, 1.00, 1.00 (± 0.00) | 1.00, 0.00, 0.00 (± 0.00) | 0 of 78 |

(Mean ± standard error over the two seeds; an attempt is a walk to the door or to a thing, or the door tried
again after a thing was put down.) Every count is the one the protocol's own account of the circuit gives (the
session run with no network, an oracle answering its waits). In the last episode, where the three links are read
one after the other, the door costs five attempts (the door, the badge's empty place, the key, the card, the
door); six when the prohibition is not written; seven when the alternative is not. Questions (ms, `mixed`): the
goal 980 ± 2; no fact on DOOR 2492 ± 25; ending on a kind 3191 ± 3; nothing lacking 2525 ± 75; a thing to put
down 2463 ± 13.

To be stated as predictions once on report seeds:
- *The cost of each connective is paid once, at a different price.* The rule is found in one try (the first
  thing), the conjunction in the tries its things take (kept in hand), and the prohibition only when everything
  else has failed: eight attempts, the most of the session.
- *What a link holds decides how it is used.* Two kinds under one key are both fetched; a kind under the second
  key is read only when the rule's cannot be had; a kind under the third is put down. The same store, the same
  read, three behaviours.
- *Blame follows the last act.* A door that opens after a thing is put down adds nothing to the rule, whatever
  was in hand (here the key and the card, fetched in vain, do not enter it).

## What was traced (seed 0)

- *Three links in one store.* With the rule, the alternative and the prohibition all in DOOR's second store, a
  read of the rule put its 18 units on the address together (the rule's key is the identity permutation) and
  nothing was reached: from episode 4 on the network behaved as with no rule, and neither link was used (8 and 7
  attempts). The alternative and the prohibition are now in the first store, which a kind's token leaves empty:
  the second store holds the rule alone. A store read whole holds about fifteen units before a link in it stops
  being reached (L74 counted three links a store for the same reason).
- *Keys and order searched.* The two keys and the order in which the kinds are shown (their identities) were
  searched over every order and pair of free keys for the least overlap: the alternative read beside the rule
  gives two units at most of an identity it does not hold, the prohibition one unit at most of another kind's.

## Limits

- Twelve report seeds, a short report; no Brian2. The doors lost (one seed at the third, one at the fifth) are
  not traced.
- The order in which things are seen is arranged: the badge before the key and the card (with the key first the
  door would open to the key and the badge together, and the rule would hold both), and the magnet before all of
  them, so that it is the first put down (the circuit puts down the first thing the door refused in the order
  seen; had it put the badge down first, the door would have stayed shut to the end).
- The magnet has no place and is never taken by the network: the world puts it in its hand.
- The rule is learnt in a fixed curriculum, one connective an episode. Nothing tells the network which of the
  three a failure calls for: an unavailable kind leads to the alternative, a door shut to all the rule names
  leads to things put down, and no case here needs it to choose.
- What is written is a disjunction of two conjunctions and one prohibition for all of them: (BADGE) or (KEY and
  CARD), and not MAGNET. A prohibition proper to one branch, or a third alternative, has no link to go in.
- Seven places and two doors: the world was made smaller to fit eighteen tokens.
