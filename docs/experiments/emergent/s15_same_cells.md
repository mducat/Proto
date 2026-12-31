# S15 A fact told from the cells a question lights

**State (2026-12-31): bench written and compiled, predictions and bars below written before any run.**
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

## First runs

None yet.

## Limits

- A bench: the store alone, its steps paced by the protocol, a relation named by an input. Whether the agents'
  slow facts go (S11.3's showing with its tokens settled, on tuning seeds) is the next step, not run.
- `settled` asks the world to show a thing twice. A token the network recruits with nothing shown again (none in
  S09 to S14) would need the network to let go and call again by itself.
- The fifth slow fact of S11's report was not explained by what its cells are driven with; nothing here bears on it.
