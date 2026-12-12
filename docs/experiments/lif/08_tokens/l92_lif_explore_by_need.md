# Experiment L92: exploring by need (`experiments/lif/08_tokens/l92_explore_by_need/`)

**State (2026-12-12): the session runs on seven tuning seeds (GPU), three of them on the `no return` control; no
report seeds yet, not checked on Brian2.** The numbers below are those runs, not a result to quote.

In L91 the agent explores first, for a number of moves the protocol sets, and solves afterwards. Here nothing is
explored beforehand: the network goes exploring when something is lacking (the door named is not known, or a kind
is called and nothing answers), goes back to where the map is unfinished, and stops when what was lacking is met.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): L91's circuit and world, with one part changed.
L85's, L87's, L90's and L91's parts are copied in (`docs/tech_debt.md`).

## The world

L91's: a ring of eight places round a centre, three doors, a key, a card and a coin; a door opens to who holds a
key or a card; the walls of the place where the agent stands are seen; a door or a thing never seen is shown when
the agent, exploring, reaches its place. The agent starts on the centre, the only place it has seen. Four
episodes, each naming a door; in episodes 2 and 3 the thing that opened the first door is not at its place.

## What the network does (`circuit.net`)

- **Places to finish.** Each place written is one to finish (`unvisited`) until the agent, standing on it, has
  asked every open move and found none left to make (`settled`: the moves all asked, no `unknown` one, at a tick
  given once the search has ended). L90 kept the places not stood on; standing on a place is no longer enough,
  since a move from it may lead somewhere new.
- **Going back to one.** When a call is not answered (`nobody`, L90), or when the world asks for it (`roam`: the
  door named is not known), the first place to finish becomes the current token, and the wave and the walk take the
  agent there. From there it explores as in L91: every open move asked, the first not made chosen, the place
  reached written with what is on it.
- **Stopping.** The exploring ends when what was lacking is met (the door named; a thing never seen), and the
  question is asked again. A place with no move left is finished, and the next one is gone to.
- **Giving a kind up.** A kind sought cannot be had (L87) only when nothing answers and no place is left to finish:
  the whole reachable world has then been walked.

## Controls

- `by need`: as written.
- `first`: L91's way, the same circuit: 14 moves of exploration before the first door.
- `no return`: no place to finish is gone to: the agent explores from where it stands only.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | moves made exploring | places reached, of nine | doors opened, 1 to 4 | attempts, episodes 1 to 4 |
|---|---|---|---|---|---|
| by need | 1 to 6 | 9.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00, 0.83 ± 0.17, 1.00 ± 0.00, 1.00 ± 0.00 | 6.50 ± 1.52, 10.00 ± 0.95, 4.83 ± 0.83, 3.00 ± 0.00 |
| no return | 0 to 2 | 6.33 ± 0.88 | 0.81 ± 0.10 | 0.67 ± 0.33, 0.00 ± 0.00, 0.00 ± 0.00, 0.67 ± 0.33 | |

(Mean ± standard error over the seeds; an attempt is L90's, or a move made exploring, those made to find the
episode's door included.) Seed 0, `by need`, the first run of the circuit: the whole world found in 9 moves, doors
1, 2 and 4 opened, door 3 lost as in L91 (the same wall read as a link). Over the seven tuning seeds 26 doors of
28 are opened, and every place the network named to go back to was the first with a move left (`explore`
1.00 ± 0.00).

To be stated as predictions once on report seeds:
- *The exploring is paid when it is needed.* The world is explored whole in 9 moves, of which only those to the
  first door come before anything is tried; L91 makes 14 beforehand.
- *It stops when the need is met*: the first episode ends with part of the map unknown whenever the door and a
  key or a card lie on the same side; the rest is explored in the second episode, when the rule's thing is gone
  and its kind is looked for everywhere before being given up.
- *Giving a kind up costs the rest of the world*, as in L90, and once only: afterwards no place is left to finish.
- *Without the return* (`no return`) the agent is stuck as soon as the place where it stands has no move left: the
  doors that need a thing from elsewhere are not opened.

## What was traced

- Nothing new: seed 0's lost door is L91's (the wave reads a walled move as a link on a place that holds three).
  Seed 1's lost door (episode 2, nothing left to try) is not traced.

## Limits

- Seven tuning seeds; no report seeds, no Brian2.
- The protocol still paces the exploring: it asks for a place to finish when the door named is not known (`roam`),
  and it decides when what was lacking is met (a door or a thing shown). The network decides where to go back
  to, which move to make, and when a kind is given up.
- The place gone back to is the first written that is unfinished, not the nearest.
- A place is finished only by standing on it and asking its moves, even when all its neighbours are known.
- The walls are given by the world as inputs; a place is recognised by its content (L91's limits).
