# A catalogue of `lib/` modules

Status: **option A taken and built** (5 December 2026): `experiments/lib/CATALOGUE.md`, written by
`python -m proto.lif.lang catalogue` (`proto.lif.lang.experiments.catalogue`) and kept current by
`tests/test_lang_catalogue.py`. Options B (a declared interface: `export`, `hook`, drivers as a timing contract) and C
(a query command) were not taken: modules are not used as functions (their users reach into them), so the generated
description of what is there was kept, and nothing declared. What follows is the proposal as reviewed; the entries in
it were filled by hand before the generator existed.

What the generator does differently from the proposal: it reads only the files git tracks (a folder still being
written neither appears nor fails the test), lists a library's knobs with the comment of their line (the only timing
it gives: "gives up after about 300 to 400 ms"), and leaves out parts that libraries copy from each other (by design).

**Goal.** An agent designing a circuit should find what `lib/` already does and reuse it, rather than write it again.
Each module is described like a function (what goes in, what comes out, its knobs, how long it takes, who uses it, an
example that runs), and only its title and description are written by hand: the rest is read from the code, so that
it cannot go stale.

## What the code gives today

Read from `experiments/lib/` and the five experiments built on `lib/tour_walk` (L65, L66.1 to L66.3, L67.1, L67.2)
and the four on `lib/bound_links` (L62 to L65a).

| Field | Where it is | Extractable? |
|---|---|---|
| Title, description | `title` and the comments after it, in `circuit.net` (the libs have the comments, no `title` yet) | yes, hand-written |
| Inputs | `input` lines | yes, exactly |
| Knobs | `?NAME` in `circuit.params`, with the value as written | yes, exactly (tour_walk: 33, from `?L53_GATE` to `?L65_STEP_REC`) |
| Lesions | `lesion "..."` lines and what each cuts | yes, exactly |
| Size | the compiler: populations, neurons, projections, fingerprint | yes (L65 = tour_walk alone: 9756 populations, 200 970 neurons) |
| Parts | `part "..."` titles, with the names each defines | yes |
| Used by | `use "lib/X" @ pin` in every experiment, pin current or stale | yes |
| **Outputs** | **not declared anywhere.** A lib is a flat include: one namespace, no ports | only by usage, see below |
| **Timing** | **not in the lib.** It lives in each user's protocol (`ask_goal` in L65's), in the params' comments ("gives up after about 300 to 400 ms") and in reports (L65: a walk 2651 ± 226 ms) | only if a lib gets a protocol |
| Tested example | none: a lib is run only through its users | needs the test bench |

**The finding that shapes the design: the real interface is wide and internal.** Comparing the names each user's own
lines touch with the names the lib defines (a regex over the `.net`, close enough here; the compiler's parse tree
would make it exact):

| User of `lib/tour_walk` | Lib names read | Lib names hooked (`until`, `+=`, `<-` onto them) |
|---|---:|---|
| L66.1 | 0 | none (protocol only) |
| L66.2 | 15 | `sel` |
| L66.3 | 15 | `at`, `clear_answer`, `fresh`, `last`, `moved`, `tried` |
| L67.1 | 33 | 13, among them `sel`, `ch_clear`, `ch_copy`, `fresh`, `moved`, `tried`, `avail`, `current`, `seen_again` |
| L67.2 | 36 | 14 (L67.1's and `last`) |

So "outputs `found`/`dead`/`current`" would be a fiction for tour_walk: experiments extend it by inhibiting its
channels and latches from outside. A catalogue that only lists declared ports would hide exactly what an agent needs
to know before reusing it (which internals the others already bend, and how). Second finding: L67.1 and L67.2 carry
the same two parts word for word ("surveying", 9 lines, from L66.3's "exploring"; "the wave", 25 lines). By the
rule in `docs/netlang.md` that is a `lib/` module waiting to be made; a catalogue can say so.

## Option A: a generated page, nothing declared

`python -m proto.lif.lang catalogue` compiles each lib and each user and writes `experiments/lib/CATALOGUE.md`
(committed). A test regenerates it and fails if it differs, as the fingerprints do. Nothing new in the language:
the hand-written part is `title` plus the comments under it.

- Inputs, knobs, lesions, parts, size, users: extracted as above.
- Outputs: the **surface used**, per user, read and hooked, from the parse tree. Names no user touches are internal by
  observation.
- Timing: the params' durations (`SHOW`, `GAP`, `T`, `WINDOW`) and the reported times of its users, quoted from their
  docs with their seeds. Nothing checks them.
- Example: a pointer to the smallest user (L65 for tour_walk).
- Duplicates: parts found identical in two experiments, listed at the end as candidates for `lib/`.

Cheap (a day), always current, honest about the wide interface. Weak on timing (quoted, not checked) and on the
example (a 3-hour report run is not an example).

### Entry, as generated

```
## lib/tour_walk — A tour written as tokens, a walk that searches its moves
L65's circuit as published (L62's tokens, L63's way back, L65's links back, question and search), copied flat.
Asked a goal, the walk starts on the token where the agent is and asks the moves one at a time, the move back
excluded; a move that reaches no token is given up by its timer; it stops on the token that holds the goal.

size      9756 populations, 200 970 neurons, 20 693 projections (MODULES=12, RELATIONS=4, ID_UNITS=24)
inputs    tonic, clear_prog, clear_x, copy, clear_answer, object[OBJECTS], relation[RELATIONS], origin[OBJECTS],
          ask[RELATIONS], back, start, again, here, mark, goal[OBJECTS]
parts     inputs · writing · links · the agent… · the step · coming back · links back · the question ·
          detectors of state · latches of the walk · the search · the candidates · the selection · the commands · done
lesions   "no veto" (reached.veto) · "tokens" / "types" (ask.ch_ask) · "no back links" (ask.ch_ask, prev_id.encode) ·
          "no search" (ask.ask_by)
knobs     33; the walk's own: ?L65_STALL=0.07 ?L65_ASK_STALL=0.12 ?L65_SELF=0.3 ?L65_BIAS=21 ?L65_STEP_HOLD=220
          ?L65_STEP_REC=0.8 ?L65_VETO=SOFT(5) ?L65_HIT=30 …  (all: --knobs)
durations SHOW 150, GAP 100, WINDOW 8000 (params); timers give up after ~300–400 ms (params comment)
measured  L65 tokens: walk 2651 ± 226 ms to the goal, before 0.69 ± 0.06, past 0.25 ± 0.06 (40 report seeds)
used by   L65 @7af16dbeae8e (current) · L66.1 · L66.2 · L66.3 · L67.1 · L67.2 (all current)
surface   read by users: answer, reached, step, ch_ask, done_ask, ans_on, res_on, moved, fresh, chosen, at, …
          hooked by users: sel (L66.2, L67.x) · fresh, moved, tried (L66.3, L67.x) · ch_clear, ch_copy, avail,
          current, seen_again, kept, prev (L67.x) · last, at, clear_answer (L66.3, L67.x)
example   L65 (lif/08_tokens/l65_tour_walk), protocol ask_goal()
```

## Option B: a declared interface, checked

The lib says what it offers, and the tools hold users to it. Two additions to the language:

- `export found, dead, current, answer, reached, step, ...` in the lib's `circuit.net`: names a user may read.
  `hook sel, fresh, moved, tried: "why"`: internals a user may inhibit or drive, each with one line on what for.
  The compiler warns (an error later) when an experiment reads or hooks a lib name not listed.
- `experiments/lib/X/circuit.protocol`, which `use "lib/X"` already brings into a protocol (its functions, not its
  schedule): the lib's **drivers**, such as `ask_goal(at, goal, kind, d)` moved from L65's protocol, with their
  `pulse`/`wait` and their `expect` lines. The expects are the timing contract, stated where it is used and checked on
  every run that calls the driver (`--strict` turns a broken one into a failure).
- `experiments/lib/X/example/`: a small experiment (one condition and its lesion, 2 seeds, a short schedule) that
  `use`s the lib and calls its drivers. It is the test bench's case for this lib: run `--strict` when the lib
  changes.

The catalogue then prints the declared interface, the contract of each driver (extracted from its lines), and the
example's last result, not quoted prose.

Strong, and the contract is checked. But it asks a decision tour_walk cannot make honestly today: 36 names read and
14 hooked by L67 would all have to be exported, or L67 rewritten. It also adds two statements to the language for a
catalogue's sake, and a third file to every lib.

### Entry, as generated

```
## lib/tour_walk — A tour written as tokens, a walk that searches its moves
(description as in A)

exports   found, dead, run, current[MODULES], reached[MODULES], answer[OBJECTS], step[RELATIONS], at (token)
hooks     sel[5]      "inhibit to stop the walk's loop from outside" (L66.2 lost, L67 survey)
          fresh, moved "hold off to take no step (survey, explore)"
          tried[r]    "drive to skip a move"
          clear_answer "drive to let the token reached go between asks"
drivers   ask_goal(at, goal_object, kind, d)                                   [lib/tour_walk/circuit.protocol]
            t=0     again, clear_x, clear_answer  400 ms
            t=450   expect run, found, dead, reached, answer silent over 50
            t=450   here 200 ms; on goal[goal_object]
            t=700   expect current fires over 150
            t=700   start 100 ms
            ≤ t=8700  expect found holds, dead silent over WINDOW (8000)
                      read answer at onset of found
          show(o, r, again_seen)   SHOW 150 + GAP 100 per place
contract  last bench run (example/, 2 tuning seeds, GPU): 11 / 11 expectations met; walk 2.4 s (d=1..3)
size, knobs, lesions, used by: as in A
```

(The bench line is illustrative: no such run exists.)

## Option C: a query, no page

No file: `python -m proto.lif.lang lib ...` answers from the compiled circuits each time, in text or `--json`, for
an agent to call while designing.

```
lib                          # one line a lib: title, size, users
lib tour_walk                # the entry (A's fields)
lib tour_walk --surface      # each lib name a user touches, by whom and how (read, until, +=, <-), with the line
lib --defines "timer|stall"  # which lib defines populations matching a pattern, in which part
lib --similar FOLDER         # parts of FOLDER that already exist in a lib or in another experiment (L67.1 ↔ L67.2)
lib --who-hooks sel          # the experiments that inhibit sel, and the line
```

Nothing to keep in sync, and the questions agents really ask ("is there already a timer that gives up?", "did
someone already stop the walk from outside?") get exact answers. But there is nothing to browse, a reader of the repo
on GitHub sees nothing, and timing is no better than A.

`lib tour_walk --surface` would print, for instance:

```
sel         hooked  L66.2  `for x in range(5): sel[x] until lost`           (the world disagrees: stop)
            hooked  L67.1  ...
fresh       hooked  L66.3  `fresh until explore`   L67.1/2 `fresh until survey`
tried       driven  L66.3  `tried[r] <- ex_ask & step[r]`   L67.1/2 `tried[r] <- hop & step[r]`
...
```

## Recommendation

**A's page and C's query from one extractor, with B's drivers but not yet B's exports.**

1. One extractor in `proto.lif.lang.experiments` (next to `ids.py` and `pins.py`): from the parse tree, each lib's
   inputs, knobs, lesions, parts, size, users with pin status, and the surface each user reads and hooks. It writes
   `experiments/lib/CATALOGUE.md` (a test keeps it current) and answers `python -m proto.lif.lang lib ...`
   (`--json` for agents). Cost: about a day.
2. Timing as drivers: move `ask_goal` and `show` from L65's protocol into `experiments/lib/tour_walk/circuit.protocol`
   (the language already brings a lib's protocol functions in with `use`). Their `expect` lines are the contract; the
   catalogue prints each driver's schedule and expectations. L65's fingerprint does not change (the protocol is not
   in it); its results should be the same to the bit, which the GPU checks by hash.
3. The tested example is the other thread's test bench: a lib's `example/` is one bench case, and the catalogue
   shows its last result. Agree the folder name and the result file with that thread rather than define them here.
4. Exports later. Once the surface stops moving, the surface listed in the catalogue becomes the `export`/`hook`
   lists almost as is; declaring them now would freeze a tour_walk that L67 is still bending.
5. The first use of the duplicate finder: the "surveying" and "wave" parts of L67.1 and L67.2 as `lib/explored_map`
   (or into tour_walk as named variants), once L67 is reported.

For agents: one line in `CLAUDE.md` and `docs/netlang.md`, "before writing a part, run `python -m proto.lif.lang lib
--similar FOLDER` and read `experiments/lib/CATALOGUE.md`".

## Open questions for review

- Should the catalogue cover experiments' own parts too (any part reused twice is a candidate), or only `lib/`?
- `title` in the libs: they have descriptions but no `title` line; add one to each (changes no fingerprint?
  to check: the title is shown by the tools, not compiled).
- Measured timing per step (the "≈300 ms a step" floated earlier) is not measured anywhere: the walk's time is
  measured per question, and only the timers' 300–400 ms are stated. A per-step time needs a read of `step` onsets,
  which the bench could add.
