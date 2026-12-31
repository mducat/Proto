# Experiment S16: a mark that the next choice ends (`experiments/emergent/s16_ended_marks/`)

**State (2026-12-31): refuted at half of its main cell: with the marks ended 12 situations are held in the first 4 lives, where 11 of 23 in 8 was the limit and the same 4 lives held 11 with the marks as written. The useless act is then written by its own pay (below).** The bars below are written before any life.

An act is paid by the change it brings, some tenths of a second later, so each synapse of a want keeps a mark of its use for a while (it fades over 500 ms). The mark outlives the act: what the next act earns pays the one before too.
Where two situations look alike to the body and differ by a sense that does not matter, a useless act leads from one to the other, the right act follows there, is paid, and the useless act with it. It is then chosen at every visit, and the right act is never tried: a *lock* ([S13](s13_steady_signal.md)).

## The question

Is a lock written by the pay of the next act, and does it go when the next choice ends the mark? And does S13's repaired signal then gain acts where S08's cannot?

## What the lives already run say (`first_writer.py` in S13's folder; the coordinator's count and mine agree)

The bench with two useless senses, 192 needs, 8 lives a signal. For each situation, the first event that can have written a want there; held: one useless want in 90 % of the visits of the second half, 4 at the least.

| Written first by | Held, repaired signal | Held, S08's signal |
|---|---|---|
| the pay of its right act | 0 of 161 | 0 of 159 |
| the pay of the next act, at a sibling (the same body senses) | **23 of 31** | **20 of 28** |
| the pay of the next act, elsewhere | 0 of 9 | 1 of 5 |
| the useless act's own pay | 0 of 1 | **6 of 7** |
| nothing seen | 0 of 50 | 0 of 52 |

- The held want is the one first written in all 23, and in all 27.
- By situation, repaired signal: 16 of 16 at the store, 3 of 3 at the thing, 4 of 11 at the thing with it in hand, 0 of 1 at the store empty-handed.
- **The locks are the whole deficit of the last quarter:** the needs that touch no held situation take the four right acts in 220 of 221 (195 of 195 with S08's signal), those that touch one in 0 of 163 (0 of 189).

These are counts on kept lives, an order of events and not yet a cause: the experiment is the manipulation.

## The mark ended

A line of the language, `x += y unmarked by e` (`docs/netlang.md`): each spike of `e` puts to zero the marks of the synapses of `y` onto `x` (one neuron of `e` a synapse). Here `go += fact unmarked by still_long`. The worths' synapses keep their trace: that a situation is worth something because a reward follows it a moment later is right.
Without the line the circuit is S13's to the bit (`recruited` 5ae86517bd9d on the plain world, 0d1651721805 with two useless senses).

**Which stage ends it, read on spikes first** (`marks.py`, `results/s13_1_marks_where.txt`: seed 5, 600 s, two useless senses, 8 rewards, one other pay, 315 openings of a choice after an act):
- *A pay is over before the next choice opens.* None of its spikes falls after that opening, in 9 pays of 9; 95 % of them have fired 1.8 s before it at a reward, 0.7 s before it at the one other pay.
- *`still_long`,* the burst that ends the pause after an act, fires 3.5 spikes a cell (1.6 at the least) from 115 ms before the opening to 85 ms after it; the next want's first spikes come 100 ms after the opening or later, and a mark needs a burst of over 5. So it comes after the pay and before the next mark.
- *What each act would gain,* recomputed from the rates of the same life (mV, before the ceiling of 8):

| The mark | Act paid, at a reward | Act before | Act paid, the one other pay |
|---|---|---|---|
| as written | 3.61 | 1.64 | 5.61 |
| **ended by `still_long`** | **3.61** | **0.05** | **5.61** |
| ended by `renewed` (the pause begins) | 3.61 | 0.00 | 5.61 |
| ended by `lull` (the act's end) | 3.34 | 0.00 | 3.90 |
| ended by `rehanded` (it lasts into the next choice) | 0.01 | 0.00 | 0.10 |
| fading in 150 ms, nothing ending it | 1.76 | 0.00 | 1.70 |

`renewed` would do as well here; `still_long` is kept as the last moment before the next choice, the one that takes least from a late pay. A mark that only fades faster also spares the act before, but halves what the act paid gains: its steps would have to be doubled.
*Its limit:* one life, and one pay that is not a reward.

## The runs

`1_bench`, S13's bench copied. "marks ended" in a condition's name puts the line in.

| | Marks as written | Marks ended |
|---|---|---|
| Repaired signal, two useless senses, 192 needs | S13's 8 lives | run (658cf9bbc7e9) |
| S08's signal, the same | S08's 8 lives (ceb7c8ba63fd) | run |
| Repaired signal, no reward, the same world, 24 needs | | run |
| Repaired signal, the plain world, 48 needs | S13's 8 lives (round 3) | run (54b982122ae2) |

Seeds 0 to 7 throughout, so each life has its twin. S08's kept lives have no burst rule on the marks, which the condition `as S08` of S13's bench has: here S08's cell goes without it too, and differs from its twins by the ended mark alone.
A life of 96 needs is the first half of the same life of 192, act for act (checked in 8 of 8): a cell can be cut there and still be compared.

**Before any life, a check of the manipulation** (`marks.py`'s measure on the circuit with the line, seed 5, 600 s): the act before a reward gains 0.0 ± 0.1 mV, the act paid 3.6 ± 0.5. If the act paid gains under 2.6, the mark is ended too soon and the design changes before the lives.
*On S08's circuit too* (added before any life): without the burst rule every spike of a want marks, from the first, and the last spikes of `still_long` are only some 15 ms before it. So the same two readings are made there: where its pays fall and whether `still_long` is over before the next want's first spikes (marks as written), then what each act gains with the line in.

### The readings on spikes, read (2026-12-31, before the lives; seed 5, 600 s, GPU; `results/s16_1_marks*.txt`)

| | Repaired signal, marks ended | S08's, as written | S08's, marks ended |
|---|---|---|---|
| Rewards in the 600 s | 5 | 5 | 7 |
| Spikes of the pay after the next choice opens | 0 | 0 | 0 |
| The act paid gains, mV before the ceiling | 3.73 ± 0.35 (all that it gains with the marks left) | 11.79 ± 1.26 | 11.97 ± 1.31 (all) |
| The act before gains | **0.02 ± 0.01** (1.40 with the marks left) | 3.72 ± 0.43 | **0.18 ± 0.09** (3.99 with the marks left) |
| Openings where a late spike of `still_long` meets the next want's first | 95 of 334 | 89 of 335 | 102 of 319 |
| Share of the next want's first second fired by then, mean | 1.6 % | 1.6 % | 1.2 % |

**The design stands for both circuits:** the act paid keeps its whole gain (2.6 was asked), and the pay is over some 1.8 s before the next choice opens, in S08's circuit as here.
*Corrected:* "`still_long` is over before the next want marks" is true at the median only (by 15 ms). In 3 openings of 10 one of its last spikes falls after the want's first; the want has then fired 1 to 2 % of its first second, so next to nothing is wiped, though in a few openings it is most of it (not traced). `renewed`, which ends 60 ms before the opening, gives the same gains with no such meeting: it could take the place of `still_long` if the lives show right acts paid too little, but not before a reading of the own pays of steps: these gains are equal on rewards, whose pay is over long before, while a step's own pay is read 500 to 200 ms before the opening and `renewed` begins at 420, so what falls after it would be lost. No pay other than a reward fell in these lives: the first reading, above, has the only one.


## Foretold

| Two useless senses, 192 needs, 8 lives | Repaired signal | S08's signal |
|---|---|---|
| Held situations in the 8 lives | **0 to 4** (23 as written) | **6 to 12** (27 as written) |
| What the ones left show | a pay of their own over 20 Hz after the held want, at or before the visit it holds from | their own pay over 5 Hz, likewise |
| Needs of 24 in the four right acts, last quarter | over 21 (13.8 ± 1.3) | 17 to 21 |
| The order at the end | 7 of 8 (1 of 8) | 3 to 6 of 8 |
| Bars of S13 (18 of 24; the useless act under 0.5 a need; 6 of 8) | all three met | the last missed |

- *The claim, and what refutes it.* The pay of the next act writes the locks: **refuted** if more than 11 of the 23 stay with the repaired signal, or if the ones left show no pay of their own.
- *Fewer, seed by seed:* fewer held situations than its twin in 7 lives of 8, for each signal.
- *The useless act goes* (repaired signal): the narrow one (`useless go` of `two_senses.py`) under 0.3 a need in the third quarter and in the fourth (0.8 and 0.8 as written). *Changed on 2026-12-31, before any life:* the first text asked for fewer in the fourth quarter than in the third in 6 lives of 8; with 0 to 4 locks left that would be settled by ties near zero.
- *On the weights the simulator wrote* (`written.py`, not recomputed from rates; added before any life): a useless want followed at once by a paid act at a sibling rises by **under 0.2 mV an event**. As written: 1.35 ± 0.12 mV (75 events, 8 lives of 96 needs read every 8). S08's kept lives have no reads of the weights along the way, so that cell is read against this bar alone.
- *What the two signals are worth beside the mark:* I expect the mark to be the main cause under both, and the repaired signal to add the few that S08's own false pay writes (6 of its 27). *They differ by the burst rule too* (added before any life): S08's cell goes without it, as its twins. So if the two end differently, the difference is not yet the signal's: the cell `as S08` with the burst rule, as the agents have it, marks ended, decides it and is run before anything is claimed of the signals. If both end alike it is not needed, and the signal adds nothing here either; If S08's keeps 20 or more, its false pay is a full writer and the count above misled us.
- *Plain world:* the order at the end in 8 of 8, held later: from need 16 to 22 against 13.4 ± 0.6. `back` now gains 1.6 mV at each reward it did not bring; without it, it waits for the store's worth to pass the floor.
- *Without reward:* nothing written (no want over 2.5 mV, no worth over 0.8, in 8 of 8).

**Not run now:** a mark that fades in 150 ms with nothing to end it. It would say whether the end has to come from the choice; the table above says what it would cost.
**Not tested here:** siblings that share what one of them learned, the other way round the same difficulty, put to Mathias by the coordinator.

**Order and time** (changed before any life; from the lives already run: 8 lives of 192 needs in 100 min, two batches of four, 7 GB; the plain world in 9): the readings on spikes, 5 min each, three; then the plain world, 10 min, which says at once whether ending the mark breaks plain learning; the repaired signal, 60 to 100 min; without reward, 20; S08's signal, 60 to 80. About 3 h of the card, under 9 GB.

## The plain world, read (2026-12-31, tuning seeds 0 to 7, 48 needs, GPU, 54b982122ae2)

Ending the mark does not break plain learning; it slows it, as foretold.

| | Marks as written (S13, round 3) | Marks ended | Difference, seed by seed |
|---|---|---|---|
| The order at the end | 8 of 8 | **8 of 8** | |
| Held from need | 13.4 ± 0.6 | **18.6 ± 1.0** (foretold 16 to 22) | +5.3 ± 0.8 (later in 8 of 8) |
| Acts in the life | 474 ± 27 | 616 ± 46 | +142 |
| Needs not met | 1.1 ± 0.4 | 1.6 ± 0.7 | |
| Worths at the end: start, thing, in hand, store | 3.42, 3.93, 4.26, 5.74 | 3.43 ± 0.07, 3.96 ± 0.06, 4.31 ± 0.06, 5.78 ± 0.03 | none |

So a part of what an errand owed to its speed was the pay reaching the act before: the same leak that locks a useless act where some senses do not matter. Seed 3 is the slowest, from need 23 with 5 needs not met; in none is an order lost once held.

## The repaired signal, two useless senses, 192 needs: the first 4 lives of 8 (2026-12-31, tuning seeds 0 to 3, 658cf9bbc7e9)

**The claim is refuted before the cell is over:** 12 situations are held (3, 3, 4, 2), where more than 11 in the 8 lives refuted it. The same 4 lives held 11 with the marks as written.

| Seeds 0 to 3 | Marks as written | Marks ended |
|---|---|---|
| Situations held | 11 | 12 |
| Needs of the last 24 in four acts | 14.0 ± 1.5 | 12.8 ± 2.8 |
| The narrow useless act a need, third and fourth quarter | 0.71 ± 0.26, 0.64 ± 0.16 | 0.78 ± 0.24, 1.71 ± 0.82 |
| In four acts among the needs that touch no held situation, by 24 needs | 0.03, 0.08, 0.22, 0.69, 0.97, 0.99, 1.00, 0.98 | 0.02, 0.02, 0.04, 0.17, 0.49, 0.77, 0.87, 0.90 |
| A useless want followed by a paid act at a sibling, mV an event | 1.31 ± 0.14 | 0.19 ± 0.10 (under 0.2 asked) |

**The line does what it says, and another writer takes over** (`what_wrote.py`: the read where each held want first rises by over 1 mV, and the choices made of it since the read before). As written, the pay of the next act wrote 9 of the 11, by need 19 on average, when nothing was worth much yet. With the marks ended, **9 of the 12 are written by the useless act's own pay**, later (need 60 on average): it led to a sibling situation that was worth 3.5 times the one left (median). That rise is true: the sibling's right act had been learned, this one's had not, so to swap one useless sense for another does bring the body to a place worth more. The signal is not at fault, nor the mark: two situations that ask for the same act are learned apart.
The three others showed no pay of their own in the 300 ms read after the act, and a reward right after.

*Read on spikes since* (`marks.py` on seeds 0 and 2; `results/s16_1_marks_lock_seed0.txt`, `_seed2.txt`; the same units answer the same patterns as in the lives). **Two of the three have a pay of their own that the 300 ms window missed:** seed 0, need 20, `back` at the store with the thing in hand: `better` 19.8 spikes a cell, +3.52 mV, most of such pays falling while the want is still on, before the window; seed 2, need 9: 10.8 spikes a cell, +1.66 mV, over a third of it after the next choice opened, after the window. The reward that follows gives them 0.01 and 0.02 mV: the marks were wiped as they should be. The third (seed 0, need 23) falls after the end of the reading and is not known. So 11 of the 12 are known to be written by their own pay, and a count from the 300 ms read misses some.
Over the three readings (29 rewards) the act before a reward gains 0.05 mV or less on average, and the act paid keeps all it had.

**S08's cell with the marks ended is dropped** (2026-12-31, 11:40, before it would have started; the coordinator's call on my proposal). The claim is refuted already where the false pay is gone, and S08's signal pays any change of situation once situations are worth much, so its useless acts keep a pay of their own. The table above foretold 6 to 12 held situations for it; after these four lives I would foretell 20 or more, as in the 27 of its twins. Not run, so neither is known.

**The second half of the cell was lost, and the cell is judged at half.** The job of seeds 4 to 7 was stopped on 2026-12-31 at 12:39, after 67 minutes, by its own memory watch (8.0 GB held, 8 allowed: the ceiling was set too low), and nothing of it was kept. The verdict stands on the first four lives. The rerun would only firm up two side claims (the locks move from the store to the thing; a held situation ends one step under its sibling's worth): it comes last, when the card is free, and may be dropped.

## Without reward, read (2026-12-31, tuning seeds 0 to 7, 24 needs, two useless senses, 658cf9bbc7e9; `results/s16_1_unpaid_gpu.*`)

As foretold, **nothing is written in 8 lives of 8**: no want ever read over the 2.00 mV it starts at (asked: under 2.5), no worth over its 0.70 (under 0.8), at the end or at any read along the life. The choices wear the wants (the lowest 0.55 to 0.96 mV). The last six needs, met by chance in 0.73 ± 0.05, take 31.4 ± 2.6 acts.
