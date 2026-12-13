# Experiment L93: rules learnt and chained (`experiments/lif/08_tokens/l93_chained_rules/`)

**State (2026-12-13): a short report on the first twelve report seeds (GPU,
`results/l93_chained_rules_gpu.txt`, rows in `results/l93_chained_rules_gpu.json`); not checked on Brian2.** Before
it, eight tuning seeds.

From L83 to L92 the network writes one rule by trying (a door of a kind opens to a thing of a kind) and uses it.
Each puzzle is one rule deep. Here two rules are found by trying, each on its own kind, and then used together:
the thing the first rule names lies behind what the second rule opens. Nothing tells the network that the two
rules bear on each other; what joins them is the list of what bars the way that the base has kept since L78.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): L87's circuit with four additions. L85's to L87's
parts are copied in (`docs/tech_debt.md`).

## The world

L85's ring of eight places round a centre. A gate stands on the ring and is the goal of every episode. It opens to
who holds a key. The key lies on the centre, which is reached from one place of the ring only (the junction), and a
hatch shuts that move. The hatch opens to who comes to it holding a card, and keeps the card. A card and a coin
lie on the ring. Four kinds are shown once with their traits (KEY, CARD, GATE, HATCH); then the map, the gate at
its place, the hatch (on no place of its own), and the three things at their places in an order drawn. Nothing is
told of what opens what. Three episodes; at the start of each the things are back and the hatch is shut.

The protocol is the world only. It carries out what the network chose (the place its question ended on), says
`blocked` when the gate or the hatch stays shut, `gained` when the agent stands where a thing is, and shows a door
that opens. It does not track what the network should do next.

## What the network does (`circuit.net`)

Everything up to an opening is L87's: the way is found shut, the question about what bars it climbs to its kind,
finds no fact there (`fact_missing`) or a kind to look for (`sought`), and a thing is picked, asked for and
fetched. What is added:

- **What is in hand is what the world gave** (`grasped`: `gained` while the thing was the one picked), no longer
  what was picked: here a thing picked may not be reached.
- **A thing behind what shuts the way is set aside** (`beyond`: the way was found shut while it was the one
  picked and not in hand). It is not picked again until something else has been gained; without that the first
  thing shown would be picked for ever when it is the key.
- **A thing a door keeps is no longer in hand** (`spent`: the world shows the thing as the door keeps it).
- **A rule is written on the kind of the door seen opening** (`opening_kind`). When a door opens the world shows
  it; on a tick (`whose`) its own `is a` link is read back, and the kind it names is held. The kinds of what is in
  hand are then read as in L85 (`consider`), and the rule is written on that kind only (`generalise`). L83 to L92
  wrote it wherever a fact had been found missing, which was right with one kind of door: here the hatch opens
  while the fact missing is the gate's.

With both rules written, the second episode needs nothing more. The gate is found shut and kept as what bars the
way; its rule names a key; the key is picked and the way to it is found shut by the hatch, which becomes what
barred the way last and is asked about first (L78's order); its rule names a card; the card is fetched and the
hatch's question ends on nothing lacking, so that the gate's is asked again; the key is picked again, the hatch
opens on the way, the key is fetched, and the gate opens. Six tries: the gate, the key (shut), the card, the key
(the hatch opens), the key, the gate.

## Controls

- `chained`: as written.
- `no credit`: the rule is written wherever a fact was missing (L87's way), not on the kind of the door seen
  opening.
- `no setting aside`: a thing behind what shuts the way is picked again at once.

## What was traced

Found on tuning seeds 0 to 3 while the circuit was written, each seen in a timeline before a line was changed:

- *The hatch's rule was not written* (seed 0). The hatch opened the first time the agent came to it, because the
  card was already in hand: no question had been asked about it, and L87's rule is written where a fact was found
  missing. It is now written on the kind of the door seen opening, asked about or not.
- *A thing set aside was counted as held* (seed 1). The key was picked, the hatch shut the way, and the mark of the
  thing being fetched (`tried_now`), silenced for 200 ms by the world's `barrier`, lit again 150 ms later by its
  slow recurrence. The next thing gained then put both in hand; the gate refused the key that had never been
  fetched, and nothing was left to try. The mark is now held down for as long as the thing is set aside.
- *The last opening was not let go* (seed 0). The states that hold the kind of the door that opened and the kinds
  in hand, silenced for 200 ms before the next opening, lit again in the same way: the gate's opening would have
  been written on the hatch too. They are now silenced for 400 ms.
- These are one law, met a third time after L87's `sought`: **a held state silenced for 200 ms comes back within
  150 ms; 400 ms lets it go.** Letting go of what is held takes a least time, somewhere between the two; the
  value was not searched.
- *A walk lost* (seed 0, second episode, before the two fixes above; not seen since): at one place the move taken
  just before was asked again beside the move due, and the world carried out the wrong one. It is the walk's own
  leak (`lib/tour_walk`: the hold of the move taken lights again at the next ask), not the chain's.
- *The protocol carried out a move twice*: the spikes were no longer recorded over the walk, and its waits read
  the move before. The recording is kept over the walk, as in L87.

## Short report (report seeds 100 to 111, GPU)

| condition | episodes solved, 1 to 3 | tries, episodes 1 to 3 | times found shut, 1 to 3 | coins fetched, 1 to 3 | gate's rule, hatch's rule | questions failed |
|---|---|---|---|---|---|---|
| chained | 1.00 ± 0.00, 0.92 ± 0.08, 1.00 ± 0.00 | 7.33 ± 0.28, 6.00 ± 0.00, 6.00 ± 0.00 | 2.67 ± 0.14, 2.00 ± 0.00, 2.00 ± 0.00 | 0.67 ± 0.14, 0.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 1 of 335 |
| no credit | 1.00 ± 0.00, 0.00 ± 0.00, 0.00 ± 0.00 | 7.33 ± 0.28, none, none | 2.67 ± 0.14, none, none | 0.67 ± 0.14, none, none | 0.00 ± 0.00, 0.50 ± 0.15 | 42 of 853 |
| no setting aside | 0.50 ± 0.15, 0.00 ± 0.00, 0.08 ± 0.08 | 7.67 ± 0.33, none, 6.00 | 2.83 ± 0.17, none, 2.00 | 0.83 ± 0.17, none, 0.00 | 0.50 ± 0.15, 0.50 ± 0.15 | 41 of 701 |

(Mean ± standard error over the twelve seeds; tries, times shut and coins over the episodes solved.) The two rules
are found by trying on every seed and read back right on every seed; 35 episodes of 36 are solved. The predictions,
on these seeds:

- *A chain costs three tries a rule, and nothing is foreseen*: 6.00 ± 0.00 tries in the second episode and
  6.00 ± 0.00 in the third, with the way found shut twice in each (the gate, then the hatch), although both rules
  were known the second time.
- *The rules buy the mean, not the best case*: 7.33 ± 0.28 tries by trying, 6.00 with the rules; the coin is
  fetched in 0.67 ± 0.14 of the first episodes and never afterwards.
- *Credit is what makes the chain*: with the rule written where a fact was missing, the first episode is solved on
  every seed and none of the 24 that follow; the gate's rule is wrong on every seed.
- *Without the setting aside* half the first episodes are solved (the seeds where the card was seen before the
  key), and one of the 24 that follow.

The episode lost (seed 108, second episode) is a walk that did not stop on a token, on its first try; not traced
further. It is the library's walk, not the chain.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | episodes solved, 1 to 3 | tries, episodes 1 to 3 | times found shut, 1 to 3 | gate's rule, hatch's rule | questions failed |
|---|---|---|---|---|---|---|
| chained | 0 to 3 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 7.00 ± 0.58, 6.00 ± 0.00, 6.00 ± 0.00 | 2.50 ± 0.29, 2.00 ± 0.00, 2.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 112 |
| chained | 4 to 7 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 8.00 ± 0.00, 6.00 ± 0.00, 6.00 ± 0.00 | 3.00 ± 0.00, 2.00 ± 0.00, 2.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 116 |
| no credit | 0 to 2 | 1.00 ± 0.00, 0.00 ± 0.00, 0.00 ± 0.00 | 7.33 ± 0.67, none, none | 2.67 ± 0.33, none, none | 0.00 ± 0.00, 0.67 ± 0.33 | 10 of 220 |
| no setting aside | 0 to 2 | 0.33 ± 0.33, 0.00 ± 0.00, 0.00 ± 0.00 | 6.00, none, none | 2.00, none, none | 0.33 ± 0.33, 0.33 ± 0.33 | 12 of 179 |

(Mean ± standard error over the seeds; tries and times shut over the episodes solved. A try is the gate tried, a
thing fetched, or a walk the hatch stopped.) Over the eight tuning seeds the 24 episodes are solved and no question
of 228 fails. The first episode, by trying, takes 6 or 8 tries with the order the things were seen in; with both
rules written every episode takes 6, the least this circuit can do.

The predictions, as first written:
- *A chain costs three tries a rule, and nothing is foreseen.* One rule costs three tries (the door found shut, its
  thing fetched, the door); two chained cost six. The third episode costs what the second did: the network knows
  both rules and still walks to the key before it fetches the card, because what bars the way is known only by
  being met. A program given the two rules would plan card, key, gate. Rules are chained backward from the obstacle
  met, not forward from the goal.
- *The rules buy the mean, not the best case.* The luckiest order of trying also takes six tries; what the rules
  remove is the dependence on the order (and the coin, never fetched once they are written).
- *Credit is what makes the chain.* Written where a fact was missing, the hatch's opening is credited to the gate
  (the gate's question was the one left open): the first episode is still solved by trying, and no later one is,
  the gate's rule naming a card that does not open it (`gate's rule` 0.00, "the walks ran out, holding card").
- *Without the setting aside* the thing that cannot be reached stays the one being fetched: it is picked again, and
  its mark makes the next thing gained count for it too. This control removes both effects together.

## Limits

- Twelve report seeds, a short report; no Brian2.
- The chain is two rules deep, and the two doors are of two kinds with one instance each.
- Nothing is foreseen: the hatch is met again in every episode before the card is fetched. Keeping "the hatch shuts
  the way to the centre" as a fact would be the next step.
- The world decides that the hatch keeps the card and shows it (`used`); the ticks of an opening (`forget`, `whose`,
  `consider`, `generalise`) are the protocol's.
- The hatch stands on no place of its own: it is known by being met, not found on the map.
- Eighteen tokens, the most the identity code holds (`docs/tech_debt.md`).
