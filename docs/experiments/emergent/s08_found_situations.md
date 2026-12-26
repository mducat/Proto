# Experiment S08: the situations found, not named (`experiments/emergent/s08_found_situations/`)

**State (2026-12-26): the bench is being developed, nothing learned yet to report.** Chosen by Mathias after S07: "Situations trouvées, non nommées". In S07 the agent learned which act to want in each of four situations, but the four situations were written by hand. Here no cell is assigned to one: cells recruit themselves on what the agent lives, and the order is learned on top.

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

Each step is developed on tuning seeds, validated once (12 to 19), and the last one that holds is reported once.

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
