# S15 A fact told from the cells a question lights

**State (2026-12-31): a repair confirmed on the validation seeds (12 to 19) after a search on seeds 0 to 11. A bench:
tuning seeds only, no report seed read, not checked on Brian2. Its step in the agent's showing (S15.2, below) is
written with its bars, not run.**
`experiments/emergent/s15_same_cells/1_bench` (id S15A), the store of `lib/emergent/recruited_tokens` alone, none of
its files changed, so the reported circuits and S14 keep their fingerprints. What is compared is how the protocol
tells a fact: from the token as the library leaves it (`straight`), from the token called again by a look
(`settled`), told a second time (`twice`), or both. One addition to the circuit, built only in the conditions named
`wide`, and one value of the library moved by a condition's name (`MIX`), were tried and are not taken.

## Result

The setting kept is `settled twice`; the figures are the validation seeds' (8 seeds, mean ± standard error over the
seeds; differences seed by seed against `straight` at the same load).

| seeds 12 to 19 | things | `straight` | `settled twice` | difference |
|---|---|---|---|---|
| fresh facts right at the library's hop (150 ms) | 12 | 0.91 ± 0.02 | 1.00 ± 0.00 | +0.09 ± 0.02 |
| | 24 | 0.89 ± 0.03 | 0.99 ± 0.01 | +0.10 ± 0.03 |
| | 36 | 0.79 ± 0.04 | 0.95 ± 0.03 | +0.16 ± 0.05 |
| two fresh facts in a row | 12 | 0.92 ± 0.04 | 1.00 ± 0.00 | +0.08 ± 0.04 |
| | 24 | 0.70 ± 0.08 | 0.89 ± 0.04 | +0.19 ± 0.08 |
| | 36 | 0.38 ± 0.03 | 0.58 ± 0.07 | +0.20 ± 0.07 |
| all questions | 12 | 0.95 ± 0.01 | 0.98 ± 0.01 | +0.03 ± 0.01 |
| | 24 | 0.88 ± 0.01 | 0.92 ± 0.01 | +0.05 ± 0.02 |
| | 36 | 0.73 ± 0.02 | 0.77 ± 0.02 | +0.03 ± 0.02 |
| nothing known, no answer (`none`) | 12 | 0.94 ± 0.03 | 0.91 ± 0.04 | -0.03 ± 0.05 |
| | 24 | 0.72 ± 0.07 | 0.72 ± 0.08 | +0.00 ± 0.10 |
| | 36 | 0.47 ± 0.05 | 0.47 ± 0.06 | +0.00 ± 0.05 |
| the link area lights after (ms, read by 50 ms) | 12 | 147 ± 2 | 122 ± 2 | -25 ± 2 |

- **The repair**: before a fact is told from the token where the network stands, the thing is looked at once more,
  so that the token is called as a question will call it (0.65 s a thing met); and each fact is told a second time
  (about 1.45 s a fact). The network is the same to the bit: it is the world that shows a thing again.
- **Over the three loads together** it answers +0.117 ± 0.023 more of the fresh facts at the library's hop and
  +0.037 ± 0.010 more of all questions (the search had +0.081 ± 0.020 and +0.048 ± 0.010), and nothing is answered
  more often where nothing is known (`none` -0.010 ± 0.027, false answers -0.006 ± 0.013).
- **Why, cell by cell** (seeds 0 and 1, runs kept): at 12 things a fact is written from 35.6 ± 0.4 cells of its
  token for 26.9 ± 0.3, and an ask lights 24.0 ± 0.6 of them for 16.7 ± 0.5 (the least over the facts: 19 for 13);
  at 36 things 24.9 ± 0.6 for 19.4 ± 0.8 (the least: 17 for 11). `settled` alone writes from as many cells as
  `straight` (28.4 ± 0.3) and shares 19.8 ± 0.6; `twice` alone writes from 37.6 ± 0.5 and shares 24.1 ± 0.5.
- **Each half alone.** `settled` alone is confirmed by the same bars (+0.096 ± 0.025 and +0.035 ± 0.008): the
  cheaper option, one look. `twice` alone answers the fresh facts and pays for them, on the search's seeds and on
  these: the store answers more often where nothing is known (-0.062 ± 0.019 over the loads; at 36 things it stays
  silent 0.31 ± 0.03 of the time for 0.47 ± 0.05). A fact written from more cells lights sooner for its own
  question and for others; calling the token again first chooses the cells instead of adding to them.
- **A price seen once, outside the bars**: on these seeds the facts told later between known things fell
  (-0.057 ± 0.023 over the loads; 0.86 ± 0.03 for 0.97 ± 0.02 at 36 things) where the search had them up
  (+0.020 ± 0.018); over the 20 seeds -0.011 ± 0.016. It would follow if a thing's fresh fact, once strong, took
  from its later fact (a guess, not traced). Twelve measures are read at three loads.
- **What it does not repair.** A hop of 100 ms stays out of reach (0.31 ± 0.06 of the facts at 12 things for
  0.05): two asks of one thing light only 22 cells of 32 in common, which is the ceiling of any way of telling.
  And the store's load is as it was: past 24 things it answers where nothing is known half the time, repaired or not.

## What it predicts

- **A fact's time is set by the cells shared.** Over 286 facts kept cell by cell, a fact's own cells light after
  72 ± 3 ms when its ask lights under 15 of the cells it was written from, 49 ± 1 ms from 18 to 20, 38 ± 1 ms over
  23 (rank correlation -0.70); at a hop of 150 ms it is right 0.79 of the time under 15 cells and 0.98 from 18 up.
- **An assembly is not the same cells twice.** A token is some 72 cells written to each other of which the pool
  lets 30 fire, drawn again at each call: two calls share 21.6 ± 0.6 of 32. Recall has a spread from call to call
  that no telling removes.
- **Telling twice speeds recall and, under load, false recall.** The second telling adds cells to those a fact is
  written from (37.6 for 26.9): its own question lights it 13 to 20 ms sooner, and at 36 things the store answers
  0.16 ± 0.05 more often where nothing is known.
- **A weaker fixed favour trades the facts' speed for the store's size** (one value, one search, not taken):
  tokens of 60 cells for 73; at 36 things the store stays silent where nothing is known 0.81 ± 0.04 of the time for
  0.48 ± 0.08 and follows two facts in a row 0.64 for 0.34, with fresh facts at 0.74 for 0.84. Two steps lower
  (x0.4) nothing is recruited at all.

## Question

[S11](s11_ready_to_choose.md) traced why five facts of 36 are slow to light in the agents on this store (S09 to S14),
on the report's own lives. A thing's token is recruited where the network stands (`current`) on 66 ± 1 cells, and all
are written. At a question its twin in `shown` lights 29 of them; left alone it stands on 26; the two sets share
15.7 ± 0.7 cells, little more than two blind draws would (11.6). A fact told about a thing no longer looked at is
written from the second set and asked from the first: the fewer they share, the fewer millivolts reach the fact's
cells in a hop, and under some 450 to 510 mV in a hop's first 100 ms the fact stays dark.

Can a token be left on the cells a question will light, with the library as it is? And what does that cost the
store elsewhere: the facts it knows, what it answers where it knows nothing, how many things it holds?

## Two repairs, both outside the library

Neither changes a file of `lib/emergent/recruited_tokens`: the reported circuits and S14 keep their fingerprints.

- **`settled`**: once a token is recruited in `current`, both areas are let go and the thing is looked at again, as a
  question calls it (the library's `cue`: 0.65 s more a thing met). What stands is then what its twin lights, and a
  fact told next is written from those cells. It is the protocol's doing (the world shows the thing a second time);
  the network is the same to the bit.
- **Fewer cells** (`NEW x0.9` to `x0.5` after a condition's name): the drive of what is new, in `shown` and
  `current`, lowered through the library's own sweep words, so that the cells recruited are no more than the cells
  that can stand. A value that trades one thing against another: searched on seeds 0 to 11 and taken only if its
  gain, seed by seed, is over 2 standard errors, then confirmed once on 12 to 19.

Not tried here, since they only move the edge: a stronger synapse from the token, a third beat a hop.

Added after the first run, each foretold in its section below before it was run:

- **`twice`**: each fresh fact is told a second time once all are told, its first thing called by a look and its
  second shown (the protocol only). The fact is then written from the cells of two calls.
- **`wide`**: the one addition to the circuit, built only in the conditions named so (`if WIDE:` in `circuit.net`):
  an input that shuts the token's pool while a fact is written, so that every cell recruited would fire. Dropped:
  the brake bounds the token at 34 cells of 72.
- **A weaker favour** (`MIX x0.7` to `x0.3`): the drive of what is new does not set how many cells are recruited;
  the fixed random favour does. It is one value for the four areas, so the facts' own assemblies shrink with the
  tokens.

## The bench

n things are met one after the other (four features of 24, as S03.1's). Each from the second on is shown with the
relation that leads to it from the thing met just before, which stands where the network is with its twin gone: the
way S09's to S14's showings tell a fact, and S03.2's tour (a *fresh* fact; n - 1 of them, a chain). Then n/4 facts
between things already met, each told after its first thing is called by a look (S03.1's way: a *later* fact).
Every fact is written both ways. Then questions in a drawn order: a thing shown (*recall*); a fresh fact from its
first thing with its relation named 100, 150, 200 and 250 ms (twelve facts at most; 200 ms added after the first
run, where 100 ms proved under the bench's floor); from its other end (*back*); a
later fact; two fresh facts in a row; a relation that leads nowhere (*none*), all at the library's 150 ms a hop.
Loads: 12, 24 and 36 things (14, 29 and 44 facts; S03.1 stated its load at 18 things and 18 facts).

Read beside the answers: when the link area's pool first fires in a hop of 250 ms (`lights`, by 50 ms), and on runs
kept cell by cell (`kept.py`, read by `sets.py`) the cells recruited with a token (R), those firing when its fact is
written (S), those lit at an ask (T), the cells of the fact itself (those of `link_on` firing while it is written), and the hop's time to light (12 of
the fact's own cells firing twice within 40 ms; first written as 40 cells of `link_on` within 50 ms, which noise
could meet).

**Controls.** `straight`: the token left as the library leaves it, which is what every result is stated against.
`paused` (extra): left for as long as the settling takes with nothing done, so that time alone is not what settles.

**What is still given.** All that S03 gives (novelty, the moment of writing, the relation of each step, the probe),
and for `settled` a second look at each thing met.

## Predictions and bars, written before any run

From the agent's traces; the bench has no relay and names a relation by an input, so its times may differ.

1. **The cause shows on the bench.** In `straight` the cells a token stands on when its fact is told and those an
   ask lights share about half: 12 to 19 cells on average, under 0.7 of the smaller set, near two blind draws among
   the cells recruited (60 to 70). *Refuted if* they share 0.8 or more: the bench does not tell facts as the agents do.
2. **Settling makes them one.** In `settled` they share 0.8 or more of the smaller set. *Refuted if* under 0.7: a
   token left alone drifts off the cells its twin lit, and calling it again repairs nothing.
3. **What it buys.** Fresh facts light sooner: `lights` falls by 20 ms or more, seed by seed over 2 standard errors;
   at the hop length where `straight` loses fresh facts (expected: 100 ms, between 0.2 and 0.9 right), `settled`
   answers more of them, over 2 standard errors; with the library's 150 ms `settled` answers 0.97 or more at 12 things.
4. **What it costs: nothing the bench reads.** At each load recall, back, later, two, none and all the questions
   together are within 2 standard errors of `straight`, seed by seed; no answer where nothing is known comes more
   often (`none`, `wrong`). The load at which all questions together fall under 0.9 is not lower. *A cost if* one of
   them is lower by over 2 standard errors at 12 or 24 things.
5. **Time alone does not settle**: `paused` is as `straight` on what the cells share and on `lights`.
6. **Fewer cells.** Some value of the drive brings the cells recruited under 40 and what the two sets share to 0.8
   or more with nothing settled. Not foretold: whether tokens still hold and facts still write there (the same count
   of written synapses from the cells that fire, fewer in all). Taken only by the rule above, with the costs of 4.
7. **The law of the agent holds across facts**: in `straight` a fresh fact lights the later the fewer cells its
   token's two sets share (rank correlation -0.5 or under over the facts kept cell by cell).

If neither repair passes 3 with the costs of 4, the limit stays as S11 wrote it and this page says so.

## First run (2026-12-31): seeds 0 and 1, 12 things, cells kept

One rented batch of 26 copies (`kept.py`; 2 minutes of play), read by `sets.py`: `straight`, `settled`, `paused`, and
both ways with the drive of what is new at x0.9 to x0.5. 22 fresh facts a setting; means with standard errors over
the facts.

| | cells recruited (R) | firing when the fact is told (S) | lit at an ask (T) | T and S share | the fact's own cells light after | right with a hop of 100, 150, 250 ms |
|---|---|---|---|---|---|---|
| `straight` | 72.7 ± 1.2 | 26.9 ± 0.3 | 32.0 ± 0.3 | 17.0 ± 0.3 | 58.2 ± 2.3 ms | 0.00, 0.91, 1.00 |
| `settled` | 71.9 ± 1.3 | 28.4 ± 0.3 | 31.9 ± 0.3 | 20.0 ± 0.6 | 48.2 ± 1.7 ms | 0.05, 0.95, 1.00 |
| `paused` | 70.8 ± 1.0 | 27.4 ± 0.3 | 31.7 ± 0.4 | 17.0 ± 0.5 | 57.7 ± 2.8 ms | 0.09, 0.82, 1.00 |
| `settled NEW x0.8` | 70.0 ± 1.2 | 28.5 ± 0.2 | 31.6 ± 0.3 | 21.0 ± 0.6 | 44.5 ± 1.7 ms | 0.14, 1.00, 1.00 |

- **Prediction 1 holds**: the bench shows the agent's cause, with the agent's numbers (17.0 cells shared of the 27
  that stand, 0.63; two blind draws 11.9).
- **Prediction 7 holds, and gives the bench its law.** Over the 286 facts of the 13 settings, a fact's own cells light
  the later the fewer cells its ask shares with those it was written from (rank correlation -0.70): 72.5 ± 2.8 ms
  under 15 cells, 60.1 ± 1.1 from 15 to 17, 48.9 ± 0.6 from 18 to 20, 43.7 ± 0.7 from 21 to 23, 38.3 ± 1.1 above;
  and with the library's hop of 150 ms the answer is right 0.79, 0.87, 0.98, 0.98 and 1.00 of the time. The 18 facts
  missed at 150 ms share 15.6 ± 0.7 cells, the others 18.8 ± 0.2. A repair has to bring every fact to 18 or more.
- **Prediction 2 fails at its bar, and says why.** Settling brings the share from 17.0 to 20.0 cells (0.70 of the
  smaller set, the bar was 0.8), and it cannot do more: **two asks of the same thing light sets that share only
  21.6 ± 0.6 cells of 32**. A token is some 72 cells written to each other of which the pool lets about 30 fire at
  a time, and which 30 is drawn again at each call. A settled token is one more such draw. So "the cells a question
  lights" is not a set a fact can be written from: the title's aim is out of reach as stated.
- **Prediction 5 holds**: time alone settles nothing (`paused` as `straight`).
- **Prediction 6 fails**: the drive of what is new does not set how many cells are recruited (67 to 73 from x1 down
  to x0.5; the excitability rule puts the cells back at the edge whatever the drive). The count comes from the
  fixed favour against the pool.
- Prediction 3 half holds on two seeds (the fact's cells light 10 ms sooner with `settled`, 0.91 to 0.95 at 150 ms):
  not counted before more seeds. On this bench a hop of 100 ms is under the floor for every fact in every setting
  (a fact lights after 40 to 70 ms but must also hold itself once its relation is no longer named), so 200 ms was
  added to the lengths asked, and 150 ms is the length that tells facts apart.

## Second run, foretold before it: the fact written from every cell of the token, or told twice

What the first run says is that every other synapse of the store is written while its source fires under the drive
of what is new, all its cells at once; a fact's synapses from the token where the network stands are the only ones
written from a token left to itself, of which a third fires. Two ways to give a fact more of its token:

- **`wide`** (the one addition to the circuit, in these conditions only): an input shuts the pool of `current`
  while a fact is written, so that every cell of the token fires, held up by the others; `wide both` shuts that of
  `shown` too, for the fact's other way. An inhibition that opens at the moment of writing.
- **`twice`**: once all facts are told, each fresh fact is told a second time (its first thing called, its second
  looked at, the relation named, no new cells): it is written again from the cells that stand then. No change to
  the circuit; the world repeats itself.

8. **`twice`**: what a fact is written from grows to 36 to 42 cells of its token; an ask shares 22 or more with
   them on average and 17 or more for the worst fact; fresh facts are right 0.97 or more at 150 ms and their cells
   light 8 ms or more sooner than `straight`'s. *Refuted if* the share stays under 20 (the second telling finds the
   first's cells) or nothing is written the second time.
9. **`wide`**: 55 or more of the token's cells fire when the fact is told, 8 at most outside it; an ask shares 28
   or more with them (what it lights is in the token: 30.5 of 32); the fact's cells light 15 ms or more sooner;
   0.97 or more at 150 ms, and more than `straight` at 100 ms. Its cost is foretold too: a token now drives each of
   its facts through 1.7 times the cells, so a relation that leads nowhere finds answers more often (`none` down,
   `wrong` up); `wide FROM x0.6` puts the mean drive back to `straight`'s with none of its spread, and should keep
   0.97 at 150 ms with `none` at `straight`'s level. *Refuted if* under 45 cells fire at the telling (the brake does
   the pool's work) or over 15 outside the token (the area runs away).
10. **Values of the library** read for what they do to the three sets, nothing foretold: the hold of a token (x1.3,
    x1.6), the pool (x0.7, x1.4), the fixed favour (x0.6, x1.5), the call across the two areas (x1.5).

Seeds 0 and 1, 12 things, one rented batch, cells kept.

**Its result** (30 copies, 2.7 minutes of play; 22 fresh facts a setting):

| | recruited (R) | the fact is written from (W) | an ask shares with W, the least | its cells light after | right at 100, 150, 200, 250 ms | all questions (seeds 0, 1) | `none` |
|---|---|---|---|---|---|---|---|
| `straight` | 72.7 ± 1.2 | 26.9 ± 0.3 | 16.7 ± 0.5, 13 | 60.5 ± 3.0 ms | 0.00, 0.91, 1.00, 1.00 | 0.92, 0.90 | 1.00, 1.00 |
| `settled` | 71.9 ± 1.3 | 28.4 ± 0.3 | 19.8 ± 0.6, 13 | 50.5 ± 2.2 ms | 0.14, 0.95, 1.00, 1.00 | 0.92, 0.94 | 1.00, 0.88 |
| `twice` | 72.7 ± 1.2 | 37.6 ± 0.5 | 24.1 ± 0.5, 18 | 43.2 ± 1.2 ms | 0.14, 1.00, 1.00, 1.00 | 1.00, 0.96 | 1.00, 1.00 |
| `settled twice` | 71.9 ± 1.3 | 35.6 ± 0.4 | 24.0 ± 0.6, 19 | 43.6 ± 1.2 ms | 0.36, 1.00, 1.00, 1.00 | 0.96, 0.98 | 1.00, 1.00 |
| `wide` | 70.9 ± 0.9 | 34.1 ± 0.8 | 19.3 ± 0.6, 15 | 51.4 ± 2.2 ms | 0.05, 1.00, 1.00, 1.00 | 0.98, 0.96 | 1.00, 1.00 |
| `wide FROM x0.6` | 72.0 ± 1.2 | 34.5 ± 0.7 | 20.2 ± 0.4, 17 | 79.1 ± 3.5 ms | 0.00, 0.55, 1.00, 1.00 | 0.76, 0.78 | 1.00, 1.00 |
| `straight MIX x0.6` | 53.0 ± 0.9 | 28.0 ± 0.3 | 22.1 ± 0.5, 16 | 48.2 ± 1.9 ms | 0.00, 0.95, 1.00, 1.00 | 0.96, 1.00 | 1.00, 1.00 |

- **Prediction 8 holds on these two seeds** at each of its bars: told twice, a fact is written from 37.6 cells of
  its token, an ask shares 24.1 with them and 18 at the least, the fact's cells light 17 ms sooner, all 22 fresh
  facts are right at 150 ms, two facts in a row go from 0.69 to 0.94, and nothing answers where nothing is known.
- **Prediction 9 is refuted at its first bar**: with the pool shut 34 cells fire, not the 72 recruited (the brake
  bounds the token as foretold in the refutation). The fact gains what 7 more cells give, and lowering its
  synapses to make up for a width that is not there loses (0.55 at 150 ms). `wide` is dropped.
- **The fixed favour sets how many cells are recruited** (prediction 6, by the right value): at x0.6, 53 cells
  instead of 73, the same 28 standing and 31.5 lit, which then share 22.1 cells and 26.1 between two asks. At
  x1.5, 83 cells, 16.0 shared, and answers where nothing is known (`none` 0.62). The other values read: the pool
  at x1.4 recruits 61 cells and loses at 150 ms (0.82), at x0.7 it answers where nothing is known (`none` 0.88);
  the hold at x1.3 changes nothing, at x1.6 it breaks the store (0.74 of all questions); the call across at x1.5
  changes nothing.

## Third run, foretold before it: how low the favour can go, and 36 things

Two repairs are left, which can be had together: a fact told twice (protocol), and a token recruited on fewer cells
by a weaker favour (`MIX`, a value of the library moved by the condition's word; it moves the four areas at once,
so the facts' assemblies shrink too: 56 cells at x0.6 for 67).

11. **The favour lower still** (x0.7, x0.5, x0.4, x0.3, 12 things): the cells recruited go on falling toward the 28
    that stand (about 45 at x0.5, 38 at x0.4), and what an ask shares with the fact's cells rises to 24 or more at
    x0.4. Somewhere a new thing no longer recruits anything, or two things recruit the same cells: recall or `none`
    then fall. Not foretold where.
12. **36 things** (`straight`, `twice`, `settled twice`, `MIX x0.6`, `MIX x0.4`): `straight` answers about 0.75 of
    all questions (S03.1 at that load); `twice` answers more fresh facts than `straight` at 150 ms and no more
    where nothing is known. Whether smaller tokens hold more things is not foretold.

Seeds 0 and 1, one rented batch, cells kept.

**Its result** (22 copies, 3.8 minutes of play; 22 fresh facts a setting at 12 things, 24 at 36):

| 12 things | recruited (R) | an ask shares with W, the least | the fact's own cells | right at 150 ms | all questions (seeds 0, 1) |
|---|---|---|---|---|---|
| `straight` (second run) | 72.7 ± 1.2 | 16.7 ± 0.5, 13 | 66.7 ± 1.4 | 0.91 | 0.92, 0.90 |
| `MIX x0.7` | 60.0 ± 0.7 | 19.0 ± 0.4, 16 | 59.5 ± 1.1 | 1.00 | 0.96, 0.98 |
| `MIX x0.6` (second run) | 53.0 ± 0.9 | 22.1 ± 0.5, 16 | 56.1 ± 1.2 | 0.95 | 0.96, 1.00 |
| `MIX x0.5` | 39.5 ± 2.2 | 24.1 ± 0.5, 20 | 48.2 ± 1.2 | 0.82 | 0.92, 0.88 |
| `MIX x0.4` | 0.8 ± 0.3 | none | 0.5 ± 0.1 | 0.00 | 0.32, 0.36 |
| `MIX x0.3` | 0 | none | 0.2 ± 0.1 | 0.00 | 0.22, 0.24 |

| 36 things | recruited (R) | an ask shares with W, the least | right at 150 ms | back | two | `none` | `wrong` | all questions (seeds 0, 1) |
|---|---|---|---|---|---|---|---|---|
| `straight` | 52.4 ± 3.5 | 19.4 ± 0.8, 11 | 0.96 | 0.62, 0.38 | 0.12, 0.50 | 0.62, 0.62 | 0.09, 0.15 | 0.75, 0.75 |
| `twice` | 52.4 ± 3.5 | 25.9 ± 0.6, 19 | 1.00 | 0.88, 0.62 | 0.62, 0.50 | 0.62, 0.25 | 0.05, 0.23 | 0.88, 0.73 |
| `settled twice` | 54.9 ± 2.7 | 24.9 ± 0.6, 17 | 0.88 | 0.75, 0.62 | 0.62, 0.38 | 0.62, 0.50 | 0.11, 0.24 | 0.84, 0.68 |
| `MIX x0.6` | 46.6 ± 1.8 | 22.5 ± 0.6, 11 | 0.71 | 0.50, 0.75 | 0.38, 0.62 | 1.00, 1.00 | 0.16, 0.14 | 0.75, 0.82 |
| `MIX x0.4` | 24.5 ± 3.7 | 15.7 ± 2.5, 0 | 0.17 | 0.38, 0.25 | 0.00, 0.25 | 0.75, 0.88 | 0.30, 0.28 | 0.45, 0.45 |
| `twice MIX x0.6` | 46.6 ± 1.8 | 26.7 ± 0.3, 24 | 0.79 | 0.62, 0.62 | 0.50, 0.50 | 0.88, 0.88 | 0.19, 0.16 | 0.79, 0.79 |

- **Prediction 11 holds, with its cliff**: the cells recruited fall with the favour (73, 60, 53, 40) and what an ask
  shares rises (16.7, 19.0, 22.1, 24.1), until at x0.4 a new thing recruits nothing at all. But the favour moves the
  four areas at once: the facts' own assemblies shrink with the tokens (67, 60, 56, 48 cells), and at x0.5 facts
  are lost though their tokens share more (0.82 at 150 ms). The value has one safe step (x0.7 to x0.6) before a
  cliff two steps further.
- **Prediction 12, at 36 things**: `straight` answers 0.75 of all questions as foretold, and what it loses there is
  not the fresh facts (0.96 at 150 ms) but the facts' other way, two in a row, and answers where nothing is known.
  `twice` answers every fresh fact, and more of the other way and of two in a row; on one seed of two it answers
  more often where nothing is known (0.25 for 0.62). A weaker favour does the opposite at that load: nothing
  answers where nothing is known (1.00) and fresh facts are lost (0.71). Two seeds: neither is counted yet.

## The wider look, its bars written before it: seeds 0 to 11, 12, 24 and 36 things

`straight`, `settled`, `twice`, `settled twice` and `MIX x0.7` (the favour's safe step, as the one value tried for
fewer cells), each at 12, 24 and 36 things, 12 seeds: 180 runs on a rented card, rows only. Differences are taken
seed by seed against `straight` at the same load.

- **A repair wins** if it answers more fresh facts at 150 ms at 12 and at 24 things, each over 2 standard errors,
  and more of all questions at one load at least over 2 standard errors and fewer at none.
- **Its price** is read on `none` and `wrong` at each load: stated if worse than `straight` over 2 standard errors
  anywhere, and the repair is then offered up to the load where it is not.
- **Foretold**: `twice` wins at 12 and 24 things (fresh at 150 ms 0.97 or more for about 0.90; all questions up by
  0.03 or more); at 36 things it answers more facts and more often where nothing is known, the two about cancelling
  in all questions. `settled` gains less than half of what `twice` gains and adds nothing to it. `MIX x0.7` gains
  at 12 things and loses fresh facts at 36.
- A winner is confirmed once on seeds 12 to 19. If none wins by these bars, the limit stays as S11 wrote it.

**Its result** (180 runs on a rented card, 25 minutes; means with their standard error over the 12 seeds; in brackets
the difference from `straight` at the same load, seed by seed, `*` when over 2 standard errors;
`python experiments/emergent/s15_same_cells/pairs.py results/s15_search.json`):

| things | way | fresh facts at 150 ms | two in a row | `none` (nothing known, no answer) | all questions | lights after (ms) |
|---|---|---|---|---|---|---|
| 12 | `straight` | 0.93 ± 0.03 | 0.80 ± 0.04 | 0.97 ± 0.02 | 0.94 ± 0.01 | 152 ± 2 |
| | `settled` | 0.98 ± 0.01 (+0.05 ± 0.02*) | 0.90 ± 0.04 (+0.09 ± 0.05*) | 0.95 ± 0.02 (-0.02 ± 0.02) | 0.97 ± 0.01 (+0.03 ± 0.01*) | 137 ± 1 (-15 ± 3*) |
| | `twice` | 0.99 ± 0.01 (+0.06 ± 0.02*) | 0.93 ± 0.03 (+0.12 ± 0.03*) | 0.94 ± 0.03 (-0.03 ± 0.03) | 0.97 ± 0.01 (+0.03 ± 0.01*) | 139 ± 1 (-13 ± 2*) |
| | `settled twice` | 1.00 ± 0.00 (+0.07 ± 0.03*) | 0.96 ± 0.02 (+0.16 ± 0.03*) | 0.95 ± 0.02 (-0.02 ± 0.02) | 0.98 ± 0.01 (+0.04 ± 0.01*) | 130 ± 2 (-23 ± 2*) |
| | `MIX x0.7` | 0.92 ± 0.02 (-0.02 ± 0.04) | 0.75 ± 0.06 (-0.05 ± 0.09) | 0.99 ± 0.01 (+0.02 ± 0.02) | 0.94 ± 0.01 (-0.00 ± 0.02) | 150 ± 1 (-2 ± 2) |
| 24 | `straight` | 0.90 ± 0.02 | 0.73 ± 0.06 | 0.84 ± 0.04 | 0.90 ± 0.02 | 147 ± 1 |
| | `settled` | 0.95 ± 0.02 (+0.06 ± 0.02*) | 0.92 ± 0.03 (+0.19 ± 0.06*) | 0.79 ± 0.04 (-0.05 ± 0.02*) | 0.93 ± 0.01 (+0.03 ± 0.01*) | 138 ± 2 (-9 ± 2*) |
| | `twice` | 0.99 ± 0.01 (+0.10 ± 0.02*) | 0.82 ± 0.04 (+0.09 ± 0.04*) | 0.78 ± 0.03 (-0.06 ± 0.02*) | 0.91 ± 0.01 (+0.01 ± 0.01) | 133 ± 1 (-14 ± 2*) |
| | `settled twice` | 0.99 ± 0.01 (+0.09 ± 0.02*) | 0.89 ± 0.03 (+0.16 ± 0.06*) | 0.81 ± 0.03 (-0.03 ± 0.03) | 0.93 ± 0.01 (+0.03 ± 0.01*) | 128 ± 2 (-19 ± 3*) |
| | `MIX x0.7` | 0.84 ± 0.02 (-0.06 ± 0.03) | 0.68 ± 0.05 (-0.05 ± 0.07) | 0.93 ± 0.04 (+0.08 ± 0.05) | 0.89 ± 0.01 (-0.01 ± 0.01) | 150 ± 1 (+3 ± 2) |
| 36 | `straight` | 0.84 ± 0.05 | 0.34 ± 0.04 | 0.48 ± 0.08 | 0.72 ± 0.02 | 145 ± 2 |
| | `settled` | 0.92 ± 0.03 (+0.08 ± 0.06) | 0.51 ± 0.06 (+0.17 ± 0.07*) | 0.52 ± 0.05 (+0.04 ± 0.08) | 0.78 ± 0.02 (+0.07 ± 0.02*) | 132 ± 2 (-13 ± 2*) |
| | `twice` | 0.88 ± 0.04 (+0.03 ± 0.04) | 0.43 ± 0.04 (+0.08 ± 0.06) | 0.40 ± 0.07 (-0.08 ± 0.06) | 0.72 ± 0.03 (+0.00 ± 0.02) | 128 ± 1 (-18 ± 2*) |
| | `settled twice` | 0.92 ± 0.02 (+0.08 ± 0.04) | 0.51 ± 0.06 (+0.17 ± 0.07*) | 0.53 ± 0.05 (+0.05 ± 0.06) | 0.79 ± 0.01 (+0.07 ± 0.02*) | 123 ± 2 (-22 ± 2*) |
| | `MIX x0.7` | 0.74 ± 0.03 (-0.10 ± 0.07) | 0.64 ± 0.06 (+0.29 ± 0.09*) | 0.81 ± 0.04 (+0.33 ± 0.07*) | 0.77 ± 0.02 (+0.05 ± 0.03) | 148 ± 2 (+3 ± 3) |

Over the three loads together (a seed's mean over the loads, against `straight`): `settled twice` fresh facts at
150 ms +0.081 ± 0.020, all questions +0.048 ± 0.010, `none` 0.000 ± 0.025, false answers (`wrong`) -0.020 ± 0.009;
`settled` +0.059 ± 0.022, +0.043 ± 0.010, -0.010 ± 0.025, -0.023 ± 0.008; `twice` +0.064 ± 0.016, +0.016 ± 0.008,
`none` -0.059 ± 0.018, known things recalled -0.014 ± 0.005.

- **`settled twice` wins by every bar and pays nothing that shows**: more fresh facts at 150 ms at 12 and at 24
  things, more of all questions at each of the three loads, `none` and `wrong` nowhere worse over 2 standard errors
  (false answers fewer at 36 things, -0.05 ± 0.03). A fact's cells light 20 ms sooner (130 ms for 152), and a hop
  of 100 ms, which never works otherwise, works for 0.29 ± 0.03 of the facts at 12 things.
- **What was foretold of `settled` is wrong**: on 12 seeds it gains as much as `twice` (the two seeds of the
  development runs had it at half), it is what gains at 36 things where `twice` gains nothing, and it adds to
  `twice`. Its one price over 2 standard errors is `none` at 24 things (-0.05 ± 0.02), not found at 12 or at 36.
- **`twice` wins by the letter of the bars and pays as foretold**: the fresh facts are answered (0.99 at 12 and at
  24 things) and the store answers more often where nothing is known (-0.059 ± 0.018 over the loads); at 24 things
  it also loses facts asked the other way (-0.06 ± 0.03) and at 36 known things (-0.04 ± 0.02). A fact written
  from more cells (37.6 for 26.9) lights sooner for its own question and for others. `settled` writes it from as
  many cells as `straight`, better chosen, which is why it does not pay that price.
- **A weaker favour is not this repair**: `MIX x0.7` gains no fresh fact at any load (foretold at 12 things:
  wrong). What it changes is the load the store holds: at 36 things nothing is answered where nothing is known
  0.81 ± 0.04 of the time for 0.48 ± 0.08, and two facts in a row 0.64 for 0.34, for fresh facts lost (0.74 for
  0.84, under 2 standard errors) and known things (-0.03 ± 0.01). That is a trade on the store's size, seen on one
  value and one search; it is recorded here and not taken.
- **The load the store holds** (`straight`): all questions 0.94, 0.90, 0.72 at 12, 24 and 36 things; where nothing
  is known it stays silent 0.97, 0.84, 0.48 of the time. Past 24 things the store answers too easily, repair or not.

## Confirmation, its bars written before it: seeds 12 to 19

The setting kept is **`settled twice`**. It is put once to the seeds no search has seen, against `straight`, at 12,
24 and 36 things. `settled` is put to them by the same bars as a setting of its own (the cheaper half: one look
before a fact is told, where telling it twice is not possible). `twice` runs beside them only to see whether its
price repeats. Nothing is chosen between settings on these seeds (`docs/design/tuning.md`).

- **Confirmed** if, over the three loads together and seed by seed, fresh facts at 150 ms and all questions are
  each a gain over 2 standard errors (or over 1, the search's own gains being over 4 for `settled twice`; `settled`
  needs 2), and `none` and `wrong` are at no load worse than `straight` over 2 standard errors.
- **To expect** for `settled twice`: fresh facts at 150 ms about 1.00, 0.99 and 0.92 at 12, 24 and 36 things; all
  questions 0.98, 0.93 and 0.79; lighting about 20 ms sooner.
- If it is not confirmed, nothing is taken and the search's result is written as what it is: one search.

**Its result** (96 runs on a rented card, 14 minutes; `pairs.py results/s15_validation.json`): **both confirmed.**

| seeds 12 to 19, against `straight` | fresh facts at 150 ms | all questions | `none`, worst load | `wrong`, worst load |
|---|---|---|---|---|
| `settled twice`, three loads together | +0.117 ± 0.023 | +0.037 ± 0.010 | -0.03 ± 0.05 (12 things) | +0.00 ± 0.01 (12) |
| `settled`, three loads together | +0.096 ± 0.025 | +0.035 ± 0.008 | -0.02 ± 0.04 (12 things) | +0.00 ± 0.01 (12) |
| `twice` (beside them) | +0.075 ± 0.019 | +0.020 ± 0.008 | -0.16 ± 0.05 (36 things) | +0.03 ± 0.01 (36) |

`settled twice` scores what was expected of it: fresh facts at 150 ms 1.00 ± 0.00, 0.99 ± 0.01 and 0.95 ± 0.03 at
12, 24 and 36 things (expected 1.00, 0.99, 0.92), all questions 0.98, 0.92 and 0.77 (0.98, 0.93, 0.79), lighting
22 ± 2 ms sooner. The price of `twice` alone repeats. Outside the bars, later facts fell on these seeds for both
settings confirmed (`settled twice` -0.057 ± 0.023, `settled` -0.054 ± 0.026 over the loads), which the search's
seeds do not show (+0.020 ± 0.018, +0.022 ± 0.025); and known things recalled at 36 things, 0.96 ± 0.02 for
0.99 ± 0.01. Over the 20 seeds: later facts -0.011 ± 0.016, known things -0.004 ± 0.005.

## Step 2, written before any run: the repair in the agent's showing (S15.2)

`experiments/emergent/s15_same_cells/2_agent` (id S15B) is S11.3's agent as reported, copied: its circuit and its
values to the bit (`NAMED = 2`, `LONGER = 1`), no library file touched. What changes is the protocol's showing, by
words of a condition's name, so that the base condition (`whole fee 3`) is S11.3's life entry for entry:

- **`settled`**: each need, once met and standing where the network is, is let go and called again by a look
  (S11.3's `recall`, 0.65 s) before the fact that leads from it to its store is told.
- **`twice`**: once every thing is shown, each of these three facts is told a second time: the need called by a look,
  the store shown, the relation named so that the fact lights, and written with no new link (2.4 s a fact, by the
  relays the showing speaks through).
- `told` (S11.3's): which key opens a store is shown too, the store called by a look first. These are the bench's
  `later` facts, told from outside; in a life the network writes them itself.

**What is read.** In S11.3 a fact is judged by what its question names, and on the eight tuning lives this agent was
not developed on (seeds 0 to 3 and 16 to 19) that leaves no room: with the beat more a hop, 3 questions for a store
of 450 fail (rows of 2026-12-31). So two things are added, both reads that change nothing of a run:

- **when a fact lights**: at each question answered, the line of its relation and the pool of the facts' area are
  read by 25 ms over the stretch where the relation came; `lights_store` is the ms from the line coming to the pool
  firing (the bench's `lights`), `dark_store` the share of questions where it never fires; `lights_first` and
  `dark_first` the same for the first relation of a question for a key (the same fact), `lights_key` and `dark_key`
  for its second (the key's fact, once known);
- **the hop as it was** (`NAMED=1 LONGER=0`, S11.3 before 2026-12-31): there the same eight lives fail 37 questions
  for a store of 478 and 11 for a key of 170, are taught 0.96 ± 0.04 and meet 22.9 ± 0.5 needs of 24 (23.4 ± 0.3
  with the beat more). A repair of the showing has something to give back there.

At a life's end each store is asked three times more from outside, and its key once found (`ASKS=4`; "store
again", "key again"), after S11.3's own last questions.

**Two runs, tuning lives only (seeds 0 to 3 and 16 to 19), on rented cards.**

*The showing alone* (`NEEDS_MET=0 ASKS=7`: each store asked eight times from outside, and each key told): the four
ways, and `told` with and without the repair. Foretold:

1. The base's showing is S11.3's: taught, seen, apart and `before` all 1.00, as its rows have them.
2. **The facts light sooner**: `lights_store` is lower with `settled twice` than in the base, by 10 to 30 ms (the
   bench: 22 ± 2), life by life over 2 standard errors. Each half alone is sooner too; both together the soonest.
3. The questions themselves have no room at this hop (base 0.97 or more): the repair is not lower.
4. **The facts told later are not lost** at this load (ten tokens, six facts; the bench lost some at 12 to 36
   things on one set of seeds and none on the other): with `told`, the keys' questions are right as often with the
   repair as without (not lower by more than 0.05), and `lights_key` is the same within 2 standard errors.
5. Nothing is named for a key nobody told (`before`: at most 2 questions of 24 more than the base name a place),
   and the things stay apart (`seen`, `apart` not lower by more than 0.05).

*Lives* of 24 needs, the base and `settled twice`, at the agent's hop and at the hop as it was. Foretold:

6. The base at the agent's hop is S11.3's life (rows `S11C_2026-12-31_000219`), score for score. If not, nothing is
   read before the difference is found.
7. **At the hop as it was the repaired showing gives back part of what the beat more gave**: fewer questions for
   a store fail (base about 37 of 478; half or fewer foretold), taught 1.00, and no fewer needs met. **Held** if
   the failing questions for a store are fewer over the eight lives and in more lives than not, and `known` is not
   lower.
8. At the agent's hop there is nothing to gain on questions (3 of 450). **No harm** if needs met are within 0.5 of
   the base's mean, the order is learned in 7 lives of 8 or more, and no more than 3 more questions for a store
   fail.
9. **The facts light sooner in a life too**: `lights_store` and `lights_first` lower with the repair in 6 lives of
   8 or more, the mean difference over 2 standard errors, at both hops.
10. **The later facts** (the keys' facts, which the network writes itself): the keys' questions once the fact is
    known (`sent_key`; base 180 right of 181 at the agent's hop), `known`, and the keys asked at the end (`kept`,
    "key again") are not lower by more than 0.03. A fall over 2 standard errors, life by life, is the repair's
    price in the agent and is written as such.

What would say the bench does not carry: the facts lighting no sooner (2 and 9 both failing), or the store's
questions at the hop as it was failing as often. The showing is longer by 9 s in 45 (each need shown twice more).

## Step 2, the showing alone (2026-12-31): the facts light 68 ms sooner; a later fact's price traced to one half

`NEEDS_MET=0 ASKS=7`, seeds 0 to 3 and 16 to 19, a rented card (rows `S15B_2026-12-31_060456`; the `told` ways a
second time with the traces of `WATCH=1`, rows `S15B_2026-12-31_062424`, the same scores to the last digit). Read
with `python experiments/emergent/s15_same_cells/agent.py ROWS.json`: eight lives a way, mean ± standard error
over lives; the differences are from the base, seed by seed. A store is asked eight times from outside in a life
(24 questions), a key told as often.

| showing | a store's fact lights after (ms) | against the base | lives sooner | never lights | store named | first fact, key asked (ms) |
|---|---|---|---|---|---|---|
| base (`whole fee 3`) | 150 ± 11 | | | 2 of 192 | 0.990 ± 0.007 | 147 ± 11 |
| `settled` | 92 ± 2 | -59 ± 11 | 8 of 8 | 0 | 1.000 | 92 ± 5 |
| `twice` | 96 ± 3 | -54 ± 9 | 8 of 8 | 0 | 1.000 | 95 ± 5 |
| `settled twice` | **83 ± 2** | **-68 ± 11** | 8 of 8 | 0 | 1.000 | 82 ± 5 |

With the keys' facts told from outside (`told`; 24 questions for a key a life):

| showing | a store's fact lights after (ms) | against `told` | key named | the key's fact lights after (ms) | against `told` |
|---|---|---|---|---|---|
| `told` | 150 ± 10 | | 0.984 ± 0.008 (3 of 192 lost) | 116 ± 5 | |
| `told twice` | 99 ± 4 | -51 ± 8 | 0.995 ± 0.005 (1 lost) | 119 ± 5 | +3 ± 3 |
| `told settled` | 90 ± 3 | -60 ± 12 | 0.875 ± 0.125 (24 lost, one life's) | 118 ± 5 | +1 ± 9 |
| `told settled twice` | 80 ± 3 | -70 ± 11 | 0.875 ± 0.125 (24 lost, one life's) | 118 ± 6 | +0 ± 11 |

Against what was foretold:

1. **Held.** The base's showing is S11.3's: taught, seen, apart and `before` all 1.00.
2. **Held, and more than foretold.** A store's fact lights 68 ± 11 ms sooner with both halves (83 ms for 150), in
   eight lives of eight; 10 to 30 ms were foretold from the bench (147 to 122 ms at 12 things). Each half alone
   gives most of it (-59 and -54 ms), both together the most and the least spread (± 2 ms over lives for ± 11).
   The same fact asked as the first hop of a question for a key gains as much (147 to 82 ms).
3. **Held.** No room on the questions at this hop, and none lost: the two questions of 192 the base leaves unnamed
   (seeds 17 and 18, one each, their fact never lit) are named in the three repaired ways.
4. **Missed as written, and traced to one half.** With the second telling alone no later fact is lost (1 key's
   question of 192 fails, for 3 without it). With the look before each fact, **one life of eight (seed 17) names
   none of its three keys**, at any of its 24 questions; the seven other lives lose none (2 without the repair).
   The traces: in that life the three keys' facts were written while the first key's token stood where the
   network is (`current`), not each store's, so they do not lead from the stores (asked plainly at the end, a
   store called by its look and the relation named, nothing lights: 0 Hz for 71 to 87 Hz without the repair). The
   stores' own facts are whole there (each need names its store, 24 of 24). The same life without the look writes
   them from the stores. Why the store did not stand there as its key was shown was then traced (below): the
   kind the keys had just been filed under was still firing, and held a key there.
   The key's fact lights as soon with the repair as without (118 for 116 ms).
5. **Held.** Nothing is named for a key nobody told (`before` 1.00 in the four ways); the things stay apart
   (1.00); one thing of 48 is not named at its look with `settled` alone (seed 19; `seen` 0.98 ± 0.02).

The reads are sound: the relation's line comes within one 25 ms step at 100 to 160 Hz, the pool is silent before
it and fires at 60 to 100 Hz once the fact lights (seed 17's profiles), so a delay is read to 25 ms.

In a life the keys' facts are written by the network itself, after the showing, and not by `told`'s block: the
count that bears on the agent is the lives' (below).

### The life that wrote its keys' facts from another token: a trace, foretold before it

Seed 17 with the look before each fact is one draw of sixteen. Two readings, and a run that tells them apart
(the showing alone, `WATCH=1 ASKS=2`, seeds 0 to 19, `told` and `told settled`, each also with the word `cleared`:
the kind the keys were just filed under is let go, 0.5 s, before their facts are told; the kind's cells and their
pool are read as each store is called and as each key's fact is written):

- **The showing's own fault, which the look only met by chance**: the kind's cells still fire as the keys' facts
  are told (S11.3's showing lets the kind go only after them), and call a key where the store should stand. Then
  lives that write a key's fact from another token are found without the look too over 20 seeds, in those lives
  the kind's cells fire as the fact is written and in the others they are silent, and with `cleared` no life of 20
  does it in either way.
- **The look's price**: lives with the look do it clearly more often than lives without (3 or more of 20 against
  none), whatever the kind's cells do, and `cleared` does not remove it. Then the second telling alone, which
  gives most of the gain and lost no key, is the option to carry.

Neither, or one more life in forty and nothing read in the kind's cells: said so, and the look stays out of S14
and of a report until it is traced.

**The run** (rented, 15 min; rows `S15B_2026-12-31_072618`; `agent.py --told ROWS.json` life by life, `--watch`
for one life). Twenty lives a way, nine questions for a key in each (mean ± standard error over lives):

| showing | lives that write a key's fact from another token | the kind's cells as the keys' facts are told | key named | questions lost |
|---|---|---|---|---|
| `told` | 0 of 20 | silent in 20 | 0.994 ± 0.006 | 1 of 180 |
| `told settled` | 1 of 20 (seed 17 again) | 7 to 8 Hz in that life, silent in 19 | 0.950 ± 0.050 | 9 of 180, that life's |
| `told cleared` | 0 of 20 | silent in 20 | 0.989 ± 0.008 | 2 of 180 |
| `told settled cleared` | 0 of 20 | silent in 20 | 1.000 ± 0.000 | 0 of 180 |

**The cause is the first reading's; its count is not.** In the one life the kind's cells did not fall silent once
the keys were filed: they fire at 7 to 8 Hz over the area (their pool at 61 to 76 Hz) as each store is called and
as each key's fact is written, and are silent (0.0 Hz) in the 79 other showings. A kind that fires calls its
things where the network stands, and the first key filed stands there at 50 to 53 Hz while the store called by its
look is lit in `shown` only (88, 92, 71 Hz): the store cannot stand where a key is held, and the three facts are
written from that key. With the kind let go first that life writes its facts from the stores and names its 9
keys of 9, and no life of 40 does otherwise. What was foretold with it did not come: without the look no life of
20 writes from another token, with it one, the life already known. One life of 20 against none says nothing of
the look as a cause (what the look changes is the state the kind is written in), and the second reading's count
(3 or more of 20) is refuted.

**What it bears on.** The check `told`, which told its facts with the kind still open (S11.3's showing does the
same and was spared on its seeds): the keys' facts told from outside are told after the kind is let go (`cleared`)
when that check is run again. Not the lives: there the showing lets the kind go before the life starts, and before
the second telling, and the facts on keys are written by the network one at a time at the world's yes. So the
look before each fact stays in the option the lives judge. Not read here: whether a kind can stay lit in the same
way after its things are asked for within a life (the agent as reported, with or without this step's change).

## Limits

- A bench: the store alone, its steps paced by the protocol, a relation named by an input. Whether the agents'
  slow facts go is the next step, not run: S11.3's showing with each token called again before its fact is told
  and each fact told twice, on tuning lives.
- Tuning seeds only: searched on 0 to 11, confirmed once on 12 to 19. No report seed is read, and nothing is
  checked on Brian2.
- Both halves ask the world to show a thing again. A token the network recruits with nothing shown again (none in
  S09 to S14) would need the network to let go and call again by itself, and a fact it meets once has no second
  telling.
- Later facts fell on the confirmation's seeds and not on the search's (see the result): not settled.
- The ceiling is not moved: two calls of one token share 22 cells of 32, a hop of 100 ms works for a third of the
  facts at best, and the store's load is S03's.
- The weaker favour's trade on the store's size is one value on one search, not confirmed and not taken.
- The cells were read on seeds 0 and 1 only (runs kept: `results/scratch/s15k`); the wider look and the
  confirmation are rows.
- The fifth slow fact of S11's report was not explained by what its cells are driven with; nothing here bears on it.
