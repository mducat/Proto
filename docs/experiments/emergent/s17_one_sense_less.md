# Experiment S17: situations found again with one sense left out (`experiments/emergent/s17_one_sense_less/`)

**State (2026-12-31): checked on spikes, its first 4 lives running, none read.** The bars, the forecast and the stop rule below are written before any life.

In [S13](s13_steady_signal.md)'s world with two useless senses, a situation is a full pattern of the senses: the same place with the other side lit is another situation, with wants and a worth of its own, learned from nothing.
So each thing is learned six times, and between two siblings (the same place, another side) a useless act can be paid: the sibling learned first is worth more, and going there is a true rise. That is what holds the useless acts, by the pay of the next act ([S13](s13_steady_signal.md)) or, that one gone, by their own ([S16](s16_ended_marks.md): the marks ended, as many situations held).

## The question

If what is learned in a situation is shared with its siblings, do the useless acts lose their pay, and is the order learned? And can that be had without telling the network which senses matter?

## The design

- **Beside the units of the full pattern, one pool of units for each sense, which never hears that sense** and finds its situations by itself, by S08's own mechanism (a unit recruited at a first sight, bound to the pattern by vetoes). Five senses here (at the thing, at the store, the thing in hand, which thing, which side): five pools, of 26, 26, 20, 14 and 20 units (the patterns each can meet, and two).
- **The wants and the worth read all six,** each with a sixth of every weight, step, cost and ceiling of S13's: six units nothing has taught weigh what one weighed.
- **Nothing says which sense is useless.** In the pools that miss the side or the thing, siblings are one unit. In a pool that misses a sense that matters, two situations that ask for two acts are one unit, which learns both: a tie there, that the other pools break.
- *What closes the signal looks at every pool:* a first sight in any of them, a change in any of them (so until the last has changed), rest, the start of a need.
- `SHARE` ("shared" in a condition's name) puts it in. Without it the circuit is S13's to the bit (5ae86517bd9d on the plain world, 0d1651721805 with two useless senses; `as S08` cad0ff84efc2 likewise).

*Three things to keep in mind:* the count of senses is given (a pool for each: it is wiring, 89,100 neurons for 28,740); one sense left out joins siblings that differ by one useless sense, not by two; and the full pattern keeps only a sixth of the say, so that a situation whose act differs from all its neighbours' could be outvoted: the dead end (at the store empty-handed) is where to look.

### The sketch it comes from (`sketch.py`: the wants and worths as numbers with S13's rule, no spikes; 16 lives a line, 96 needs)

| | As written | Shared |
|---|---|---|
| Order at the end | 6 of 16 | 15 of 16 |
| Six needs in a row from need | 75 ± 2 | 46 ± 1 |
| Last 24 needs in four acts | 14.7 ± 0.7 | 22.4 ± 0.5 |
| Situations held, a life | 1.7 | 0.1 |
| Acts | 1,046 | 987 |

The sketch is too kind: as written, the spiking lives do worse than it on every line (below). In it, units that hear one sense each fail, and units that hear two are fragile to its values.

## The checks on spikes, before any life (`checks.py`)

They set the working point; no value changes once a life is read.

1. Six fresh units drive the wants as S13's one does, and a choice takes the same time, also at a first visit (the full pattern's unit silent, the pools answering) and at the dead end.
2. The staircase of the errand, given through the pools (1.5, 3, 4.5, 6), pays each step about 70, 32 and 16 Hz, and nothing going back.
3. A redraw between two siblings of equal worth pays nothing. *If it does and no simple closure ends it, the experiment stops here.*
4. In each pool, each pattern it can tell apart gets one unit.

### Read (2026-12-31; lives of 400 s, nothing learned, two useless senses, GPU: shared on seeds 0 and 1, as written on seed 0; `results/s17_1_checks*`)

- *Check 1:* from a choice's opening to its want, 265 ms (middle half 250 to 280, 232 choices) shared and 265 (250 to 280, 227) as written; with the full pattern's unit silent, 278 (12 choices) and 265 (13). A choice repeats the want before in 0.61 ± 0.03 and 0.66 ± 0.03: six units with a sixth of the say each weigh as one, as far as this shows. On seed 1, 265 ms, 280 with the unit silent, and 0.50 ± 0.04.
- *Check 4:* 32 patterns met, on 32 units of the full pool and on 22, 22, 18, 12 and 18 of the others; none with a second unit in a pool. On seed 1 one unit of the pool that misses the thing answers for two situations (at the store empty-handed, one side and the other), each of which has a unit of its own too; most likely it was recruited while the side was being redrawn, both sides lit (not traced). The other doubles there were each seen once, at the edge of a change. So one unit in some 210 is not what it should be.
- *Checks 2 and 3,* the worths given (sums over the units of a pattern: 1.5 mV nowhere and at the store empty-handed, 3 at the thing, 4.5 with it in hand, 6 at the store with it). `better`, Hz over 300 ms, the error over changes; patterns already met; changes with a pattern that another unit answered in the second play are left out (2 of 88, 28 of 115, 21 of 96):

| | Shared, seed 0 | Shared, seed 1 | As written, seed 0 |
|---|---|---|---|
| Up, 1.5 to 3 | 70.5 ± 3.9 (7) | 69.6 ± 3.6 (9) | 70.8 ± 3.3 (8) |
| Up, 3 to 4.5 | none seen | 38.1 ± 12.4 (2) | 49.4 ± 14.5 (2) |
| Up, 4.5 to 6 | 3.8 ± 1.5 (2) | 14.5 ± 2.7 (3) | 24.3 ± 4.6 (2) |
| Down | 0.0 ± 0.0 (7) | 0.3 ± 0.2 (10) | 0.0 ± 0.0 (5) |
| Between siblings worth 1.5 | **9.3 ± 1.8 (9)** | **9.8 ± 1.4 (3)** | 5.2 ± 1.7 (10) |
| worth 3 | 2.4 ± 0.6 (11) | 2.6 ± 0.7 (11) | 5.9 ± 1.7 (8) |
| worth 4.5 | 0.6 ± 0.2 (4) | 0.2 (1) | 3.0 ± 0.7 (3) |
| worth 6 | 0.0 ± 0.0 (5) | 0.0 ± 0.0 (5) | 0.4 ± 0.4 (11) |
| A pattern's first sight | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |

  The first step and the falls are S13's. Between equal siblings the pay is small and no larger than as written, but for the lowest worth, 1.5 mV, at the store empty-handed: some 9 Hz, with `worse` at 3 to 7. As written pays 5 there. That worth sits just over the signal's floor (1.0 to 1.5 mV), where a tremor of the worth is a large ratio.
  **The last step up looked weak:** 4 and 15 Hz, on 5 changes, for 16 to 24 as written. So it was measured apart.

*The steps on a small circuit* (Brian2; S13's signal alone, its floor and closures included, the worth of each level given, held by one register or split over six; `better`, Hz over 300 ms, the error over changes):

| | One register, as written | Six, together | Six, one 45 to 50 ms before the others |
|---|---|---|---|
| Up 1.5 to 3 (7 changes) | 72.8 ± 3.0 | 72.6 ± 2.6 | 68.3 ± 3.0 |
| Up 3 to 4.5 (7) | 31.1 ± 2.2 | 26.9 ± 2.4 | **21.2 ± 2.6** |
| Up 4.5 to 6 (14) | 11.4 ± 1.0 | 10.2 ± 1.1 | 9.4 ± 0.9 |
| Siblings worth 4.5 (7) | 0.2 ± 0.1 | 0.4 ± 0.2 | 0.4 ± 0.2 |
| Siblings worth 6 (14) | 0.0 | 0.0 | 0.0 |

  The last step loses a fifth at the most (2.0 ± 1.4 Hz, not shown), under a spread wider than the lives' average; one change of it alone goes from 4 to 20 Hz with a single register. The five changes above, 10.2 Hz on average, are that scatter and not a fault of the pools.
  **A known cost, written before the lives: the middle step, from the thing to the thing in hand, is paid a third less** (9.9 ± 3.4 Hz less). In the sketch, steps paid a third less keep the order (14 or 15 lives of 16) and 0.1 situation held a life, and lower the last needs in four acts from 22 to 18 of 24, still over the bar.
  *Its limit:* one spread only was measured. Two were meant, and came out as one run, an input's change being applied on a coarse grid.

## The runs, the bars, the forecast

`shared`, two useless senses, 96 needs, seeds 0 to 3 first, then 4 to 7 if the stop rule lets; against S13's kept lives cut at need 96 (`bars.py`; a life of 96 is the first half of the same life of 192, act for act). Then `shared unpaid`, 2 lives of 48 needs.

| Measure | S13's 8 lives, at need 96 | Of them, seeds 0 to 3 | Bar, 8 lives |
|---|---|---|---|
| 1. The order at the end | 1 of 8 | 0 of 4 | 5 or more |
| 2. The last 24 needs, in four acts | 9.2 ± 1.4 | 10.0 ± 1.5 | 16 or more |
| 3. Situations held, needs 48 to 95, in all | 23 | 11 | 8 or fewer |
| 4. Acts; needs met | 2,007 ± 72; 88.4 ± 1.1 | 1,908 ± 115; 90.0 ± 1.1 | 2,150 or fewer; 86 or more |
| 5. No reward: wants and worths written, in the full pattern's units and in every pool | | | none |

*Forecast:* the bars are met, with some 15 % more choices at the dead end (742 ± 56 as written), where the pools that miss the hand or the store learn another act.

**What says that the siblings teach each other** (no bar; `bars.py`): the first choice of a visit, right or not, by the number of visits that full pattern has had before, its own experience. A visit is a run of choices in one need and one pattern.

| The pattern's own visits | As written, 8 lives | Seeds 0 to 3 | Foretold, shared |
|---|---|---|---|
| 1 | 0.14 ± 0.02 (204 visits) | 0.14 ± 0.05 | |
| 2 to 5 | 0.30 ± 0.02 (770) | 0.26 ± 0.01 | 0.40 or more |
| 6 to 10 | 0.46 ± 0.02 (948) | 0.47 ± 0.03 | 0.57 or more |
| 11 to 20 | 0.74 ± 0.02 (1,470) | 0.77 ± 0.02 | 0.85 or more |
| 21 on | 0.98 ± 0.01 (327) | 0.96 ± 0.03 | |
| At the dead end, whatever the visits | 0.04 to 0.10 (1,224) | | no rise |

If the bars are met and this curve does not rise, the gain does not come from what siblings teach each other. (It starts under chance because a choice tends to repeat the one before, S07's habit: at a first visit the want before comes again in 0.56 ± 0.04.)
The same for patterns that nothing has paid yet, off the dead end: 0.24 ± 0.01 right in the first half of the life, 0.54 ± 0.02 in the second; at the dead end 0.04 ± 0.00 and 0.08 ± 0.02.

**Stop rule, after seeds 0 to 3:** no life with the order at need 96, or 6 situations held or more, or under 80 needs met on average: refuted, and the law is written. After 8 lives, fewer than three of bars 1 to 4: the same.
