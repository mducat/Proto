# Experiment L65: a tour written as tokens, a walk that searches its moves (`experiments/lif/08_tokens/l65_tour_walk/`)

The second step of roadmap item 8 (`docs/design/agent_in_world.md`), open loop. An agent tours a grid of 3 by 4 places
and writes each place as a token, with the move that led there. It is then asked to reach the place that shows a goal
object, from where it stands, and must find the moves itself: nothing in the question names them. Two places show the
same object (the look-alikes), so a walk through the second one must take the link written at that visit, not the one
written at the first. This is L55's case (the same object leading elsewhere) in a task with four relations.

## The tour and the questions

The grid is toured as a snake, each place once (E E E, S, W W W, S, E E E). Each place shows one of L61's objects; place
`near` (6 to 9, drawn per seed) shows the object of place `far` (0 to 4). The agent ends the tour on place 11. A goal is
the object of the place d steps back along the tour, for d from 1 to 6, except the look-alike's own place.

- **before**: walks that end before reaching the look-alike;
- **past**: walks that go through it, so that the next move must be read from the token of that visit;
- **wrong**: the share of answers that are a token other than the goal;
- **time**: from the start of a question to `found`, over the walks answered right.

## The circuit

L63's circuit, as it is, through `experiments/lib/tokens` (L63 with two fixes as values: `seen_again` needs the
`back` cue and a higher floor, and the link store holds with a recurrence of 1.15 and a tighter write gate). Added:

- **Links back.** The token arriving stores the identity of the one before, permuted by the inverse move, while the one
  before stores the link on. A place in the middle of the tour then holds two superposed links (L63), the move on and
  the move back. The write is shut at the gap after each place (`coming[r] until gap`): left open, it stored self-links.
- **Where the agent is.** A `mark` pulse after the tour sets a state `at` on the token written last; `here` reads it when
  a question starts.
- **The search.** L56's loop of selection (candidate channels, a winner-take-all, held until done), and per move: `step`
  (the move being asked), `tried` (asked and given up), `came` (the move back to the token just left, excluded), `avail`
  and `pick` (the lowest move neither tried nor the way back). Only the move being asked reaches the link store
  (`ask_by`). A move that reaches no token is given up by its timer and marked tried; one that reaches a token is taken,
  and the move back to the token left is noted (`heading`, then `came` at the copy). The walk stops when the token
  reached holds the goal (`found`), or when every move is tried (`exhausted`, dead).
- **The decode's veto** stays L63's soft one (5 mV): a read of a store with two links carries the other link's units too.

## Conditions

| Condition | What changes |
|---|---|
| tokens | the circuit as described |
| types | the look-alike's second visit shown with `back` (L63), so that one token holds the links of both places: the place found again by content, as a map of types would |
| no back links | no identity written back: the lesion of the links back (only forward walks, which the questions never need) |
| no search | every move asked at once: the lesion of the search |

## Tuning

Tuned on the eight tuning seeds, in this order of fixes: the step's write gate (hold 220) and the step made a latch
(recurrence 0.8, cleared on each move), since residual spikes revived a held step; the timer on the move's own ask;
`at` in place of `last`, which faded within 2 s; `seen_again` requiring `back`; the links back shut at the gap; the
link store's recurrence (1.15) and write hold (60); the move back noted at the ask's end (`heading`). On the tuning
seeds tokens reached before 0.88 ± 0.09 and past 0.35 ± 0.14, types 0.81 ± 0.10 and 0.00, wrong 0.00.

## Results

Run on the 40 report seeds on the GPU (`results/l65_lif_tour_walk_gpu.txt`, 2 h 36 min for 160 runs, 10 copies at a time), with standard errors over seeds:

| Condition | Before | Past | Wrong | Time (ms) |
|---|---:|---:|---:|---:|
| tokens | 0.69 ± 0.06 | 0.25 ± 0.06 | 0.01 ± 0.01 | 2651 ± 226 |
| types | 0.52 ± 0.07 | 0.06 ± 0.04 | 0.01 ± 0.00 | 1786 ± 132 |
| no back links | 0.00 ± 0.00 | 0.01 ± 0.01 | 0.00 ± 0.00 | 760 |
| no search | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | |

- **The walk finds its moves.** With nothing naming the moves, the walk reaches goals before the look-alike at 0.69 and
  almost never stops on a wrong token (0.01): it fails by not finding, not by error.
- **Tokens pass the look-alike where types do not.** Past it, tokens 0.25, types 0.06: the token of the second visit
  holds that visit's links. The gap is about three standard errors (unpaired). It is far from L55's 0.97, since a walk
  past the look-alike is also the longest (four to six moves).
- **The links back and the search are both needed.** Without links back no walk is answered (the questions all go back
  along the tour), and with every move asked at once the superposed reads are scrambled and nothing is answered.
- **The report is below the tuning.** Before 0.69 against 0.88 on the tuning seeds, past 0.25 against 0.35: the many
  values set by hand on eight seeds do not carry fully to others.

## Check against Brian2

Tokens against types on report seeds 100 to 107 (`experiments/lif/08_tokens/crosscheck.py l65 "tokens" "types"
before,past`, `results/l65_lif_tour_walk_crosscheck.txt`; 187 min on Brian2 for 16 runs, 16 min on the GPU):

| Measure | Brian2: tokens, types, gain | GPU: tokens, types, gain | Brian2 − GPU, the gain |
|---|---|---|---:|
| before | 0.72 ± 0.16, 0.62 ± 0.16, +0.094 ± 0.066 | 0.72 ± 0.16, 0.48 ± 0.14, +0.240 ± 0.147 | −0.146 ± 0.146 |
| past | 0.50 ± 0.19, 0.25 ± 0.14, +0.250 ± 0.175 | 0.34 ± 0.14, 0.12 ± 0.12, +0.219 ± 0.221 | +0.031 ± 0.192 |

The gain of tokens over types is the same on both simulators within one error; with 8 seeds the errors are wide.

## With the leaks fixed, and the values searched (2026-12-04)

Two leaks found after the report were fixed on a copy of the circuit: `taken`'s write, which took a token about 50 ms
before the gap (so the next token was recruited for the end of the same object; fixed in `experiments/lib/tokens`),
and `done_copy`, whose leak set `moved` and let go the move being asked (a hold of 90). The scores do not move:

| 40 report seeds, GPU | before | past | wrong |
|---|---:|---:|---:|
| tokens, as published | 0.69 ± 0.06 | 0.25 ± 0.06 | 0.01 ± 0.01 |
| tokens, both leaks fixed | 0.65 ± 0.07 | 0.17 ± 0.05 | 0.01 ± 0.01 |
| types, as published | 0.52 ± 0.07 | 0.06 ± 0.04 | 0.01 ± 0.00 |
| types, both leaks fixed | 0.55 ± 0.06 | 0.07 ± 0.04 | 0.01 ± 0.00 |

On the tuning seeds each fix alone is within noise, seed by seed (`results/l65_lif_tour_walk_tuning.txt`,
`results/tokens_fixed_taken.txt`). So L65 stays as published, pinned at the lib before the fix, and L66 on it; the
fixed run is `results/l65_lif_tour_walk_fixed_gpu.txt`.

The values were then searched on the fixed circuit with `python -m proto.lif.lang tune` (`docs/design/tuning.md`):
six knobs one at a time on the twelve search seeds, each setting against the values as written seed by seed, on
before + past. None gains. A faster timer loses (`L65_ASK_STALL` 0.09: −0.58 ± 0.15; `L65_STALL` 0.10: −0.36 ± 0.13),
a softer veto loses (`L65_VETO` 3: −0.60 ± 0.19), a stronger step loses (`L65_STEP_REC` 0.9: −0.15 ± 0.07); the bias
of the match changes nothing from 19 to 23. The values set by hand are a local best, and what the eight seeds gave
beyond that was their luck: on the validation seeds, which no tuning saw, the fixed circuit gives before 0.68 ± 0.13
and past 0.12 ± 0.12, which is what the report then gave (0.65 and 0.17).

## Expectations

Its protocol states, since 2026-12-05, what each question should see (`expect`, `docs/netlang.md`): the last walk's
latches and registers cleared after the reset, a token current before `start`, `found` holding and `dead` silent over
the walk, a token marked after the tour. They change no read (the same traces on tuning seeds 0 and 1 with and
without them, on the GPU) and add a column `kept`, the share met. On those two seeds 45 of 52 hold; the failures are
the long walks: `found` never holds, with `dead` firing from 4.5 to 6.4 s into the walk (seed 0, d4, d5, d6), or
without it, a walk still searching at the end (seed 1, d6). It also watches the walk's populations (`run`, `found`,
`dead`, `current`, `reached`), allowed from the reset of each question to the next: on tuning seed 0 none fires over
10 Hz outside those windows (`proto.lif.lang rates L65 --gpu`), so the writing of the tour does not start a walk.

## Limits

- **Leaks inherited from L62's writing**, not fixed: `taken` relays at 200 to 280 Hz while the gap is shut, and
  `recruited` from `shown` at 14 to 19 Hz. Occasional self-links or extra links come from them, and with them walks
  that loop back (the `came` exclusion holds for one move only). Found since: `taken`'s write takes the token about
  50 ms before the gap, and `recruited`'s leak is its tail; fixed in `lib/tokens` after L66, which L65 does not
  use yet (it is pinned at the lib before the fix; `docs/tech_debt.md`, `results/tokens_fixed_taken.txt`).
- **Long walks fail.** Each move is asked in turn, a failed ask costs a timer, and a walk past the look-alike needs four
  to six moves; most failures are walks that are still searching or that went back.
- **Tuned by hand on eight seeds**, with many values (`?L65_*` knobs); the report seeds lose about 0.2, the luck of
  those eight seeds: a search of six knobs finds nothing better (the section above).
- **Open loop.** The tour is shown, not explored; the goal is given from outside; the walk is read, not acted.
- **Functional markers only** (§9.3, §9.4).

## Then

L66 (`docs/design/agent_in_world.md`): the closed loop in the world, starting with a `world:` mode in the protocol
language and an early stop of each question on `found` or dead (most of a run's simulated time is spent after the
answer: about 40 to 50 % saved), then exploration by curiosity.

## On the map library (2026-12-05)

L67 found that the map L65 writes is wrong in ways its short walks tolerate, and fixed it: identities of 5 units in
48 (a token with several links can be read), writes held harder, a place shown 300 ms (400 when found again), a
stricter match of a place seen again (`experiments/lib/map`, `l67_lif_explored_map.md`). L65 run again on that
library, nothing else changed: a copy of its folder whose three files `use "lib/map"` instead of `lib/tour_walk`, and
whose `show` is L67's (`SEE`, `LOOK`). A copy has 365k neurons against 201k.

| 40 report seeds, GPU | before | past | wrong | time (ms) |
|---|---:|---:|---:|---:|
| tokens, as published | 0.69 ± 0.06 | 0.25 ± 0.06 | 0.01 ± 0.01 | 2651 ± 226 |
| tokens, on `lib/map` | 0.77 ± 0.05 | 0.68 ± 0.06 | 0.00 ± 0.00 | 3509 ± 183 |
| types, as published | 0.52 ± 0.07 | 0.06 ± 0.04 | 0.01 ± 0.00 | |
| types, on `lib/map` | 0.85 ± 0.04 | 0.24 ± 0.06 | 0.00 ± 0.00 | 2656 ± 181 |
| no back links, on `lib/map` | 0.00 ± 0.00 | 0.01 ± 0.01 | 0.00 ± 0.00 | |
| no search, on `lib/map` | 0.57 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 | 137 ± 8 |

(`results/l65_on_lib_map_gpu.txt`; a standard error over the seeds.)

- **Long walks were failing on the map, not on the walk.** Past the look-alike tokens go from 0.25 to 0.68, with the
  walk's circuit and values untouched. The weakness the report put on the search (too long, going back) was mostly
  links half written or unreadable.
- **The gap between tokens and types past the look-alike is the result, and it is wider**: 0.68 against 0.24, where
  it was 0.25 against 0.06. Before the look-alike types do as well as tokens (0.85 and 0.77), as they should: nothing
  there needs two tokens for one object.
- **The controls hold**: nothing without the links back; without the search only the goals one move away.
- A walk that fails still seldom answers wrong (0.00): it gives up or runs out of its window.
- One run, on the GPU only. `lib/map`'s values were set on traces of two tuning seeds of L67's world and none was
  searched (`docs/tech_debt.md`); the report seeds were not used to set anything. L65 as published stays pinned on
  `lib/tour_walk`.

## The map written whole (2026-12-06)

`lib/map` now writes a stored unit whole or not at all, and the leaks of the walk that showed once the map was right
are closed (`l66_lif_closed_loop.md`, "The map written whole": what the half-written links were, and each fix). L65
run again on it, the same copy of its folder, 40 report seeds, every seed
(`results/l65_on_lib_map_whole_gpu.txt`; a standard error over the seeds):

| 40 report seeds, GPU | before | past | wrong | time (ms) |
|---|---:|---:|---:|---:|
| tokens, on `lib/map` as it was | 0.77 ± 0.05 | 0.68 ± 0.06 | 0.00 ± 0.00 | 3509 ± 183 |
| tokens, the map whole | 0.96 ± 0.03 | 0.92 ± 0.04 | 0.00 ± 0.00 | 4006 ± 112 |
| types, on `lib/map` as it was | 0.85 ± 0.04 | 0.24 ± 0.06 | 0.00 ± 0.00 | 2656 ± 181 |
| types, the map whole | 0.96 ± 0.03 | 0.37 ± 0.07 | 0.00 ± 0.00 | 3178 ± 190 |
| no search, the map whole | 0.57 ± 0.05 | 0.00 ± 0.00 | 0.00 ± 0.00 | 130 ± 9 |

- **The walk reaches its goal nine times in ten, past the look-alike as before it** (0.92 and 0.96, from 0.68 and
  0.77), and never answers wrong.
- **The gap between tokens and types past the look-alike is 0.92 against 0.37.** With types, 40 of the 70 failed
  questions have no way to the goal on the stored map (one token holds the two places that show the same object);
  before the look-alike types equal tokens (0.96).
- **What still fails with tokens** (12 questions of 200, by the triage's first cause): the walk left the map's way
  (4), was still walking at the end of its window (3), gave up with no source seen (2) or no move left (1), and the
  stored map had no way to the goal (2). Not traced: the report seeds are not looked at.
- The control without the search answers only the goals one move away; the one without links back was not run again
  (an `extra` condition).
- One run, on the GPU only; the values were set on the stored map of the tuning seeds, none searched with
  `proto.lif.lang tune` (`docs/tech_debt.md`). L65 as published stays pinned on `lib/tour_walk`.
