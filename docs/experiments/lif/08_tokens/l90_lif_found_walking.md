# Experiment L90: things found by walking (`experiments/lif/08_tokens/l90_found_walking/`)

**State (2026-12-12): a short report on the first twelve report seeds (GPU, `results/l90_found_walking_gpu.txt`);
not checked on Brian2.** Before it, eight tuning seeds, two of them on the three conditions.

From L76 on the network is shown, before the first question, everything a puzzle needs: the places, the doors,
and each thing at its place. What it finds out by itself is what opens what (L79, L83 to L89). Here it is no
longer shown where the things are: it finds them by going where it has not been.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): L87's circuit and world (eighteen tokens; a door
opens to who holds a key or a card), with one part added. L85's and L87's parts are copied in
(`docs/tech_debt.md`).

## The world

L85's ring of eight places round a centre, three doors, a key, a card and a coin, each at its place. The map (the
tour of the places) and the doors are shown at the start; the three kinds are shown with their traits. The things
are not shown: when the agent stands on a place it went to for its own sake and a thing is there, the world shows
it (the place, the thing, its traits), as it showed things at the start in L87. Four episodes, the fourth the
first door again; in episodes 2 and 3 the thing that opened the first door is not at its place.

## What the network does (`circuit.net`)

- **Places not stood on yet.** Each place of the map is kept as one (`on_map`, set while the map is shown), and
  each place the agent has placed itself on (`visited`, from the base's `at`). A place of the map not visited is
  `unvisited`; the first of them in the order of the map is the one to go to.
- **Going there.** When things are called and nothing answers (`nobody`: a kind is sought and no thing of it is
  known, or nothing known is left to try) and a place is left, that place becomes the current token
  (`heading_out`); the wave and the walk take the agent there as they take it to a thing's place. Nothing else is
  added: the thing seen there is a token like any thing shown, with its place and its kind by its traits (L81),
  and is tried by L79's rule at the next question.
- **Giving a kind up.** A kind sought becomes one that cannot be had (L87) only when nothing answers and no place
  is left (`nowhere_left`): before looking for another way, the network has stood everywhere.
- **Episode 1.** Nothing is known: places are gone to in the order of the map until a thing is seen; it is taken
  and tried; the door opens to the first key or card found, and its kind is written as the rule.
- **Episode 2.** That thing is gone: its place is found empty, its kind is called, nothing answers, and the places
  left are gone to, where the other things are seen. With no place left the kind cannot be had; what is known is
  tried, and the kind that opens the door is written as the alternative.
- **Episodes 3 and 4.** As in L87: the empty place then the alternative (four attempts); the rule's thing then
  the door (three).

## Controls

- `found`: as written.
- `shown`: the same circuit, the three things shown at the start (L87's way).
- `no wander`: the things not shown and no place gone to for its own sake: nothing can be tried.

## Short report (report seeds 100 to 111, GPU)

| condition | doors opened, 1 to 4 | attempts, episodes 1 to 4 | places gone to for their own sake, episodes 1, 2 | things seen | questions failed |
|---|---|---|---|---|---|
| found | 1.00 ± 0.00 each | 6.75 ± 0.59, 8.83 ± 0.42, 4.17 ± 0.17, 3.00 ± 0.00 | 3.25 ± 0.39, 3.17 ± 0.30 | 3.00 ± 0.00 | 3 of 380 |
| shown | 1.00 ± 0.00 each | 3.33 ± 0.22, 10.17 ± 0.27, 4.00 ± 0.00, 3.00 ± 0.00 | 0.00 ± 0.00, 4.83 ± 0.11 | 3.00 ± 0.00 | 0 of 354 |
| no wander | 0.00 ± 0.00 each | none | 0.00 ± 0.00, 0.00 ± 0.00 | 0.00 ± 0.00 | the 48 doors, of 156 |

(Mean ± standard error over the twelve seeds.) With nothing shown of the things the four doors are opened on
every seed, and the three things are seen on every seed by the end of the second episode. The first door costs
6.75 ± 0.59 attempts against 3.33 ± 0.22 when the things are shown: 3.25 ± 0.39 places gone to, and the thing
taken where it is seen. The second door, where the rule's thing is gone, costs 8.83 ± 0.42 against 10.17 ± 0.27:
every place left is stood on before the kind is given up, 3.17 ± 0.30 places when the first episode has already
covered some, 4.83 ± 0.11 when the things were shown and none was. The last two doors cost the same in both
(4.17 ± 0.17 and 3.00 ± 0.00 against 4.00 and 3.00). Every place gone to is the first of the map not stood on
(`explore` 1.00 ± 0.00). With no place gone to for its own sake no door is opened. Questions (ms, `found`): the
goal 979 ± 2; no fact on DOOR 2505 ± 16; ending on a kind 3176 ± 8; nothing lacking 2490 ± 11. Not traced: three
questions of `found` (twice "not known" said where nothing was lacking, `ready` 0.94 ± 0.06; no door lost).

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

Seeds 0 and 1, the three conditions:

| condition | doors opened, 1 to 4 | attempts, episodes 1 to 4 | places gone to for their own sake, episodes 1, 2 | things seen | questions failed |
|---|---|---|---|---|---|
| found | 1.00 ± 0.00, 0.50 ± 0.50, 0.50 ± 0.50, 1.00 ± 0.00 | 6.00 ± 0.00, 9.00 (one seed), 4.00 (one seed), 3.00 ± 0.00 | 3.00 ± 0.00, 1.50 ± 1.50 | 2.00 ± 1.00 | 2 of 49 |
| shown | 1.00 ± 0.00 each | 3.00 ± 0.00, 10.00 ± 1.00, 4.00 ± 0.00, 3.00 ± 0.00 | 0.00 ± 0.00, 5.00 ± 0.00 | 3.00 ± 0.00 | 0 of 58 |
| no wander | 0.00 ± 0.00 each | none | 0.00, 0.00 | 0.00 ± 0.00 | the eight doors, of 26 |

Seeds 2 to 7, `found`:

| condition | doors opened, 1 to 4 | attempts, episodes 1 to 4 | places gone to for their own sake, episodes 1, 2 | things seen | questions failed |
|---|---|---|---|---|---|
| found | 1.00 ± 0.00 each | 6.17 ± 0.60, 8.33 ± 0.21, 4.00 ± 0.00, 3.00 ± 0.00 | 2.83 ± 0.31, 3.67 ± 0.21 | 3.00 ± 0.00 | 1 of 183 |

(Mean ± standard error over the seeds; an attempt is a walk to the door, to a thing, to where a thing was or to a
place not stood on, or a thing taken where the agent stands.) Over the eight tuning seeds the four doors are
opened on seven. Every place gone to is the first of the map not stood on, and every count is the one the
protocol's own account of the circuit gives (the session run with no network, an oracle answering its waits).

To be stated as predictions once on report seeds:
- *Not being shown costs the first door, and only it.* 6.2 attempts against 3 when the things are shown; the
  extra attempts are the places gone to (about three) and one for a thing taken where it is seen. From the third
  episode on the two conditions cost the same.
- *The cost of a door is what the network has not stood on yet.* The first door costs one attempt for each place
  gone to before a key or a card is seen: it depends on where the things lie along the map, not on how far they
  are.
- *Giving a kind up costs every place left.* When the rule's thing is gone, the network stands on every place it
  has not stood on before it tries anything else: about four places here, and five when the things were shown
  (their places were never stood on). A world twice as large would make that one failure twice as dear.
- *Without it nothing is solved* (`no wander`): with nothing shown and no place gone to, no thing can be tried.

## What was traced (seed 1)

- *A walk that set off the wrong way.* In episode 2 the walk from a door to the place of the thing next to it went
  the other way and ended on no token. The wave, surveying the thing's place, read two moves as leading to the
  agent's place: that place holds three links (two moves and the thing it holds), and under one move's key the
  three links together gave enough units of the neighbour's identity (L72's count, L74's limit of three links a
  store). The agent's place then pointed two ways, and the walk took the first. The same loss exists where things
  are shown (the place holds the same three links); here the thing's token is not the same, since tokens come in
  the order things are seen, so it falls on other seeds.

## Limits

- Twelve report seeds, a short report; no Brian2.
- The places are still given: the map is shown as a tour before the first episode, and the doors with it. Only
  the things are found. Finding the map itself by walking (L67 writes it in a guided walk) is the next step.
- A thing is seen only where the agent stops, not on a place a walk passes through.
- The order of the search is the order of the map, not the nearest place first: the network keeps no distance.
- A place is `visited` once stood on, for the whole session: a thing put somewhere after the agent stood there
  would never be found.
- The world shows what is at a place (the thing and its traits) as the protocol did at the start; nothing is
  perceived from pixels here (L82, L84).
