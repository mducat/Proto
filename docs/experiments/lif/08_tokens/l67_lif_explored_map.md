# Experiment L67: a plan on a map the agent explored itself (`experiments/lif/08_tokens/l67_explored_map/`)

The last step of roadmap item 8 (`docs/design/agent_in_world.md`): explore, map, plan. L65 walks a map by taking the
first move that reaches a token; on a map with a loop it goes the long way round as often as not, and with a dead end
it can get stuck. L67 adds a plan made before the walk, and then runs it on a map the agent wrote while exploring by
curiosity (L66.3), the moves carried out in a world and checked (L66.2). Two steps, both on `lib/map_plan` since
2026-12-06 (the map that reads back whole, `lib/map`, and the plan: the lines the two steps share); each folder keeps
its conditions, and step 2 its exploring. The first report (2026-12-05) was run on `lib/tour_walk` with the map's
fixes in L67's own files; its numbers are kept below for comparison.

The world: 3 by 3 places, each showing its own object. The eight places of the border are a ring; the centre is a
dead end, joined to one border place only (the junction); every other side is a wall. Turned and mirrored per seed.
Between two places of the ring there are two ways round; the centre is reached only through the junction. No two
places look alike: a place seen again is found by its content, which would merge look-alikes.

## Step 1: a wave from the goal sets a pointer on each token (`1_wave/`)

The map is written by a tour shown from outside: the centre, round the ring, and the junction again, found by content
(`back`), which closes the ring in the map and gives the junction's token three links. Then four questions per seed:
the agent is put on a place, which it finds again by content, and given a goal, the object of another place (two goals
at two moves at most, two at three or more).

- **The wave.** The goal's token is found by its object (L62's match) and marked `lit` and `front`. Then, one
  generation at a time: each token of the front is surveyed in turn (every move asked from it, none taken, L66.3's
  exploring mode); a token reached for the first time keeps the move back to the one surveyed (`toward[INV[r]]`), its
  pointer toward the goal; the tokens that just got a pointer are the next front, and their pointers are sealed
  (`lit`). The wave stops when the token where the agent is (`at`) is lit, or after six generations.
- **The guided walk.** L65's walk with one veto: only the move the current token points to is asked
  (`avail[r] until stray[r]`, `stray[r] = follow & !point[r]`). The move taken is carried out in the world and the place
  reached is checked against the token reached (L66.2).
- **What paces the wave is the protocol.** The pointers, the front, the turn of each token and the survey are in the
  network; the order of the phases (seed, expand, spread, advance, seal, probe) is a sequence of pulses sent by the
  protocol, which reads two populations (`more`: a token is left in the front; `home`: the agent's token is lit). A
  clock in the network would replace it (not done).

Conditions: `wave` (the plan, then the guided walk); `search` (no wave: L65's walk, the lesioned control); `no lock` (a
pointer written at every reach, by later generations too).

### What the map needed

Most of the work was the map, not the wave: on the first runs the plan was complete in half the questions, because the
map written by the tour was wrong in ways L65's short walks tolerate. Each was found by decoding the stored map after
the tour (every token's units, and its link store read through each key), and fixed by a value or a line in L67
(`1_wave/circuit.params`, `.net`, then `lib/map`); L65 and L66 are not changed. On 2026-12-06 the writing was made
all or none in `lib/map` (a stored unit silent or full, the last written holding by itself; `experiments/lib/README.md`),
which closed what was left of the half-written links.

- **A token with three links could not be read.** A move read from the junction's token carries the units of its two
  other links. With identities of 3 units in 24 (L65a), three units among nine could not be told from two among six by
  any veto or floor. Identities are now 5 units in 48 (annealed: two identities share one unit at most, and so does an
  identity stored with one key and read with another), with a veto of 2 per extra unit: 50 − 20 for a true link of the
  junction, where a false identity has three units at most.
- **Half-written links.** At L65's 150 ms a place's links held at 50 to 230 Hz, and some went out. Places are shown
  300 ms; the write of `taken` is then held harder (a place recruited two tokens), as are the writes of the links and
  of the units (units half lit, 45 to 140 Hz, count as whole units when the store is read).
- **A place seen again found the wrong token.** Two shared units fired the match nearly as well as three, and the
  token written just before won. A token that lacks a feature of the object shown is now vetoed
  (`other += feature & back & !unit`), and `kept` fires only with `back` (without it a token just written matched its
  own object, and was linked to as one found again).
- **Links to itself and to the token two before.** The token found again was `last` 50 ms before `arriving`, so it
  was the token before for that long; and a token still `last` at 2 to 6 Hz opened its link back. Vetoed and held.
- **Units that faded.** A token's units fell from 270 Hz to 100 in 4 s and one in three was out after 40 s, so a
  place was not found again after a long wave. The recurrence of the links (1.15).

### Results

On the 40 report seeds on the GPU (`results/l67_1_wave_gpu.txt`, 62 min; four questions a seed, two near and two
far; a standard error over the seeds), on `lib/map_plan`:

| | Near | Far | Near, shortest | Far, shortest | Wrong | Lost | Plan complete | Wave (ms) | Walk (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wave | 0.96 ± 0.02 | 0.84 ± 0.04 | 0.96 ± 0.02 | 0.84 ± 0.04 | 0.00 ± 0.00 | 0.01 ± 0.01 | 1.00 ± 0.00 | 15422 ± 344 | 1221 ± 41 |
| search (L65's walk) | 0.62 ± 0.06 | 0.64 ± 0.05 | 0.45 ± 0.06 | 0.47 ± 0.05 | 0.00 ± 0.00 | 0.04 ± 0.02 | | | 3506 ± 209 |
| no lock | 0.94 ± 0.03 | 0.80 ± 0.05 | 0.94 ± 0.03 | 0.80 ± 0.05 | 0.00 ± 0.00 | 0.01 ± 0.01 | 1.00 ± 0.00 | 15917 ± 395 | 1199 ± 42 |

Near and far: the walk ended on the goal's place in the world (goals at two moves at most, at three or more);
shortest: by a shortest path; lost: the place seen did not match the token reached; plan complete: the wave lit the
token where the agent is.

The first report, on the map before its rewrite (2026-12-05, same seeds):

| | Near | Far | Near, shortest | Far, shortest | Lost |
|---|---:|---:|---:|---:|---:|
| wave | 0.90 ± 0.04 | 0.65 ± 0.06 | 0.90 ± 0.04 | 0.65 ± 0.06 | 0.08 ± 0.03 |
| search (L65's walk) | 0.53 ± 0.06 | 0.45 ± 0.06 | 0.41 ± 0.06 | 0.35 ± 0.05 | 0.18 ± 0.04 |
| no lock | 0.89 ± 0.04 | 0.46 ± 0.06 | 0.89 ± 0.04 | 0.46 ± 0.06 | 0.08 ± 0.03 |

- **The plan is always made, and a walk that follows it goes by a shortest path.** The wave reaches the agent's token
  in every question. With it the goal is reached at 0.96 near and 0.84 far, against 0.62 and 0.64 for L65's search on
  the same map, which goes the long way round or into the dead end (0.45 and 0.47 by a shortest path).
- **The map's rewrite lifts every condition**: far goals with the plan 0.65 to 0.84, lost walks 0.08 to 0.01; the
  search 0.45 to 0.64 on far goals. A fifth of the far goals of the first report were lost to the map.
- **Far goals still fail one time in six after a complete plan** (0.84), with nothing signalled as lost. Not traced.
- **The seal on the pointers no longer shows**: 0.80 without it against 0.84, within one error, where the first
  report had 0.46 against 0.65. On the map as it was a later generation rewrote pointers through links that should
  not have read; on a clean map it seldom reaches a token already pointed. The seal stays, for a world where it would.
- **A plan is slow**: 15 s of simulated time on average, since each token of the front is surveyed until its search
  gives up (`dead`), one token at a time.
- The plan's values were set on traces of tuning seeds 0 and 1 of the first version; none was searched with
  `proto.lif.lang tune`, none was set again on the new map (four tuning seeds were run once to see it work: 0.88 ±
  0.12 and 0.75 ± 0.25), and nothing was checked on Brian2.

## Step 2: the plan on a map the agent explored itself (`2_explored/`)

No tour. The agent starts on a place and explores for 12 moves by curiosity (L66.3: from the token where it is every
move is asked, a move that reaches a token is known, the first other one is chosen), now with walls: it sees the walls
of the place where it stands (`wall[r]`), and a walled move is not asked. The world carries each move out and shows the
place reached with the move: a new place writes a token, a place seen before is found again by content. Then four
goals, from where the agent is: the wave from the goal's token, and the guided walk. A goal is the object of any other
place, visited or not; a place never visited cannot be reached.

Conditions: `curiosity`; `random` (the exploration's moves drawn by the protocol among the open ones, the plan as
before); `search` (explored by curiosity, no wave: L65's walk).

**With the walls seen (2026-12-12).** The weakness reported below was traced on tuning seed 0 to the walls' input,
not to the exploration or the plan: `wall[r]` was driven as any input (25 mV, about 47 Hz), too little to take
`avail[r]` away before the walk asked that move. The walled move was asked once, reached no token, counted as a move
not made yet, and was chosen; the world left the agent where it stood, and the same choice came again (nine of
twelve steps on that seed). With the walls' input at 150 Hz (`circuit.params`), and a walled move never counted as one
to choose (`circuit.net`), on six tuning seeds the places visited go from 0.74 ± 0.15 to 0.98 ± 0.02. On the 40 report
seeds on the GPU (`results/l67_2_explored_walls_gpu.txt`, 93 min; a standard error over the seeds):

| | Places visited | Moves chosen | Near | Far | Near, shortest | Far, shortest | Wrong | Lost | Plan complete | Wave (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| curiosity | 0.97 ± 0.01 | 0.76 ± 0.01 | 0.88 ± 0.04 | 0.80 ± 0.05 | 0.86 ± 0.04 | 0.78 ± 0.06 | 0.00 ± 0.00 | 0.01 ± 0.01 | 0.98 ± 0.02 | 15144 ± 467 |
| random | 0.66 ± 0.03 | | 0.70 ± 0.05 | 0.24 ± 0.05 | 0.69 ± 0.05 | 0.21 ± 0.05 | 0.00 ± 0.00 | 0.01 ± 0.01 | 0.92 ± 0.03 | 10114 ± 705 |
| search | 0.97 ± 0.01 | 0.76 ± 0.01 | 0.54 ± 0.07 | 0.68 ± 0.06 | 0.39 ± 0.06 | 0.51 ± 0.06 | 0.00 ± 0.00 | 0.05 ± 0.02 | | |

- **Curiosity covers the map**: 0.97 ± 0.01 of the nine places in 12 moves against 0.66 ± 0.03 for a random walk (a
  perfect exploration covers 0.96).
- **The whole chain holds**: an agent that explored by itself, wrote its map, planned on it and walked the plan
  reaches 0.88 ± 0.04 of the near goals and 0.80 ± 0.05 of the far ones, nearly all by a shortest path, with a
  complete plan in 0.98 ± 0.02 of the questions; on a map explored at random 0.70 and 0.24 (the far places were
  seldom visited).
- **The plan's gain is the shortest path**: on the same explorations the search alone reaches 0.54 ± 0.07 and
  0.68 ± 0.06, by a shortest path 0.39 and 0.51 only.
- **Moves chosen falls to 0.76 ± 0.01** (0.90 before): on a place whose open moves are all made, nothing is left to
  choose and the protocol draws the move. Curiosity is local: it does not go to a place where a move is left. A
  prediction: the steps with no choice grow with the share of the map already known.
- What the first two reports left not understood (a map explored by curiosity planned on less well than one
  explored at random) is gone with the fault: plan complete 0.98 against 0.92. Why the stuck explorations gave
  incomplete plans was not looked at.

The first two reports, before that fix:

On the 40 report seeds on the GPU (`results/l67_2_explored_gpu.txt`, 81 min; four goals a seed, two near and two
far, from where the agent is; a standard error over the seeds), on `lib/map_plan`:

| | Places visited | Moves chosen | Near | Far | Near, shortest | Far, shortest | Wrong | Lost | Plan complete | Wave (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| curiosity | 0.66 ± 0.06 | 0.90 ± 0.02 | 0.49 ± 0.07 | 0.46 ± 0.07 | 0.47 ± 0.07 | 0.44 ± 0.07 | 0.01 ± 0.01 | 0.04 ± 0.02 | 0.76 ± 0.06 | 10171 ± 910 |
| random | 0.66 ± 0.03 | | 0.71 ± 0.05 | 0.26 ± 0.06 | 0.70 ± 0.05 | 0.24 ± 0.06 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.93 ± 0.03 | 10314 ± 743 |
| search | 0.66 ± 0.06 | 0.90 ± 0.02 | 0.12 ± 0.04 | 0.16 ± 0.05 | 0.11 ± 0.04 | 0.14 ± 0.05 | 0.00 ± 0.00 | 0.23 ± 0.06 | | |

Moves chosen: the share of exploring steps where the network chose the move. A goal on a place never visited counts
as failed in every condition.

The first report, on the map before its rewrite (2026-12-05, same seeds; `search` run again alone after a fault of
that condition, which had left on the veto of the moves not pointed):

| | Places visited | Near | Far | Lost | Plan complete |
|---|---:|---:|---:|---:|---:|
| curiosity | 0.67 ± 0.06 | 0.40 ± 0.07 | 0.39 ± 0.07 | 0.03 ± 0.01 | 0.80 ± 0.05 |
| random | 0.66 ± 0.03 | 0.70 ± 0.06 | 0.25 ± 0.05 | 0.05 ± 0.03 | 0.94 ± 0.02 |
| search | 0.67 ± 0.06 | 0.23 ± 0.05 | 0.12 ± 0.04 | 0.21 ± 0.05 | |

- **The whole chain runs, and stays weak.** An agent that explored by itself, wrote its map, planned on it and walked
  the plan reaches about one goal in two (0.49 near, 0.46 far), nearly all by a shortest path.
- **The map's rewrite changes little here** (0.40 and 0.39 before), where it lifted step 1, L65 and L66: the weak
  link is not the map's writing. The exploration is as it was: curiosity covers 0.66 of the places in 12 moves, no
  more than a random walk (0.66), where a perfect exploration covers 0.96 and the same curiosity covers 0.99 of
  L66.3's torus on this library. What differs from L66.3 is the walls. Its spread over the seeds is twice the
  random walk's: some explorations stop early. Not traced.
- **A map explored by curiosity is planned on less well than one explored at random** (plan complete 0.76 against
  0.93, near goals 0.49 against 0.71), though far goals go the other way (0.46 against 0.26). The same in both
  reports, and not understood: the two explorations write the same kind of map, at the same coverage.
- **The plan gains over the search alone on the explored map too**: 0.49 and 0.46 against 0.12 ± 0.04 and
  0.16 ± 0.05 on the same explorations, and the search ends lost in a fifth of the questions (0.23 against 0.04).
- `curiosity` and `random` compile to the same circuit: they differ by the protocol only.
- No value was set for step 2: it runs the plan's values, and L66.3's for the exploration (`last.resumed` at 80, as
  L66.3 needs on this library).

## Limits

- **Step 2 since the walls are seen**: one report on the 40 report seeds; its values are L66.3's and the plan's, with
  the walls' input set on one traced seed. The losses left (one near goal in eight, one far in five) are not traced.
- **The wave is paced by the protocol**, and slow (10 to 15 s of simulated time a plan).
- **One map per seed, one world.** A ring with a dead end: no look-alike places (content alone would merge them), one
  junction, nine places. A token holds three links at most with these identities; a fourth was not tried.
- **The map's and the plan's values are set by hand** (`lib/map`, `lib/map_plan`; `docs/tech_debt.md`), on traces of
  a few tuning seeds, none searched with `proto.lif.lang tune`.
- **Nothing repairs a map or a plan**: a walk that is lost stops, and a far goal missed after a complete plan (one in six in
  step 1) is not retried.
- **Not checked on Brian2** (due before this is shown, `docs/tech_debt.md`).
- The outputs are functional markers: a population that holds says a token was reached or a place matched, nothing
  more (essay §9.3, §9.4).
