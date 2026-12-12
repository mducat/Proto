# Experiment L91: the map found by walking (`experiments/lif/08_tokens/l91_map_walked/`)

**State (2026-12-12): a short report on the first twelve report seeds (GPU, `results/l91_map_walked_gpu.txt`);
not checked on Brian2.** Before it, seven tuning seeds.

In L90 the things are found by walking, on a map that is given: the places are shown as a tour, and the doors at
their places. Here nothing of the world is shown before the agent stands on it: the places, the doors and the
things are all written from what the agent met on a walk of its own.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): L90's circuit and world, with L67.2's exploration
added (its fix of 2026-12-12 included: the walls' input at 150 Hz). L85's, L87's and L90's parts are copied in, and
L67.2's (`docs/tech_debt.md`).

## The world

L90's: a ring of eight places round a centre, three doors, a key, a card and a coin, each at its place; a door
opens to who holds a key or a card. The three kinds are shown once with their traits. The agent starts on the
centre, the only place shown to it, and makes 14 moves of its own. After each the world shows the place reached
(with the move that led there), and, when a door or a thing never seen is on it, shows that too, as L90's world
shows a thing where the agent stands. Then four episodes as in L90, from where the walk left the agent; in
episodes 2 and 3 the thing that opened the first door is not at its place.

## What the network does (`circuit.net`)

- **The move chosen (L66.3, L67.2).** From the token where the agent is, every open move is asked; a move that
  reaches a token is `known`; one asked that reached nothing is `unknown`; the first of them is chosen (`go`). The
  walls of the place are seen (`wall[r]`): a walled move is not asked, and never chosen.
- **The map written as it goes.** The place reached is a new token, or one found again by its content; the link
  from the place left and the link back are written as when a tour is shown. Before the world shows the place
  reached, the token where the agent is becomes the last written again (`resume`), so that a door or a thing shown
  in between does not take the link.
- **The rest is L90's**, unchanged: each place written is one of the map (`on_map`) and one stood on (`visited`);
  the doors' rule is learnt, its alternative, and what is not to be had.

## Controls

- `walked`: as written.
- `random`: the same circuit; the exploration's moves are drawn by the protocol among the open ones.
- `given`: L90's way (the map shown as a tour, the doors at their places, the things found by walking).

## Short report (report seeds 100 to 111, GPU)

| condition | places reached, of nine | doors met | things met | doors opened, 1 to 4 | attempts, episodes 1 to 4 | questions failed |
|---|---|---|---|---|---|---|
| walked | 1.00 ± 0.00 | 3.00 ± 0.00 | 3.00 ± 0.00 | 0.92 ± 0.08, 1.00 ± 0.00, 0.92 ± 0.08, 1.00 ± 0.00 | 3.18 ± 0.18, 5.25 ± 0.33, 4.00 ± 0.00, 3.00 ± 0.00 | 2 of 285 |
| random | 0.70 ± 0.05 | 1.83 ± 0.32 | 1.92 ± 0.23 | 0.50 ± 0.15, 0.50 ± 0.15, 0.33 ± 0.14, 0.50 ± 0.15 | 3.67 ± 0.42, 4.33 ± 0.56, 3.75 ± 0.25, 3.00 ± 0.00 | 26 of 182 |
| given | all shown | all shown | 3.00 ± 0.00 | 1.00 ± 0.00 each | 6.75 ± 0.59, 8.83 ± 0.42, 4.17 ± 0.17, 3.00 ± 0.00 | 3 of 380 |

(Mean ± standard error over the twelve seeds; attempts over the doors opened.) With no place shown, the network
finds the nine places, the three doors and the three things on every seed in its 14 moves, and opens 46 doors of
48; it chose its move on 0.64 ± 0.00 of the steps. A random walk of the same length reaches 0.70 ± 0.05 of the
places and opens under half the doors. On the map it explored the first door costs 3.18 ± 0.18 attempts and the
second 5.25 ± 0.33, against 6.75 ± 0.59 and 8.83 ± 0.42 when the map is given and the things are still to be
found (`given`, L90's numbers on the same seeds): the walk that wrote the map has already met the things and stood
everywhere. The two doors lost are not traced.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | places reached, of nine | doors met | things met | doors opened, 1 to 4 | attempts, episodes 1 to 4 |
|---|---|---|---|---|---|---|
| walked | 1 to 6 | 1.00 ± 0.00 | 3.00 ± 0.00 | 3.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00, 0.83 ± 0.17, 1.00 ± 0.00 | 3.67 ± 0.42, 4.67 ± 0.42, 4.00 ± 0.00, 3.00 ± 0.00 |
| random | 0 to 2 | 0.70 ± 0.16 | 1.67 ± 0.88 | 1.67 ± 0.67 | 0.33 ± 0.33 each | 5.00, 6.00, 4.00, 3.00 (one seed) |

(Mean ± standard error over the seeds.) Seed 0, `walked`, the first run of the circuit: nine places, three doors
and three things met, doors 1, 2 and 4 opened in 3, 6 and 3 attempts, door 3 lost. Over the seven tuning seeds the
whole world is found on every one, and 26 doors of 28 are opened. The network chose its move on 0.64 ± 0.00 of the
steps: nine of fourteen, the eight moves round the ring and the first; once the ring is closed every open move from
where it stands is made, and the protocol draws the move.

To be stated as predictions once on report seeds:
- *A map explored whole costs nothing later.* With the things met while exploring, the first door takes 3.7
  attempts (3 when everything is shown, 6.2 in L90 where the things are still to be found).
- *What was stood on is not searched again.* In L90 a kind is given up only after every place left is stood on
  (8.8 attempts at the second door); here every place was stood on while exploring, the kind is given up at once,
  and the second door takes 4.7.
- *A random walk of the same length leaves the puzzle unsolvable*: a door or a thing on a place never reached
  cannot be gone to (0.70 of the places, one door in three opened).
- *Curiosity is local*: it chooses while a move from where the agent stands is not made, and has nothing to
  choose after (five steps of fourteen here).

## What was traced (seed 0)

- *A wall read as a link.* In episode 3 the wave from the door's place read, under a move that is walled there, a
  token: that place holds three links (two moves and its door), and the three together gave enough units of
  another place's identity (L72's count, L74's limit). That other place was the agent's: it was lit at once, with
  a pointer through the wall, and the walk asked a move that leads nowhere. L90's loss on its seed 1 is the same.
  The walls are seen while exploring but not kept: a wave that asked only the moves found open would not make this
  error.

## Limits

- Twelve report seeds, a short report; no Brian2. The exploration's 14 moves are not counted in the attempts.
- The exploration comes first and has a fixed length (14 moves, set by the protocol): the agent does not go back to
  exploring when something is lacking, and L90's going to a place not stood on has nothing to do here. Joining the
  two (a move not made yet as a place to go to) is the next step.
- A place is recognised by its content: two places that look alike would be merged (L65's look-alike).
- The world shows what is at a place as the protocol did at the start; nothing is perceived from pixels (L82, L84).
- The walls are given by the world as inputs, while the agent stands on the place.
