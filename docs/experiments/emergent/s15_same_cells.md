# S15 A fact told from the cells a question lights

**State (2026-12-31): two development runs on seeds 0 and 1; nothing confirmed yet.**
`experiments/emergent/s15_same_cells/1_bench` (id S15A), the store of `lib/emergent/recruited_tokens` alone, nothing
added to its circuit and none of its values changed: what is compared is how the protocol leaves a token once it is
recruited, and one value of the library moved by the condition's name. Tuning seeds only (developed on 0 and 1, looked
at wider on 0 to 11, a value taken confirmed on 12 to 19); GPU; no report seed is read; not checked on Brian2.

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

## The bench

n things are met one after the other (four features of 24, as S03.1's). Each from the second on is shown with the
relation that leads to it from the thing met just before, which stands where the network is with its twin gone: the
way S09's to S14's showings tell a fact, and S03.2's tour (a *fresh* fact; n - 1 of them, a chain). Then n/4 facts
between things already met, each told after its first thing is called by a look (S03.1's way: a *later* fact).
Every fact is written both ways. Then questions in a drawn order: a thing shown (*recall*); a fresh fact from its
first thing with its relation named 100, 150 and 250 ms (twelve facts at most); from its other end (*back*); a
later fact; two fresh facts in a row; a relation that leads nowhere (*none*), all at the library's 150 ms a hop.
Loads: 12, 24 and 36 things (14, 29 and 44 facts; S03.1 stated its load at 18 things and 18 facts).

Read beside the answers: when the link area's pool first fires in a hop of 250 ms (`lights`, by 50 ms), and on runs
kept cell by cell (`kept.py`, read by `sets.py`) the cells recruited with a token (R), those firing when its fact is
written (S), those lit at an ask (T), and the hop's time to light (40 cells of `link_on` within 50 ms).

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

## Limits

- A bench: the store alone, its steps paced by the protocol, a relation named by an input. Whether the agents'
  slow facts go (S11.3's showing with its tokens settled, on tuning seeds) is the next step, not run.
- `settled` asks the world to show a thing twice. A token the network recruits with nothing shown again (none in
  S09 to S14) would need the network to let go and call again by itself.
- The fifth slow fact of S11's report was not explained by what its cells are driven with; nothing here bears on it.
