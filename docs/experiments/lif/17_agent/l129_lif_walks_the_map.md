# Experiment L129: one agent walks to what it wants (`experiments/lif/17_agent/l129_walks_the_map/`)

**State (2026-12-18): done, reported once on the first 12 report seeds (GPU). Not checked on Brian2.**

Step 5b of the one agent, its second half. In L128 going was one act of the world: an effector took the agent to
the thing the network pointed at. Here the stores and the keys are places joined by moves, and going is a walk
the network plans and makes a step at a time. L126's network is `lib/agent_revises`, which already holds
`lib/map_plan`'s wave (never used by the agent until now); 297,954 neurons.

## The world (`circuit.protocol`)

L128's things and episodes (a need with nothing known; curiosity alone; five more needs). The three stores and
the two keys stand on five cells of a grid, (0,0), (1,0), (2,0), (0,1), (1,1), turned by one of the eight
symmetries of the square for each seed: a corridor, a ring of four, a store at the end of the corridor. A move
(north, south, east, west) is a relation the body names, as `is a` is the network's own: a move and the move back
are a key and its inverse.

- The agent is led along the places and back (every joint in both directions), each place shown with the move
  its body made to reach it. This is the only time the map is given.
- It then has six effectors nobody names: four move its body by one place (or do nothing against a wall), one
  takes the thing where it stands, one uses what it holds on the store where it stands. Which is which is drawn
  for each seed and never told.
- After a move of its own the place reached comes into view, and the body says which way it moved
  (`body_moved`); nothing else is told.

## What is added to the network (`circuit.net`)

1. **Where it stands.** After each move felt, the network takes its mark off, waits for the place to be seen,
   and marks the token last written (`unpinning`, `between`, `pinning`, `stood`): lib/map's `unmark` and `mark`,
   which the world gave in L66 to L78, are stages of the network's own.
2. **Where to.** The place of the thing the question ended on, then the place of the store it passed before.
3. **The plan.** lib/map_plan's wave, each tick a stage of the network: the loop let go, the place wanted taken
   as the current token and seeded, each token of the front surveyed in turn (the four moves asked, none taken),
   the generation sealed, until the place where the agent stands has its pointer; then the workspace put back on
   what the question ended on. A wave that dies with nothing surveyed is "no way", and the need yields.
4. **A step.** The move the place where it stands points to is the effect wanted; the effector kept for that
   move is fired, else one not yet tried. The body's sense of the move credits the effector with the move it
   made, whatever was wanted (`apt`, one latch per effect and effector).
5. **Off the plan.** An effector tried for one move may make another: the place where the agent then stands has
   no pointer, and the plan is made again from there.
6. **What it holds** is kept from one question to the next (a latch on the token taken), so that a need whose
   key is in the hand starts at the way back.

L128's parts are kept: the four wants in order, an act and its pause, which effector, the need that yields.

## Control

- **no plan**: no pointer is kept (`token.toward.write`): the wave runs and leaves nothing to follow.

## Results (12 report seeds, 100 to 111, GPU, run once)

`results/l129_walks_the_map_gpu.txt` (whole, six episodes a seed); `results/l129_walks_the_map_no_plan_gpu.txt`
(the control, two episodes a seed: an episode lost runs to the end of its time, 240 to 300 simulated seconds).
Means over the seeds, ± one standard error.

| condition | images sorted | first need met | served (later episodes) | seconds of a plan, 1 move away | 2 moves | 3 moves | seconds between two moves | moves beyond the fewest, later trips | effectors fired for nothing, a seed | seconds, need met with nothing supposed |
|---|---|---|---|---|---|---|---|---|---|---|
| whole | 0.98 ± 0.02 | 0.58 ± 0.15 | 0.70 ± 0.12 | 5.54 ± 0.23 | 11.40 ± 0.32 | 15.38 ± 0.43 | 2.67 ± 0.25 | 0.23 ± 0.18 | 13.75 ± 4.00 | 33.77 ± 1.02 |
| no plan | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | | | | | | 0.00 ± 0.00 | |

- **The agent plans, walks to the key, takes it, walks back and uses it, by itself**, on a map it was led along
  once and back: the first need on 7 seeds of 12, the later episodes on 42 of 60. Five seeds lose nothing
  (100, 101, 105, 109, 111), three lose one episode (103, 104, 110), four lose three or more (102, 106, 107, 108).
- **Without the pointers, no need is ever met** (0 of 24 episodes): the same wave, the same effectors, nothing
  to follow.
- On the six tuning seeds, with four episodes a seed: 34 questions of 36, served 0.94 ± 0.06. The report seeds
  lose more, and the losses below are those of mechanisms that were tuned at their edge.

### The losses, traced

- **Seed 102 (six episodes)**: a look that did not end in the first episode (L125's look; already seen on seed
  103 in L128). Nothing after it is the map's.
- **Seed 106 (six)**: the place reached after the second step of the first walk was marked weakly (`at` at
  20 Hz, then gone): the agent stands nowhere, wishes nothing, and stays so. The mark is a gate of the command
  and the token last written; on this seed the command is at its edge.
- **Seed 107 (five)**: the walks are right and both keys are used in turn, but on a store that is not the
  need's: the place to come back to is the token the question passed before its end, and on this seed the loop
  passed another store. The world leaves it shut, and the agent supposes the other key, without end.
- Seeds 103, 104, 108, 110: not traced.

## What the circuit predicts

- **A plan takes time in proportion to the distance**: 5.5, 11.4 and 15.4 s at one, two and three moves (some
  5 s a move away): the wave surveys every token of each generation in turn, four asks a token, before the
  place where the agent stands is reached. A plan is made from the place wanted, so its time grows with how far
  the agent is, not with how far it has to look.
- **The walk itself is cheap once planned**: 2.67 ± 0.25 s between two moves, with no thought between them (the
  pointer of the place is read, the effector kept for that move fired). A need met with nothing supposed takes
  33.8 ± 1.0 s here against 6.95 s in L128, where going was one act: the difference is two plans and the steps.
- **An effector is learnt by the move the body felt, not by the move wanted**: an effector tried for north that
  moves the body east is kept for east, and the agent, now off its plan, plans again. The first walk therefore
  costs several plans (the first episode lasts 150 to 190 s on the seeds that meet it), the later ones two.
- **Few detours once the effectors are known**: 0.23 ± 0.18 moves beyond the fewest on a later trip. Where two
  shortest ways exist, a place takes two pointers in the same generation and one is followed.
- **The failure of a plan is silence, not a wrong walk**: a store whose link was half written has no way found
  to it, and the need yields ("no way"); the agent does not set off in a wrong direction.

## Faults traced while tuning (seeds 0 to 5)

- A stage of the network onto a library input that opens gates (`mark`, `seed_goal`, `advance`, `seal`): driven
  by the stage's latch (100 to 400 Hz), every weight tried marked all the tokens or none. The command now goes
  through `tonic & stage`, at the rate the world gave the input.
- A slow end outlasts its stage and set the next stage a second time: a survey just begun was ended, a plan
  closed twice. Each such latch is cleared by the stage after it for that stage's whole length.
- An answer that came late in an ask met the end of `step`, and the token reached got no pointer: the move asked
  is kept in a latch until the next ask (`went_m`).
- Shown with its relation at each step of the agent's own walk, a place took links from a token that was not the
  one before: two places then answered one move, and pointers were wrong. On its own walk the body's move is
  given apart (`body_moved`) and nothing is written: the map is the tour's.
- A link written once on the tour was at times half written (five units of nine in the answer), and the store
  at the end of the corridor had no way to it: the tour is made there and back.
- After a move, `acting` came back for a moment, the place left was the last written again, and the place
  reached was not marked.
- Thwarted with the key in its hand, the agent went to fetch the key where it no longer was: what is held is now
  kept across questions.

Three passes on the six tuning seeds (39 of 48, 29 of 36, 34 of 36). The report was run once.

## Limits

- The map is given by a tour; the agent does not explore, and does not write the map while it walks (L130).
- The places are the stores and the keys themselves: the four moves take four of the eight relation keys, and
  none is left for "is at".
- Before a key is supposed, a need's question ends on a kind, and a plan is made toward it, which finds no way
  (some 6 s lost each time, four times in a first episode).
- The mark of the place where it stands has no check: a mark that fails leaves the agent still (seed 106).
- The order of the wants is wired, as in L128; a key goes back to its place once used.
- The page: `results/traces/lif/17_agent/l129_whole_0_replay.html` (the places and their joints, the agent on them, what it
  holds, each effector named by what the world makes it do, the plan's front).
