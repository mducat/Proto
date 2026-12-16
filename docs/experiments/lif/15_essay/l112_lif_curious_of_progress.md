# L112: curiosity speaks where the error is falling

`experiments/lif/15_essay/l112_curious_of_progress/` (text form, on `lib/kind_rules`; eighteen tokens, 346,560
neurons).

**State (2026-12-16): run on eight tuning seeds (GPU), the three conditions; the report on twelve report seeds is
running; not checked on Brian2.**

The essay's curiosity (§4, claim C13) is a goal whose voice follows the fall of the prediction error, not the error:
silent where a thing is known, silent where it is noise, speaking where it is being learned (Schmidhuber 1991;
Oudeyer, Kaplan and Hafner 2007). It fails if the agent is held by a source of noise, or learns no faster than by
wandering.

## The world

Three screens, each showing signs one after another when watched: `steady`, two signs in turn; `cycle`, six signs in
a fixed order; `noise`, seven signs drawn at random. The screens move on unwatched: a visit finds each anywhere in its
order. A visit is three signs, so two predictions. Each screen is shown once, then eighteen visits; before each the
network names the screen to watch. The protocol is the world: it shows the screen named and its signs, and paces the
ticks.

## What the network does

- *What follows what* (L98's link, copied): a sign keeps in synapses the sign it was watched after. Before each sign
  the sign before is the cue, and the sign that answers is foretold (`expected`).
- *Written only where not foretold, wiped where wrong* (L111's rule, on signs): a sign seen that was not foretold
  keeps its cue (`unforeseen`); a sign foretold that did not come loses its links (`mistaken`).
- *What a visit showed*: a prediction come true (`matched_now`), a sign not foretold (`surprised_now`); the screen
  keeps the second until its next visit (`surprised_last`).
- *Curiosity* (`promising`): after a visit it speaks for the screen if a prediction came true there, in a visit that
  still surprised or that follows one that did. All foretold twice in a row: known, silent. Nothing foretold: noise
  or not yet learned, silent.
- *The choice*: the first screen curiosity speaks for; with none, the screens in turn (`in_line`).

## Controls

- `curious`: as written.
- `drawn by error`: the voice is `surprised_last`, the error and not its fall.
- `in turn`: no voice: each screen has its turn.

## What to expect (a simulation of the rule alone, 2,000 sessions; not the network)

| policy | visits to the cycle | visits to the noise | cycle covered in 18 visits |
|---|---|---|---|
| curious | 0.42 | 0.29 | 0.72 |
| in turn | 0.33 | 0.33 | 0.61 |
| drawn by error | 0.12 | 0.81 | 0.14 |

The agent drawn by error is held by the noise; the curious one is not. Its gain over taking turns is small: a link is
written in one trial, so the error at a screen falls only at the second encounter of a transition, and curiosity
cannot speak for a thing before part of it has come back. On three seeds of the logic simulator the three policies
order the same way.

## First runs (eight tuning seeds, 0 to 7, GPU; `results/scratch/l112_wide.txt`, not a report)

Eighteen visits a session; every choice was made (160 questions a condition, none failed).

| condition | visits to the steady screen | to the cycle | to the noise | noise visited again at once | predictions right at the cycle | at the noise | cycle covered in 18 visits | links right at the end |
|---|---|---|---|---|---|---|---|---|
| curious | 0.24 ± 0.02 | 0.47 ± 0.03 | 0.29 ± 0.02 | 0.55 ± 0.04 | 0.67 ± 0.03 | 0.12 ± 0.02 | 0.38 ± 0.18 | 0.90 ± 0.03 |
| drawn by error | 0.08 ± 0.03 | 0.23 ± 0.05 | 0.69 ± 0.06 | 1.00 ± 0.00 | 0.53 ± 0.02 | 0.12 ± 0.02 | 0.38 ± 0.18 | 0.65 ± 0.15 |
| in turn | 0.33 ± 0.00 | 0.33 ± 0.00 | 0.33 ± 0.00 | 0.00 ± 0.00 | 0.53 ± 0.02 | 0.10 ± 0.03 | 0.62 ± 0.18 | 0.94 ± 0.03 |

(Mean ± standard error over the seeds.)

- *Not held by the noise.* The curious network gives the noise 0.29 of its visits, the one drawn by error 0.69, and
  that one never leaves it of itself (1.00 of its visits to the noise are followed by another).
- *Drawn to what is being learned.* 0.47 of the visits go to the cycle against 0.33 in turn and 0.23 by error, and
  the steady screen, known after one visit, gets fewer (0.24). Predictions at the cycle are right more often (0.67
  against 0.53).
- *No gain in what is known at the end, on these seeds.* The cycle is wholly foretold after 18 visits on 3 seeds of 8
  when curious and 5 of 8 in turn, which eight seeds do not tell apart; the simulation of the rule gave 0.72 against
  0.61. The visits follow the simulation (0.47 and 0.29 against 0.42 and 0.29), the coverage does not: to be looked
  at with the report.
- *The noise is stickier than its chance matches say*: 0.55 of the curious visits to it are followed by another.

## Limits

- The logic simulator reads a bound link only with `L112_FOLLOW=12` (8 as written, L98's value).
- *The fall of the error is two bits a screen*, this visit and the last; no rate.
- *A chance match on the noise looks like progress*, for one visit (seven signs: about one prediction in six).
- *The gain over taking turns is small by construction* (above). A thing learned by degrees was not tried.
- *Places are named, not walked to*; the protocol paces every tick of a visit.
- L98's lines are copied (`docs/tech_debt.md`).
