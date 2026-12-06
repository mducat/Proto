# Experiment L66: the agent in a closed loop with its world (`experiments/lif/08_tokens/l66_closed_loop/1_wait/`)

The third step of roadmap item 8 (`docs/design/agent_in_world.md`): the plan carried out as it is found, the world
answering each move, then exploration by curiosity. Written step by step.

## Step 1: the protocol waits on the network

A closed loop needs a protocol that reacts to what the network does. The first piece is `wait until`
(`docs/netlang.md`): `wait until found, dead within WINDOW` waits until one of these populations holds (50 Hz over
100 ms), at most WINDOW ms. A protocol that has one is run as the simulation goes (`proto.lif.live`), on Brian2 and on
the GPU, each job's schedule in a thread of its own; the populations waited on are tapped from the GPU's record of
spikes as they come (`_Network.tap`, `peek`), the simulator itself unchanged.

L66 is so far L65 as it is (its circuit, values and constants through pinned `use`s, the same fingerprints), each
question ended once the walk ends (on `found`, or on `dead` when it gives up) instead of after its 8 s window.

On the eight tuning seeds on the GPU (condition tokens), against L65 on the same seeds:

| | Before | Past | Wrong | Time (ms) | Running time |
|---|---:|---:|---:|---:|---:|
| L65 (fixed window) | 0.88 ± 0.09 | 0.35 ± 0.14 | 0.00 ± 0.00 | 2916 ± 416 | 10 min 36 s |
| L66 (ended when the walk ends) | 0.96 ± 0.04 | 0.25 ± 0.14 | 0.00 ± 0.00 | 2654 ± 346 | 9 min 05 s |

- **The answers are those of L65.** Until a question ends, a copy's run is L65's spike for spike; the questions after
  it start earlier, from a slightly different state: five of 40 answers changed, two gained and three lost.
- **It saves 15 %, not the 40 to 50 % hoped.** Failed walks seldom signal `dead` (inferred from the saving, not counted walk by walk): they search until the window
  ends, as in L65. And the copies of a batch share a clock, so a batch lasts as long as its slowest copy. A walk that
  gives up when it should (its exhaustion signalled) would save more; so would batches refilled with new jobs as
  copies finish (not done).
- Not run on the report seeds: the circuit is L65's, whose report stands.

## Step 2: the moves carried out in the world, and the world's answer checked (`08_tokens/l66_closed_loop/2_world/`)

L65's circuit with two additions:

- **The move taken**, `act[r]`: a register set when the move asked reaches a token (`done_ask & step[r]`, as L65's
  `heading` notes the move back, with a tighter write), cleared with the answer. The protocol keeps the agent's place in
  the world: each `act[r]` that starts to hold moves it (`wait until act[0], ..., found, dead, lost`, `which`).
- **The world's answer checked.** Once the move is carried out the world shows the object of the place reached
  (`see[o]`, 150 ms). It is compared with the object of the token the move reached (`agree[o] = see[o] & answer[o]`),
  only while that token is still read (`checking = seen & ans_on`). Seen and not confirmed is a mismatch, which sets
  `lost` and stops the loop: the map is wrong here (the first trace of C11, the residual, in this setting).

`score` counts whether the walk ended on the goal's place in the world, not only on its object, and whether it ended
as lost. Conditions: L65's four, and **no check** (the mismatch cut: the lesion of the comparison).

On the 40 report seeds on the GPU (`results/l66_lif_closed_loop_gpu.txt`), standard errors over seeds:

| Condition | Before | Past | Wrong | World before | World past | Lost before | Lost past |
|---|---:|---:|---:|---:|---:|---:|---:|
| tokens | 0.66 ± 0.06 | 0.22 ± 0.05 | 0.01 ± 0.01 | 0.70 ± 0.06 | 0.22 ± 0.05 | 0.14 ± 0.05 | 0.24 ± 0.06 |
| types | 0.50 ± 0.07 | 0.03 ± 0.02 | 0.01 ± 0.01 | 0.53 ± 0.07 | 0.00 ± 0.00 | 0.24 ± 0.06 | 0.26 ± 0.06 |
| no back links | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.04 ± 0.03 | 0.01 ± 0.01 |
| no search | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no check | 0.68 ± 0.06 | 0.23 ± 0.05 | 0.01 ± 0.01 | 0.70 ± 0.06 | 0.23 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 |

- **The world follows the walk.** On tokens the walk ends on the goal's place at 0.70 before the look-alike and 0.22
  past it, as L65's walk on the same seeds (0.69 and 0.25).
- **Past the look-alike, tokens reach the right place and types do not** (0.22 against 0.00): with types, the token
  found again holds both places' links, and the walk leaves the look-alike by the wrong place's.
- **The check signals failures without costing successes.** Without it the walks succeed as often (0.68 and 0.23
  against 0.66 and 0.22, within one error), and nothing is lost. With it, about half of the failed walks on tokens before the look-alike and a third past it end
  as lost (0.14 of 0.30 before the look-alike, 0.24 of 0.78 past it) instead of searching on until the window ends; on
  the tuning seeds none of the walks that succeeded was lost.
- **The double counts came from the reading, not the circuit.** `act` fades slowly once set (180 Hz, then 58, 56, 48,
  43 Hz), crossing 50 Hz back and forth, and a fresh hold was read as a second move. A wait now counts again the
  population that ended the wait before only once it has let go (under 25 Hz over 50 ms); the others count when they
  start to hold since that onset, not when already held. Two earlier forms of `act` failed (held until the copy; held
  until the next ask).

Limits: the world shows its answer 100 to 200 ms after the move (the time a hold takes to be read), so the check works
only while the token reached is still read; the walk itself is L65's, weak on long walks; `lost` stops the walk but
nothing yet repairs the map; not checked against Brian2.

## Step 3: exploration by curiosity (`experiments/lif/08_tokens/l66_closed_loop/3_explore/`)

The agent now writes its map itself. A world of 3 by 3 places on a torus (no walls: every move leads to a place), each
place showing its own object. The agent starts on a place, its object shown. At each of 12 steps the network chooses a
move, the world carries it out and shows the place reached with the move: a new place writes a token (L62), a place
seen before is shown with `back` and found again by content (L63), and the links are written both ways (L65).

- **The move chosen.** L65's search runs in an exploring mode (`explore`) from the token where the agent is: every
  move is asked in turn, none is taken. A move that reaches a token is a move made before from there: it is noted
  `known`. A move given up by its timer is unknown. Once no move is left to ask (`dead`), the first unknown move is
  chosen (`go[r]`, by vetoes). If none is chosen (every move known, or the search stalled) the protocol draws one.
- **Where the agent is.** `at` is let go (`unmark`) and set again on the token written or found last after each move;
  that token is lit again as the last written (`resume`) just before the world shows the place reached, since L62's
  `last` fades within 2 s and an exploration takes 3 to 4.

Conditions: **curiosity**; **random** (the protocol draws every move: the random walk, on the same circuit, which
only writes); **no known** (the veto of the known moves cut: the first move asked and given up is chosen, known or
not: the lesion of the memory of the moves made).

On the 40 report seeds on the GPU (`results/l66_lif_curiosity_gpu.txt`, 27 min), standard errors over seeds:

| Condition | Coverage | New | Untaken | Chosen |
|---|---:|---:|---:|---:|
| curiosity | 0.89 ± 0.02 | 0.59 ± 0.02 | 0.83 ± 0.02 | 0.95 ± 0.01 |
| random | 0.77 ± 0.02 | 0.49 ± 0.01 | 0.63 ± 0.02 | |
| no known | 0.41 ± 0.03 | 0.23 ± 0.02 | 0.33 ± 0.02 | 0.97 ± 0.01 |

Coverage is the share of the nine places visited after 12 moves; new, the share of moves that reached a place not yet
visited; untaken, the share of moves not made before from that place (either way); chosen, the share of steps where
the network chose. On the eight tuning seeds: 0.93 ± 0.04, 0.75 ± 0.04, 0.33 ± 0.00.

- **Curiosity covers more than a random walk** (0.89 against 0.77, about four standard errors, unpaired), by choosing
  moves it has not made (0.83 against 0.63).
- **The memory of the moves made is what does it.** Without the veto of the known moves the agent turns around one
  column (north, three places) and covers 0.41: worse than chance, since the first move is always chosen.
- **The policy is the simplest one**: the first move not made from here, in a fixed order (N E S W). It looks one move
  ahead only; it does not go towards a place known to have untried moves.

Found while tuning, on traces (`python -m proto.lif.lang rates ... --trace`):

- `at` stayed on two tokens: a 100 ms `unmark` left enough in the hold for `mark` to light it again (400 ms, then a
  wait of 600).
- `last` had faded by the time the world answered, so the link of the move was not written and the place found again
  did not take the mark (`resume`).
- The token reached came back after its clear and passed for the next move's answer: `clear_answer` is now held by a
  level between the asks (`resting`), and a move is known as soon as a token is reached (`res_on`), not when its
  object is read (a read that did not decode stalled the search: the timer is vetoed while a token is reached).
- `moved` was set by a leak of `done_copy` (15 Hz while `ch_copy` is shut) and let go the move being asked: shut while
  exploring. The same leak exists in L65's walk.
- The veto of the known moves at 30 let a known move through (a known move holds at 70 Hz, a tried one at 110): 90.
- A place seen again after seconds of exploring was often not found (`seen_again` at 10 to 16 Hz, its features at 35
  to 45 Hz against a floor of 50): floor 42 in this folder.
- The current token sometimes let go after a move known: `here` is held for the whole exploration.

Limits: a torus of nine places, without walls (a move into a wall would be asked again at each visit: it writes
nothing); the order of the moves is fixed; the first three fixes are the protocol's or this folder's values, tuned on
seed 0's trace and eight seeds; the link back written at a place found again is not always read (the agent then makes
a move it has made the other way); a place not found again leaves the agent's mark on the wrong token, and nothing
detects it here (step 2's check is not in this folder); exploring and planning are not joined yet (L65's walk runs
on a tour shown from outside); not checked against Brian2. Functional markers only (§9.3, §9.4).

## On the map library (2026-12-05)

Steps 2 and 3 run again on `experiments/lib/map` (L67's fixes of the map: identities of 5 units in 48, writes held
harder, places shown 300 ms, a stricter match of a place seen again; `l67_lif_explored_map.md`), nothing else
changed: copies of the two folders whose files `use "lib/map"` and whose `show` is L67's. 40 report seeds on the
GPU, a standard error over the seeds.

Step 2 (`results/l66_2_on_lib_map_gpu.txt`), the goal's place reached in the world:

| Condition | World before | World past | Lost before | Lost past |
|---|---:|---:|---:|---:|
| tokens, as published | 0.70 ± 0.06 | 0.22 ± 0.05 | 0.14 ± 0.05 | 0.24 ± 0.06 |
| tokens, on `lib/map` | 0.65 ± 0.07 | 0.46 ± 0.07 | 0.19 ± 0.06 | 0.27 ± 0.06 |
| types, as published | 0.53 ± 0.07 | 0.00 ± 0.00 | 0.24 ± 0.06 | 0.26 ± 0.06 |
| types, on `lib/map` | 0.78 ± 0.05 | 0.18 ± 0.06 | 0.09 ± 0.04 | 0.46 ± 0.07 |
| no check, as published | 0.70 ± 0.06 | 0.23 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no check, on `lib/map` | 0.71 ± 0.06 | 0.51 ± 0.07 | 0.00 ± 0.00 | 0.00 ± 0.00 |

Step 3 (`results/l66_3_on_lib_map_gpu.txt`), 12 moves on the torus:

| Condition | Coverage | New | Untaken | Chosen |
|---|---:|---:|---:|---:|
| curiosity, as published | 0.89 ± 0.02 | 0.59 ± 0.02 | 0.83 ± 0.02 | 0.95 ± 0.01 |
| curiosity, on `lib/map` | 0.99 ± 0.01 | 0.66 ± 0.00 | 0.98 ± 0.01 | 0.99 ± 0.00 |
| random, on `lib/map` | 0.77 ± 0.02 | 0.49 ± 0.01 | 0.63 ± 0.02 | |
| no known, on `lib/map` | 0.33 ± 0.00 | 0.17 ± 0.00 | 0.25 ± 0.00 | 1.00 ± 0.00 |

- **Past the look-alike the walk reaches the goal's place twice as often** (0.46 against 0.22), and types now pass it
  at times (0.18), as in L65 on this library (0.68 and 0.24 on tokens there, where nothing is checked).
- **The check now costs something.** Without it tokens reach 0.71 and 0.51; with it 0.65 and 0.46, and 0.19 of the
  walks before the look-alike end as lost. With types past the look-alike it does its work (lost 0.46). The
  comparison's window was set for places shown 150 ms and was not set again: some of these are false alarms. Not
  traced.
- **Curiosity covers nearly the whole torus** (0.99, 0.98 of its moves not made before): what it lacked as published
  was places found again, which the map's stricter match gives. Without the memory of the moves made it turns round
  one column (0.33).
- So L67 step 2's weak exploration (0.67 behind walls) is not the map's: what is new there is the walls.
- One run each, on the GPU only; the library's values were set on two tuning seeds of L67's world and not searched;
  L66 as published stays pinned on `lib/tour_walk`.

## The map written whole (2026-12-06)

The triage of step 2 on `lib/map` (`results/triage_l65_l66_2_on_lib_map_tuning.txt`) had put its `lost` walks down to
links the map held half: three units of five, some of them at 45 to 140 Hz, which a read counts as whole. The map
decoded after the tour, seed by seed (every token's units and links against the links the tour should leave), showed
where they came from, and `lib/map` now writes a unit whole or not at all:

- **A stored unit kept any rate.** A latch with its own inhibitory population, written weakly, stays at any rate
  from 30 to 230 Hz for good (some of its neurons hold each other). Without that inhibition it is silent or at
  445 Hz, whatever the write (`WHOLE`).
- **The weak writes had three sources.** The look-alike's first token matched the object shown without `back` (three
  features against its floor, 50 to 150 Hz) and a few spikes made it the last written again, so that its identity
  went into the links being written (`seen_again until unasked`). A write gate's hold let one neuron or two
  through while the move was shown (10 to 16 Hz), which lit a unit beside the identity's: the write now needs a real
  drive (a set of 8 instead of 20). And the last written, a latch that fades, came back at 8 to 35 Hz after the gap
  that cleared it and opened the link back of a token two places before: it now holds by itself (a recurrence of
  1.2; at 1.0 it still went out within 0.8 s, before step 3's exploration marked where the agent is), against a
  floor, and is cleared by a gap of 250 ms between places (100 did not clear it).
- **After the tour the stored map has no unit off on any of the 20 tuning seeds** (one seed of the first twelve
  before), and the same 20 s later.

With the map right, the failures left were the walk's and the check's, each a gate that leaked: the move back did not
hold its veto (`came` at 45 Hz against `run` at 250; the walk went 11 10 11), the move back was written from all four
moves at once (`heading`'s write had a gate's default hold of 4), `came` let go within half a second, and step 2's
check called lost walks whose place agreed (`confirmed` at 276 Hz let `checking` through at 11 to 13 Hz: the false
alarms the section above put on the comparison's window). The first three are in `lib/map`'s values; the check's
veto (120 for 30) is step 2's own, in the copy run here. On the 20 tuning seeds, tokens
(`results/triage_l66_2_on_lib_map_whole_tuning.txt`): 51 questions of 100 failed before, 3 after; on the eight
validation seeds, which none of this was set on, 16 of 40 before and none after.

Step 2 again, 40 report seeds, every seed (`results/l66_2_on_lib_map_whole_gpu.txt`):

| Condition | World before | World past | Lost before | Lost past |
|---|---:|---:|---:|---:|
| tokens, on `lib/map` as it was | 0.65 ± 0.07 | 0.46 ± 0.07 | 0.19 ± 0.06 | 0.27 ± 0.06 |
| tokens, the map whole | 0.94 ± 0.04 | 0.91 ± 0.04 | 0.06 ± 0.03 | 0.05 ± 0.03 |
| types, on `lib/map` as it was | 0.78 ± 0.05 | 0.18 ± 0.06 | 0.09 ± 0.04 | 0.46 ± 0.07 |
| types, the map whole | 0.97 ± 0.02 | 0.33 ± 0.07 | 0.03 ± 0.02 | 0.53 ± 0.08 |
| no check, on `lib/map` as it was | 0.71 ± 0.06 | 0.51 ± 0.07 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no check, the map whole | 0.94 ± 0.04 | 0.91 ± 0.04 | 0.00 ± 0.00 | 0.00 ± 0.00 |

- **The walk carried out in the world reaches the goal's place nine times in ten, before the look-alike and past
  it** (0.94 and 0.91), where it was 0.65 and 0.46. The gap with types past the look-alike is the result: 0.91
  against 0.33.
- **The check no longer costs anything, and does its work.** With tokens it stops 0.06 of the walks (as many reach
  the goal without it); with types past the look-alike, where one token holds two places, it stops half of them
  (0.53), each with the world showing another object than the token reached.
- **What still fails** (17 questions of 200 with tokens): lost (7), the walk still going at the end of its window (5),
  no way on the stored map (2: the map is not right on every report seed), found on the map but not in the world
  (2), given up (1). Not traced: the report seeds are not looked at.

Step 3 again (`results/l66_3_on_lib_map_whole_gpu.txt`), the copy's relight of the last written doubled
(`last.resumed : w=80`, against that latch's floor):

| Condition | Coverage | New | Untaken | Chosen |
|---|---:|---:|---:|---:|
| curiosity, on `lib/map` as it was | 0.99 ± 0.01 | 0.66 ± 0.00 | 0.98 ± 0.01 | 0.99 ± 0.00 |
| curiosity, the map whole | 0.99 ± 0.01 | 0.66 ± 0.01 | 0.97 ± 0.01 | 0.99 ± 0.01 |
| random, the map whole | 0.77 ± 0.02 | 0.49 ± 0.01 | 0.63 ± 0.02 | |
| no known, the map whole | 0.35 ± 0.01 | 0.18 ± 0.01 | 0.27 ± 0.01 | 0.99 ± 0.00 |

- **The exploration is unchanged** (0.99 of the torus). It was the test of the last written: with that latch at a
  recurrence of 1.0, which the tour's map and step 2 were content with, the same run covered 0.89 ± 0.02 and chose
  a move at 0.82 of the steps only (the token written was no longer the last when the protocol marked it).
- One run each, on the GPU only. The values were set on the stored map of the tuning seeds and on the triage of the
  search seeds, none searched with `proto.lif.lang tune` (`docs/tech_debt.md`); L66 as published stays pinned on
  `lib/tour_walk`. The outputs are functional markers (§9.3, §9.4).

## Next

L65's walk on a map the agent explored itself (curiosity, then goals), with step 2's check; walls: L67.
