# L100: when to leave

`experiments/lif/08_tokens/l100_time_to_leave/` (text form, on `lib/cycle_clock`, L98's and L99's parts; fourteen
tokens, no kind).

**State (2026-12-14): a short report on the first twelve report seeds (GPU, `results/l100_time_to_leave_gpu.txt`,
rows in `results/l100_time_to_leave_gpu.json`); not checked on Brian2.** Before it, eight tuning seeds.

L98 chose when to leave in a world that moved one step at each move of the agent: the plan could count. L99 gave the
network a clock of its own, but the agent went to the gate and waited there. Here both are needed at once: the sign
moves on by the world's clock, a move of the agent takes a time of its own that is not a whole number of signs, and
the gate answers once, as the agent arrives. The agent has to leave at the moment that brings it there under the
open sign, from wherever it starts, with nothing to be seen while it plans, waits and walks.

## The world

L99's: a ring of eight places round a centre, a gate on the ring, a sign of a cycle of four that changes every 4.0 to
5.6 s (drawn by seed), the gate open under one. A move takes 1.6 s to 2.0 s less than a sign (drawn by seed): one to
four moves last 1.6 to 14.4 s. Shown first: the map, the gate at its place, the sign through one cycle, then one move,
made as the sign changed. Nothing is told of the order of the signs, of how long a sign or a move lasts, nor of the
sign that opens. Episode 1 is L99's, at the gate: it is pushed at each turn of the clock until it opens. Then four
episodes, one from each distance (one to four moves), in an order drawn: the sign is seen to change once and hidden,
the walk is planned, and the agent leaves when the network says so. The protocol is the world only: the sign by its
clock, each move carried out in its time, and the gate open or shut as the agent arrives.

## What the network does

Added to `lib/cycle_clock` (the cycle kept in synapses, the clock of beats, the period learned, the sign foreseen):

- *What is left of a sign once a move is made.* The clock starts again when a move ends, and the beat it has reached
  when the sign next changes is kept in synapses (`left_after_move <~ beat`), as L99 keeps the length of a sign.
  One move watched writes it.
- *The plan moves the clock on.* A turn that comes at that beat, rather than at the sign's end, comes early by
  exactly one move. Each generation of the wave that plans the walk (one move of the path) cuts one turn short
  (`to_count`, taken up at a fixed beat of the turn as `armed`). When the wave has reached the agent the clock is ahead
  of the world by the length of the walk, and the sign foreseen is the one it would find if it left now.
- *Leaving.* The clock goes on at the world's pace, ahead by the same time. At the beats 10 to 19 of a turn (1.3 to
  2.6 s into the sign it would find), with the plan made and every move counted, the agent leaves if the gate was found
  open under the sign foreseen.

Nothing counts the moves, adds the times or works out a moment of departure: the walk's length is how far ahead the
clock has been moved, and the moment comes by itself.

## Controls

- `in time`: as written.
- `as now`: the plan's wave does not move the clock on (`generation` cut, the lesion of what is added): L99's clock,
  right about the present; the agent leaves when the gate is open as it leaves.

## Short report (report seeds 100 to 111, GPU)

| condition | gate open on arrival | by distance: 1, 2, 3, 4 moves | sign foreseen right | into the sign on arrival, ms | waited, plan made, s | left for the first passage | questions failed |
|---|---|---|---|---|---|---|---|
| in time | 1.00 ± 0.00 (48 of 48) | 12, 12, 12, 12 of 12 | 1.00 ± 0.00 | 1,215 ± 79 | 10.3 ± 0.4 | 0.81 ± 0.06 | 0 of 156 |
| as now | 0.25 ± 0.03 (12 of 48) | 11, 1, 0, 0 of 12 | 0.25 ± 0.03 | 2,544 ± 139 | 7.8 ± 0.9 | | 72 of 156 |

(Mean ± standard error over the twelve seeds; the counts are episodes.) The predictions, on these seeds:

- *The gate is open as the agent arrives*: 48 episodes of 48, the sign last seen 7.9 ± 0.2 periods before (3.2 to
  11.4), with signs of 4.0 to 5.6 s and moves of 1.6 to 3.2 s.
- *The error does not grow with the length of the walk*: 1,263 ± 76, 1,229 ± 88, 1,192 ± 85 and 1,175 ± 101 ms into the
  sign at one, two, three and four moves (550 to 1,750 ms over the 48).
- *Acting on the present is right only when the walk is shorter than what is left of the sign*: 11 of 12 at one move,
  1 of 12 at two (moves of 1.6 s under a sign of 5.0 s), 0 of 24 farther. The miss at one move left late in the sign.
- *The wait is bought by safety*: 9 departures of 48 let a first passage go and waited a cycle, about one in
  five; the 39 others left 550 to 1,750 ms after the first moment that would have done.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | gate open on arrival | by distance: 1, 2, 3, 4 moves | sign foreseen right | into the sign on arrival, ms | waited, plan made, s | left for the first passage | questions failed |
|---|---|---|---|---|---|---|---|---|
| in time | 0 to 7 | 1.00 ± 0.00 (32 of 32) | 1.00, 1.00, 1.00, 1.00 (± 0.00) | 1.00 ± 0.00 | 1,181 ± 73 | 9.9 ± 0.6 | 0.84 ± 0.05 | 0 of 104 |
| as now | 0 to 2 | 0.25 ± 0.00 (3 of 12) | 1.00, 0.00, 0.00, 0.00 (± 0.00) | 0.25 ± 0.00 | 2,358 ± 56 | 12.4 ± 2.1 | | 18 of 39 |

(Mean ± standard error over the seeds.) The sign was last seen 8.1 ± 0.2 periods before the arrival. By distance, `in
time` arrives 1,263 ± 83, 1,256 ± 64, 1,044 ± 94 and 1,163 ± 73 ms into the sign at one, two, three and four moves.
Five departures of 32 let a first passage of the open sign go and waited a cycle.

## Predictions

- *The gate is open as the agent arrives, at every distance*, whatever the two lengths of the world.
- *The error does not grow with the length of the walk*: the agent arrives as far into the sign from four moves as
  from one (the moves are each learned and used as one length in beats, and the cuts add no visible error).
- *Acting on the present is right only when the walk is shorter than what is left of the sign*: the control passes at
  one move and fails at every other distance.
- *The wait is bought by safety.* The agent leaves so as to arrive about 1.2 s after the gate opens, so it waits that
  much more than the fewest. If the plan ends while the clock is already past those beats in the open sign, it
  lets that passage go and waits a whole cycle: in the time of (a sign less about 1.5 s) out of a cycle, about one
  episode in six.
- *The plan costs more than the walk*: about 7 s a move, with the distance (L98), during which the world goes on;
  the clock's turns during the plan are what makes its result still true when it ends.

## Limits

- *Seeds*: see State; no Brian2.
- *One length for every move*, learned from one move that the world makes as the sign changes; moves of different
  lengths (a slow path) would need a length kept by each link.
- *A move has to be shorter than a sign by at least 2 s* (the first beats of a turn step the model, and the cut comes
  after them); a move longer than a sign is not handled.
- *Open loop*: nothing is corrected on the way or at the gate, and a world that changed its pace would not be noticed.
- *Which way to go is not weighed against when*: the plan is the shortest walk; waiting on the way, or a longer walk
  that arrives sooner under the sign, is not considered.
- *What the protocol decides*: what is watched for the two lengths (`pacing`, `timing`), the wave's steps, and that the
  choice of a move falls within the time of that move.
- The beats (when a move is taken up, when to leave) are set by hand.
