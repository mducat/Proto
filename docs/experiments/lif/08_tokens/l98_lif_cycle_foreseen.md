# L98: a cycle foreseen

`experiments/lif/08_tokens/l98_cycle_foreseen/` (text form, on `lib/kind_rules`; fourteen tokens, no kind).

**State (2026-12-14): a short report on the first twelve report seeds (GPU, `results/l98_cycle_foreseen_gpu.txt`,
rows in `results/l98_cycle_foreseen_gpu.json`); not checked on Brian2.** Before it, eight tuning seeds.

The worlds of L68 to L97 stand still: what the network learns of them is true whenever it acts. Here one thing
moves by itself, and the goal can only be reached by knowing what it will be *later*: a gate is open under one
sign of a cycle of four, and the sign moves on while the agent walks. The network has to hold a model of the
cycle, learned by watching it, and run it forward by as many steps as its walk will take. It is the first
experiment where something is simulated in time rather than looked up (the place of predictive models of the
world; here the model is a chain of learned transitions, stepped by the plan).

## The world

L76's ring of eight places round a centre, and a gate on the ring. A sign is seen from every place: one of four
objects, in a fixed order, moving on by one at each move the agent makes and at each tick it waits. The gate is
open under one sign only. The map is shown, the gate at its place, and the agent watches the sign through one
cycle (five signs, four transitions). Nothing is told of the order of the signs nor of the one that opens the
gate. Five episodes, each with the gate as its goal: the first from the centre; for the four others the agent is
put on another place of the ring (one to four moves from the gate) with the sign anywhere in its cycle. The
protocol is the world only: it moves the sign, carries out the walk, and waits a tick when the network says so.

## What the network does

Added to `lib/kind_rules` (its map, goal, wave and walk; no kind is shown and no rule is learned):

- *The sign seen.* The sign shown is a token like any other, found again by its content; a state marks the sign
  seen now (`sign_now`), another the one watched just before (`sign_before`).
- *What follows what.* A sign watched just after another keeps that one's identity in synapses
  (`comes_after <~ cue_id`, written in one trial, as L95's door keeps the place aimed at). Later, when a sign is
  put on the cue's bus, the sign that was watched after it answers. Four signs watched in a row are the cycle.
- *The sign foreseen.* A state, one token at a time. When a plan starts it is the sign seen now. A step puts it
  on the cue's bus; the sign that answers is held (`upcoming`), the sign foreseen is let go and the one that
  answered takes its place. With no answer the sign foreseen stays.
- *The plan is the clock.* The walk is planned by L67's wave, from the goal back to the agent, one generation a
  move. The protocol gives the model one step for each generation of the wave: when the wave reaches the agent,
  the sign foreseen has moved on by as many signs as the walk has moves. Nothing counts the moves. A tick waited
  gives one step more.
- *The gate found open.* The sign seen as the agent comes through the gate keeps that (`lets_through`), once.
- *Leave or wait.* Once the plan is made: the agent leaves if the gate was seen open under the sign foreseen
  (`leave`), and waits a tick if not (`hold_back`); with no sign known to open the gate it leaves.

## Controls

- `foreseen`: as written.
- `as seen`: the plan's wave does not step the model (its tick is cut): the sign foreseen stays the sign seen, and
  moves on only with the ticks waited. The agent leaves when the sign it sees is the one that opens the gate.
- `at once` (extra): the agent never waits. Chance: one sign in four.

## Short report (report seeds 100 to 111, GPU)

| condition | gate open on arrival, episodes 2 to 5 | by distance: 1, 2, 3, 4 moves | sign foreseen right | ticks waited | beyond the fewest | questions failed |
|---|---|---|---|---|---|---|
| foreseen | 1.00 ± 0.00 (48 of 48) | 12 of 12, 15 of 15, 13 of 13, 8 of 8 | 1.00 ± 0.00 | 1.56 ± 0.20 | 0.00 ± 0.00 | 0 of 168 |
| as seen | 0.17 ± 0.04 (8 of 48) | 0 of 12, 0 of 15, 0 of 13, 8 of 8 | 0.17 ± 0.04 | 1.42 ± 0.17 | | 90 of 168 |

(Mean ± standard error over the twelve seeds; the counts are episodes.) The predictions, on these seeds:

- *The gate is open as the agent arrives*: 48 episodes of 48, at every distance, and no tick is waited beyond the
  fewest that allow it. The sign foreseen as it leaves is the sign found at the gate in 60 plans of 60 (the first
  episodes too).
- *Acting on the sign seen arrives late by the length of the walk*: 0 of 40 at one, two and three moves, 8 of 8 at
  four, the length of the cycle.
- *The time to plan grows by the same amount for each move*: 7,114 ± 13 ms at one move, 16,394 ± 206 at two,
  26,372 ± 428 at three, 36,175 ± 411 at four (about 9.7 s a move), the same with and without the model's steps
  counted in.
- *One passage writes the sign that opens*: the first episode passes by chance (four seeds of twelve).

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | gate open on arrival, episodes 2 to 5 | by distance: 1, 2, 3, 4 moves | sign foreseen right | ticks waited beyond the fewest | questions failed |
|---|---|---|---|---|---|---|
| foreseen | 0 to 7 | 1.00 ± 0.00 | 1.00, 1.00, 1.00, 1.00 (± 0.00) | 1.00 ± 0.00 | 0.00 ± 0.00 | 0 of 112 |
| as seen | 0 to 2 | 0.17 ± 0.08 | 0.00, 0.00, 0.00, 1.00 (± 0.00) | 0.20 ± 0.12 | | 22 of 42 |
| at once | 0 to 2 | 0.50 ± 0.14 | | | | |

(Mean ± standard error over the seeds; `at once` was run before the protocol's correction below, which does not
touch a run that never waits.) With the model the agent waits 1.56 ± 0.25 ticks an episode. The plan takes
7,100 ± 14 ms with the gate one move away, 16,625 ± 417 at two, 25,683 ± 385 at three, 35,617 ± 538 at four.

## Predictions

- *The gate is open as the agent arrives, whatever the distance and the sign at the start*, and the agent waits
  the fewest ticks that allow it, no more.
- *Acting on the sign seen arrives late by the length of the walk*: the gate is open on arrival only when the walk
  is as long as the cycle (four moves), and never at one, two or three.
- *The time to plan grows by the same amount for each move* (about 9.5 s a move here: a generation of the wave and a
  step of the model), with the distance and not with the ticks to wait.
- *One watching writes the model, one passage the sign that opens*: in the first episode the agent leaves at once
  and passes by chance (four seeds of eight); from the second it does not miss.
- A step lost leaves the sign foreseen one sign behind (it stays); none was lost in 40 plans.

## What was traced

- The first eight seeds passed 0.86 of the time, the sign foreseen wrong in a quarter of the plans. The steps
  given by the wave were all right. The error came at a tick waited: the sign is watched (its `comes_after` fires
  while it is noted), and the step given 50 ms later took that sign as one that follows, beside the right one:
  two signs foreseen. The step is now given before the sign is watched, and 600 ms are left after a note.
- `lit`, `coming`, `moved`, `noting`, `follows` and `passed` are names of the libraries.

## Limits

- Twelve report seeds, a short report; no Brian2.
- *Time is the agent's own moves.* The sign moves on when the agent moves or waits a tick, and a generation of the
  wave is one move: the plan can clock the model because both count the same thing. A world with its own pace,
  faster or slower than a move, needs a rhythm the network does not have.
- *The model is open-loop.* The sign foreseen is not compared with the sign found on arrival; a cycle that
  changed would not be noticed, and no surprise is marked.
- *The cycle is a chain with one successor each.* A sign followed by two others, or a cycle watched only in
  part, is not handled; the watching is a phase of its own, and the protocol says which signs were watched in a
  row (after a walk nothing is noted).
- *Only the time of arrival matters.* A thing that moves across the agent's path (a guard on a round) needs the
  walk itself run forward, place by place, against the other's; the wave runs from the goal back.
- *What the protocol decides*: the step of the model at each generation and each tick waited, the tick that
  weighs leaving, and the wait itself.
- Fourteen tokens (`MODULES` = 14), the library's first fourteen identities.
