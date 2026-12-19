# Experiment L130: one agent finds the map by walking (`experiments/lif/17_agent/l130_explores_the_map/`)

**State (2026-12-19): done, reported once on 40 report seeds (100 to 139; the run was meant for the first 12, and
the whole set was run: all are given). GPU. Not checked on Brian2.**

Step 5b, its last brick. In L129 the agent was led along the squares and back before acting, and the map it planned
on was that tour's. Here nobody shows it the map: the network writes each joint as its body walks it, and when its
plan finds no way it tries a move it has not tried from where it stands. L129's network, with the parts below added;
about 298,000 neurons.

## The world (`circuit.protocol`)

L129's room (three stores and two keys on five squares of a grid, turned for each seed), things, kinds, needs and
six effectors with no names (four moves, take, use; which is which drawn for each seed). The five things are shown
once, nothing said of the moves between them, and the agent is set down on one of them. After a move of its own,
the square reached is shown with the move its body made, and the network writes the joint (lib/map's store, as the
tour did in L129). The first episode has 480 s, the later ones 300 s.

## What is added to the network (`circuit.net`)

1. **No way, then a move not tried.** A plan that ends with no way no longer makes the need yield: the agent takes
   the first move not yet tried from the square where it stands, fires the effector kept for it (or one not yet
   kept), and plans again from the square reached.
2. **Each square keeps the moves tried from it** (one latch a move on each place token): a move felt there, or a
   wall met (the effector kept for that move fired and nothing felt, or every effector fired for it in vain). With
   every move tried from one square, the need yields and that square forgets them.
3. **An effector fired against a wall is not at fault** when it is the one kept for that move.
4. **A plan with no stage on ends** as if no way were found (a stage latch set too weakly left a plan waiting for
   ever).
5. **The move felt is let go once the square reached is marked**: the pause after a move was at times cut, and the
   move felt was credited to the next effector fired (the effector that uses was then kept as a move).

## Control

- **no moves kept**: a square keeps no move tried from it (`token.walled`, `token.gone` lesioned): the same move is
  tried again from where it stands.

## Results (40 report seeds, 100 to 139, GPU, run once)

`results/l130_explores_the_map_gpu.txt` (whole: the first need, the looking, three later needs a seed),
`results/l130_explores_the_map_no_moves_kept_gpu.txt` (the control: the first need and the looking). Means over the
seeds, ± one standard error.

| condition | images sorted | first need met | served (later) | the five squares stood on | moves until then | seconds until then | joints walked (of 5) | seconds of a plan, 1 / 2 / 3 moves | seconds between two moves | seconds, need met with nothing supposed |
|---|---|---|---|---|---|---|---|---|---|---|
| whole | 0.97 ± 0.01 | 0.45 ± 0.08 | 0.51 ± 0.06 | 0.97 ± 0.02 | 15.2 ± 4.9 (median 7) | 164 ± 14 | 4.65 ± 0.14 | 6.6 ± 0.5 / 10.8 ± 0.3 / 14.3 ± 0.7 | 5.21 ± 0.25 | 29.0 ± 1.6 |
| no moves kept | 0.98 ± 0.01 | 0.03 ± 0.02 | | 0.00 ± 0.00 | | | 1.68 ± 0.10 | | | |

- **The agent finds the map by itself.** On 39 seeds of 40 it stands on all five squares, after 7 moves at the
  median, and walks 4.65 of the 5 joints; the map it writes is the one it then plans on. The first need is met on
  18 seeds of 40, the later ones 61 times of 120; 6 seeds lose nothing.
- **Without the moves tried kept, it does not explore**: the same move is tried again from where it stands, the
  agent stays on one or two squares (1.68 joints walked, never the five) and the first need is met once in 40.
- On the six tuning seeds (three later needs): 29 questions of 36, first 0.67 ± 0.21, served 0.72 ± 0.10. The report
  seeds lose more.

### The losses

The triage finds no cause for most (63 of 81 lost questions; 12 more follow a first need lost). Seen while tuning:

- the move felt credited to the next effector fired (fixed: item 5 above);
- a plan stage that did not take (fixed: item 4);
- a need whose question ends on a kind (`kind KEY`) before a key is supposed: the plan finds no way, the agent
  explores toward nothing, and the need yields when every move from one square is tried (the time is not lost to
  the map, which is written meanwhile, but it is lost to the need);
- a long search on a seed whose effectors are found late: one seed made 182 moves before standing on all five.

## What the circuit predicts

- **Exploration is local and in a fixed order**: from a square the moves are tried in the order of the effects
  (north, south, east, west), each once; a square left is not avoided, so the walk is a depth-first visit without
  memory of the squares already seen, beyond the moves tried from each. The five squares take 7 moves at the median
  (5 joints, 4 walls met on the way).
- **A plan costs what it cost in L129** (6.6, 10.8 and 14.3 s at one, two and three moves): the map written by
  walking is read by the same wave as the map given by a tour.
- **The map is only what was walked**: a joint never walked is never planned on, and the agent may make a detour
  (1.22 ± 0.96 moves beyond the fewest on the first need's trips, 0.42 ± 0.30 later) where a shorter way exists but
  was never taken.
- **What is lost when the moves tried are not kept is the exploration itself**, not the walk: the plan and the steps
  are those of the whole circuit.

## Limits

- The report is weak: half of the needs are met, against 0.72 on the tuning seeds and 0.70 for L129 with the tour;
  most losses are untraced.
- A need ending on a kind still starts a plan (and now an exploration) toward it.
- Which move is tried first is fixed by the order of the effects; no curiosity chooses among the moves not tried.
- The squares are the stores and the keys themselves, as in L129; the grid has five squares and no dead end deeper
  than one.
- The report ran on 40 report seeds instead of 12: the results above are on all 40 (on the first 12: first 0.25 ±
  0.13, served 0.44 ± 0.09).
- The page: `results/traces/lif/17_agent/l130_whole_0_replay.html` (a tuning seed, with `about.txt` at its top).
