# Experiment L67: a plan on a map the agent explored itself (`experiments/lif/08_tokens/l67_explored_map/`)

The last step of roadmap item 8 (`docs/design/agent_in_world.md`): explore, map, plan. L65 walks a map by taking the
first move that reaches a token; on a map with a loop it goes the long way round as often as not, and with a dead end
it can get stuck. L67 adds a plan made before the walk, and then runs it on a map the agent wrote while exploring by
curiosity (L66.3), the moves carried out in a world and checked (L66.2). Two steps, both on `lib/tour_walk` (L65 as
published); step 2 holds a copy of step 1's lines.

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
(`1_wave/circuit.params`, `.net`); L65 and L66 are not changed.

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

On the 40 report seeds on the GPU (`results/l67_1_wave_gpu.txt`; four questions a seed, two near and two far; a
standard error over the seeds):

| | Near | Far | Near, shortest | Far, shortest | Wrong | Lost | Plan complete | Wave (ms) | Walk (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| wave | 0.90 ± 0.04 | 0.65 ± 0.06 | 0.90 ± 0.04 | 0.65 ± 0.06 | 0.00 ± 0.00 | 0.08 ± 0.03 | 1.00 ± 0.00 | 15450 ± 376 | 1117 ± 55 |
| search (L65's walk) | 0.53 ± 0.06 | 0.45 ± 0.06 | 0.41 ± 0.06 | 0.35 ± 0.05 | 0.00 ± 0.00 | 0.18 ± 0.04 | | | 2919 ± 215 |
| no lock | 0.89 ± 0.04 | 0.46 ± 0.06 | 0.89 ± 0.04 | 0.46 ± 0.06 | 0.00 ± 0.00 | 0.08 ± 0.03 | 1.00 ± 0.00 | 15965 ± 407 | 1021 ± 55 |

Near and far: the walk ended on the goal's place in the world (goals at two moves at most, at three or more);
shortest: by a shortest path; lost: the place seen did not match the token reached; plan complete: the wave lit the
token where the agent is.

- **The plan is always made, and a walk that follows it goes by a shortest path.** The wave reaches the agent's token
  in every question. With it the goal is reached at 0.90 near and 0.65 far, against 0.53 and 0.45 for L65's search on
  the same map, which goes the long way round or into the dead end (0.41 and 0.35 by a shortest path).
- **Far goals fail in the walk, not in the plan.** The plan is complete and the walk still stops short a third of the
  time on three moves or more; 0.08 are signalled as lost. Not traced on the report seeds.
- **The seal on the pointers matters for far goals** (0.46 without it, 0.65 with): a pointer rewritten by a later
  generation points away from the goal. Near goals do not need it (0.89).
- **A plan is slow**: 15 s of simulated time on average, since each token of the front is surveyed until its search
  gives up (`dead`), one token at a time.
- The values were set on traces of tuning seeds 0 and 1 and the table of tuning seeds 0 to 3 (there: 0.88 ± 0.12
  and 0.75 ± 0.14 with the wave); none was searched with `proto.lif.lang tune`, and nothing was checked on Brian2.

## Step 2: the plan on a map the agent explored itself (`2_explored/`)

No tour. The agent starts on a place and explores for 12 moves by curiosity (L66.3: from the token where it is every
move is asked, a move that reaches a token is known, the first other one is chosen), now with walls: it sees the walls
of the place where it stands (`wall[r]`), and a walled move is not asked. The world carries each move out and shows the
place reached with the move: a new place writes a token, a place seen before is found again by content. Then four
goals, from where the agent is: the wave from the goal's token, and the guided walk. A goal is the object of any other
place, visited or not; a place never visited cannot be reached.

Conditions: `curiosity`; `random` (the exploration's moves drawn by the protocol among the open ones, the plan as
before); `search` (explored by curiosity, no wave: L65's walk).

On the 40 report seeds on the GPU (`results/l67_2_explored_gpu.txt`, and `results/l67_2_explored_search_gpu.txt` for
`search`, run again alone after its fix; four goals a seed, two near and two far, from
where the agent is; a standard error over the seeds):

| | Places visited | Moves chosen | Near | Far | Near, shortest | Far, shortest | Wrong | Lost | Plan complete | Wave (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| curiosity | 0.67 ± 0.06 | 0.88 ± 0.02 | 0.40 ± 0.07 | 0.39 ± 0.07 | 0.40 ± 0.07 | 0.36 ± 0.07 | 0.01 ± 0.01 | 0.03 ± 0.01 | 0.80 ± 0.05 | 10246 ± 840 |
| random | 0.66 ± 0.03 | | 0.70 ± 0.06 | 0.25 ± 0.05 | 0.70 ± 0.06 | 0.23 ± 0.05 | 0.00 ± 0.00 | 0.05 ± 0.03 | 0.94 ± 0.02 | 9957 ± 669 |
| search | 0.67 ± 0.06 | 0.88 ± 0.02 | 0.23 ± 0.05 | 0.12 ± 0.04 | 0.11 ± 0.04 | 0.11 ± 0.04 | 0.00 ± 0.00 | 0.21 ± 0.05 | | |

Moves chosen: the share of exploring steps where the network chose the move. A goal on a place never visited counts
as failed in every condition.

- **The whole chain runs, and gives a weak result.** An agent that explored by itself, wrote its map, planned on it and
  walked the plan reaches four goals in ten (0.40 near, 0.39 far), nearly all by a shortest path. On the four tuning
  seeds it was 0.75 and 0.50.
- **Curiosity does not cover more than a random walk here** (0.67 against 0.66 in 12 moves, where a perfect
  exploration covers 0.96 and L66.3 had 0.89 against 0.77 on a torus). Its spread over the seeds is twice the random
  walk's: some explorations stop early. Not traced. L66.3 run again on `lib/map` covers 0.99 of
  its torus (`l66_lif_closed_loop.md`), so the map is not the cause: what is new here is the walls.
- **A map explored by curiosity is planned on less well than one explored at random** (plan complete 0.80 against
  0.94, near goals 0.40 against 0.70), though far goals go the other way (0.39 against 0.25). Not understood: the
  two explorations write the same kind of map, at the same coverage.
- **The plan gains over the search alone on the explored map too**: 0.40 and 0.39 against 0.23 ± 0.05 and
  0.12 ± 0.04 on the same explorations (0.11 by a shortest path), and the search ends lost in a fifth of the
  questions (0.21 against 0.03). In the first report run this control left on the veto of the moves not pointed,
  with no pointers written, so no move was asked (its rows in `results/l67_2_explored_gpu.txt` are void); it now
  cuts that veto (`stray.inputs`) and was run again alone.
- `curiosity` and `random` compile to the same circuit: they differ by the protocol only.
- No value was set for step 2: it runs step 1's values, and L66.3's for the exploration.

## Limits

- **Step 2 is a first run, not a result to show**: weak scores, an exploration no better than a random walk, and
  none of it traced.
- **The wave is paced by the protocol**, and slow (10 to 15 s of simulated time a plan).
- **One map per seed, one world.** A ring with a dead end: no look-alike places (content alone would merge them), one
  junction, nine places. A token holds three links at most with these identities; a fourth was not tried.
- **The map's fixes are L67's own** (`docs/tech_debt.md`), set on traces of two tuning seeds, none searched with
  `proto.lif.lang tune`; `lib/map` now holds them for the experiments after L67.
- **Nothing repairs a map or a plan**: a walk that is lost stops (0.08 of step 1's walks), and a far goal missed after
  a complete plan (a third of them) is not retried.
- **Not checked on Brian2** (due before this is shown, `docs/tech_debt.md`).
- The outputs are functional markers: a population that holds says a token was reached or a place matched, nothing
  more (essay §9.3, §9.4).
