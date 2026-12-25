# Experiment S05: a plan from learned links (`experiments/emergent/s05_learned_plan/`)

**State: done, reported on 12 report seeds (GPU).** The predictions below were written before any run on validation or
report seeds.

L67 plans a way over a map it has explored: a wave is stepped from the goal, place by place, by a chain of stages wired
for that, and leaves at each place the move that leads back. This is experiment 4 of `docs/design/emergent_circuits.md`:
does the same plan come from links that were learned, with nothing that says when to pass on to the next place?

## What is new against S03, and what stays given

S03 (`s03_recruited_tokens.md`) has things and facts written on assemblies recruited from pools. Here the things are places,
the facts are moves between them, and what is new is what is done with them.

| Given | Not given |
|---|---|
| The areas of S03, their pools and their inhibition | Which cells are a place, which cells are a link |
| The tour, shown from outside as in L67.1: what is seen at each place and the move that led there | The links between places, both ways |
| The goal, named by the object seen there | How many steps the wave takes, and when it passes on |
| A mode, `replay`, on for a fixed time: three signals broadcast to whole areas (drive, less shared inhibition, stronger learned synapses) | The direction at each place |
| A refractory state, by an inhibition that grows on the cells that fire (S01's rule) | Which link belongs to which place in the wave |
| The pace of the walk: the protocol asks at each place and carries out the move | |
| Four groups of cells for the four moves, taught with the map | |

**Mechanism.** The goal's assembly is lit and the mode turned on. Activity passes from a place to its links and on to the
places they lead to. A place that lights is bound, by a fast synapse, to the link that was firing just before it did
(post before pre, as in Ponulak and Hopfield 2013). At the walk, the place lights the link so marked, and the link names the
move that undoes it.

## Predictions

Written before the runs. "Wired" is L67 step 1 on the same seeds (0.96 near, 0.84 far, 15.4 s a plan).

1. **The wave.** Every place lights once in a wave, after a time that grows with its distance from the goal. The time per
   step is that of two synapses and an ignition, some tens of ms, so a plan takes under 1 s.
2. **The direction.** At most places the marked move lies on a shortest path.
3. **The walk.** Near goals are reached about as often as wired; far ones less often, since one wrong mark anywhere on
   the way is enough.
4. **How it fails.** Where the wired wave cannot: a place reached the long way round the ring because the short way was late; two
   marks where two ways are equal; a wave that dies before the far side. Errors should fall mostly at the junction, which holds three
   links, and at the place facing the goal.

**Controls.** No wave (the mode never on); the wave with nothing written; the wired L67.1 on the same seeds.

**What would count against it.** Places lit in an order that does not follow the distance; or a walk that does as well
with no wave.

## Results

Report seeds 100 to 111, two near and two far goals a seed, 7,920 neurons (four areas of 1,076 cells). `2_walk`:

| Condition | Near | Far | Far, shortest path |
|---|---|---|---|
| Wave | 0.96 ± 0.04 | 0.50 ± 0.09 | 0.42 ± 0.08 |
| No wave | 0.29 ± 0.10 | 0.12 ± 0.09 | 0.04 ± 0.04 |
| No mark | 0.25 ± 0.10 | 0.21 ± 0.10 | 0.08 ± 0.06 |
| Wave, no gain on the learned synapses | 0.29 ± 0.10 | 0.12 ± 0.09 | 0.04 ± 0.04 |
| Wired, L67.1, same seeds | 0.88 ± 0.07 | 0.88 ± 0.07 | 0.88 ± 0.07 |

Seed by seed, far goals: +0.38 ± 0.09 against no wave, +0.29 ± 0.13 against no mark (a little over two standard errors),
-0.38 ± 0.11 against wired. Near goals: +0.08 ± 0.08 against wired, not told apart.

`1_wave`, same seeds: the network is put at each place after a wave; share of the moves read that lie on a shortest path, by
distance from the goal, and when the place lights (first of its two assemblies, 48 waves read on the spikes, bins of 10 ms):

| Steps from the goal | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Right, wave (0.82 ± 0.02 over all) | 0.99 ± 0.01 | 0.83 ± 0.03 | 0.69 ± 0.04 | 0.71 ± 0.06 | |
| Right, no wave (0.55 ± 0.02) | 0.47 ± 0.03 | 0.50 ± 0.04 | 0.47 ± 0.04 | 0.78 ± 0.04 | |
| Lit at (ms) | 20 ± 0 | 70 ± 4 | 97 ± 4 | 93 ± 3 | 84 ± 4 |

At four steps two moves are often both right, so 0.78 is what no wave gives: the marks there carry no measured information.

Before the report, same circuit: tuning seeds 0 to 11, wave 1.00 and 0.58 ± 0.10 (no wave 0.50 and 0.29; wired 0.96
and 0.79); validation seeds 12 to 19, wave 1.00 and 0.69 ± 0.09 (no wave 0.69 and 0.25; wired 0.81 and 0.81).

On Brian2, wave only, seeds 100 to 107: near 0.88 ± 0.08, far 0.31 ± 0.13, against 0.94 ± 0.06 and 0.44 ± 0.11 on the GPU for the same
seeds (seed by seed -0.06 ± 0.06 and -0.12 ± 0.08). Not told apart, but 8 seeds would not show a small loss, and both differences go
the same way; the controls were not run there.

**Against the predictions.**

1. The wave: half right. It takes about 0.1 s where the wired one takes 15.5 ± 0.6 s, and reaches 8.7 of the 9 places. The
   time grows with the distance to three steps only. Beyond, places light together or out of order: every place in the
   order of its distance in 4 waves of 48. This is the item listed above as counting against it.
2. The direction: yes to three steps, not at four.
3. The walk: as predicted, near goals as often as wired, far ones less.
4. How it fails: by wandering. Of 12 far walks missed, 11 use up the 8 moves and one stops with no move named. The wired
   walk was not seen to do so (0.00 lost). That the errors gather at the junction was not measured.

**What it says.** Learned links are enough for a plan of two steps or so, with no stage wired. Its
reach is two to three steps, where the order of arrival ends. Why it ends there is not known: that the wave speeds up was the
first explanation, and slowing it does not lengthen the reach (last section but one).

**Sizes and values.** 1,076 cells an area, and the other values, come from a random search of 64 settings around 1,200 cells on
tuning seeds; 800 to 1,260 cells gave far 0.42 to 0.58. New random connections alone move the marks right by 0.07.

Each of the 27 values the circuit reads, moved by ±20 %, one at a time, tuning seeds 0 to 11; the measure is near + far (1.58 as written), its
difference taken seed by seed. Of 54 moves, 3 lose over two standard errors (about one would by chance), all downward: the hold of a place's
assembly by itself (HOLD, -0.79 ± 0.14), the learned synapses from a place to its links (FROM, -0.29 ± 0.10), the cells of an area
(CELLS, -0.25 ± 0.10). None gains. The gain on the learned synapses, the fatigue and the marks stand it. A loss under about 0.2 would not be seen.
Rows: `results/s05_2_walk_sensitivity_gpu.txt`.

## What was tried and not kept

- For the order: more fatigue or inhibition (the wave dies); a rhythm made by the network (a first 4 settings; the
  full search is below).
- Race (`3_race`, `lib/emergent/raced_plan`): one wave a move, and the first link lit among those that arrive where the
  network stands names the move. In 20 recorded waves the neighbour nearer the goal lights first at 0.95 of places, so the
  order is there; reading it in the circuit is what was hard. On 12 tuning seeds, walks reached (near, far):

  | Reading | Near | Far |
  |---|---|---|
  | The place it comes from heard as well (a lead of ~25 ms between places is ~4 ms between links) | 0.75 ± 0.08 | 0.33 ± 0.07 |
  | The held place heard through a slow, NMDA-like input (24 random settings; the best near, the best far) | 0.75, 0.54 | 0.46, 0.54 |
  | A learned inhibition brings the links to one rate, eta 0.2, capped at 4 mV | 0.62 ± 0.12 | 0.54 ± 0.13 |
  | The same, up to 25 mV, eta 1 | 0.00 | 0.00 |
  | The same, held still while the goal is shown, free in the wave (6 settings; the best) | 0.42 ± 0.10 | 0.12 ± 0.07 |
  | The same, eta 0.1 and 5 s more to settle (the values kept) | 0.92 ± 0.06 | 0.42 ± 0.10 |
  | The same with the held place heard less (HEARD 10) | 0.96 ± 0.04 | 0.38 ± 0.09 |
  | The same, eta 0.03 and 12 s to settle | 0.88 ± 0.07 | 0.29 ± 0.11 |

  Two causes were found. The links a place holds are learned with unequal strengths, and the stronger one fired with no wave (about 200
  spikes in 20 ms against 17 for its rival) and won whatever the wave did. An inhibition that evens them must not
  move during the wave: a fast one cancelled the first link lit, the one from the goal (no right move at one step out of 71). Slow
  enough, every move at one step is right (32 of 32), but 0.33 of 60 at three steps, and the walks do as well as the
  marks, not better. The rule set before the last runs was to keep the race only if it beat the marks: it is stopped here.
  It was not run without a wave, and its values were chosen on the seeds it is scored on.

## A slowed wave (written on 2026-12-25, before any of its runs)

**Prediction.** If the wave's own speeding up is what ends the order of arrival, then a wave that is slowed, or cut into cycles,
keeps that order beyond three steps, the marks at four and five steps become informative, and far goals rise.

**Against it.** The order holds further and far goals do not rise; or no setting keeps a slowed wave alive.

**Two ways.** (a) A rhythm made by the network: activity in the areas sets off an inhibition of all of them, and slow synapses
carry what was lit over the silence. (b) No rhythm: slow synapses between places and links, a weaker gain on the fast ones.

**Scoring, tuning seeds only.** First the order: over neighbouring places of which one is a step further, the further one at three steps or more, the share where
the nearer lights first (a place not lit counts as a miss); the share of waves in the order of their distance throughout; the marks right at 3, 4 and 5 steps.
At most three settings of each way, chosen on these, go to the walks.

**Bar.** On tuning seeds 0 to 11, far goals above 0.58 (the marks as reported), by two standard errors of the difference seed by
seed; then, on seeds 12 to 19, a difference that is again positive by one standard error at least. A setting that passes is reported once on
the 12 report seeds. If none passes, that is the result.

### What came out (tuning seeds)

- **(b), 90 settings on seeds 0 to 3.** The wave stays alive (8.5 places of 9 or more) in 32. Among them the time to the third step runs from under 95 to over 160 ms and
  says nothing of the order: over neighbours at three steps or more, 0.51, 0.54, 0.52 and 0.51 in the order in bins of that time (correlation -0.07); 0.54 ± 0.05
  for the circuit as reported. **The wave's speed is not what ends its order: the explanation the prediction rested on is not supported.** One setting stands out, 0.73 ± 0.05, the best of 90.
- **Where the order goes wrong** (circuit as reported, 8 seeds, 32 waves). At four steps, 10 places of 39 light with no link that leads to them lit
  before; at five, 6 of 7. Not shared cells (0 to 2 % of a place's cells belong to places lit before it), and not
  ignition by the mode alone (no goal lit: no place in 24 waves).
- **Learned synapses outside the map.** 27 % of those between the areas join cells that are not the two ends of a link or of a place (most have an
  end in no assembly). Erased between the tour and the first wave, the wave dies early; as many erased at random do the
  same harm (order 0.28 ± 0.09 against 0.38 ± 0.06 for those between two wrong assemblies, 0.04 against 0.00 for the others). So they are not shown to be the cause,
  and the wave does lose from a few synapses less (4 % of them in the first case). What lights the far places early is not known.
- **(a), 100 settings on seeds 0 to 3** (52 drawn, 48 around the best; the ranges first planned put the wave out in all 5 settings run, so they were widened
  towards a weaker rhythm). The wave stays alive in 21, with a mean order of 0.54, as without a rhythm; 0.67 ± 0.04 at best.
- **Walks**, the three best of each way on seeds 0 to 11, against the circuit as reported on the same seeds (near 1.00, far 0.58):

  | Setting (order at three steps or more, seeds 0 to 3) | Near | Far | Far, difference seed by seed |
  |---|---|---|---|
  | Slow, 1st (0.73) | 0.96 | 0.42 ± 0.10 | -0.17 ± 0.13 |
  | Slow, 2nd (0.64) | 1.00 | 0.71 ± 0.11 | +0.12 ± 0.09 |
  | Slow, 3rd (0.59) | 0.92 | 0.58 ± 0.10 | 0.00 ± 0.12 |
  | Rhythm, 1st (0.67) | 0.96 | 0.58 ± 0.12 | 0.00 ± 0.15 |
  | Rhythm, 2nd (0.60) | 0.96 | 0.54 ± 0.13 | -0.04 ± 0.11 |
  | Rhythm, 3rd (0.60) | 1.00 | 0.58 ± 0.08 | 0.00 ± 0.11 |

**None passes the bar** (two standard errors), so nothing was run on seeds 12 to 19 nor on report seeds. The setting with the best order has the worst
walks: the order gained was the luck of the best of 90. A reach of two to three steps stands as the result, and the prediction was not confirmed.
The circuits with slow synapses and a rhythm are not kept as experiments.

## Owed

- Where on the map the errors fall.
- The gain in the wave is often read as acetylcholine's (Hasselmo). That is cited from memory, to be read before a claim rests on it.
