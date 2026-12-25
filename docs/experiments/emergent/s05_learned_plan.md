# Experiment S05: a plan from learned links (`experiments/emergent/s05_learned_plan/`)

**State: in progress. This section was written before any run on validation or report seeds.** Values were being
chosen on tuning seeds 0 to 2 when it was written.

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

## State on 2026-12-24: first runs on tuning seeds, not a report (unfinished, nothing to cite)

- Marks (`2_walk`), 12 tuning seeds, 800 cells: near 0.92 ± 0.06, far 0.42 ± 0.10; no wave 0.33 ± 0.11 and 0.38 ± 0.11; no mark
  0.46 ± 0.11 and 0.38 ± 0.11. With 1076 or 1260 cells and other readings (7 settings): near 0.92 to 1.00, far 0.42 to 0.58.
  Far goals are not shown to be better than without a wave: from the third step on, generations come within about 20 ms.
- Tried for the order: 64 settings around 1200 cells (marks right 0.87 at best; new random connections alone move
  that to 0.80), more fatigue or inhibition (the wave dies), a rhythm made by the network (4 settings of 80 run, 0.42 at
  best, then stopped: not a fair try; its lines are in `results/scratch/beat.net`, not kept by git).
- `scaled by` first acted on the `_binds_` synapses only, so runs with HUSH=0 before 20:00 did not silence the marks. Corrected.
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
- Owed: controls with the values as written, wired L67.1 on the same seeds, seeds 12 to 19, the report, the full tests, the catalogue.
