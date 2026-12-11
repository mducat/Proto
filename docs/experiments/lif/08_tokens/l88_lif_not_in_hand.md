# Experiment L88: a door that opens with a key, but not while a card is held (`experiments/lif/08_tokens/l88_not_in_hand/`)

**State (2026-12-12): a short report on the first twelve report seeds (GPU, `results/l88_not_in_hand_gpu.txt`);
not checked on Brian2.** Before it, two tuning seeds for each condition.

After a conjunction (L85) and an alternative (L87), a negation: a door opens to who holds a KEY and holds **no**
CARD. Until now the network only ever added to what it holds; here it has to put a thing down, find out by doing
so that the door opens without it, keep the kind of what it put down as one not to hold, and use that before
trying the next door.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): 309,540 neurons, eighteen tokens. L85's and L86's
parts are copied in (`docs/tech_debt.md`).

## The world

L85's ring of eight places round a centre, three doors, a card, a key and a coin (of no kind), the card seen
before the key (the order of the three is drawn among the three that allow it). A door opens to who holds a key
and no card. Things taken stay in hand; a thing the network lets go of is put down by the world (`dropped`). Three
episodes, one door each; in the second the card is put in the agent's hand at the start (`handed`).

## What the network does (`circuit.net`)

- **Nothing left to try: a thing is put down.** With no rule the things are tried in turn and kept (L79). The
  card comes before the key, so the door stays shut with all three in hand. At the next call nothing answers
  (`nobody`) and no kind is sought (`stuck`): the first thing the door refused is let go of (`letting_go`, read by
  the world), kept as `set_down`, and the door is tried again where the agent stands. If it stays shut, the next
  is put down.
- **What was put down is written.** When the door opens, the kinds in hand are read back from the things' own
  links (`consider`, L85) and written under `opened by`: KEY. A second read (`reconsider`) gives the kinds of what
  was put down for this door, written on the same token under another key (`NOT_KEY`): CARD. The coin, put down
  or in hand, has no kind and enters neither.
- **Read before the door is tried.** When a later question finds nothing lacking, a tick (`weigh`) reads that
  second link where the question ended and calls its kind, as a kind sought is called. A thing that answers and
  is in hand is let go of (`encumbered`, in place of "nothing lacking"); once it is put down the door is tried.
- **Episode 2.** The card is in hand; the door is seen shut; the key is fetched; the card is put down; the door
  opens: three attempts.
- **Episode 3.** Nothing in hand: the key, the door. Nothing is put down.

## Controls

- `banned`: as written.
- `no ban`: the kinds of what was put down are not written. In episode 2 the door is tried with the key and the
  card and stays shut: the rule is contradicted (L86), the search is taken up again, the coin is fetched, and with
  nothing left to try things are put down in turn until the door opens.

## Short report (report seeds 100 to 111, GPU)

| condition | doors opened, 1, 2, 3 | attempts, episodes 1, 2, 3 | things put down, episodes 1, 2, 3 | door tried against the rule, episode 2 | questions failed |
|---|---|---|---|---|---|
| banned | 1.00 ± 0.00 each | 8.42 ± 0.15, 3.00 ± 0.00, 3.00 ± 0.00 | 1.42 ± 0.15, 1.00 ± 0.00, 0.00 ± 0.00 | 0.00 ± 0.00 | 0 of 262 |
| no ban | 1.00 ± 0.00 each | 8.42 ± 0.15, 6.42 ± 0.15, 3.00 ± 0.00 | 1.42 ± 0.15, 1.42 ± 0.15, 0.00 ± 0.00 | 1.00 ± 0.00 | 0 of 320 |

(Mean ± standard error over the twelve seeds.) As on the tuning seeds, with no question failed in either
condition: with the kind of what was put down written, the card in hand is put down before the door is tried
(3.00 ± 0.00 attempts, no vain try); without it the same door costs 6.42 ± 0.15, after one try against the rule.
Where no card is in hand (episode 3) nothing is put down and the door costs the same three attempts. Every thing
let go of and every thing taken is the one expected. Questions (ms, `banned`): the goal 979 ± 3; no fact on DOOR
2490 ± 12; ending on a kind 3158 ± 16; nothing lacking 2550 ± 28; a thing to put down 2517 ± 15.

## First runs (tuning seeds 0 and 1, GPU; `results/scratch`, not a report)

| condition | doors opened, 1, 2, 3 | attempts, episodes 1, 2, 3 | things put down, episodes 1, 2, 3 | door tried against the rule, episode 2 | questions failed |
|---|---|---|---|---|---|
| banned | 1.00 each ± 0.00 | 8.50 ± 0.50, 3.00 ± 0.00, 3.00 ± 0.00 | 1.50 ± 0.50, 1.00 ± 0.00, 0.00 ± 0.00 | 0.00 ± 0.00 | 0 of 44 |
| no ban | 1.00 each ± 0.00 | 8.50 ± 0.50, 6.50 ± 0.50, 3.00 ± 0.00 | 1.50 ± 0.50, 1.50 ± 0.50, 0.00 ± 0.00 | 1.00 ± 0.00 | 0 of 54 |

(Mean ± standard error over the two seeds; an attempt is a walk to the door or to a thing, or the door tried
again after a thing was put down.) Episode 1 takes eight attempts when the card is the first thing seen (it is
the first put down) and nine when the coin is (the coin is put down first, to no effect). With the second link
the card is put down before the door is tried in episode 2 (3 attempts, no vain try); without it the same door
costs 6.50 ± 0.50. In episode 3 nothing is put down in either condition. Every thing let go of is the one
expected. Questions (ms, `banned`): the goal 990 ± 10; no fact on DOOR 2528 ± 3; ending on a kind 3163 ± 13;
nothing lacking 2525 ± 25; a thing to put down 2525 ± 25 (the same question, read 250 ms later).

To be stated as predictions once on report seeds:
- *A negation is found only when everything else has failed.* The network puts a thing down only when nothing is
  left to take: the first door costs the whole search and then one try for each thing put down, in the order the
  door refused them.
- *What is blamed is what was put down.* Everything set down before the door opened is written as not to hold,
  if it has a kind: a thing put down to no effect would be blamed with the one that mattered (here it is the
  coin, of no kind).
- *The prohibition costs nothing where it does not apply* (episode 3: the same three attempts), and one tick of
  250 ms on each question's end.

## What was traced (seed 0)

- *The door not tried again.* After a thing is put down the agent stands at the door; the walk, asked to go where
  it is, ended on no token. The protocol now tries the door again without a walk.
- *A gate held open by a long signal.* The second link was first read by `nothing_lacking` itself, a long and
  fast signal: the gate let all 64 units through and every thing answered. It is read on a tick of its own
  (`weigh`), before `probe`.
- *Two units of KEY's identity.* Under the key first chosen for the second link (`PERM[2]`), the rule's own link
  read back gave two units of KEY's identity; with CARD's five the key answered the call, was let go of with the
  card, and at the opening KEY was written as not to hold. `PERM[3]` gives one unit at most.

## Limits

- Twelve report seeds, a short report; no Brian2.
- The card is always seen before the key: with the key first the door opens before the card is ever taken, and
  nothing is learnt (that case is L83's).
- The card is put in the agent's hand by the world in episode 2 (`handed`): nothing in this world makes the agent
  pick up a card for a reason of its own.
- A thing is put down where the agent stands and the world takes it back to its place; the network keeps no
  trace of where it is.
- What is not to be held is kept for one kind of door and read only where nothing is lacking; it does not stop
  the agent from taking a card during a search.
- Put together with L85 and L87 this gives and, or and not, each in its own experiment with its own second key;
  one rule that mixes them (a key or a card, and no coin) is not written.
