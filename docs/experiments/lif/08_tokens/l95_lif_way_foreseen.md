# L95: a shut way foreseen

`experiments/lif/08_tokens/l95_way_foreseen/` (text form, on `lib/kind_rules`).

**State (2026-12-13): a short report on the first twelve report seeds (GPU, `results/l95_way_foreseen_gpu.txt`,
rows in `results/l95_way_foreseen_gpu.json`); not checked on Brian2.** Before it, eight tuning seeds.

L93 chains two rules it has learnt and foresees nothing: with both rules written it still walks to the key, finds
the hatch shut, and only then goes for the card, in every episode. Here a door that has shut the way is expected
the next time the same place is aimed at, before any walk, and what it needs is fetched first. The rules are
chained from the goal: the gate needs a key, the way to the key is shut by the hatch, the hatch needs a card.

## The world

L93's: a ring of eight places round a centre; a gate on the ring, the goal of every episode; a key on the centre,
reached through a hatch; a card and a coin on the ring. The gate opens to who holds a key; the hatch opens to who
holds a card, and keeps it. Three episodes; the things go back and both doors are shut again between them.

## What the network does

Added to `lib/kind_rules` with `CHAINED` (L93's circuit), in the experiment's own `circuit.net`:

- *The place aimed at.* When a question ends on a place, its token is kept (`aimed`) while the agent goes there,
  and its identity stands on a bus (`aim_id`).
- *A door keeps the place whose way it shut.* When a door is seen shutting the way, synapses from that identity
  onto the door's token are written (`guards`, bound synapses as a thing's `answers`): "the way to this place is
  shut by me". The gate keeps its own place; the hatch keeps the centre, where the key lies.
- *The door expected.* When a later question names that place, the door's token answers (`foreseen_now`,
  `forewarned`); it is taken as what bars the way and as the one met last, as a door seen shut is, and the thing
  picked behind it is set aside (`beyond`). No walk is made; the next question is about that door, and its rule
  names what to fetch.
- *Once for a goal.* A door met or expected is not expected again for the same goal (`met`): once the card is in
  hand the walk to the key is made, and the hatch opens.

The protocol gives the ticks (`drop_aim`, `set_aim`, `expect`, `admit`, `note_way`) and reads `forewarned`: when it
fires it makes no walk and asks again. Which door is expected, and what follows, are the network's. With both doors
expected an episode is: the card fetched, the walk to the key (the hatch opens), the key, the gate: four walks,
and no door found shut.

## Controls

- `foreseen`: as written.
- `no foresight`: no door answers the place aimed at (`foreseen_now` cut): L93's circuit, six walks an episode.

## Short report (report seeds 100 to 111, GPU)

| condition | episodes solved, 1 to 3 | walks, episodes 1 to 3 | times found shut, 1 to 3 | doors expected, 2 and 3 | gate's rule, hatch's rule | questions failed |
|---|---|---|---|---|---|---|
| foreseen | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 7.83 ± 0.17, 4.50 ± 0.15, 4.00 ± 0.00 | 2.92 ± 0.08, 0.50 ± 0.15, 0.00 ± 0.00 | 1.50 ± 0.15, 2.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 346 |
| no foresight | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 7.83 ± 0.17, 6.00 ± 0.00, 6.00 ± 0.00 | 2.92 ± 0.08, 2.00 ± 0.00, 2.00 ± 0.00 | 0.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 346 |

(Mean ± standard error over the twelve seeds.) Both conditions solve the 36 episodes and lose no question; the
first episode is the same in both, seed by seed. The predictions, on these seeds:

- *With foresight a chain costs two walks a rule, and no door is found shut*: 4.00 ± 0.00 walks in the third
  episode against 6.00 ± 0.00, and the way found shut 0.00 ± 0.00 times against 2.00 ± 0.00, on every seed.
- *A door is expected only where it has shut the way*: in the first episode the hatch was found shut on six seeds
  of twelve (the key tried before the card), and opened the first time it was met on the other six. In the second
  episode the first six expect both doors and take four walks; the other six expect the gate alone, find the
  hatch shut once and take five: 4.50 ± 0.15, with no exception. In the third all twelve expect both.
- *One trial writes it*: a door found shut once is expected at the next episode on every seed (18 doors of 18 in
  the second episode, 24 of 24 in the third).

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | episodes solved, 1 to 3 | walks, episodes 1 to 3 | times found shut, 1 to 3 | doors expected, 2 and 3 | gate's rule, hatch's rule | questions failed |
|---|---|---|---|---|---|---|---|
| foreseen | 0 to 3 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 7.00 ± 0.58, 5.00 ± 0.00, 4.00 ± 0.00 | 2.50 ± 0.29, 1.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00, 2.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 112 |
| foreseen | 4 to 7 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 8.00 ± 0.00, 4.75 ± 0.25, 4.00 ± 0.00 | 3.00 ± 0.00, 0.75 ± 0.25, 0.00 ± 0.00 | 1.25 ± 0.25, 2.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 116 |
| no foresight | 0 to 1 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 7.00 ± 1.00, 6.00 ± 0.00, 6.00 ± 0.00 | 2.50 ± 0.50, 2.00 ± 0.00, 2.00 ± 0.00 | 0.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 56 |

(Mean ± standard error over the seeds. A walk is the gate tried, a thing fetched, or a walk the hatch stopped; a
door expected costs no walk.) Seed 0 was the first run of the circuit, with the door's synapses at 12 mV; the
table is with 8 (below). Over the eight tuning seeds the 24 episodes are solved and no question of 228 fails. In
the third episode both doors are expected on every seed: four walks, and no door found shut.

The predictions, as first written:
- *With foresight a chain costs two walks a rule, and no door is found shut.* Four walks in the third episode
  (card; key, where the hatch opens; key; gate) against L93's six, and the way found shut twice there, never here.
  The rules are now chained from the goal, before the first step.
- *A door is expected only where it has shut the way.* In the first episode the hatch is found shut only when the
  key is tried before the card (1 seed of 8); on the other seven it opened the first time it was met, was not
  expected in the second episode, shut the way there once (five walks), and was expected in the third. What is
  foreseen is what has been lived, by place: one trial writes it.
- *What is foreseen is a memory, not a look.* The door answers from its synapses, before anything is seen. A door
  left open would still be expected, and its card fetched for nothing: an error of habit. Not run here.

## What was traced

- A door answered a place that shares one unit of five with its own (43 to 61 Hz, synapses at 12 mV as a thing's
  `answers`): the place aimed at is a held state, at about 200 Hz, where a kind called is at 135 to 155. At 8 mV
  the door answers its place alone (seed 0, episodes 2 and 3).
- `aim` is a name of the base (`lib/map_plan`): the ticks are `set_aim` and `drop_aim`.

## Limits

- Twelve report seeds, a short report; no Brian2.
- One door is kept per place aimed at, and a door keeps places, not things: a key moved elsewhere would be
  expected behind the hatch no longer, and one behind another hatch not at all before that hatch is met.
- A door expected is believed: nothing checks it against what is seen (the error of habit above).
- The plan is not held as a whole: each question is still about one door, and the order comes from the list of
  what bars the way (L78), filled before walking instead of on the way.
- The ticks of an expectation are the protocol's; L93's limits hold (two rules deep, eighteen tokens).
