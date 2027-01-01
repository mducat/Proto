# Experiment S17: situations found again with one sense left out (`experiments/emergent/s17_one_sense_less/`)

**State (2026-12-31): refuted by its own stop rule on its first 4 lives (tuning seeds 0 to 3, 96 needs, GPU), with its aim reached: the order in 4 lives of 4 (0 of 4 without sharing), at the price of 75.2 ± 3.3 needs met of 96 (90.0 ± 1.1).** What it cannot say is no. Step 2 gave the units that know better room to say it: the fixed step alone is what is kept of it (below). The bars, the forecast and the stop rule below were written before any life.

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

## The first four lives, read (2026-12-31; `shared` f96c93e054e6, seeds 0 to 3; `results/s17_1_shared_{a,b}_gpu.*`, `bars.py`, `dead_end.py`, `kinds.py`)

**Refuted, by two of the three clauses of the stop rule.** No more life of `shared` is run.

| Seeds 0 to 3, 96 needs | As written (S13) | Shared | By life | The rule stops at |
|---|---|---|---|---|
| The order at need 96 | 0 of 4 | **4 of 4** | from need 64, 63, 71, 79 | none |
| Situations held, needs 48 to 95, in all | 11 | **9** | 2, 0, 2, 5 | 6 or more |
| Needs met, of 96 | 90.0 ± 1.1 | **75.2 ± 3.3** | 80, 80, 75, 66 | under 80 |
| The last 24 needs, in four acts | 10.0 ± 1.5 | 22.5 ± 1.5 | 24, 24, 24, 18 | |
| Acts | 1,908 ± 115 | 2,312 ± 187 | | |
| Choices at the dead end | 677 ± 83 | 1,354 ± 78 | | |

**What it was built for, it does.** The first choice of a visit off the dead end is right 0.57, 0.64 and 0.88 of the time at visits 2 to 5, 6 to 10 and 11 to 20 of a pattern (0.30, 0.46, 0.74 as written, 8 lives; foretold 0.40, 0.57, 0.85 at least), then always. *A useless act that the body feels no longer holds a situation:* 0 of the 9, where it holds 10 of the 11 as written.
**What it costs is one act in one place.** All 9 are held on an act with nothing felt: `use` at the dead end (6), `take` nowhere (3). `use` at the dead end is tried 157 times a pattern (334 at the most) for 35 as written. Of the 83 needs lost, 75 were spent mostly at the dead end; the choices there doubled, where I had foretold some 15 % more.
**The last two lives say what the first two did,** and more of it: the pool that misses the hand wants `use` there by 0.7 mV more than `go`, the five other units are at 0.00 by need 40. They fail longer: a need lost at need 62 and at 66, where the first two lose none after 53.

**Where it helps, where it harms** (`kinds.py`; read after the rule was applied). What is paid first is the last act, so lessons travel from the places near the reward to their neighbours further off. Two places have no neighbour, one sense apart and nearer to the reward, that asks for another act: they only gain. The four others have one, and are taught its act by the pool that misses the sense between the two:

| The place, the act that serves | The neighbour, the sense between, its act | Wrong choices a life: as written | Shared | Of them the neighbour's act: as written | Shared |
|---|---|---|---|---|---|
| At the store, laden: use | none | 80 ± 10 | 5 ± 1 | | |
| At the thing, laden: back | none | 170 ± 18 | 16 ± 2 | | |
| Nowhere, laden: back | at the store, laden; the store; `use` | 2 ± 1 | 24 ± 8 | 0.08 ± 0.08 | **0.99 ± 0.01** |
| At the thing: take | at the thing, laden; the hand; `back` | 101 ± 3 | 71 ± 4 | 0.10 ± 0.01 | **0.35 ± 0.02** |
| The dead end: go | at the store, laden; the hand; `use` | 639 ± 82 | 1,320 ± 81 | 0.33 ± 0.00 | **0.71 ± 0.01** |
| Nowhere: go | at the thing; the thing's place; `take` | 537 ± 71 | 548 ± 144 | 0.51 ± 0.04 | **0.68 ± 0.04** |

Four of four go the way the missing sense says (4 lives each, seeds 0 to 3), and each time one pool alone wants that act: +0.3 to +0.9 mV over the right one at the thing, +0.2 to +0.6 nowhere from need 48 on. It costs little where the right act is paid soon after, and most at the dead end, whose way out is hardly paid in these lives: 7 exits of 124, all after need 32, and only through the take that follows.

**How it ends: the exception is not learned, the body stops coming** (`dead_end.py`). Pay goes back from the reward one act at a time, and reaches an act first through the act after it ([S13](s13_steady_signal.md)). Sharing makes it go back faster. Of the right acts made at each place, the share that is paid, themselves or through the next, shared and as written:

| Needs | 0 to 15 | 16 to 31 | 32 to 47 | 48 to 63 | 64 to 79 | 80 to 95 |
|---|---|---|---|---|---|---|
| At the store, laden: use | 1; 1 | 1; 1 | 1; 1 | 1; 1 | 1; 1 | 1; 1 |
| At the thing, laden: back | 0.83 ± 0.03; 0.40 ± 0.03 | 1; 0.80 ± 0.03 | 1; 0.97 ± 0.02 | 1; 0.93 ± 0.02 | 1; 0.86 ± 0.02 | 1; 0.84 ± 0.04 |
| At the thing: take | 0.19 ± 0.03; 0.12 ± 0.02 | 0.93 ± 0.04; 0.42 ± 0.05 | 1; 0.79 ± 0.05 | 0.97 ± 0.02; 0.78 ± 0.06 | 0.95 ± 0.03; 0.87 ± 0.02 | 0.75 ± 0.10; 0.91 ± 0.04 |
| Nowhere: go | 0; 0 | 0; 0 | 0.10 ± 0.06; 0 | 0.45 ± 0.12; 0.14 ± 0.03 | 0.93 ± 0.03; 0.48 ± 0.05 | 1; 0.75 ± 0.07 |
| The dead end: go | 0; 0 | 0; 0 | 0.03 ± 0.03; 0 | 0.50 ± 0.50; 0.12 ± 0.04 | 1 (one life); 0.38 ± 0.09 | none; 0.57 ± 0.17 |

The way out of the dead end is one act before the take, as the way from nowhere is, and is paid no sooner. Until then a visit there costs more as the rule is learned:

| Needs | Visits a life: as written, 8 lives | Shared, 4 lives | Of them from the thing | Choices a visit | Left before the need is lost |
|---|---|---|---|---|---|
| 0 to 15 | 14.2 | 17.8 | 6.5 ± 0.6; 11.0 ± 1.5 | 16.4 ± 1.1; 23.4 ± 1.7 | 0.95; 0.77 |
| 16 to 31 | 7.6 | 19.0 | 1.4 ± 0.5; 12.2 ± 1.3 | 21.3 ± 2.2; 25.3 ± 1.8 | 0.89; 0.63 |
| 32 to 47 | 7.5 | 8.5 | 0.8 ± 0.2; 1.8 ± 0.9 | 23.0 ± 1.9; 41.3 ± 2.5 | 0.88; 0.41 |
| 48 to 63 | 6.2 | 2.5 | 0.2 ± 0.2; 0.0 | 20.8 ± 2.5; 43.5 ± 12.5 | 0.86; 0.30 |
| 64 to 79 | 2.9 | 1.5 | 0.0; 0.0 | 16.4 ± 2.3; 20.5 (one life) | 1.00; 0.67 |
| 80 to 95 | 1.6 | 0.0 | 0.0; none | 7.6 ± 2.6; none | 0.92; none |

What ends the cost is that the visits stop, first from the thing, once `take` is learned there, then from nowhere, once `go` is. The dead end itself is not learned: over any 16 needs of any life, the first choice of a visit there is right in 0.14 of the visits at the most.
And one confusion leads the body into the other: `back` at the thing, which the pool that misses the hand teaches there, sends it to the dead end some nine times as often in needs 16 to 31, where the same pool wants `use`.

**The law.** *Sharing by what situations have in common teaches the rule and its exception at once, and a unit that knows the exception cannot say it while it can only withdraw what it had.* The price is paid before the order: 82 of the 83 lost needs come before need 66, 1 at need 66, none after.
*Limits:* 4 lives, tuning seeds, GPU only; `shared unpaid` was not run, so bar 5 is not read.

## Step 2: room to say no

**State (2026-12-31): written, its step measured on spikes; the step alone is read on 8 lives (bar 5 missed: the order in 4 lives of 8, 3 at most foretold), `shared fee` on 4 (not stopped by its rule, but both lines of the comparison with the step alone fail, so the step alone is kept).** Written after the first 2 lives of `shared` were read (what follows says where their cost comes from) and before its lives 3 and 4: the stop rule above stands as it is, on the four.

### Where the cost of sharing comes from (`dead_end.py`; the first 2 lives)

The siblings teach each other, and one pool teaches the wrong thing. At the store empty-handed the pool that misses the hand takes the place for the store with the thing, and wants what is paid there: `use`, 0.6 to 0.8 mV over `go`, the way out.
The five other units know better and can't say so: a want's synapses are excitatory and stop at nothing, so all a unit can do against a want is to withdraw what it had at the start, a sixth of 2 mV, and by need 32 their `use` is worn to 0.01 or less.

What each unit wants there, `use` less `go`, in mV (in brackets its `use`), over the patterns met there in the 8 needs before:

| After need | Full pattern | No thing's place | No store | **No hand** | No which thing | No side |
|---|---|---|---|---|---|---|
| 8 | −0.09 (0.19) | −0.09 (0.19) | −0.08 (0.19) | **+0.61 (0.89)** | −0.11 (0.03) | −0.11 (0.14) |
| 24 | −0.17 (0.04) | −0.17 (0.04) | −0.11 (0.02) | **+0.73 (0.93)** | 0.00 (0.00) | −0.10 (0.00) |
| 48 | −0.17 (0.00) | −0.17 (0.00) | −0.06 (0.00) | **+0.72 (0.88)** | −0.04 (0.00) | −0.05 (0.00) |

| Needs | At the dead end, choices a need: as written, 8 lives | Shared, 2 lives | `use` among them | Needs lost, of the period |
|---|---|---|---|---|
| 0 to 7 | 13.0 ± 1.8 | 24.1 ± 0.4 | 0.30; 0.58 | 1.8 ± 0.3; 2.0 ± 1.0 |
| 8 to 15 | 16.2 ± 1.3 | 25.8 ± 3.8 | 0.31; 0.54 | 1.0 ± 0.2; 3.0 ± 1.0 |
| 16 to 31 | 9.9 ± 1.3 | 29.3 ± 0.0 | 0.32; 0.64 | 1.6 ± 0.4; 6.5 ± 0.5 |
| 32 to 47 | 10.6 ± 1.6 | 20.0 ± 6.2 | 0.31; 0.84 | 1.2 ± 0.4; 4.0 ± 0.0 |
| 48 to 63 | 7.7 ± 0.7 | 2.2 ± 1.2 | 0.33; 0.88 | 1.2 ± 0.4; 0.5 ± 0.5 |
| 64 to 95 | 1.8 ± 0.2 | 0.0 | 0.28; none | 0.8 ± 0.4; 0.0 |

So `use` is tried there 137 times a pattern where 39 as written, and the needs lost are lost there. *(Corrected on the four lives: I had written that this lasts until `go` is paid from that place. It is not paid there; the body stops coming: "How it ends", above.)*

**As a law:** what a pool learns where its sense does not matter it also says where it does; the units that know better can take back at most what a want weighs at first, while the pool can add up to a sixth of 8 mV. *Siblings teach each other the rule; the exception needs room of its own.*

### The change

**S11.3's fixed step, its lines and its dose, on the full pattern's unit alone** ([S11](s11_ready_to_choose.md); S14's agent carries a form of it). Each full pattern's unit has second synapses onto the wants, alike at first (2 mV), which nothing pays; the end of an act with nothing felt takes a step from the want that was tried.
Two mV, because one pool can add 8 / 6 = 1.33 to a want. So **what pay teaches is shared by six, and what brought nothing is kept to the one situation where it brought nothing.**
`FEE_ON` ("fee" in a condition's name) puts it in: 90,810 neurons shared (6ad28f0a9491), 30,450 without the pools (b353f9c20cf9). Without the word the circuits are the ones above to the bit (f96c93e054e6, 0d1651721805, cad0ff84efc2).

*What it can't reach:* an act that the body feels, however useless. Going where one already stands is felt (it arrives, and the side is drawn again), and most situations held are that (`back` at the store, `go` at the thing). Those are the siblings' to cure. The two pieces should each cure what the other leaves.

### The sketch, fitted this time (`sketch.py --fitted`; 16 lives a line, 96 needs)

Four of its values are fitted on the course of S13's 8 kept lives as written: the second row is a fit, the others follow from it.

| | Order at the end | Last 24 in four acts | Held, a life | Needs met | Acts | At the dead end |
|---|---|---|---|---|---|---|
| S13's 8 lives | 1 of 8 | 9.2 ± 1.4 | 2.9 | 88.4 ± 1.1 | 2,007 ± 72 | 742 ± 56 |
| As written | 1 of 16 | 8.6 ± 0.9 | 3.8 | 87.8 ± 0.4 | 2,110 ± 37 | 852 ± 26 |
| Shared | 7 of 16 | 15.3 ± 1.6 | 2.0 | 85.6 ± 0.9 | 1,909 ± 39 | 893 ± 36 |
| Shared, without the pool that misses the hand | 9 of 16 | 15.2 ± 1.0 | 1.6 | 91.9 ± 0.3 | 1,411 ± 26 | 481 ± 17 |
| Shared, a third of the say to the full pattern | 5 of 16 | 11.4 ± 1.6 | 2.8 | 86.4 ± 0.5 | 1,914 ± 31 | 857 ± 31 |
| **Shared, a step of 0.1 mV an act** | 10 of 16 | 16.6 ± 1.0 | 1.4 | 93.1 ± 0.3 | 1,264 ± 24 | 505 ± 11 |
| **Shared, a step of 0.2** | 10 of 16 | 15.2 ± 1.0 | 1.7 | 94.4 ± 0.2 | 1,102 ± 14 | 418 ± 12 |
| Shared, a step of 0.4 | 7 of 16 | 14.4 ± 1.2 | 2.2 | 95.0 ± 0.2 | 1,061 ± 14 | 419 ± 10 |
| Shared, a step of 0.2, half the room (1 mV) | 3 of 16 | 13.9 ± 0.9 | 2.1 | 92.6 ± 0.3 | 1,309 ± 17 | 559 ± 12 |
| Shared, a step of 0.2, a room that wears as the paid synapses do | 2 of 16 | 10.6 ± 1.0 | 2.2 | 93.4 ± 0.3 | 1,464 ± 23 | 628 ± 28 |
| The step of 0.2 alone, nothing shared | 3 of 16 | 10.1 ± 0.7 | 4.4 | 94.2 ± 0.3 | 1,299 ± 15 | 474 ± 9 |

The pool that misses the hand is what costs; but it can't be left out by hand, that would be telling the network which sense matters. More say to the full pattern does not do it either: it still can't say less than nothing. The step does, at any dose from 0.1 to 0.4, and alone it does not give the order. The room has to be as large as what one pool can add, and not to wear: worn, the exception is forgotten (S14's agent carries the form that wears, `whole fee 3`).
*What this sketch gets wrong on the lives of `shared`:* it gives them 893 choices at the dead end (1,354 ± 78 lived, 4 lives) and the order in 7 lives of 16 (4 of 4 lived): too kind to the cost, too hard on the end.

### The step, measured on spikes before any life (Brian2; `kinds.py`)

The first need of `shared fee` (seed 0) and the first two of `recruited fee` (seeds 0 and 1), needs of 40 s at the most, 100 acts:

- the end of an act is told by what was felt of it: `nothing_came` fires after each of the 27 acts with nothing felt (22 Hz over 600 ms, 7 at the least) and is silent after the 69 others read;
- one try with nothing felt takes **0.18 ± 0.02 mV** of the 2 (19 synapse sets, 23 tries), an act that was felt 0.004 (0.02 at the most);
- no choice failed to come with 4 mV on every want in the place of 2, and 4 needs of the 5 were met, in 14 to 26 acts (the fifth was cut at its 40 s).

### The runs, the bars, the forecast

Two useless senses, 96 needs, tuning seeds 0 to 7, the weights kept every 8 needs. With what is there already this makes a square: shared or not, with the step or not.

- `shared fee`, the question: seeds 0 to 3 first, then 4 to 7 if the stop rule lets.
- `recruited fee`, the step alone: seeds 0 to 7, run first (it says nothing of `shared fee`).
- `shared fee unpaid`: 2 lives of 48 needs.

| | S13's 8 lives, at need 96 | Shared, 4 lives | Foretold, `shared fee` | Bar, 8 lives |
|---|---|---|---|---|
| 1. The order at the end | 1 of 8 | 4 of 4 | 6 to 8 | 5 or more |
| 2. The last 24 needs, in four acts | 9.2 ± 1.4 | 22.5 ± 1.5 | 20 or more | 16 or more |
| 3. Situations held, needs 48 to 95, in all | 23 | 9 | 0 to 5 | 8 or fewer |
| 4. Needs met; acts | 88.4 ± 1.1; 2,007 ± 72 | 75.2 ± 3.3; 2,312 ± 187 | 92 to 95; 1,000 to 1,400 | 90 or more; 1,500 or fewer |
| 5. The step alone (`recruited fee`), the order at the end | | | 0 to 2 of 8 | 3 or fewer |
| 6. No reward: wants and worths written by pay | | | none | none |

**What each piece should leave to the other** (`kinds.py`; no bar). Choices a life by what the body feels of them, and the situations held, in all, by the act they are held on:

| | The right act | Nothing felt | Felt, and useless | Held on an act that is felt | On one that is not |
|---|---|---|---|---|---|
| As written, 8 lives | 369 ± 6 | 1,179 ± 67 | 458 ± 19 | 22 | 1 |
| Shared, 4 lives | 328 ± 18 | 1,713 ± 202 | 271 ± 9 | 0 | 9 |
| The step alone, foretold (sketch, 0.2 mV) | 398 | 261 | 640 | as many, or more | none |
| Both, foretold | 394 | 267 | under 450 | few | none |

- *A useless act that brings nothing is tried a set number of times at a pattern, the room over the step,* and then hardly again: some 2 / 0.18 = 11, whatever the pools say. As written 39 to 53 on average nowhere and at the store empty-handed, 269 at the most; `use` there 137 with the pools, 230 at the most.
- *Of the four confusions above the step can end three,* those that bring nothing (`take` nowhere, `use` at the dead end and on the way back); it leaves the one the body feels, `back` at the thing, a third or so of the wrong choices there. (Added on 2026-12-31, the four lives of `shared` read and none of step 2's.)
- *A visit to the dead end costs less and less with the step, more and more without it.* Sketch, by 16 needs: 12, 14, 8, 4 choices a visit with both pieces, 10, 12, 13, 6 with the step alone, for the 23, 25, 41, 44 of `shared` and the 16, 21, 23, 21 as written; and hardly a need is lost there (0.96 of the visits left, or more). The visits themselves should stay as many with the pools, from the thing above all (12 a life in needs 16 to 31), since `back` is felt and the step does not reach it. (Added on 2026-12-31, as the line above: no life of step 2 read.)
- *Without reward the step still teaches something:* which acts bring anything at all, not which lead on. `shared fee unpaid` meets more needs than unpaid lives without it (sketch: 44 of 48 for 29, in half the acts a need), and never holds the order.

(The column of `shared` was filled when its four lives were read; the forecasts and the bars are those written before.)

*Forecast against us:* where the step can take the pay's place. A want of the hand that is right somewhere is stepped down in the full pattern alone, so its siblings still say it; but a pattern met first by a wrong choice keeps its lesson for good. If a life with the step meets fewer needs than as written, look there.

**Stop rule, after seeds 0 to 3 of `shared fee`:** fewer than 2 lives with the order at need 96, or 6 situations held or more, or under 86 needs met on average: refuted, and written so. After 8 lives, fewer than three of bars 1 to 4: the same. No value changes once a life is read.

If the bars are met: a report on 12 seeds never read, `shared fee` beside the step alone and S13's circuit as written, at Mathias's word. (They were not: S17 is closed without a report, and the seeds first named here, 324 to 335, go to [S18](s18_what_acts_need.md)'s.)

*What it stands against.* Learning from features beside whole objects is known in people and in models ([Farashahi et al. 2017](https://doi.org/10.1038/s41467-017-01874-w): people start by the features and turn to whole objects as far as the features foretell them badly), and so is a rule kept with its exceptions apart ([Nosofsky, Palmeri and McKinley 1994](https://doi.org/10.1037/0033-295X.101.1.53)) or a slow store of generalities beside one of conjunctions ([O'Reilly and Rudy 2001](https://doi.org/10.1037/0033-295X.108.2.311)); known from their abstracts only. In conditioning the exception to what its parts foretell is negative patterning, and Rescorla and Wagner's model pays for it as our lives do: the cue for the whole has to become as inhibitory as its parts are exciting, so it is learned after them and slowly ([Delamater et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5352505), text). Here too the exception gets worse while the rule is learned (23 choices a visit to the dead end, then 41); in these lives it is not learned at all, the body stops going there. Models of the striatum give the refusal weights of its own ([Collins and Frank 2014](https://ccn.studentorg.berkeley.edu/pdfs/papers/CollinsFrank2014_OpAL_psyrev.pdf), text). What is asked here is narrower: with synapses that only excite, where can the exception be written. More in [positioning](../../positioning.md) ("A rule and its exceptions").

### The step alone, read (2026-12-31; `recruited fee` b353f9c20cf9, tuning seeds 0 to 7, 96 needs, GPU; `results/s17_2_recruited_fee_gpu.*`)

**Bar 5 is missed: the order stands at need 96 in 4 lives of 8** (3 or fewer; 0 to 2 foretold). The step does more by itself than I gave it, so the order in a life of `shared fee` is not by itself the work of the two pieces together: it has to be read against these lives.

| 96 needs, 8 lives | As written (S13) | The step alone | Difference, seed by seed | Foretold |
|---|---|---|---|---|
| The order at need 96 | 1 of 8 | 4 of 8 (from need 62, 63, 67, 91, counted from 1; two others reach it at 69 and 90 and do not keep it) | | 0 to 2 |
| The last 24 needs, in four acts | 9.2 ± 1.4 | 15.1 ± 1.7 | | |
| Needs met | 88.4 ± 1.1 | 95.5 ± 0.3 | +7.1 ± 1.1 | |
| Acts | 2,007 ± 72 | **1,006 ± 38** | −1,000 ± 58 (8 of 8) | 1,299 |
| Choices at the dead end | 742 ± 56 | 336 ± 20 | −406 ± 39 (8 of 8) | 474 |
| Right; nothing felt; felt and useless | 369; 1,179; 458 | 392 ± 1; 202 ± 14; 412 ± 26 | | 398; 261; 640 |
| Held, needs 48 to 95, in all | 23 | **17, all on an act that is felt** | | as many, or more; none on one that is not |
| A visit to the dead end, choices, by 16 needs up to 64 | 16, 21, 23, 21 | 8.4 ± 0.6, 12.2 ± 0.9, 12.0 ± 1.3, 7.6 ± 1.4 | | 10, 12, 13, 6 |

- **Half the acts, and hardly a need lost** (4 of 768). Of 270 visits to the dead end over the first 64 needs, 0.99 or more are left before the need is lost.
- **What it leaves is what it cannot reach,** as written before: `back` at the store with everything (10 of the 17), `go` at the thing (7, laden or not), which are felt. At the dead end `back` is now most of the choices (0.55 to 0.69), 36 tries a pattern, where `take` and `use` stop at 7.
- *Where the forecast was wrong:* fewer felt and useless acts than the sketch gave (412 for 640), and more lives with the order. Why is not known.
- One try with nothing felt takes 0.183 ± 0.002 mV, an act that was felt 0.0035 (0.043 at the most), as measured on Brian2.

- *What the step ends is a habit (read after the fact, 2027-01-01; `again.py`).* With nothing learned the act just made is made again at once more often than one time in four ([S07](s07_learned_errand.md)'s habit). Over the first four needs, after an act with nothing felt, 0.47 ± 0.02 of the time as written and 0.12 ± 0.03 with the step (8 lives each, 462 and 156 such acts); after an act that is felt, which the step does not touch, as often with it as without (0.57 ± 0.02 and 0.53 ± 0.02). The 0.18 mV that a try takes is enough to leave the act. *Measured since:* what the last race leaves in the choice, some 0.13 mV, is what makes the habit ([S18](s18_what_acts_need.md), "Where the habit comes from"): less than the step.

Four lives of 8 against one of 8 does not show a gain of the order by itself; the acts and the needs do.

### What sharing has to add to the step (written on 2026-12-31 at 19:15 UTC, `shared fee` running, none of its rows read)

The bars and the stop rule stand as they are. But bar 1 (5 lives of 8) is now one life above what the step gives alone, and could be met by a circuit three times as large that adds nothing. So one comparison is added, and it decides what is kept: `shared fee` against the step alone, on the same four seeds, 0 to 3, seed by seed.

| Seeds 0 to 3 | The step alone | For sharing to be kept |
|---|---|---|
| Situations held on an act that is felt, needs 48 to 95, in all | 11 | 3 or fewer |
| The last 24 needs, in four acts | 9, 15, 18, 11 | more on each of the four seeds, by 5 or more on average |

Foretold: 0 or 1 held so, and 20 or more of the last 24 (`shared` alone: none, and 24, 24, 24, 18 on these seeds). No bar on the acts: 975 ± 75 a life here with the step alone, 1,000 to 1,400 foretold with both.
**If either line fails, the simpler circuit is kept,** the step alone, whatever bars 1 to 4 say.

### Both pieces, read (2026-12-31; `shared fee` 6ad28f0a9491, seeds 0 to 3, 96 needs, GPU; `results/s17_2_shared_fee_{a,b}_gpu.*`)

**The stop rule does not stop it:** the order at need 96 in 3 lives of 4 (2 or more), 5 situations held (fewer than 6), 94.5 ± 0.5 needs met (86 or more).
**Both lines of the comparison fail, so the simpler circuit is kept, the step alone:**

| Seeds 0, 1, 2, 3 | The step alone | Both | For sharing to be kept | |
|---|---|---|---|---|
| Held on an act that is felt, in all | 3, 2, 2, 4: 11 | 2, 0, 3, 0: **5** | 3 or fewer | fails |
| The last 24 needs, in four acts | 9, 15, 18, 11 | 16, 24, **11**, 24 | more on each seed; by 5 or more on average | fails: +7, +9, −7, +13 (5.5 on average) |

*The two pairs of lives do not say the same:* on seeds 0 and 1 both lines hold (2 held for 5; 16 and 24 for 9 and 15), on seeds 2 and 3 neither does (3 held on seed 2 alone).

| Seeds 0 to 3 | As written | Shared | The step alone | Both |
|---|---|---|---|---|
| The order at need 96 | 0 of 4 | 4 of 4 | 1 of 4 | 3 of 4 |
| Six needs in a row in four acts, first from need | none, none, none, 75 | 64, 63, 71, 79 | 90, 91, 69, none | **40, 37, 58, 46** |
| Needs met | 90.0 ± 1.1 | 75.2 ± 3.3 | 95.5 ± 0.5 | 94.5 ± 0.5 |
| Acts | 1,908 ± 115 | 2,312 ± 187 | 975 ± 75 | 931 ± 54 |
| First choices right off the dead end, at visits 2 to 5, 6 to 10, 11 to 20 (the first and third columns on 8 lives) | 0.30, 0.46, 0.74 | 0.57, 0.64, 0.88 | 0.39, 0.56, 0.84 | 0.51, 0.75, 0.95 |

- **What sharing brings is time:** with both pieces the order first holds 11 to 54 needs earlier than with either piece alone, seed by seed, in 4 lives of 4. No line was written on that, so it decides nothing here.
- **What it does not cure is one act in one place:** the 5 held are all `back` at the store with everything in hand, felt and useless, in two lives, those where 8 and 13 of the last 24 needs are not met in four acts. `go` at the thing, 5 of the 11 of the step alone, is gone. `shared` alone held none of either, on these seeds.
- **The pools' cost is mostly paid off:** `use` at the dead end is tried 13 times a pattern (157 without the step, 31 at the most for 334); no more is held on an act with nothing felt.

*Limits:* 4 lives, tuning seeds, GPU only; `shared fee unpaid` was not run (bar 6 not read), nor seeds 4 to 7 (bars 1 to 4 are written for 8 lives).
