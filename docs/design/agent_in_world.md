# The agent back in a world, on tokens (roadmap item 8): a design for review

Status: proposed, for the user's review before anything is built.

## What it should show

An agent explores a small grid world. As it goes, it writes what it sees as tokens: one token per visit, holding the
object seen as a pattern, linked from the previous visit by the move it made (the relation). Later it is given a goal
(an object it saw) and must get there. It plans by walking its tokens, from the token of where it is to the token
that holds the goal. At each step the network itself finds which move leads on, and the moves found are carried out
in the world. What it then sees is compared with what the token predicted.

The claim to test is that **tokens solve perceptual aliasing in planning**. Two places in the world look alike
(the same object). A memory of types (one node per object, L54's facts) merges them: at the look-alike it holds the
exits of both places, and a plan through it takes a wrong turn. Tokens keep the two visits apart: each holds its own
links. This is L55's case (the same object leading elsewhere), now arising in a real task rather than a written path.
It is also the problem clone-structured cognitive graphs address (George et al. 2021) and the one hippocampal
"splitter" cells are thought to solve. Here it is solved in a spiking substrate with bound links, chosen and read by
a loop of selection (L56, L64) rather than learned by EM. That positions the work for a supervisor.

## The world

- A grid of 3 by 4 places with a few walls, so that the route between some places is not the straight one.
- Each place shows one object (L61's patterns of 3 of 8 units, 11 objects). Exactly one pair of places shows the
  same object; their exits differ.
- Four moves (N, E, S, W): four relations, so four permutation keys.
- The world lives in the protocol (Python), not in the network. Each step it shows the object at the agent's place,
  and the move the agent made.

## Two experiments

### L65: a map written by a tour, and a plan walked on tokens (open loop)

1. **The tour.** The protocol drives a fixed tour of the world (as L62's path is shown now), passing both
   look-alikes, each place once (a snake through the grid). Each step shows the object seen with the move that led
   there, and a token is written as in L62.
2. **Links both ways.** The agent must be able to go back. So each step also stores, in the token just written, a
   link back to the previous token by the inverse move (S for N). A token then holds two links superposed: L63's
   case, read at 0.90 and 0.93 there.
3. **The question.** The agent is at the end of the tour, and the goal is an object seen earlier. The question is
   given as the goal and the current token (the last written). There are no relations in the question: the plan is
   what has to find them.
4. **The planner.** The question is answered by L64's loop, with one change: the relation of each step is **searched,
   not given**. At each token the loop asks the moves one at a time, in a fixed order, skipping the inverse of the
   move it came by. A move that reaches nothing is ended by its timer and the next is tried. A move that reaches a
   token is taken: the token reached becomes the current one, and the move is recorded on an output register
   (`act[r]`). The walk stops on the goal (L56's `hit`). The moves recorded in order are the plan.
5. **Measures.** Goal reached on tokens (the walk stops on it), the plan's moves right in order, and wrong turns at
   the look-alike, as a function of the distance to the goal (2 to 6 moves).
6. **Conditions.**
   - *tokens*: as above.
   - *types*: the same tour written into one node per object (L54's facts with L62's bound links). At the look-alike
     the node holds both places' exits.
   - *no search*: the walk takes every move at once (L64's "any relation"), which scrambles the read.
   - *no back links*: only forward links; goals behind the agent are unreachable. The lesion that shows the back
     links are used.

### L66: the same agent in a closed loop with the world

1. The plan is carried out as it is found: each `act[r]` drives a move in the world.
2. The world shows the object at the new place. It is compared with the object of the token reached (a coincidence
   per unit, as L61's match). A match confirms the step. A mismatch is the residual, which stops the walk (`lost`):
   the first trace of C11 in this setting.
3. Then **exploration by the network itself, driven by curiosity**: no scripted tour. At each place the loop asks
   the moves in turn, as the planner does (L65). A move whose ask reaches no token (ended by its timer) is one the map
   does not hold from here: *unexplored*. It is noted on a latch per move (`unknown[r]`) and biases a selector of
   moves (a wta over the four, with a little noise to break ties), so the move taken leads where the map is empty.
   When every move from here is known, the noise alone chooses (a random step), until a place with an unexplored
   move is reached. The point for the thesis: **one circuit, the search on bound links, both plans and explores**.
   Its failures under aliasing say the same thing as L65's.
   - When the agent returns to a place, L63's `back` finds its token again by content. That is only safe where the
     object is not a look-alike, and that limit is part of the result: recognition under aliasing needs the context,
     which is where the item "the context generated inside the network" comes back.
   - *Measures:* places visited and links written against the steps taken, against a random walk (the same circuit,
     `unknown` cut: the lesion of curiosity); then the plans of L65 on the map written so.
   - *Conditions:* curiosity; random (the bias cut); tokens against types as in L65.
   - The goal is still given from outside (the question, as in L65). A goal chosen from a need (L16) and the choice
     between exploring and going to the goal (L56's selection) are possible next steps, not part of this design.

## What the language and the runner need

- **A world in the protocol (L66).** A `world:` block run every few ms during the simulation: it reads populations
  (`act[r]` above a rate), changes the world's state, and turns inputs on and off. Brian2's `Bench` and the GPU's
  `GpuBatch` both run in steps already (`run(duration)`, `set(name, on)`), so this is a runner mode, not a new
  simulator. On the GPU each copy has its own world.
- **Four relations.** L62's keys keep any permuted identity overlapping every other by one unit at most. A quick
  search did not find four such keys for 12 identities of 3 units in 12, 16 or even 20 units (it came within two
  violations at 20 and 24). So L65 will need about 24 identity units, identities of 4 units, or a decode tolerant to
  an overlap of 2 (to be settled first, on a bench, as L62 did).
- **Modules.** About 14 tokens (12 places, a few revisits) against L62's 8: about 80k neurons a copy, still fine on
  the GPU.

## Risks, and what would be done about them

- **The search loop is new** (asking moves in turn, a timer per failed move). L51b's back and L58's slots are the
  nearest. If it is too slow or leaky, the fallback is to ask the moves in parallel through separate address
  buses, one per relation, with a winner-take-all on the decoded tokens.
- **Superposed links** were measured for two per store (L63). Places in the middle of the tour need two (forward,
  back). A crossing would need three or four, so the first tour avoids crossings.
- **The count of steps (L64)** is not needed here: the walk stops on the goal, not after a number of steps.
- **Execution time:** each step of the walk takes about 400 ms simulated (L64), so a plan of six moves is about
  2.5 s. That is acceptable.

## Order

1. A bench for four relations (keys, identity size, decode), as a small text-form experiment.
2. L65 with its four conditions, tuned on tuning seeds, reported on 40 seeds, checked on Brian2.
3. The `world:` mode of the protocol (with a test on the playground), then L66: the closed loop, then curiosity
   against the random walk.

Functional markers only (§9.3, §9.4): "sees", "plans" and "lost" name states of the network, not experience.
