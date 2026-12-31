# Experiment S17: situations found again with one sense left out (`experiments/emergent/s17_one_sense_less/`)

**State (2026-12-31): designed, no life run.** The bars, the forecast and the stop rule below are written before any life.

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

*Three things to keep in mind:* the count of senses is given (a pool for each: it is wiring, about 3 times the neurons); one sense left out joins siblings that differ by one useless sense, not by two; and the full pattern keeps only a sixth of the say, so that a situation whose act differs from all its neighbours' could be outvoted: the dead end (at the store empty-handed) is where to look.

### The sketch it comes from (`sketch.py`, the coordinator's; numbers and not spikes, 16 lives a line, 96 needs)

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

## The runs, the bars, the forecast

`shared`, two useless senses, 96 needs, seeds 0 to 3 first, then 4 to 7 if the stop rule lets; against S13's kept lives cut at need 96 (`bars.py`; a life of 96 is the first half of the same life of 192, act for act). Then `shared unpaid`, 2 lives of 48 needs.

| Measure | S13's 8 lives, at need 96 | Of them, seeds 0 to 3 | Bar, 8 lives |
|---|---|---|---|
| 1. The order at the end | 1 of 8 | 0 of 4 | 5 or more |
| 2. The last 24 needs, in four acts | 9.2 ± 1.4 | 10.0 ± 1.5 | 16 or more |
| 3. Situations held, needs 48 to 95, in all | 23 | 11 | 8 or fewer |
| 4. Acts; needs met | 2,007 ± 72; 88.4 ± 1.1 | 1,908 ± 115; 90.0 ± 1.1 | 2,150 or fewer; 86 or more |
| 5. No reward: wants and worths written | | | none |

*Forecast:* the bars are met, with some 15 % more choices at the dead end (742 ± 56 as written), where the pools that miss the hand or the store learn another act.
*A measure without a bar:* the first want of a visit to a full pattern never paid yet, the share right: 0.16 ± 0.01 in the first half and 0.39 ± 0.02 in the second as written (under chance at first: a pattern stays unpaid because its choices were wrong). If the siblings teach each other it rises.

**Stop rule, after seeds 0 to 3:** no life with the order at need 96, or 6 situations held or more, or under 80 needs met on average: refuted, and the law is written. After 8 lives, fewer than three of bars 1 to 4: the same.
