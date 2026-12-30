# Experiment S08: the situations found, not named (`experiments/emergent/s08_found_situations/`)

**State (2026-12-28): step 3, the agent, reported on 12 new seeds (GPU; not checked on Brian2): on situations it finds, 12 lives of 12 learn the errand's order (bar 10), from need 10.6 ± 0.2, and 0 of 12 with the reward withheld; with the situations written by hand 12 of 12, from need 7.7 ± 0.3. Its lesion, units drawn by lot, learns in 0 of 12. Over 48 needs (8 lives, validation seeds) the order is still held at the end in 8 of 8, with 7 slips in 2 of them, one of which cost a whole need; with written situations on the same seeds there was none. Steps 1 and 2 are on the bench, tuning seeds. Step 2 misses its bar: with one sense that does not matter the order is learned in 4 lives of 4, later in proportion to the patterns lived; with two, in 2 of 4 (the bar was 3), where the situations written by hand give 4 of 4 from need 9. Finding the situations works; nothing says which senses to leave out. Over 192 needs (8 lives, 2026-12-30) the errors of too many patterns end, the useless act that is paid does not. Closed as reported on 2026-12-28; what is left open is at the end of the page.**

![Acts a need along the life, four conditions; the need from which the order holds, found against written](s08_found_situations.png)

*The report, seeds 140 to 151. a: mean and standard error over 12 lives; a need that is not met counts the acts made before it was given up (187 of the 288 with units drawn by lot). b: a line joins the two lives of a seed. Drawn by `experiments/emergent/s08_found_situations/figure.py`.*

**The limit of S08, as written:** each combination of the senses is learned apart, some 2.3 needs a pattern, and any change of a sense that does not matter is paid once the situations are worth much, whether it brings more or less. **Step 3, the agent, runs with the body's three senses only**, as planned: decided on 2026-12-27 by the coordinator while Mathias was away, his to change. Learning to leave a sense out is an open follow-up (`docs/roadmap.md`), not started.

**Step 1 stands on its bench (tuning seeds, GPU), with its second rule; not a report. On units nobody assigned, 52 lives of 52 come to the order (six needs in a row met in 4.5 acts or less on average) and 50 of 52 end with it (the same of their last six needs, the measure `learned`), whichever of six values is moved by 20 %, and nothing is learned without a reward (0 of 52). They need 24 needs for it: in 16, the bar set, 36 of 52 do.** It learns a little later than with the four situations written (need 10.5 ± 0.3 against 8.5 ± 0.3). The first rule learned sooner but let one unpaid life learn. Chosen by Mathias after S07: "Situations trouvées, non nommées". In S07 the agent learned which act to want in each of four situations, but the four situations were written by hand. Here no cell is assigned to one: cells recruit themselves on what the agent lives, and the order is learned on top.

**What stays given:** the body's three senses and their latches (at the thing, at the store, the thing in hand), each with its opposite (not at the thing...); the four wants and what each stands for; the moment to choose; the hold of a choice to its act's end; that an errand is on; the reward, when the need is met. What tells that a pattern is new is **not** played by the protocol, as it was in S03: the network finds it, by a rule written here.

## The question (written before any run)

Can the order of the errand be learned on units that nobody assigned to a situation, and what does it cost when the senses also carry things that do not matter?

## The circuit

S07's bench, with one part replaced.

| S07 | S08 |
|---|---|
| `case[0..3]`: four ANDs of the senses and their opposites, one a situation | `unit[u]`: 16 units, alike, each listening to every sense line through synapses that start at zero |
| the situation is known by its wiring | a unit answers to the pattern it was written with |

**How a unit is recruited.** The senses drive the units; those already written compete, and one that matches the whole pattern fires. If the senses hold still for some 100 ms and no unit answers, the pattern is *strange*: the units not yet used are all driven alike, their noise picks one, and its synapses from the lines firing at that moment are written in one go (L80's rule). It is then used, and takes no other pattern.

**After it, S07's lines, with the unit in place of the case**: the unit held to the act's end, the marks, what it is worth, the wants. Its detector of a new situation becomes one a unit. The shared lines go to `lib/emergent/`; S07's folder stays as reported.

**Units, not cells.** A unit is a group of 20 cells, as each case was in S07, so that the lines after it are the same. Which unit takes which pattern is left to noise and differs from life to life; that there are units is still given.

**More patterns than situations.** The three senses make six reachable patterns, not four: S07's `case[0]` is "empty hands, not at the thing", whether at the store or not. The two extra ones have to be learned apart.

## Steps

1. **`1_bench`: the three senses alone.** Is the order learned on units not assigned?
2. **`2_distractors`: senses that do not bear on the order**, on the bench: one fixed within a need (which thing is wanted, three values), one that changes at each arrival (drawn by lot, two values). Is the order still learned? Does what was learned for one thing hold at once for another?
3. **`3_agent`**: L128's agent, where such senses are those it has.

Each step is developed on tuning seeds, validated once (12 to 19), and the last one that holds is reported once. The report of `3_agent`, if it comes to it, takes seeds 140 to 151 (named on 2026-12-27, before the step is written): S07 has read 100 to 135 on this circuit.

## Conditions

| Condition | What it is | What it is for |
|---|---|---|
| `recruited` | the units above | the result |
| `named` | S07's four cases, same seeds | the known answer |
| `unpaid` | `recruited`, the reward withheld | a rule is learned from the reward only by what it does beyond this, seed by seed |
| `frozen` | units recruited, nothing learned after them | the floor |
| `drawn` | each unit is given two lines by lot, nothing written; several units answer at once | the lesion of what S08 adds: if the lot is enough, it is the simpler one and is kept |

`unpaid` is run beside every version and in every world, **before any tuning**: the leak of S06 can come back by the units. A sense that changes brings another unit, whose worth differs, with no progress made.

## Predictions (written before any run)

1. **With the three senses**, `recruited` learns in as many lives as `named`, later: six patterns to learn instead of four, so some 1.5 times the needs.
2. **`recruited` does not carry over.** A unit answers to a whole pattern, so each value of a sense that does not matter doubles the patterns, and what was learned with one says nothing of the other. Needs to learn should grow with the number of patterns lived, about in proportion.
3. **`drawn` carries over but is noisier.** A unit that hears two lines ignores the others, so the units without the useless sense keep what they learned. With the three senses alone it learns less surely than `recruited`: neighbouring situations share a third of their units.
4. If 2 and 3 both hold, neither is enough, and the useful version is the two together: units recruited on *part* of what is lived. That would be a step added, with its own prediction.
5. Where it fails, it confuses the two situations that differ by one sense: at the store with the thing or without it, at the thing with it in hand or not.

## Added before step 2 (2026-12-26, before any life of the bench was read)

- **The size of the sheet.** With both useless senses, 6 x 3 x 2 = 36 patterns can be lived: more than 16 units. Step 2 has 40 units, so that running out does not pass for slow learning. How many are used, and the needs at which a pattern found none, are read in every life.
- **Prediction 6: false recognitions grow with the number of senses.** Two neighbouring patterns share two lines of three with the three senses, four of five with two more. The room between "known" and "new" narrows, so a new pattern should more often be taken for its neighbour and recruit no unit. What sets that room (`MATCH` against `AGAINST`)
  is the first value moved by ±20 % once step 1 learns.
- **A control of the detector** (`told`, on the `extra` line): the protocol says when a pattern is new, as in S03. What the network loses by finding it itself is the difference.

## Measures

S07's (lives learned, need from which the order holds, acts a need, right want first against `unpaid` seed by seed). As laws: needs to learn against the number of patterns lived, and against the share of units two situations have in common; for a failed life, the two situations confused. And for the units: how many are used, how many patterns have more than one unit or none, how long a new pattern waits for its unit.

## Bar

For the report (12 seeds not used by S07): at least 10 lives of 12 learned with the version kept, none with `unpaid` or `frozen`, and beyond `unpaid` over 2 standard errors on the right want first. How much later than `named` it learns is a measure, with no bar. Before that, on tuning seeds, 3 lives of 4; at the validation, 7 of 8.

If `recruited` does not learn with the three senses, the experiment stops there and says why, before any useless sense is added.

## Cost, estimated

The bench has some 6,200 neurons; 16 units in place of 4 cases add about 4,000. A life lasts some 400 s simulated. From S07's bench (32 lives in 46 min), four conditions on four seeds should take about half an hour on the GPU, under 6 GB. The agent: S07's, 4 to 9 min a life.

## Step 1, tuning seeds 0 to 3 (2026-12-26, GPU, 16 needs a life)

| Condition | Lives that learn the order | Need it holds from | Acts a need, last 4 | Right want first, last 4 needs | Units a choice was made on |
|---|---|---|---|---|---|
| `recruited` | 4 of 4 | 9.0 ± 0.4 | 4.0 ± 0.0 | 1.00 ± 0.00 | 6.0 ± 0.0 |
| `named` (S07's four) | 4 of 4 | 8.5 ± 0.3 | 4.0 ± 0.0 | 1.00 ± 0.00 | 4 |
| `unpaid` | 0 of 4 | | 17.6 ± 2.3 | 0.34 ± 0.04 | 5.5 ± 0.3 |
| `frozen` (8 needs) | 0 of 4 | | 26.1 ± 4.2 | 0.17 ± 0.03 | 5.8 ± 0.5 |

(`results/s08_1_bench_gpu.json`. The bar for tuning seeds, 3 lives of 4, is met; no useless sense yet, and `drawn` has not run. The values of the units were set by hand on the same seeds, before these lives.)

- **Prediction 1 is half wrong.** It learns in as many lives, but no later: 9.0 needs against 8.5, where 12 to 13 were expected. The count of patterns was the wrong one. The two that S07 folds into its four (at the store with empty hands; the thing in hand and at neither place) lie off the path that is learned; four lie on it, as in S07.
- **No unit stands for two patterns** in any of the 12 lives.
- **A pattern sometimes has two units**: 4 lives of 12, always "at the store with the thing", in the passage from the pattern before it. In the three `recruited` lives the second serves one choice, once. In one `frozen` life it serves a third of them. A choice made there starts again from weights that know nothing.
- **The first choice of a life is made on no unit**: the pattern is still new.
- **The want that climbs is here too**: at the store, a rival ends at 5.5 and 5.1 mV in two lives, against 7.8 and 7.5 for the right one. The rule is S07's, so is its flaw.

## What sets known from new, moved by 20 % (written before the runs)

`MATCH` (5.4 mV, what each line adds to the units written with it) and `AGAINST` (4.4 mV, what each line takes from every unit). With three lines on, a unit whose whole pattern is there gets 3 x (5.4 - 4.4) = 3.0 mV a volley; one that differs by a sense gets 2 x 5.4 - 3 x 4.4 = -2.4.

| Value moved | Whole match | One sense off | Expected |
|---|---|---|---|
| `MATCH` 4.32 | -0.2 | -4.6 | no unit knows its own pattern: unit after unit is taken, nothing is learned |
| `AGAINST` 5.28 | +0.4 | -5.0 | the same, or units that answer now and then |
| `MATCH` 6.48 | +6.2 | -0.2 | learned; at worst a new pattern taken now and then for its neighbour |
| `AGAINST` 3.52 | +5.6 | +0.2 | as the line above, a little more often |

So the values should not hold both ways: they sit nearer the side where a unit misses its own pattern. If so, the pair is to be moved toward the middle before step 2, where the room is narrower. Run: `recruited` and `unpaid`, seeds 0 to 3.

**Read (2026-12-26, `results/s08_1_bench_{match,against}_*_gpu.json`): neither value holds both ways, as expected, and the side that should have held leaks.**

| | `recruited` learns | Right want first | `unpaid` learns | Right want first |
|---|---|---|---|---|
| as written | 4 of 4 | 1.00 ± 0.00 | 0 of 4 | 0.34 ± 0.04 |
| `MATCH` 4.32 | 0 of 4 | 0.15 ± 0.02 | 0 of 4 | 0.15 ± 0.02 |
| `AGAINST` 5.28 | 0 of 4 | 0.18 ± 0.04 | 0 of 4 | 0.16 ± 0.03 |
| `MATCH` 6.48 | 4 of 4 | 1.00 ± 0.00 | 0 of 4 | **0.61 ± 0.12** |
| `AGAINST` 3.52 | 2 of 4 | 0.86 ± 0.13 | **1 of 4** | **0.68 ± 0.14** |

- *The two first are as expected*: no unit knows its own pattern, and choices are made on none.
- *The two others are not.* With nothing paid, `better` fires all the same after some acts (61 of 1,193 acts at `MATCH` 6.48, 640 of 1,151 at `AGAINST` 3.52, against 1 of 1,489 as written), and wants climb to 5 to 8 mV on it. At `AGAINST` 3.52 one life learns the whole order so. This is S06's leak, by a new way: **the bar's `unpaid` line would have caught it, the table of successes would not.**

**Cause, traced (`leak.py`, `results/s08_1_bench_two_units_read.txt`): two units answer to one pattern.** In 11 bursts of 11 printed (four lives), two units come on together, each brings its own worth, `worth` rises by as much as for a better situation, and `better` fires. The veto on what is new lasts some 60 ms and ends first. The two are twins (both written with the pattern) or a unit and its neighbour, which answers at a third of the rate when the room is too small.
Two other causes were guessed before the trace, units that fire harder and one that flickers: neither is it. As written, twins exist too (3 `recruited` lives of 4), but no unrewarded life had any.

**The cure tried: one answers** (`ONE`, 0 in all that is above). The units that know the pattern go through a winner-take-all, and what follows hears the winner. *Expected, before it runs:* the bursts go at every setting; `unpaid` picks the right want first no more than as written (0.34) and learns in no life; `recruited` still learns in 4 of 4 as written and at `MATCH` 6.48. The cost: with twins, now one and now the other wins, so what is learned is split and a life may learn later.

**What no setting can give: a law of the rule.** A pattern of *n* lines drives its own unit by *n* (m - a) and a neighbour one sense off by (*n* - 1) m - *n* a. The first must be above 0 and the second not: a/m has to lie between 1 - 1/*n* and 1. The room is 1/*n*: a third with three senses, a fifth with five. With three, moving m or a by 20 % leaves it from any starting point but one.
*Foretold for step 2:* with five senses this rule holds to some ±10 % at best, whatever is tuned.
(It was first written here that weighing the share of its lines instead of their sum would do better. It would not: a neighbour's share is 1 - 1/*n*, so the room is the same.)

**A rule without that limit** (`VETO`). The error is in what the unit counts. What tells a neighbour from the pattern is not that fewer of its lines are on, it is that a line it does not know is on. So each line holds back every unit by a lot, and writing *lifts* this for the lines on at that moment (`veto` on `<~`, `docs/netlang.md`: inhibition that goes where both ends fire under the write signal); all units are driven alike as soon as something is sensed.
A unit written with the pattern is held back by nothing; a neighbour by a whole line, however many senses there are; one not used, by all. One value has to beat another with no upper bound, instead of lying in a gap.

**No second unit** (`ONCE`): no unit is picked while a written one answers. It acts before the twins exist, where `ONE` acts after.

**The first result is not covered by its own control yet.** Three rewarded lives of four had twins and no unrewarded one did, so "none learns with the reward withheld" was shown only where the fault did not occur. It is *to be confirmed*, by the version kept.

*What the version kept must show, on seeds 0 to 3, `recruited` and `unpaid`, as written and with each of its values moved by 20 %:* 4 lives of 4 learn, none unpaid, and the right want first in `unpaid` no higher than 0.34 by more than 2 standard errors. And the twins are counted in the unpaid lives: if there is none, the control says nothing of them, and lives are added, or a twin planted, until `better` has been seen silent on one.
With `ONE`, the worth can still step when one twin takes over from the other: `better` is read at each change of winner within a pattern.
*Expected:* `ONE` stops the bursts that two units make together but not all, and does nothing for the room; `ONCE` with `VETO` leaves no twin, and holds at ±20 % on both of its values. **If `VETO` does not hold here, step 2 is not started with it.**

**First look (two seeds, 2 needs, nothing paid, `leak.py`, `results/s08_1_bench_cures_read.txt`), as written and with `MATCH` 6.48 or `AGAINST` 3.52:**

| | Patterns with two units, 6 lives | Bursts of `better` | |
|---|---|---|---|
| `ONE` | 8, in 5 of the lives | **0** | the case the control lacked: twins, nothing paid, and `better` silent |
| `ONCE` | **0** | 4, one in each life with a value moved | see below |

- **There is a second way in, that `ONCE` does not close.** When an errand starts the lines do not come on together: for some 30 ms three units or four that share the lines already on answer at once, and their worths add up. All 4 bursts are this. `ONE` closes it too, since one alone is heard.
- So the two are kept together: `ONE` for what is heard, `ONCE` so that what is learned is not split between twins.
- **`VETO` recruited no unit** in its 12 lives: held back by three lines at 15 mV, no unit could be called. The hold has to beat what drives the units (9 mV) and be beaten by the call (120 mV) once per line; it is now 5. This bounds it from above after all, by the call and the number of lines, but the call can be made larger, where a gap of 1/*n* could not be.

**The winner stuck (one life each on Brian2, seed 2, one need).** With the hold at 5 mV the units are recruited, one a pattern. But once the agent went from the store back to the thing, the unit of the store went on answering: in the winner-take-all the winner's drive on itself (2) kept it going after its pattern had left. At 0.5 and at 0 each pattern keeps its unit, there and back. It is now 0.5.
The rule without `VETO` sticks in the same way with the drive at 2 (one more life, same seed): once the agent has left the thing for the store with empty hands, the unit of the thing goes on answering although that pattern already had its own. So the fault is the winner-take-all's, not the new rule's.
So the look at `ONE` above was made with a winner that could stick, and its silence may owe something to that: it is to be read again in the table.

**The table to come** (`moves.py`, `VETO`, `ONE` and `ONCE` on, seeds 0 to 3): as written, then `HELD`, `PUSH`, `CALL_IN`, `ANSWER_IN`, `ANSWER_SELF` and `STRANGE` moved by 20 %, one at a time, each with `recruited` and `unpaid`; 104 lives. Beside the bar above it counts the bursts of `better` in the unpaid lives and the patterns with two units.
*Expected:* at least 3 lives of 4 learn at each of the 13 settings and none unpaid; no burst in the unpaid lives; no pattern with two units. If there is none, twins are planted for the control.


## `drawn`, the lesion (written before its runs)

Each unit fires when both of two lines are on. Nothing is written, nothing competes, and three units answer to each pattern. Each weighs a third of what one did: the weight it starts with, its steps and its bounds. The situation is not held by a register, which would keep one unit: the units go straight to its worth.

*One change to the plan.* It said two lines given by lot. A first lot of 16 was drawn and left before any run: the patterns of the path hardly shared a unit in it, so it would have flattered the lesion. The 12 pairs that can be on together are there once each, which is what a large lot gives, and does not depend on luck.

*Expected (prediction 3, made exact):* on the path, "nowhere, empty hands" and "at the thing, empty hands" share one unit of three, and so do "at the thing, empty hands" and "at the thing, in hand"; the two others share none. A shared unit votes for both acts, a third against two thirds. So `drawn` should learn in most lives (3 or 4 of 4), later than `recruited` (9.0 ± 0.4), and lose the order more easily where units are shared.
`drawn unpaid` learns in none. **If `drawn` learns as surely and as soon, the written units have nothing to justify them with three senses**, and only step 2 can.

**Read (seeds 0 to 3, 16 needs, `results/s08_1_bench_drawn_gpu.json`): it learns in no life, and does worse than with the reward withheld.**

| | Lives that learn | Right want first, last 6 needs | Needs met, of 16 |
|---|---|---|---|
| `drawn` | 0 of 4 | 0.22 ± 0.02 | 5.8 ± 0.3 |
| `drawn unpaid` | 0 of 4 | 0.24 ± 0.04 | 15.3 ± 0.5 |
| `recruited` (above) | 4 of 4 | 1.00 ± 0.00 | 15.8 ± 0.3 |

- **The expectation was wrong** (3 or 4 lives of 4), in the direction that favours the written units.
- **How it fails is the failure foretold: neighbours are confused.** The two acts nearest the reward are learned in all four lives (at the store with the thing, use it: 5.2 to 7.8 mV; at the thing with it in hand, come back: 6.6 to 7.1). Then each spills over by the unit it shares with a neighbour. At the thing with empty hands the strongest want becomes "come back" (1.5 to 2.2 mV, against 0.5 to 1.0 for taking), and at the store with empty hands "use", in three lives.
  The agent leaves without the thing, or tries to use what it does not have, so it meets fewer needs than one that has learned nothing.
- **The change of worth never fires** outside the reward itself (0 acts of 2,941): the worth of a shared situation does not rise. So nothing teaches the first two steps, and nothing undoes the spill.
- *What this does not say:* this version was given no tuning, and its weights, a third of the others', were set by arithmetic. It shows that hearing pairs is not enough *as built*, not that no version of it would do.

**Read (`results/s08_1_bench_veto_moves_gpu.json`, 104 lives): the signal is clean, but the bar on learning is not met.**

| | `recruited` | `unpaid` |
|---|---|---|
| Lives that learn, as written | 4 of 4 | 0 of 4 |
| Lives that learn, all 13 settings | 36 of 52 | **0 of 52** |
| Settings with at least 3 lives of 4 | **10 of 13** (`HELD` 6: 1; `ANSWER_SELF` 0.4: 1; `STRANGE` 0.4: 2) | |
| Strongest `better` after an act | 98 Hz | 0.13 Hz (11 of 20,714 acts are not at zero) |
| Lives where two units chose for one pattern | 2 | 1 |

- **The signal:** nothing is taught without a reward at any setting, where the first rule had an unpaid life that learned and 0.61 to 0.68 of the right wants first (`MATCH` 6.48, `AGAINST` 3.52).
- **The lives that miss are late, not lost.** All 16 end in 4 acts a need or close to it (last four needs: 4.0 in most, 4.75 at most; unpaid 18.9). Six needs in a row have to begin at need 11 at the latest in a life of 16, and as written they begin at 10 or 11: there is no room for a life a little slower. The first rule began at 9.0 ± 0.4. So this rule may learn later, which these lives, cut short, cannot measure.
- A second unit was still picked in two rewarded lives (one choice of 20, and 5 of 26). Whether `better` fired there is not read. The control with twins, nothing paid, is owed.

**Next, written before it runs:** the same 13 settings, `recruited` alone, seeds 0 to 3, **24 needs**. This length is chosen having seen the lives above, so it says whether they learn at all, and does not turn the bar missed into a bar met.
*Expected:* at least 3 lives of 4 at every setting, most from need 10 to 14. *Held if so.* If a setting still falls under 3, that value is where the rule does not hold, and step 2 is not begun before it is understood.
With it the twins: `ONE` without `ONCE`, nothing paid (`leak.py`, seeds 1 and 2, as written, `MATCH` 6.48, `AGAINST` 3.52), now that the winner does not stick. *Expected:* patterns with two units, as before, and no burst of `better`.

**The twins, read (`results/s08_1_bench_twins_gpu.json`, 8 lives of 2 needs, nothing paid): as expected.** Seven patterns have two units, in 4 of the 8 lives (`ONE` alone: none as written, 3 with `MATCH` 6.48, 1 with `AGAINST` 3.52; `VETO` with `ONE`: 3, all in one life), and `better` fires in none of the 8. The control the first table lacked is there: twins, nothing paid, nothing taught. One heard is enough for the signal; no second unit picked keeps what is learned in one place.

**The longer lives, read (`results/s08_1_bench_veto_long_gpu.json`, 52 lives of 24 needs): held. 52 of 52 come to the order, 4 of 4 at each of the 13 settings; by the measure `learned`, their last six needs, 50 of 52, and 3 of 4 as written and at `PUSH` 10.8.**

- The order holds from need 10.8 ± 0.2 on (8 to 13), 10.5 ± 0.3 as written. No life loses it afterwards; the most a later need takes is 7 acts.
- The bar on lives of 16 needs stays missed: what was missing was needs, not learning, and this length was chosen knowing that.
- **The rule learns later than the first one:** need 10.5 ± 0.3 against 9.0 ± 0.4 on the same four seeds (`named`: 8.5 ± 0.3). What slows it is not traced.
- In 4 lives of 52 two units or three chose for one pattern (the store with the thing in hand each time), and these learn like the others.
- The two counts differ by two needs once the order held, not met after a single right act (as written, seed 0, need 21; `PUSH` 10.8, seed 2, need 20): the pause that ends the act was not seen, 2.5 s after the body had arrived. Traced (*Two needs lost to the bench*, below): it had come, too weak for the protocol to see.

So step 1 stands with the rule that lifts inhibition: each value may move by 20 %, nothing is taught unpaid, and twins do no harm. It is a result of the bench, on tuning seeds.

## Step 2: senses that do not matter (`2_distractors`, written on 2026-12-27 before any life of it is read)

The bench of step 1 with its second rule (`VETO`, `ONE`, `ONCE`), 40 units, and two senses more that the units hear like the others:

- **`THING`**: which of the three things this need wants, on from its onset to its end (three lines). It changes from one need to the next.
- **`TOSS`**: one side or the other, drawn by lot at the onset and at each arrival (two lines), also when the body goes where it already is: then the pattern changes and nothing has been gained, which is the case where a signal of progress could be fooled.

| World | Patterns that can be lived | Needs a life |
|---|---|---|
| neither | 6 | 24 |
| `TOSS` | 12 | 48 |
| `THING` | 18 | 60 |
| both | 36 | 96 |

`recruited` and `unpaid` in each, `named` (the four situations written, deaf to the two senses) in the last; tuning seeds 0 to 3. `drawn` is not run: it learned nothing with three senses.

*Expected:*
1. **It learns, and the needs it takes grow with the patterns**, about in proportion (prediction 2): from need 10 to 11 with neither, some 20 with `TOSS`, 30 with `THING`, 60 with both. `named` stays at 8 to 9.
2. **Nothing carries over:** the first time a known situation comes with a new value of a useless sense, the right want is first one time in four.
3. **`unpaid` learns in no life** and `better` stays silent, `TOSS` included, since without a reward every unit is worth the same. In the rewarded lives a toss can pay a useless `go`, from a unit worth little to one worth more: some lives may keep a useless act there. It is the risk of this step.
4. Units: one a pattern, 40 enough.

*Held if* 3 lives of 4 learn in each world and none unpaid. The cost read in 1 is the result as much as the lives that learn: it says what finding the situations costs when nothing says which senses matter. If it is in proportion, the next thing to build is what would let a unit leave a sense out.

**A fault found by the first trial (seed 2, two needs, Brian2).** With both senses no unit ever answered: units were picked and marked used one after another, none was written, and every choice was made with no situation behind it. Each line that is on holds back a unit not yet written, and five are on instead of three, against the same drive to write (`CALL_IN` 120). With 200 the first unit picked is written, answers and is held. The drive is now 40 a line on: 120 with the three senses, as before, 160 with one more, 200 with both. It is set by that count, not tuned on lives. *As a law:* what writes a unit has to grow with the number of senses it hears. The ±20 % read in step 1 was read at three lines and does not cover five.

**A second fault, of the bench this time (4 lives of 8 needs on the GPU, not kept as lives).** Units were recruited (17 choices of 978 made with none), but a third of the choices were made on a unit that most often stood for another pattern, always the one with the other side: when the side alone flipped, the same unit answered in 126 cases of 144, and in none of 171 for any other change. The side's two latches were both on: a pulse of 200 ms put the old side out, and it came back 200 ms later, so units were written with both. The recruiting rule is not in cause. The pulse is now 400 ms, as for the others that clear a latch; over 22 s on two seeds (Brian2) each flip changes the unit, and a pattern that comes back finds its own again.

*To be read before the table:* the same trial again. *Sound if* no unit stands for two patterns, or nearly (under 1 choice in 20), and no pattern lived more than twice is without a unit. The table is not kept otherwise.

**Read (4 lives of 8 needs, both senses, GPU): sound.** Of 1,010 choices none is made on a unit that stands for two patterns, and 14 are made with no unit, each at the first visits to a pattern. 27 to 30 patterns are lived in 8 needs, each with one unit and none with two. Nothing of the order is learned yet, as expected in so few needs. The table is running.

## Two needs lost to the bench (traced on 2026-12-27, the lives replayed number for number on the GPU)

The first run of the world with neither sense (`results/s08_2_distractors_neither_before_gpu.*`): 4 of 4 learn, from need 10.25 ± 0.48, none of 4 unpaid. In one life a need was lost at need 18, once the order held, after 67 acts. With the two needs of step 1 that makes three; none is an order lost, and none is a wrong want learned.

1. **The pause that ends an act can light in part of its cells** (step 1, seed 0, need 21; `PUSH` 10.8, seed 2, need 20). `lull` came at some 50 Hz instead of 150 to 300: what lights it is put out by it, sometimes before the whole of it holds. The network went on, ended the act and chose the right next one; the protocol waits for 50 Hz held over 100 ms, saw nothing, and gave the need up.
2. **The pause can come before the body sets off** (this run, seed 3, need 18). The body left 350 ms after the act, 100 of them spent by the protocol on reading which unit was chosen on; the pause came 50 ms before. The act was over while the body walked, a new want was chosen on the way, and the arrival, no longer awaited, was not taken in: at the store, the network went on sensing "on the way with the thing", and did the same useless act 64 times. What was first read as a second unit for one pattern is that unit, the right one for what was sensed. The same reading is likely for the 4 lives of 52 with "two units" in step 1, where it was the same pattern each time; they were not replayed.

**Repaired in step 2's protocol only** (the circuit is untouched, and step 1 and S07 stay as run): the body sets off first and the unit is read after; the next stage of the pause (`renewed`) also says that an act has ended. *What stays:* both are races in the circuit's timing of an act, which S07's circuit has too. A body slower to set off than the pause would lose arrivals.

*Expected of the four worlds, run again from the smallest:* as written above; and no need lost once the order holds for a reason other than a wrong want. Any that is will be counted apart.

## The four worlds, read (2026-12-27, tuning seeds 0 to 3, GPU): the bar is missed in the last

(`results/s08_2_distractors_{neither,toss,thing,both_recruited,both_named,both_unpaid}_gpu.*`; the last world was split by condition, to stay within its memory.)

| World | Patterns lived | Needs a life | Learn (last six needs) | Order holds from need | Acts, last six | `unpaid` learns |
|---|---|---|---|---|---|---|
| neither | 5.0 | 24 | 4 of 4 | 10.0 ± 0.8 | 4.00 ± 0.00 | 0 of 4 |
| `TOSS` | 10.0 | 48 | 4 of 4 | 25.5 ± 1.5 | 4.08 ± 0.08 | 0 of 4 |
| `THING` | 15.5 | 60 | 4 of 4 | 33.8 ± 1.3 | 4.00 ± 0.00 | 0 of 4 |
| both | 31.8 | 96 | **2 of 4** (bar 3) | 57, 82, 87, never | 4.71 ± 0.17 | 0 of 4 |
| both, `named` | 4 written | 96 | 4 of 4 | 9.3 ± 0.3 | 4.00 ± 0.00 | |

Unpaid, `better` stays silent (under 0.5 Hz after 21,571 acts of 21,572, 4 Hz after one), and the right want is first 0.84 ± 0.04, 0.73 ± 0.04, 0.74 ± 0.04 and 0.60 ± 0.01 more often with the reward, seed by seed. In the last world one of the two lives that fail had held six needs in a row from need 82 and ends at 5 acts.

1. **The needs it takes grow with the patterns, about in proportion (foretold):** 2.0, 2.6 and 2.2 needs a pattern, and some 2.4 for the three lives of the last world that come to the order. Foretold were needs 10 to 11, 20, 30 and 60. The task is no harder with the two senses: `named`, deaf to them, learns at need 9. So all of the cost is that of finding situations without knowing which senses matter.
2. **Nothing carries over, as far as it can be read.** The measure foretold (the first meeting with a new value) cannot be: every value is met in the first needs, before anything is known. *Chosen after:* while a pattern is not yet known, the right want is first about as often whether one with the same body senses is known or not (`order.py`): 0 to 0.13 in 6 of the 7 lives that have such visits with one useless sense (the seventh, 0.58, is one pattern known and missed once late), 0.11 to 0.29 with both. Chance is 0.25.
3. **A change of side is paid (a risk foretold, for another reason).** `go` where the body already is changes nothing but draws the side again, and `better` fires when the side has changed. *Corrected the same evening:* this said "where the other side is worth more". By the weights at the end, it never was: 71 ± 10 Hz after the 20 draws where both were worth the same, 33 ± 2 after the 39 where the new side was worth less. What is paid is the change (last section). One life of 4 keeps it with `TOSS`; with both senses all four do: 121 of their 207 useless acts in the last third of the life, `better` at 33 to 79 Hz when the side changed, 0 when it did not (`redraw.py`). A reward was needed for this: without one every unit is worth the same.
4. **One unit a pattern, 40 enough (foretold):** 30 to 33 used in the last world. There, in 3 lives of 4, 4 patterns were chosen on two units and 3 units on two patterns, not traced.
5. *Not foretold:* **the order is learned from its end.** In the 12 lives with a useless sense, by the first pattern to settle for good in each situation, the act next to the reward comes first (the store with the thing in hand), then the way back (at the same need in one life), then taking the thing, and setting off last (`order.py`). It is what a worth learned from the reward backward should give.
6. No need is lost once the order holds: the bench's two races are gone from these 16 lives.

**What follows.** *As a law:* needs to learn = some 2.3 times the patterns lived, so each two-valued sense that does not matter doubles them. By what was written before the runs, the next thing to build was what lets a unit leave a sense out. Whether that comes first or step 3 runs with the three senses was put to Mathias on 2026-12-27: the second shows situations found in the agent's own circuit, with the choice of senses still given; the first would lift that, on the bench. Step 3 with the three senses was chosen the same day (head of this page).

*An idea for the follow-up, not a plan, nothing run:* generalise first and split on surprise. A unit that matches all lines but one answers; if what follows is what its worth foretold, that line's veto is written and the unit leaves the sense out; if not, a new unit is recruited for the pattern. It would predict needs that grow with the patterns of the senses that matter plus the number of those that do not, not their product, and no paid draw, both sides sharing a unit.

## Do the last world's two faults mend with time? (written on 2026-12-27, before the run)

Too many patterns for the life, which longer lives should mend, and the paid draw, which they may not. *Run:* both senses, `recruited`, seeds 0 to 3, 192 needs instead of 96. Read by sixths of the life with `redraw.py`. The first 96 needs should be those already run, number for number.

*Expected (replaced before the run, see the last section: level worths do not silence the signal):* the act right in both sides of a pattern leads to the same future, so their worths come level as each is learned, a draw then brings no rise, and the useless `go` stops being paid and is worn down by its cost. So: (1) at least 3 lives of 4 end with the order; (2) `better` after a `go` on the spot that changes the side falls below 10 Hz in the last sixth, from 33 to 79 in needs 65 to 96; (3) useless acts of that kind in the last sixth are under a third of those in the third sixth. *If (2) or (3) fails* in 2 lives or more, the fault does not mend with time and the follow-up has to deal with it by itself.

## Step 3, the agent (`3_agent`; written on 2026-12-27, before any life)

*The question:* in the agent's own circuit, where the question, the way and the effectors are the network's, is the order still learned when the situations are found?

*The circuit:* S07's agent with its burst rule, its four written cases replaced by step 1's units with the second rule; 272,214 neurons, 16 units. Built on the four written cases (`named`) it is S07's circuit, connection for connection. *One fault of writing, caught before any run:* the number of units had the name of a value of the agent's libraries and replaced it without a word; the name was changed, and every connection S07's agent shares with this one was checked to be the same. The protocol is S07's with step 2's two repairs (the body sets off before the unit is read; the next stage of the pause also ends an act).

*What stays given,* more than step 1's list: **which senses the units hear**, the body's three and their opposites. The agent has others (which thing is wanted, what was seen last). Step 2 says what not giving it would cost: some 2.3 needs for each combination lived, a useless act kept where a sense changes by luck, and with two such senses 2 lives of 4. Also given: the six lines are clean, one unit is 20 cells, and which effector brings which effect.

*Conditions:* `recruited`; `named`, on the same seeds; `unpaid`; `drawn` as an extra. Lives of 24 needs, the length the bench fixed. One or two tuning seeds first, then validation seeds 12 to 19. The report's seeds (140 to 151) wait for the validation to be read.

*Expected:*
1. **`recruited` learns**, from need 9.5 ± 1.5: the bench has 10.5 against 8.5 for `named`, and `named` in the agent 7.4.
2. **Units:** 5 or 6 patterns lived, one unit each, nearly none on two patterns; 6 of 16 used at most in 7 lives of 8.
3. **Once learned**, four acts a need and at most 0.2 s a need over `named` on the same seeds: a unit answers as a case does.
4. **The needs given up** are among the first three of a life, as in S07. Any need lost once the order holds is counted apart if one of the two races of an act's end lost it (`lull` in part of its cells; the pause before the body sets off).
5. **`unpaid` learns in no life**, and `better` stays under 5 Hz after an act.
6. **The innate share does not move:** 86.7 % of the synapses, against 86.8 % for S07's agent (counted, not foretold). What the units add is 38,400 synapses written whole and 31,200 paid ones. So this step takes a choice of the designer's away without making the circuit measurably less written.

*The bar, S07's:* 7 lives of 8 of `recruited` with their last six needs all met in 4.5 acts or fewer on average, and `unpaid` in none. *If it fails:* by the units (a pattern without one, or two patterns on one), by the signal (`better` after the step forward, against S07's 37 to 47 Hz) or by the bench's races; each is read apart before anything is changed.

**The first trial (2026-12-27, seeds 0 and 1, 4 needs, GPU, not kept as lives): sound.** 8 needs of 8 met. 5 patterns lived in each life, one unit each, none on two patterns; 2 choices of 230 made with no unit, each the first of a life. No act failed to end. Nothing is learned yet, as expected in four needs. (A first try stopped on a name in the protocol that the language already uses; the circuit did not change.) The lives of 24 needs come next, on the same two seeds, `recruited` and `named`.

*How the signal is to be read with units (2026-12-27, before these lives; the coordinator's recount, checked with S07's `stretches.py`).* A mean over a life mixes when the order comes with how high the signal then goes. From twelve needs after the order holds, `better` after `go`, `take`, `back` is 49 ± 3, 53 ± 2, 41 ± 1 Hz in S07's agent, and 74 ± 3, 68 ± 3, 38 ± 3 on the bench with units (step 2, no useless sense). So units raise it after the first two steps, and standing still stays unpaid. A rate of 60 to 95 Hz after `go` is therefore not, here, the sign of a signal too strong; `better` after an act that changes nothing, once the order holds, is. *A cause proposed and refuted:* that a unit drives the worth harder than a case. On the bench, held steady at the starting weights (Brian2, 2 seeds with units, 1 with cases), the synapses onto `worth` are driven at 137 and 138 Hz and `worth` fires at 27 Hz in both. What raises the signal is not traced.

**The first lives of 24 needs (2026-12-27, seeds 0 and 1, GPU, `results/s08_3_agent_tune_recruited_gpu.*`): both learn.** The order holds from need 11 in both, foretold 9.5 ± 1.5; every need is met (48 of 48), the last six in 4.00 acts; 5 patterns, 5 units, none on two patterns. `better` after `go`, `take`, `back` over needs +6 to +11 from there: 74, 71, 52 Hz; nothing is paid after the 281 acts that change nothing, but all of them are early.

*A probe, written before it runs:* two lives that keep the order make no wrong act late, so they do not say whether standing still would be paid once the worths are high, which is how the signal fails when it is too strong. `PROBE=18`: from need 18 on, the world leaves one right act a need unanswered (`take`, `back`, `use` in turn). Lives of 30 needs, `recruited` and `named`, seeds 0 and 1. *Expected:* `better` under 5 Hz after such an act in both, the store with the thing included, and the act done again at once. (Made exact before the read: the mean over the acts of each situation, not each act. S07's lives without the burst rule hold 303 late acts at the store that change nothing, with written cases: 0.6 Hz on average after `take`, 7.4 at most.) *If it is paid* with units and not with cases, the signal has moved with the units and is looked at before any validation life.

**A sixth unit, that no choice is made on (seen by the coordinator in the two lives' weights, 2026-12-27).** In each life one unit more has learned a worth, 5.92 and 5.94, with its four wants still at the start (2.0). It should be the one that answers on the way with the thing in hand, a pattern lived for the seconds of every walk back and never at a choice. The unit that answers during each walk is read from the probe on, and `written` counts the units written in a life, beside `units`, those chosen on; both are set before the validation. *Prediction 2 is so made exact:* 5 units chosen on, 6 written, in 7 lives of 8.

*What it means, if that is the unit.* S07 gave the thing in hand one situation until the store; the network makes two of it, at the thing's place and on the way, each with its own worth. The designer had not told them apart. *As a law:* one unit for each pattern of the senses held long enough for one to be written, the walks included. The way there gets none of its own, since its senses are those a need starts with.

*What follows for the signal.* `back` is two changes with units (leaving the thing's place, reaching the store), and the read after the act holds the second alone; with cases it is one. So 52 against 36 Hz is not like for like; `go` and `take` are. *A prediction, unread in lives that keep the order:* a step back from the store passes the unit of the way (worth 5.9) to the thing's place (6.0), both worth more than the store (4.85), so with units it should be paid on arriving. With cases that change comes at the departure, outside what is read.

**`named` on the same two seeds (`results/s08_3_agent_tune_named_gpu.*`):** both learn, from needs 8 and 9, 4.00 acts, every need met. `better` over needs +6 to +11: 62, 59, 36 Hz, against 74, 71, 52 with units. So units cost some 2.5 needs here, as on the bench (2.0).

## What the signal pays once the worths are high: the change itself (2026-12-27, bench, Brian2)

*The question,* put by the coordinator: with units `better` is higher at equal weights; is it the moment of change? *The read (`change.py`):* on step 1's bench, every worth set at its cap and nothing learned, so that no change is a rise; choices then come by chance. 60 s on seeds 0 and 1, `named` and `recruited`, over the changes between two situations already known.

| | Changes | Old and new both drive `worth` | `better`, 300 ms from the change |
|---|---|---|---|
| cases | 9 | 66 ± 2 ms | **58 ± 3 Hz** |
| units | 10 | 75 ± 3 ms | **69 ± 4 Hz** |

**Read again on more changes, the directions apart (`python change.py run results/s08_1_bench_change.json`, seeds 0 to 11, 60 s each; `results/s08_1_bench_change.*`).** This is the read the law rests on; the one above was the first, on seeds 0 and 1, which are in both.

| `better`, 300 ms from the change | All | Forward | Back | Sideways | Both drive `worth` |
|---|---|---|---|---|---|
| cases | **58 ± 1 Hz** (44) | 52 ± 1 (22) | 63 ± 1 (22) | none | 65 ± 1 ms |
| units | **68 ± 1 Hz** (44) | 66 ± 2 (17) | 72 ± 2 (15) | 63 ± 2 (12) | 74 ± 1 ms |

(Standard errors over the changes.) None of the 88 changes is under 20 Hz. 

*Chosen after reading the file (by the coordinator, counted again here):*
- **`better` follows the overlap, on one line for cases and units:** -22.5 + 1.23 Hz for each ms both situations drive `worth`, over the 56 to 90 ms read (r = 0.92 with cases, 0.93 with units, 0.95 together). Arrivals and departures leave nothing beyond the line (under 1 Hz).
- **The direction has nothing of its own.** Back is over forward with cases (11.6 ± 1.1 Hz life by life) because the steps back were departures and nearly all the steps forward arrivals, and leaving a place overlaps longer (69 against 61 ms). With units, where both directions hold both, arrivals are paid 69 and departures 67 Hz.
- **The 10 Hz of units over cases is the same line:** 8 ms more of overlap. A unit takes over later, and that is the whole of it.
- *A prediction, not a result:* the line reaches zero near 18 ms, well under what was read. A sturdier signal that brings the overlap under some 20 ms should no longer pay a change between two situations worth the same.

- **Between two situations worth the same, the signal fires as much as after a step forward in a life.** For some 70 ms the old situation and the new one drive `worth` together, it goes from 145 to 200 Hz, and `better` takes that for a rise. S06's repair (nothing is paid while a situation is new) covers the first part of it only.
- **The coordinator's guess holds:** a unit takes over a little later than a case, both drive for longer, and the burst is larger by 11 ± 5 Hz in the first read, 10 ± 2 in the second. In the lives the difference is 12 to 16. What the store's lower weight on the bench comes from is not read.
- **So the 50 to 75 Hz after each step late in a life are, for the most part, not a rise of worth.** The two are not told apart in the lives. What the order is learned from is earlier, when the situations are worth little and the overlap brings little: unpaid, the signal is silent.
- *As a law:* once situations are worth much, any act that changes the situation is paid, forward, back or sideways, in proportion to the level; an act that changes nothing is not.
- **What it corrects.** The useless `go` of step 2 (point 3 there). And the prediction for the lives of 192 needs, written on the ground that level worths silence the signal: they do not. *Replaced, before the run:* the useless `go` does not fade. In the last sixth `better` after a change of side is still over 30 Hz, and at least 3 lives of 4 still make that act; so longer lives mend the number of patterns and not this.
- **What it threatens.** In the agent with the three senses no useless act changes the situation where the order is kept, but a step back does, and is foretold paid. A sturdier signal has to deal with the overlap first: either one situation puts the other out before it drives the worth, or nothing is paid until one alone is left.

## The probe late in a life, with units (2026-12-27, seeds 0 and 1, 30 needs, GPU, `results/s08_3_agent_probe_recruited_gpu.*`)

- **Standing still is not paid.** After a right act the world left unanswered, from need 18 on, `better` is 0.6 Hz on average after `take` (8 acts, 1.6 at most), 0.6 after `back` (8, 1.8), 0.0 after `use`, at the store (8). Foretold: means under 5 Hz. The right want comes again at once 24 times of 24, and every need takes the five acts it then needs.
- With the section above, the signal's account once situations are worth much: paid for any change of situation, silent for none.
- **The sixth unit is the one of the way back with the thing.** It answers in 31 and 28 of the walks read there (5 walks more had none yet), is never chosen on, and is worth 5.99 in both lives. The way there answers with the unit a need starts on. Six units are written in each life, five chosen on.
- These lives are not the two above number for number (what is read changed): two more that learn, from needs 11 and 12, before the probe begins.

The validation is started on this: seeds 12 to 19, 24 needs, `recruited`, `unpaid`, `named`, in jobs of four lives.

**The same probe with written situations (`results/s08_3_agent_probe_named_gpu.*`):** 1.6 Hz on average after `take` (8 acts, 7.0 at most), 0.9 after `back` (2.2), 0.0 after `use`; the right want again at once 24 times of 24. Units and cases alike: standing still is not paid.

## The same read in the agent (question and prediction written 2026-12-28, before it runs)

*Question:* the bench has no walk of seconds. In the agent, once every situation is worth its cap, is `better` paid at each change of the senses, leaving a place and arriving, forward and back, and silent after an act that changes nothing? `3_agent` with `CHANGES=1`, every worth at its cap and nothing learned (as `change.py`), so choices come by chance: `recruited` and `named`, seeds 0 to 3, 6 needs, GPU, some 20 minutes. *`better` is read over the 300 ms from leaving, and over the 300 and the 600 ms before the pause that ends an act* (a read covers the time before it is made).

*Expected, by the bench's law:*
1. **Units:** paid at every change of the senses, leaving included: over 20 Hz on average in each kind of change, a step back (the store left with the thing, then the thing's place reached) as much as a step forward.
2. **Cases:** paid where the case changes: reaching a place with empty hands, leaving it, reaching the store with the thing, leaving it with the thing. Silent on leaving the thing's place with the thing and on coming back to it, since S07 gave both one case.
3. **An act that changes nothing:** under 5 Hz on average, both.
4. **The overlap** (added before the run): read from the summed rate of the situations over the same windows, against one alone; between the kinds of change, the means of `better` rise with it, correlation over 0.8.

The sharpest line is in 2: with cases, senses that change with no change of case are not paid. It tells a change of situation from the senses moving.

**Read (2026-12-28, seeds 0 to 3, 6 needs, GPU; `results/s08_3_agent_change_{recruited,named}_gpu.*`, `change_agent.py`): the signal pays a change of situation, not a change of the senses.** `better`, Hz ± standard error over the acts (their number); in brackets, the ms both situations drive `worth`.

| The senses change | cases | units |
|---|---|---|
| nowhere → at the thing | 49 ± 2 (42) [54] | 63 ± 4 (39) [63] |
| the thing taken | 56 ± 2 (20) [61] | 58 ± 6 (22) [60] |
| arriving at the store with it | 48 ± 2 (32) [53] | 57 ± 4 (37) [55] |
| leaving the thing's place, empty hands | 65 ± 1 (21) [68] | 67 ± 2 (17) [68] |
| **leaving the store with it (a step back)** | **65 ± 1** (17) [69] | **57 ± 5** (18) [60] |
| *arriving at the store, empty hands* | **1.3 ± 0.3** (36) [0] | 52 ± 5 (28) [54] |
| *leaving the store, empty hands* | **0.9 ± 0.3** (34) [-1] | 63 ± 1 (28) [67] |
| *leaving the thing's place with it* | **1.8 ± 0.5** (32) [0] | 54 ± 5 (37) [56] |
| *coming back to the thing's place with it* | **0.6 ± 0.2** (18) [0] | 60 ± 5 (20) [60] |
| nothing changes, first act of a need left out | 1.0 ± 0.1 (757) | 1.0 ± 0.1 (784) |

- **In italics, the four changes that S07 gave one case.** The same body makes the same move: with cases nothing is paid, 2 Hz at most on average; with units each is paid, 52 to 63 Hz, since each pattern has its own unit. All four predictions hold.
- **`better` follows the overlap**, the law of the bench: between the kinds where the situation changes (5 acts or more), the correlation is 0.999 with cases (5 kinds) and 0.92 with units (9), foretold over 0.8. (*Corrected:* this said 1.00 and 0.97 over ten kinds, some of them no change of situation.) *The line's numbers are not shown to be the bench's:* the agent's kinds sit 3 to 13 Hz above it, but the overlap is not measured alike (here the net excess of the summed rate over 300 ms, from which a gap takes away; there the excess bin by bin, never under zero), and one is the GPU, the other Brian2.
- **A step back is paid as a step forward**, in the agent too, with cases and with units.
- *Not foretold:* the first act of a need that changes nothing is paid, 19 ± 4 Hz with cases (13 acts), 68 ± 11 with units (11), 297 at most in a unit life's very first act. A need's start is itself a change; not traced further. *In a life:* once worths are high, the first want of a need is paid by the need's start, whatever it is. Where the order is kept that want is `go`, the right one; a wrong one made late would be paid there too. Here the worths are at the cap from the first need, which no life has.
- *And with units,* the first time a pattern is met its arrival is paid 15 Hz (18 arrivals) against 65 ± 1 after (130): S06's repair, nothing is paid while a unit is new.
- The protocol's reads for this (`CHANGES=1`) are in `3_agent` since 2026-12-28, after the report; off as written, the circuits' fingerprints unchanged.

## The validation of the agent (seeds 12 to 19, 24 needs, GPU, 2026-12-27 and 28): the bar is passed

`results/s08_3_agent_validation_{recruited,named,unpaid}_{12,16}_gpu.*`. Means ± standard error over 8 lives.

| | `recruited` | `named` | `unpaid` |
|---|---|---|---|
| Learned (last six needs met, 4.5 acts or fewer) | **8 of 8** (bar 7) | 8 of 8 | **0 of 8** (bar 0) |
| The need from which the order holds | 10.5 ± 0.4 | 7.5 ± 0.4 | none |
| Acts a need, last six | 4.06 ± 0.06 | 4.00 ± 0.00 | 18.7 ± 0.7 |
| Seconds a need, last six | 14.6 ± 0.5 | 14.4 ± 0.5 | 36.8 ± 1.0 |
| Needs met, of 192 | 184 | 186 | 174 |
| Units chosen on; written | 5.6 ± 0.3; 6.1 ± 0.1 | 4 cases | 5.9 ± 0.1; 6.0 ± 0.0 |

**What finding the situations costs,** seed by seed: 3.0 ± 0.5 needs more before the order holds, then 0.20 ± 0.10 s a need. `better` at needs +6 to +11 after `go`, `take`, `back`: 83, 70, 52 Hz (seeds 12 to 15) and 81, 67, 52 (16 to 19) with units; 54, 62, 36 and 54, 60, 33 with cases. Without a reward it is 0.1 Hz at most after any act.

**The predictions:** 1 holds (10.5; foretold 9.5 ± 1.5). 2 holds as first written (6 units used at most in 7 of 8) and **fails as made exact** (5 chosen on, 6 written, in 7 of 8): 4 of 8. 3 holds on its edge (0.20 s, foretold 0.2 at most). 4 fails by one need: the 8 needs lost are among the first four of a life, not the first three; none was lost once the order held, in 116 needs, and all were given up at the end of their time, none by the races of an act's end.

**A choice made while the unit of another situation answers** (`stale.py`). 5 choices of 2,236, in 2 lives of 8; with cases 0 of 1,835 on the same seeds. (*Withdrawn after the report:* this was called what found situations cost. The report has it with written situations as often: next section.) Two kinds: the unit of the way back holds on at the store, once for three choices in a row (seed 12), or the unit of a place left earlier answers there (seed 19, need 22). All are arrivals at the store. Where no unit takes over nothing is paid, though the senses changed: `better` after the `back` that led there is 0.0 Hz at seed 12 need 6 (18.9 and 42.9 in the needs around) and seed 19 need 16 (40.2 the need before, 68.4 at the second `back`), as the read of the change foretells. `unpaid` has 3 of 4,634, in one life: the slip does not need the reward.
- Seed 12, need 6, at the store, on the unit of the way back: `take`, `take`, `back`, not paid (0, 0, 8 Hz).
- Seed 19, need 16, at the store, on the same unit: `go`, back to the thing's place, **paid at 50 Hz**: the step back foretold for units, seen once. That unit ends with `go` at 7.5 against 1.2 to 1.8 for its other wants, so the slip can write itself in; the weights are read at the end only, so what this one act did is inferred.
- Seed 19, need 22, at the store, on the unit of the thing's place: `back`; then a second unit is written for the store, whose wants are not learned, and two more useless acts follow. None paid.

*Corrected:* this said 2 needs of the 116 lived after the order held took acts too many. It is 12 of 116 (1 to 3 acts), nearly all in the first six, where the order is still settling; with cases 7 of 140. From the seventh need on it is 1 of 68, seed 19's need 22, and 0 of 92 with cases. Seed 19 counts as learned on the edge itself: 27 acts in its last six needs, 4.5.

**A rule of the world met here, and S07's too:** a need's start clears the hand and the senses and leaves the body where it is. After a need lost at the thing's place, the next one begins there sensing `nowhere`; `take` then works, and the senses say `holding, at no place`, the pattern of the way back, until the next walk. Needs begun so: `recruited` 4, in 4 lives (12, 15, 16, 19), the thing then taken at once in 3 of them; `named` 5, in 5 lives (12, 15, 16, 18, 19), 2; `unpaid` 11, in all 8 lives, 9. So it is met with cases as with units; with units it adds the unit of the way back to those chosen on (seeds 15, 16, 19). Not repaired before the report (`docs/tech_debt.md`).

## The report's predictions (written on 2026-12-28, before it runs; drawn from the validation)

Seeds 140 to 151, twelve lives a condition, 24 needs, `recruited`, `named`, `unpaid`, the circuit as validated. *The bar is the one written before any run (section "Bar"):* **at least 10 lives of 12 `recruited` learned, `unpaid` none, and `recruited` beyond `unpaid` by over 2 standard errors on the right want first, seed by seed** (0.73 ± 0.02 in the validation). *One clause of it is not carried over, said before the run:* "none with `frozen`". The agent's step was planned without that condition; the floor was read on the bench only (0 of 4), and with the reward withheld nothing is paid at all.

**`drawn`, the lesion of what S08 adds, runs after the three conditions** (it was left as an extra by mistake): one tuning life first (seed 0), since it has never run in the agent, then seeds 140 to 151. *Expected of the tuning life, before it runs:* the order does not come to hold in 24 needs, and the right want is first in under half of the last visits, as on the bench (0 of 4; first 0.22 ± 0.02). *The prediction for the twelve is written after that life and before them.* If `drawn` learns as surely as `recruited`, that is the result, and the simpler version is kept.

1. **`recruited` learns** in 11 or 12 lives of 12, from need 10.5 ± 1.5 on average; `named` in 12 of 12, from 7.5 ± 1; units cost 3 ± 1 needs, seed by seed.
2. **Lives on the wrong side of `learned`'s edge: 0 or 1 of 12.** A slip costs 2 or 3 acts and comes in some 2 needs of 116 once the order holds, so about 1 life in 10 has one in its last six needs; it takes four acts too many there, two slips or a longer one, to fail.
3. **Units** (*changed after the validation, where the exact form failed*): 6 written in 10 lives of 12 or more; 5 chosen on in about half the lives, 6 or more in the others. The two sources: a stale unit in 3 lives of 12 (2 of 8 here; 1 to 6 would not surprise), a need begun at the thing's place in 4 or 5 (3 of 8; 2 to 8).
4. **Stale choices:** under 1 % with units, none with cases.
5. **Needs lost:** all in the first five of a life; once the order holds, 2 at most over the twelve lives.
6. **`unpaid`:** 15 acts a need or more at the end, `better` under 1 Hz.
7. **Seconds a need** at the end: 0 to 0.4 more than `named`, seed by seed.

## The report (seeds 140 to 151, 24 needs, GPU, 2026-12-28): the bar is passed

`results/s08_3_agent_report_{recruited,named,unpaid}_{140,144,148}_gpu.*`, the circuit as validated (fingerprints `recruited` and `unpaid` 9ad79eaf6479, `named` 886a9500f77b). Means ± standard error over 12 lives.

| | `recruited` | `named` | `unpaid` |
|---|---|---|---|
| Learned (last six needs met, 4.5 acts or fewer) | **12 of 12** (bar 10) | 12 of 12 | **0 of 12** (bar 0) |
| The need from which the order holds | 10.6 ± 0.2 | 7.7 ± 0.3 | none |
| Acts a need, last six | 4.01 ± 0.01 | 4.00 ± 0.00 | 21.3 ± 1.0 |
| The right want tried first, last six | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.25 ± 0.02 |
| Seconds a need, last six | 13.6 ± 0.5 | 13.4 ± 0.5 | 39.7 ± 1.4 |
| Needs met, of 288 | 282 | 279 | 266 |
| Units chosen on; written | 5.5 ± 0.2; 6.1 ± 0.1 | 4 cases | 5.8 ± 0.1; 6.0 ± 0.0 |
| `better` at needs +6 to +11 after `go`, `take`, `back` (Hz) | 80 ± 2, 68 ± 3, 51 ± 2 | 52 ± 4, 64 ± 2, 35 ± 1 | 0.0 at most after any of 7,131 acts |

Acts and seconds a need are over the needs met. `unpaid` lost 5 of its last 72: over all of them it takes 22.5 ± 1.3 acts.

**The bar's three clauses hold:** 12 lives of 12 (10 asked), `unpaid` in none, and the right want first beyond `unpaid` by 0.74 ± 0.02, seed by seed (over 2 standard errors asked).

**What finding the situations costs,** seed by seed: 2.9 ± 0.3 needs more before the order holds, then 0.17 ± 0.03 s a need.

**The predictions:** 1 holds. 2 holds: no life on the wrong side of the edge (the slip rate it was drawn from was miscounted: correction above). 3 holds: 6 units written in 11 lives, 5 chosen on in 6 of 12; the sources are a choice on another's unit in 3 lives, a need begun at the thing's place with the thing then taken in 3 (4 or 5 foretold, 2 to 8 allowed). **4 fails for cases:** none was foretold, there are 5. 5 holds: the 6 needs lost are among the first three of a life, none once the order held. 6 holds. 7 fails by one seed: 0.17 on average, but 0.43 s in seed 142 (0.4 at most foretold), the life with the late slip.

**Choices on another situation's unit are not a cost of finding the situations.** With units 3 of 3,230, in 3 lives; **with cases 5 of 2,790, in 2 lives**; `unpaid` 4 of 7,397, in 2. With the validation: 8 of 5,466 with units (5 lives of 20), 5 of 4,625 with cases (2 of 20). So few, and several in a row in one need, that no difference can be told.
- With cases: seed 150, need 2, at the store, four choices in a row on the case of the thing in hand (`take` three times, then `use`, right); seed 144, need 15, the same case, `back`, 0 Hz.
- With units: seed 142, need 19 (`back`, 1 Hz; a second unit is then written for the store); seed 146, need 5 (`back`, 0 Hz); seed 150, need 24, on the unit of the way back: `use`, right and rewarded, so that unit now holds the right want for the store (4.96 against 2.0). A slip can mend itself as it can write itself in.
- Late in a life, from the seventh need after the order holds: 1 need of 101 took an act too many with units, 1 of 136 with cases.

**The rule of the world** (a need begun at the thing's place sensing nowhere, after a lost one): `recruited` 5 needs in 4 lives, `named` 6 in 5, `unpaid` 13 in 11.

## The lesion in the agent: units drawn by lot (`drawn`)

**One tuning life (seed 0, 24 needs, 2026-12-28, `results/s08_3_agent_tune_drawn_gpu.*`):** as expected, the order never holds. 8 needs met of 24, the right want first in 0.18 of the last visits, `better` silent after every act. From need 13 on, with empty hands away from the thing, the agent wants `use`, the last act of the errand, 476 times of 598. *A likely reason, not tested:* a unit that answers in several situations is paid in one of them and votes in the others.

**The prediction for the twelve (written before they run; seeds 140 to 151, 24 needs, a job a life, since a life that locks makes over a thousand acts):**
1. The order comes to hold and stays in none of 12 lives; one would not surprise, two would.
2. The right want first: under 0.35 over the last six needs, and `recruited` beyond it by over 2 standard errors, seed by seed.
3. Fewer needs met than with the reward withheld (266 of 288): under 192, two thirds.
4. In 8 lives of 12 or more, `use` is over half of what is wanted with empty hands away from the thing, from need 13 on.

**Read (2026-12-28, `results/s08_3_agent_report_drawn_*_gpu.*`, fingerprint 2268fa600222): it learns in no life of 12, and all four predictions hold.**

| 12 lives | `recruited` | `unpaid` | `drawn` |
|---|---|---|---|
| Learned | 12 | 0 | **0** |
| The right want tried first, last six | 1.00 ± 0.00 | 0.25 ± 0.02 | 0.23 ± 0.02 |
| Acts a need, all of the last six | 4.01 ± 0.01 | 22.5 ± 1.3 | 49.9 ± 1.6 |
| Needs met, of 288 | 282 | 266 | **101** |

`recruited` is beyond it on the right want first by 0.77 ± 0.02, seed by seed. `use` is 76 ± 2 % of what is wanted with empty hands away from the thing from need 13 on, 64 % at least, in 12 lives of 12.

- **Where it is stuck: at the store, empty hands, wanting `use`** (4,989 of the 6,355 choices made there from need 13 on). One of the units that answer there hears "at the store" and "not at the thing": it answers as well at the store with the thing, where `use` is what the reward pays. That is what a unit shared by two situations costs, and what a unit written on the whole pattern avoids. (Read from the weights and the choices; no lesion of that unit was run.)
- **`better` never fires after an act** (0.0 Hz at most, 13,919 acts), only at the reward (197 Hz): the situations end worth 0.7 to 2.1, against 4.7 to 6 for the situations of the errand with found units, so nothing but the last act is ever paid.
- *What it does not say:* the settings are those of `recruited`, not tuned for `drawn`. It shows that units drawn by lot do not do in the place of found ones, not that no setting would.

*If two or more lives learn,* the units drawn by lot are not a clean lesion in the agent, and the page says so; if as many as `recruited`, the simpler version is kept.

## Is the order kept over 48 needs? (prediction written on 2026-12-28, before the run)

`recruited`, validation seeds 12 to 19, 48 needs, the circuit as reported. *Compared with* S07's lives with written situations on the same seeds and at the same length (`results/s07_2_agent_burst_gpu.*`: 8 of 8 learned, none lost the order). The protocol differs by the two repairs of S08's step 2 (the end of an act is also seen by the next stage; the body sets off before the unit is read). *The first 24 needs should be the validation's own lives, number for number.*

*A slip* is a need, from the seventh after the order holds, that takes over 4 acts or is not met. *A life has kept the order* if its last six needs are met in 4.5 acts or fewer on average.
1. **7 lives of 8 or more keep it.**
2. **Slips:** 1 need of 68 in the validation, so some 4 of the 260 or so lived here; 1 to 8 would not surprise. In 4 lives at most.
3. **A slip that wrote itself in** (seed 19, `go` on the unit of the way back): it is made again only if that unit answers at the store again, so once at most in the 24 needs added; if it answers there, the want is `go`.
4. **No useless want climbs,** as S07's did without the burst rule: at need 48 the strongest wrong want on the store's unit is under 3.

**Read (2026-12-28, `results/s08_3_agent_kept_{12,16}_gpu.*`, fingerprint 9ad79eaf6479): 8 lives of 8 end with the order, but not without slips. The first two predictions hold, the last two do not.** The first 24 needs are the validation's, act for act, in the eight lives.

| Seeds 12 to 19, 48 needs | situations found | situations written (S07) |
|---|---|---|
| Lives that end with the order | 8 of 8 | 8 of 8 |
| Slips, of the needs from the seventh after it holds | **7 of 260** | 0 of 278 |
| Lives with a slip | 2 | 0 |

1. *Kept in 7 or more:* **holds**, 8 of 8.
2. *1 to 8 slips, in 4 lives at most:* **holds**, 7 in 2 lives (seeds 17 and 19).
3. *A slip that wrote itself in is made again once at most:* **fails.** Seed 19's `go`, on the unit of the way back, is made at needs 16, 32, 36, 38 and 48: four times in the needs added, not one. The want is `go` each time, as foretold. It costs two acts, the way there and back, and it is paid each time (`better` 56 to 66 Hz), so nothing wears it out.
4. *The strongest wrong want on the store's unit under 3 at need 48:* **fails as written**, 4.5 to 5.4 in 7 lives of 8. The limit was set without looking at the lives already kept: these wants were written before need 6, and none moves by more than 0.01 from there to need 48. The right one goes from 7.0 to 7.7 at need 6 to 6.3 to 7.2 at need 48. So no wrong want climbs, which is what the prediction was for.

**One slip costs a whole need** (seed 17, need 31): at the store with the thing, the unit of the way back answers in the place of the store's, and `take`, which does nothing there, is wanted 69 times in a row until the need is lost. The next need is met in 4 acts, and so are all those after it. That unit had never been chosen on: its four wants stood at 2.0; `take` is at 6.0 afterwards, and still at need 48, so this slip can come back too. *A likely reason, from the circuit and not tested:* the unit that answers holds itself until no unit knows the pattern of the senses; at the store with a useless act nothing changes, so nothing makes it let go.

**All seven slips are the same fault,** a choice made while the unit of another situation still answers (79 choices of 3,081 here, 69 of them in that one need). Over 24 needs it was no more frequent with found situations than with written ones (8 choices of 5,466 against 5 of 4,625). Over 48 it is seen with found ones only. *All the lives there are, by needs with a slip after the order holds:* found, 8 of 361 in 3 lives of 20 (17, 19 and the report's 142); written, 1 of 933 in 1 life of 40 (S07's 20 lives of 48 needs, 0 of 705; `named`'s 20 of 24 needs, 1 of 228, seed 144). By lives that is p = 0.10: not established. S07's runs also lack step 2's two repairs and did not keep which unit answered. **What is new is its price:** with found situations the unit left behind can be one that was never chosen on, with nothing learned to do.

(`stale.py` now takes as a unit's own pattern the one it answers in the most needs, not in the most choices: the 69 choices had made the store that unit's own. The counts already given do not change.)

**How `take` climbed in seed 17, under the burst rule.** Over the 69 acts `better` is at 1.4 Hz on average and 7.1 at most, and the want goes from 2.0 to 6.0 (no bound: the weights stop at 8). The rule asks for a burst of the *wanting* cells: a spike of `go` lays its mark only when its cell has fired over 5 times of late. It asks nothing of `better`: each of its spikes pays the marks there, however few they are. So the rule keeps out the wants that lost the race, not a trickle of pay to the one that won. The size fits: one act paid at 50 Hz moved seed 19's `go` by 5.5; 69 acts at 1.4 Hz are some 100 Hz of one act in all, and moved `take` by 4. *Law, from two cases:* what counts is the pay summed over the acts, so an act that changes nothing, repeated in a situation worth much, writes itself in. This is S07's strong side met inside a life.

**What a slip costs is what is written on the unit left behind.** On the unit of the way back: `use` (seed 150), nothing; `go` (seed 19), two acts, paid again; a want that changes nothing at the store (`take`, seed 17), up to the whole need, since the unit can then hold itself. That unit is the network's own: with written situations the way back is not one apart, and what is left behind at the store is "thing in hand", whose want is `back`: one useless act once it is learned (seed 144), four choices in a row before (seed 150 of `named`).
- *Slips are not all that writes on it.* In 5 lives of 20 one want of that unit is at 6.7 to 7.5 although no choice was ever made on it (`back` in four, `go` in seed 142). How is not traced. `back` changes nothing at the store either, so these lives carry the same risk; the hold has lasted from 1 choice to 69, and what sets its length is not known.

- *It comes with the length of the life.* Of the eight lives of 48 needs, 2 have a want near 6 or over on that unit at need 24 (12, 19) and 6 at need 48. In 15, 16 and 18 `back` rose between needs 25 and 48 with no choice on that unit in that time (2.0 to 7.4, 4.5 to 6.0, 2.0 to 7.5), each time between two reads six needs apart. In the report's twelve, 6 are at 6.7 or over at need 24. *A guess, not tested:* the want in force during the walk lays a mark as that unit comes on, and the arrival pays it; `back` is then what one expects. It does not say why it comes late and in one step. A repair of the handover would have to read this first.

## Closed as reported (2026-12-28); what was not run

**The lives of 192 needs with both useless senses: not run on 2026-12-28** (run since: below), the GPU having gone to the next threads on 2026-12-28.
- *What they would read:* whether a longer life mends the number of patterns (2 lives of 4 learn in 96 needs), and whether the useless `go` fades.
- *Prediction, standing:* the useless `go` does not fade. In the last sixth `better` after a change of side is still over 30 Hz, and at least 3 lives of 4 still make that act. The first 96 needs should be those already run, number for number.
- *Command:* `S08_SEEDS=0:4 THING=1 TOSS=1 NEEDS_MET=192`, `python -m proto.lif.lang run experiments/emergent/s08_found_situations/2_distractors --gpu --only recruited --save OUT.json`, then `redraw.py OUT.json --parts 6`. For the wants along the life, `WEIGH=16` too. No cap on a life's acts there: `MOST_ACTS` is in S07's bench only.
- *Estimate:* some 2 h 30 of GPU and up to 8 GB (71 minutes and 4.2 GB for 96 needs).

- *Run on 2026-12-30 with seeds 0 to 7, not 0 to 3* (written before the run; a batch of 8 costs little more on a rented card). The prediction above is judged on seeds 0 to 3, as written; seeds 4 to 7 are given beside, with the same thresholds: `better` over 30 Hz in the last sixth, and the useless act still made in at least 6 lives of 8.

**Read on 2026-12-30** (`results/s08_2_distractors_both_192_gpu.*`, 8 lives in one batch on a rented RTX 3090: 82 minutes, $0.23). Both useless senses, situations found; means and standard errors over the 8 lives, by sixths (32 needs each).

| Needs | 1-32 | 33-64 | 65-96 | 97-128 | 129-160 | 161-192 |
|---|---:|---:|---:|---:|---:|---:|
| met, of 32 | 27.9 ± 0.7 | 32 | 32 | 32 | 32 | 32 |
| acts a need met (4 is the order alone) | 22.2 ± 0.7 | 11.5 ± 0.3 | 5.6 ± 0.2 | 5.1 ± 0.2 | 5.2 ± 0.2 | 5.0 ± 0.1 |
| needs met in exactly 4 acts | 0.01 ± 0.01 | 0.12 ± 0.02 | 0.45 ± 0.02 | 0.51 ± 0.05 | 0.48 ± 0.05 | 0.53 ± 0.04 |
| useless `go`, all lives | 410 | 226 | 254 | 263 | 282 | 243 |
| other wrong acts, all lives | 5455 | 1673 | 154 | 13 | 23 | 22 |

- **The prediction holds: the useless `go` does not fade.** On seeds 0 to 3, `better` after a change of side is at 42 to 57 Hz in the last sixth (foretold over 30), and 4 lives of 4 still make that act (foretold at least 3). On seeds 4 to 7: 44 to 48 Hz, 4 of 4. Over the eight, 49 ± 2 Hz, and about one such act a need from need 33 to the end. After a `go` that leaves the side as it was, `better` is at most 4 Hz.
- **A longer life does mend the number of patterns.** The other wrong acts end: 154 between needs 65 and 96, 13 between 97 and 128, and none in the last sixth in 6 lives of 8. Every need from the 33rd on is met.
- **But by its bar the bench does not learn better:** the last six needs take 4.5 acts or fewer on average in 2 lives of 8 (2 of 4 at 96 needs). Nearly all that is missing is the useless `go`: 243 of the 265 acts too many in the last sixth. All eight lives hold the order for six needs in a row at some time, from need 83 ± 5 on, and lose it again to that act.
- *As a law:* what comes from too many patterns goes with practice, what is paid by mistake does not. More experience is no repair for the second; the handover between two situations is.
- *Corrected on 2026-12-31:* the false pay is there, but it is not what makes the useless act last. 835 of the 846 wrong acts of the second half are in 27 situations locked on one act, written by the pay of the act that follows; S13 took the false pay away and the act stays ([S13](s13_steady_signal.md), "The two-senses world at equal length").
- **The first 96 needs are those of the shorter run, number for number,** on the 4 seeds the two share: every act, time and rate. That run was made on the RTX 4070, this one on a machine whose GPU Lium reported as faulty seven minutes after it was rented.

**Open, Mathias's to choose:** the synthesis of S06 to S08; a repair of the handover between situations (a sturdier signal, a unit that lets go), in S07's agent and S08's together; learning to leave a sense out. *Not traced:* what writes a want on a unit never chosen on, and what sets the length of the hold.
