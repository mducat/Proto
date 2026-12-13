# Experiment L92: exploring by need (`experiments/lif/08_tokens/l92_explore_by_need/`)

**State (2026-12-13): a short report on the first twelve report seeds (GPU,
`results/l92_explore_by_need_gpu.txt`); not checked on Brian2.** Before it, seven tuning seeds.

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

## Short report (report seeds 100 to 111, GPU)

| condition | moves made exploring | places reached, of nine | doors opened, 1 to 4 | attempts, episodes 1 to 4 | questions failed |
|---|---|---|---|---|---|
| by need | 9.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00, 0.92 ± 0.08, 1.00 ± 0.00, 1.00 ± 0.00 | 4.08 ± 0.50, 9.82 ± 0.63, 4.33 ± 0.33, 3.00 ± 0.00 | 2 of 317 |
| first | 9.00 ± 0.00, before the first door | 1.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08, 1.00 ± 0.00 | 3.17 ± 0.17, 5.33 ± 0.28, 4.00 ± 0.00, 3.00 ± 0.00 | 1 of 289 |
| no return | 6.75 ± 0.41 | 0.86 ± 0.05 | 0.67 ± 0.14, 0.25 ± 0.13, 0.00 ± 0.00, 0.92 ± 0.08 | 3.00 ± 0.00, 3.67 ± 0.67, none, 3.00 ± 0.00 | 41 of 229 |

(Mean ± standard error over the twelve seeds; attempts over the doors opened. In `by need` an attempt is L90's or a
move made exploring in the episode; in `first` the nine moves made beforehand are not in the attempts.) Exploring
only when something is lacking, the network finds the whole world on every seed and opens 47 doors of 48, as many
as when it explores first (47). The exploring costs the same nine moves either way: what changes is when they are
made. By need the first door is opened in 4.08 ± 0.50 attempts with part of the map still unknown (0.33 ± 0.14
places gone back to in the first episode), against nine moves and then 3.17 ± 0.17; the rest is paid in the second
episode, when the rule's thing is gone and the network goes back to 2.00 ± 0.28 places to finish before giving its
kind up (9.82 ± 0.63 attempts against 5.33 ± 0.28). Over the four doors: 21.2 attempts by need, against 15.5 and
the nine moves beforehand. With no return to the places to finish, 0.86 ± 0.05 of the places are reached and the
third door is never opened. Each place the network named to go back to was the first with a move left (`explore`
1.00 ± 0.00). The door lost in each of the two first conditions is not traced.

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
- *The exploring is paid when it is needed.* The world is explored whole in 9 moves either way; by need, only
  those to the first door come before anything is tried.
- *It stops when the need is met*: the first episode ends with part of the map unknown whenever the door and a
  key or a card lie on the same side; the rest is explored in the second episode, when the rule's thing is gone
  and its kind is looked for everywhere before being given up.
- *Giving a kind up costs the rest of the world*, as in L90, and once only: afterwards no place is left to finish.
- *Without the return* (`no return`) the agent is stuck as soon as the place where it stands has no move left: the
  doors that need a thing from elsewhere are not opened.

## What was traced

- Nothing new: seed 0's lost door is L91's (the wave reads a walled move as a link on a place that holds three).
  Seed 1's lost door (episode 2) is located since a run keeps its rows (2026-12-13, the same circuit): when the call
  for the kind that is gone should have gone unanswered, something was taken (`absent` wrong, question 2.3.0), and the
  question that followed did not end. What answered the call is not traced.

## Limits

- Twelve report seeds, a short report; no Brian2.
- The protocol still paces the exploring: it asks for a place to finish when the door named is not known (`roam`),
  and it decides when what was lacking is met (a door or a thing shown). The network decides where to go back
  to, which move to make, and when a kind is given up.
- The place gone back to is the first written that is unfinished, not the nearest.
- A place is finished only by standing on it and asking its moves, even when all its neighbours are known.
- The walls are given by the world as inputs; a place is recognised by its content (L91's limits).
