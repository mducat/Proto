# Experiment S09: the agent's memory on cells nobody assigned (`experiments/emergent/s09_recruited_memory/`)

**State (2026-12-28): step 1 reported on 12 new seeds (152 to 163, GPU; not checked on Brian2): the bar is passed. With where to go asked of the recruited store, 11 lives of 12 end with the errand's order (bar 9), 12 of 12 with the answer played, 0 of 12 with the reward withheld, 0 of 12 with the store's lesion, where no need is met. The store names the right place in 0.96 ± 0.01 of the questions (982); the questions cost 5.2 ± 0.1 s a need; three lives of 12 lose two needs each to a key named for another. Innate share of the bench: 30.9 % of its synapses, against 88.1 % for S08's bench without a memory and 86.7 to 86.9 % for the agents with a wired store. The steps of a question are still paced by the protocol: step 2, not started.**

**Step 3 (2026-12-30, tuning seeds, not reported):** asked about a thing it was never told about, the store as reported gives its only fact of that relation; a variant (`3_silent`) cures that for the errand's questions, and then gives a thing's own fact when it is asked for a relation it lacks. Three leads, then a fourth, tried: no repair stands. The best values are S10's.

First of three pieces of the plan Mathias approved on 2026-12-27 ("Oui c'est un bon plan"): the agent's memory, then the moment to choose, then the acts. In S07 and S08 the order of the errand's acts is learned and the situations are found, but what the agent knows of its world (what is kept where, which key opens which store) sits in a wired store, each thing and each link at its place (L128's, `lib/agent`), or is played by the protocol's table (the benches). Here that knowledge is on S03's store (`lib/emergent/recruited_tokens`), where a thing or a fact recruits its own cells.

## The question (written before any run)

Can the errand be learned and carried out when where to go is asked of a store nobody laid out, at the rate it reaches with the answer given? And what does the store cost: in time a need, in needs lost, in synapses given by the designer?

## The circuit

S08's bench (its second rule: the units held back by the lines they were not written with, one answer, a known pattern recruits nothing), with S03's store beside it. The bench's lines are copied (an experiment uses `lib/` only; recorded in `docs/tech_debt.md`).

| S08's bench | S09 |
|---|---|
| the protocol's table says where the key and the store of a need are | the store is asked: the need lights its thing's token, `kept in` leads to the store, `opened by` to the key, and the token left lit names the place |
| nothing is shown before the life | the facts are shown once: for each need its thing, the store (new), the key (new, or seen again: one key opens two stores) |

**What the three things look like.** The things that meet the needs have no look in the errand's world: the need itself (an input a need, `need[i]`) recruits its thing's token and lights it again, in place of a look's features.

**The question, each time the agent wants to be somewhere.** When the effector that goes fires, an input `asking` holds the act's wait (as `moving` does on the way), the store is cued and stepped as in S03 (some 1.9 s for the store, 3 s for the key), the token lit is read on S03's probe, and the body goes to the place of that token. No token: the body stays, and the agent chooses again (three times, then the need is withdrawn). A wrong one: the body goes there. A store used with the wrong key stays shut and the need is withdrawn.

**Nothing is held across the errand.** The store is asked again at each want; a destination held for a whole errand (15 to 40 s) is not tried.

**Report, seeds 164 to 175, 24 needs a life, GPU** (`results/s09b_report_a.txt`, `_b`, `_c`). The bar on lives is passed at its edge; the bar on places is missed.

| condition | lives with the order | from need | places named right | needs met, last 8 | acts, last 8 | a need, s | its questions, s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `recruited` | 9 of 12 | 13.9 ± 0.6 | 0.90 (1,069 of 1,185); by life 0.95 ± 0.04 | 0.82 ± 0.11 | 4.00 ± 0.00 | 18.3 ± 0.4 | 7.30 ± 0.01 |
| `played` | 12 of 12 | 13.8 ± 0.5 | 0.94 (906 of 963) | 1.00 ± 0.00 | 4.00 ± 0.00 | 18.3 ± 0.3 | 7.29 ± 0.01 |
| `unpaid` | 0 of 12 | | 0.91 (1,578 of 1,733) | 0.79 ± 0.07 | 16.2 ± 0.7 | 52.0 ± 2.7 | 22.1 ± 1.5 |
| `by chance` | 0 of 12 | | 0 of 864 | 0.00 ± 0.00 | | | |

- **Nine lives are as on the tuning seeds**: every place named right, the order from need 13.9, four acts a need.
- **Three lives (165, 174, 175) do not end with the order, and all three by the store**: a thing's token answers for its neighbour's (key 7 for key 6 in the three; store 5 for 4, store 4 for 3), 116 times in all, at the showing already (taught 0.94 ± 0.04). No question names nothing, none is left unended by the clock. With the right place played the same three lives learn the order (12 of 12): the choice is not what fails.
- **As a prediction**: the errors are confusions of two things whose patterns are neighbours, whole and steady within a life (a need sent to the wrong place every time, not one time in ten), and they fall on 3 lives of 12, not evenly. Step 1 had the same pair (key 7 for key 6) in three lives too, but for two needs each: asked through relays of 20 cells, the store confuses the same things more often. Not traced to the cells; the decoder (`proto.lif.decode`) is the tool for it.
- The tuning seeds (8 of 8, no place wrong in 598) did not show this: they flattered the result.
### The confusion traced (2026-12-29)

**Where it is.** The cells that fire at each write were recorded on the failing seeds (the decoder's recorder cannot follow this protocol, whose waits are on the network; the same reading was done on a run as it goes). The tokens are distinct: two things share 0 or 1 cell of about 50 in `shown`. What is shared is a **link**: two facts of the same relation (`kept in` from two things, `opened by` from two stores) fire the same cells of `link_on` at their writes, 44 to 68 cells of about 75 in every question that failed (seeds 8, 165, 175), 0 to 27 in the seeds without a fault. The second fact is written on the cells of the first, and a question that names the relation from the second thing follows the first thing's link: the neighbour's store, then the neighbour's key. It is not a resemblance of the things (the pairs confused share one feature of three as often as two).

**Why.** The store's pool keeps a new fact off the cells already used, when the relation and the pool's opening come together, as its own inputs do in S03 and in step 1. Through a relay the relation comes 50 to 200 ms after it is named, by the seed. Three timings were tried on the store alone, tuning seeds 0 to 19, 12 questions a seed:

| the relation named | seeds with a fault, of 20 | places right |
|---|---:|---:|
| 150 ms before the pool opens (as reported) | 3 | 0.97 ± 0.01 taught, 0.99 ± 0.01 kept |
| as the pool opens | 16 | |
| 300 ms before | 11 | |
| 300 ms before, the links held down until the pool opens | 0 | 240 of 240 |

Named late, the pool has opened on the thing alone; named early, the relation alone lights an older link of its own, which the pool does not put out. Finer relays (four of 20 cells a relation) change which seeds fail, not how many (2 of 20). The fix kept: the relation is named 300 ms before, and `clear_link` holds the links down until the pool opens (`LEAD`, the protocol's `shown_next`).

**Lives after the fix.** The report's twelve seeds played again, `recruited` only (`results/s09b_fixed_same.txt`; not a new report, three of these seeds were traced): 11 lives of 12 end with the order (9 before), from need 13.4 ± 0.4; 957 places of 976 named right (0.98; 0.90 before). The three lives lost before now learn it. One life (171), right before, now has a link written on another's cells (19 places wrong) and does not learn. The four report seeds never used (176 to 179, four conditions, `results/s09b_fixed_new.txt`): 281 places of 282 right, none wrong; 3 lives of 4 with the order, the fourth lost to an act that did not end, with the answer played too; `unpaid` 0 of 4, `by chance` 0 of 4.

**A report of the corrected circuit, its seeds and bars written before it is run.** Seeds 180 to 191, opened for it (`MORE_REPORT_SEEDS`, never read). The bars are the first report's, unchanged: `recruited` ends with the order in 9 lives of 12 or more; `unpaid` and `by chance` in none; places named right over 0.95. The first report (9 of 12, 0.90) stays above, beside it.
**The corrected circuit's report, seeds 180 to 191, 24 needs a life, GPU** (`results/s09b_report2_a.txt` to `_d`). Both bars passed.

| condition | lives with the order | from need | places named right | needs met, last 8 | acts, last 8 | a need, s | its questions, s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `recruited` | 11 of 12 | 14.6 ± 0.7 | 951 of 955 (2 wrong, 2 unnamed); by life 1.00 ± 0.00 | 1.00 ± 0.00 | 4.06 ± 0.06 | 19.1 ± 0.5 | 7.29 ± 0.01 |
| `played` | 11 of 12 | 14.6 ± 0.7 | 925 of 928 | 1.00 ± 0.00 | 4.06 ± 0.06 | 19.1 ± 0.5 | 7.29 ± 0.01 |
| `unpaid` | 0 of 12 | | 1,625 of 1,630 | 0.88 ± 0.02 | 16.1 ± 0.8 | 49.0 ± 2.1 | 18.9 ± 0.8 |
| `by chance` | 0 of 12 | | 0 of 864 | 0.00 ± 0.00 | | | |

No life is lost to the store: the two places wrong (seed 181, one store named for another, twice) are in a life that ends with the order. The one life that does not (190) meets its last eight needs with every place right and is the same with the answer played: one need of its last eight takes more than four acts, which is the choice's, not the memory's.
**As a law.** A link written on another link's cells answers for both, whole and steady for the life: what fails is one fact, every time, not every fact one time in ten. It falls on facts of the same relation, and the more so the less the relation and the pool's opening come together: 1 seed in 20 to 30 after the fix, 3 in 20 before, 16 in 20 with the relation late. The pool's exclusion of used cells is what a timing can defeat; it is the store's weak point, in S03 as here.
### Does a relation's only fact answer for a thing that has none? (written on 2026-12-30, before the run)

S10.3 found that with one fact written, another thing asked by the same relation was given that fact: the relation alone, sent by relays at twice S03's weight as here, passed the link's floor. Here every thing asked had a fact, so the report could not show it. *Run:* step 2's circuit, the store alone (`NEEDS_MET=0`), tuning seeds 0 to 19, with the relations' weights as reported and at S03's (`BY=1 REL_IN=1`: half, on the same 20 neurons, which is what S10.3's repair is in fact):
- `ONE_FACT=1`: the first need's thing has its two facts, the two other things are met and told nothing. Each is asked for its store and its key, twice: 4 questions of a life that should name (`taught`), 8 that should name nothing (`silent`).
- `ONE_FACT=0`: the six questions of the report's showing.

*Expected:* (1) as reported, `silent` is under 0.5: the store's only fact is named for things that have none. (2) At S03's weights `silent` is 0.9 or more. (3) At S03's weights the six facts are named right as often as before, 0.98 or more: halving the drive does not lose them. If (1) fails, S09's store does not have the fault, and the limit written for it goes. If (3) fails, the repair costs facts and is not to be taken as it is.

**Read, one fact each of a relation (20 seeds, 2026-12-30, GPU; `results/s09b_relays_*.txt`).** The fault is there, and in every question:

| relations' weights | `taught` (its own store and key) | asked for a thing with no fact: nothing named |
|---|---:|---:|
| as reported | 80 of 80 | **0 of 160** |
| S03's | 74 of 80 (0.93 ± 0.04) | 160 of 160 |

(1) and (2) hold. As a law: with the relation's drive at twice S03's, a store with one fact of a relation answers that fact to whoever is asked, always; at S03's, never. The price at S03's weights: in 4 seeds of 20 (1, 5, 17, 18) the key is not named, once or both times it is asked; the store always is.

**Read, the six facts (same seeds).** (3) fails. As reported, 240 questions of 240 are right, no fact written on another's cells in these 20 seeds. At S03's weights 195 of 240 (right after the showing 0.83 ± 0.03 a life, asked again 0.79 ± 0.05), and all 45 failures name nothing, none names another thing.

*So the two faults trade against each other* on this one drive: strong, the memory answers what it does not know; weak, it is silent on some of what it knows. In the errand as built every thing asked has a fact, so the report's numbers stand and its weights are kept; an agent that must know that it does not know (S10's, which asks before it tries) cannot use them. *Not tried:* the two uses of the relation apart, its drive onto the cells that recruit a link (`REL_IN`) kept strong and its synapses onto the link itself (`BY`) weak, or a value between.

### A store that names what it knows and nothing else (step 3, `3_silent`; written on 2026-12-30, before the runs)

Asked for by the project after the check above. `3_silent` is step 2's circuit (the same fingerprint until the repair below was written in) with what a link needs to light open to be moved. Step 2 and the agent stay as reported: this is a variant.

*What the arithmetic says.* A cell of a link hears some 10 of the floor's 20 neurons: about 21.6 mV held off (10 x 120 Hz x 1.8 mV x 10 ms). The relation alone gives 31.5 mV as reported (10 x 150 Hz x 4.2 mV x 5 ms), over the floor by itself, and 15.8 at half, under it. The store of S03, whose relation had 40 neurons at 120 Hz, stood at 25.2. So what S10.3 took for S03's weights is 0.63 of S03's drive, and the token's own line (0.9 mV a synapse) has to make up the rest: where it is short, a known fact is not named.

*Three leads* (`leads.py`; the store alone, one fact and six facts):
1. **The token's line stronger, the relation at half:** `BY=1 REL_IN=1`, `FROM` and `FROM_SHOWN` 1.35 or 1.8 for 0.9. The relation alone still stays under the floor, and the two together pass it by more.
2. **The relation between the two:** `BY` and `REL_IN` 1.3 or 1.6 (S03's drive).
3. **The two uses of the relation apart:** `REL_IN` 2 (which cells are recruited), `BY` 1 (what lights them later).

*Expected.* Lead 1 mends both sides, 1.8 better than 1.35; its danger is the other way round, the token alone lighting its link: then a thing asked for its store gives the key, one step too far. Lead 2 gives one side for the other: at 1.6 it is no longer silent, at 1.3 it still loses facts. Lead 3 changes little (facts still lost), since what is short is what lights a link and not which cells it has.

*Bars.* Chosen on seeds 0 to 11, then judged on 12 to 19 (both have been used on this store before: tuning seeds, no report): on 12 to 19, at least 0.98 of the questions with no answer get none (64), and at least 0.98 of the facts are named right, with one fact (32 questions) and with six (96). For memory, seeds 0 to 19: as reported 0.00 silent and 1.00 named; at half 1.00 silent, 0.93 and 0.81 named. If none passes, it is written here and the work stops.

**This repair does not stand: see the next section, where a thing is asked for a relation it lacks.** What follows is what the errand's own questions show.

**Read (2026-12-30, GPU, tuning seeds; `results/s09c_leads.txt`, `s09c_judged.txt`, `s09c_margin.txt`). Lead 1 passes every bar.** (Its values were written in `3_silent` until the next section; `as written` in `s09c_every.txt` is them.)

| Relation (`BY` / `REL_IN`) | Token (`FROM`, `FROM_SHOWN`) | One fact: named | No fact: nothing named | Six facts: named |
|---|---:|---:|---:|---:|
| 1 / 1 | 1.35 | 0.98 ± 0.02 (48) | 1.00 (96) | 1.00 (144) |
| **1 / 1** | **1.8** | **1.00** (48) | **1.00** (96) | **1.00** (144) |
| 1.3 / 1.3 | 0.9 | 1.00 | 0.94 ± 0.02 | 1.00 |
| 1.6 / 1.6 (S03's drive) | 0.9 | 1.00 | **0.00** | 1.00 |
| 1 / 2 | 0.9 | 0.94 ± 0.05 | 0.99 ± 0.01 | 0.92 ± 0.03 |
| *seeds 12 to 19:* **1 / 1** | **1.8** | **1.00** (32) | **1.00** (64) | **1.00** (96) |

(Seeds 0 to 11 but for the last line; questions in brackets, standard errors over the seeds.)

- **The fault was not a balance to strike but a line too weak.** Raising what the thing asked about says, and not the relation, gives both sides at once. The two together then pass the floor by more, and the relation alone is as far under it as before.
- *Expected and seen:* 1.8 at least as good as 1.35 (one question of 192 missed there); the relation at S03's drive answers for things it knows nothing about, every time; the two uses of the relation apart still lose facts. *Not as expected:* 1.3 loses no fact, its fault is on the other side (6 questions of 96 answered wrongly). The danger foretold for lead 1, a token alone lighting its link, did not show: no store asked for gave its key.
- *Margin* (12 seeds, each value moved by 20 % around the repair): nothing under 0.98 on either side, for the token's line, the relation's, or the floor. Weaker lines or a higher floor lose 1 or 2 facts of 144; a stronger relation answers 1 unknown question of 96.
- *In the errand* (12 lives of 16 needs, seeds 0 to 11, these values): every place asked for along the life is named right, so the repair costs the agent nothing there. This run was not planned: it came of a fault of the tuning tool, which lost the setting that cuts the life out (repaired). It has no comparison beside it.
- *As a law:* a memory that binds a thing and a relation is silent about what it was never told as long as neither input alone passes the floor; how sure it is of what it knows depends on the weaker of the two lines, not on the stronger.

*Not done:* a report on new seeds, and the repair in the agent. S10's store has the same weak token's line; moving it there is a change to that experiment. The bench never asks a thing that has one fact for another relation that it lacks.

### Every thing asked for every relation (written on 2026-12-30, before the run)

The errand asks only what a thing has. With the token's line doubled, the case most at risk is a thing that has one fact asked for another relation: its own line could light the fact it has. *Run* (`every.py`; tuning seeds 0 to 19): after the showing, each thing met is asked for each of the four relations (kept in, keeps, opened by, opens), at the pace of the circuit's clock but from outside, since the clock asks only from a need. Three stores: one fact, two (a thing's store, the store's key), six. A key that opens two stores has two answers and is not asked that.
- `has`: a relation it has, either way round. `lacks`: a relation it has not, the thing having another fact (one to three). `bare`: a thing with no fact at all. `alone`: a thing with facts, no relation named.
- Beside it, the circuit as reported (`BY=2 REL_IN=2 FROM=0.9 FROM_SHOWN=0.9`).

*Expected:* `lacks` and `alone` hold, because in the runs above a store asked for (which then stands lit, with its own fact `opened by`) never went on to its key. If one gives way it is `lacks`, in the store of six facts, and it gives the fact the thing has. As reported, `lacks` fails as `bare` does: another thing's fact of the relation asked, or none where the store holds no such relation.
*Bars:* each of the four at 0.98 or more in each of the three stores. All passed: a report on seeds never read. One missed: no report; it is repaired or written down.

**Read (2026-12-30, GPU; `results/s09c_every.txt`): the repair fails, on the two kinds feared.**

| | Store | `has` | `lacks` | `bare` | `alone` |
|---|---|---:|---:|---:|---:|
| repair | one fact | 0.83 ± 0.06 | **0.23 ± 0.04** | 1.00 | **0.25 ± 0.06** |
| | two | 0.71 ± 0.04 | **0.18 ± 0.04** | 1.00 | **0.18 ± 0.04** |
| | six | 0.82 ± 0.02 | **0.21 ± 0.02** | | **0.21 ± 0.02** |
| as reported | one fact | 1.00 | 0.63 ± 0.02 | 0.50 | 1.00 |
| | two | 1.00 | 0.00 | 0.00 | 1.00 |
| | six | 1.00 ± 0.01 | 0.01 ± 0.00 | | 1.00 |

- **The thing alone now lights its fact, with no relation named.** The fault has changed sides: as reported the relation speaks alone, here the thing does. It costs `has` too: a thing with two facts gives the wrong one.
- *My reading of the errand's questions was wrong:* a store standing lit was not a test of this. Those questions never set a thing's own fact against the one asked.
- *As reported, `lacks` fails as foretold*, wherever the store holds a fact of the relation asked.

### Both lines and the floor together (written on 2026-12-30, before the runs)

*What the two failures say.* A link lights above some level T (the floor and the cell's threshold). The relation alone reaches it near 1.3 times S10's weight, the token alone somewhere between 0.9 and 1.8. Each has to stay under T and the two together over it. The room between is widest with both at about the same share of T, and grows with T, while the cells' noise does not: so raise the floor and both lines with it. A higher floor also holds down a new link while it is recruited (`NEW_LINK` has to make up for it) and a lit link once its inputs are gone (`HOLD_LINK`).
*Settings* (`every.py`, seeds 0 to 11, the three stores; `REL_IN` 1): at the floor as it is, `BY` 1 with `FROM` 1.1 or 1.35; at twice the floor (3.6, `NEW_LINK` 2.5), `BY` 2 `FROM` 2 with `HOLD_LINK` 0.7 or 1.2, and `BY` 2 `FROM` 1.6 with 1.2; at three times (5.4, `NEW_LINK` 3.4), `BY` 3 `FROM` 3 with 1.8.
*Expected:* at the floor as it is no setting passes the four bars (0.98) in the three stores; at twice, with the hold raised, one does; with the hold as it is, `has` falls. *Judged* on seeds 12 to 19, the same bars, once. This is the last lead: if it fails, where it stands is written and the work stops.

**Read (2026-12-30, seeds 0 to 11, GPU; `results/s09c_floor.txt`): no setting passes, and nothing was taken to seeds 12 to 19.** The lowest and highest of the three stores:

| Floor | `BY` | `FROM` | `HOLD_LINK` | `has` | `lacks` | `bare` | `alone` |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.8 | 1 | 1.1 | 0.7 | 1.00 | 0.79 to 0.82 | 1.00 | 0.83 to 0.93 |
| 1.8 | 1 | 1.35 | 0.7 | 1.00 | 0.40 to 0.49 | 1.00 | 0.42 to 0.50 |
| 3.6 | 2 | 2 | 0.7 | 0.99 to 1.00 | 0.52 to 0.66 | 0.99 to 1.00 | 0.53 to 0.63 |
| 3.6 | 2 | 2 | 1.2 | 0.69 to 0.91 | 0.21 to 0.40 | 0.71 to 0.76 | 0.31 to 0.46 |
| 3.6 | 2 | 1.6 | 1.2 | 0.96 to 1.00 | 0.30 to 0.60 | 0.71 to 0.76 | 0.75 to 0.80 |
| 5.4 | 3 | 3 | 1.8 | 0.35 to 0.50 | 0.00 to 0.14 | 0.02 to 0.50 | 0.17 to 0.26 |

- *Expected and seen:* no setting passes at the floor as it is. *Expected and wrong:* one at twice the floor passes; raising the hold makes it worse on every kind, and with the hold as it is `has` does not fall.
- **Raising the floor and both lines widens nothing.** A stronger hold helps a link that one input has barely started to light itself fully, and at the lines tried the thing alone still starts it.
- **What a thing says is the delicate side:** at the floor as it is, `alone` goes from 0.83 to 0.93 at `FROM` 1.1 to about half at 1.35 and a fifth at 1.8.

*One reading more, to say where S10's store stands and not as a repair (written before the run):* `FROM` 0.9, S10's values, and 1.0, with `BY` 1, same bench and seeds. Expected: `lacks` and `alone` at 0.98 or more at 0.9 with `has` under 0.9; at 1.0 all four between 0.9 and 1.

| `BY` 1, seeds 0 to 11 (`results/s09c_s10values.txt`) | Store | `has` | `lacks` | `bare` | `alone` |
|---|---|---:|---:|---:|---:|
| `FROM` 0.9 (S10's values) | one fact | 1.00 | 1.00 | 1.00 | 1.00 |
| | two | 0.94 ± 0.03 | 1.00 | 1.00 | 1.00 |
| | six | 0.93 ± 0.02 | 0.97 ± 0.01 | | 1.00 |
| `FROM` 1.0 | one fact | 1.00 | 1.00 | 1.00 | 0.96 ± 0.04 |
| | two | 0.98 ± 0.02 | 0.95 ± 0.02 | 1.00 | 1.00 |
| | six | 0.95 ± 0.02 | 0.93 ± 0.02 | | 0.98 ± 0.01 |

- *Expected:* right at 1.0. Wrong at 0.9: `has` is better than foretold, and `lacks` just misses 0.98 with six facts.
- **Where it stands: no repair.** The best values found are S10's, which are now those written in `3_silent`. At them the store hardly ever answers what it does not know, and is silent on some 7 % of what it knows when it holds two facts or more. Asked by the circuit's own clock it lost more (45 questions of 240, further up); why the clock loses more than the questions put from outside is not read.
- *As a law:* with one sum over one floor, what a store wrongly answers and what it leaves unsaid trade against each other. The relation's weight, the thing's, or both with the floor move the fault from one kind of question to another; none removes it.
- *Not tried:* a rule that is not a sum, a link that only opens while a relation is named (it would end `alone`, not `lacks`), or the answer checked against the thing asked, by the link the other way.

## What stays given (step 1)

- The store's four areas, their pools and their rule of excitability (S03's).
- At the showing: what is new (`new_*`), the moments of writing, the relation named, the order shown. As in S03.
- At a question: its relations and their order (`kept in`, then `opened by` for the key), **its pacing by the protocol** (step 2 moves it into the circuit), the probe that reads the token (reading only) and the table from a token to a place of the world.
- All that S08's bench gives: the senses and their latches, the four wants, the moment to choose, what each effector brings, the reward.

What is no longer given: a place for a thing or a fact, and the answer to "where".

## Steps

1. **`1_bench`**: the store in S08's bench, the question paced by the protocol.
2. **`2_paced`**: the steps of the question paced by the circuit; the innate share against the wired agent's (`python -m proto.lif.lang innate`).

S05's learned plans (a wave over learned links) are not used: in the errand's world going is carried out by the world, there is no map to cross. They come in when the agent walks a map.

## Conditions and controls

- `recruited`: the result.
- `played`: the same circuit and the same questions, asked and scored, but the body is sent by the protocol's table. S08's bench with the time of the questions: what the errand's learning does when the memory is never wrong.
- `unpaid`: as `recruited`, no reward ever. Run before any tuning.
- `by chance`: the store's lesion (S03's: cells taken with no regard to their past).

## Predictions (before any run)

1. **Right after the showing** the six places are named right in nearly all lives (`taught` near 1.0): eight tokens and six facts are well under S03's 18 and 18. Risk: one key in two facts (the second write of `opens` from the same key meets the first one's assembly).
2. **Along the life** `sent` stays where `taught` is, and `kept` (asked again at the end) too: asking writes nothing. A fall along the life would be a finding.
3. **The order is learned as in `played`**: no later than a need or two, since the learning sees only the senses. With `sent` at p a question, a need (two questions) is lost or lengthened at about 2(1 - p).
4. **`unpaid` learns in no life.**
5. **`by chance` loses the memory** (S03: 0.05): few needs met, so little reward and no order.
6. **A need takes some 5 s more** than on S08's bench, the two questions.
7. **How it fails**: an unnamed place costs one act (the agent asks again); a wrong place costs a need when it is the wrong key, a way when it is the wrong store. S03 answers wrongly rather than not at all when loaded: wrong places rather than unnamed ones.

## Results on tuning seeds (0 to 7, 24 needs, GPU, 2026-12-28)

Nothing was tuned: the values are S08's bench's and S03's, as written. Two faults of the assembly were found on the first runs and repaired before these (below).

| Condition | Lives that end with the order | From need | Acts a need, last six | Last six met | Places named right | Named right at the end (`kept`) | Seconds a need | Of which asking |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `recruited` | 7 of 8 | 13.0 ± 0.8 | 4.12 ± 0.06 | 0.96 ± 0.04 | 0.97 ± 0.01 | 0.94 ± 0.03 | 17.1 ± 0.5 | 5.3 ± 0.2 |
| `played` | 8 of 8 | 13.0 ± 0.7 | 4.00 ± 0.00 | 1.00 ± 0.00 | 0.97 ± 0.01 (asked, not used) | 0.96 ± 0.03 | 16.8 ± 0.4 | 5.0 ± 0.0 |
| `unpaid` | 0 of 8 | | 15.8 ± 0.6 | 0.96 ± 0.03 | 0.97 ± 0.01 | 0.98 ± 0.02 | 45.3 ± 2.3 | 14.5 ± 1.1 |
| `by chance` | 0 of 8 | | | 0.00 ± 0.00 | 0.06 ± 0.02 | 0.10 ± 0.04 | | |

Mean and standard error over the 8 lives. Right after the showing (`taught`) 0.98 ± 0.02 of the six places are named right (0.08 ± 0.03 `by chance`).

**Against the predictions.** 1 holds (0.98). 2 holds (0.97 along the life, 0.94 at the end). 3 holds for the order: from need 13.0 in both, the right want first in 0.99 ± 0.01 of the situations at the end; but one life of 8 does not end with six needs met. 4 holds (0 of 8, the right want first in 0.33 ± 0.02). 5 holds, more sharply than written: no need at all is met, 192 of 192 withdrawn because no place was named. 6 holds (5.3 s). 7 holds in kind: of 612 questions 14 named no place and 3 a wrong one; the 14 cost an act each and no need, the 3 cost a need each.

**How it fails, as a prediction.** The life that does not end with the order (seed 0) has learned it: from need 14 on every need takes 4 acts. It loses 3 needs of 24 because one store's key is named as the other key in 3 questions of 8 on that fact; right after the showing the same question was answered right, and wrongly once at the end. So a fact of the store can be *unsteady*: right at times, and when wrong it gives the other thing that the same relation leads to from elsewhere (here the key that opens the two other stores). An agent on this store errs by need, not by act, and on a link, not on the order. The fact not named (14 questions, mostly a key) is silent and costs one act: the agent asks again and is answered.

**The lost needs of the start are S08's.** 11 needs of 192 are given up in `recruited` and the same 11 in `played`, early in a life, while the order is not learned.

## The report: what it should say (written before it runs; seeds 152 to 163, 24 needs, the circuit as on the tuning seeds)

Bar: `recruited` ends with the order in 9 lives of 12 or more, `unpaid` in none, `by chance` in none. Expected: 10 or 11 of 12 for `recruited`, 12 of 12 for `played`; places named right 0.95 to 0.98; one or two lives with an unsteady fact, losing needs to a wrong key or a wrong store; the order learned from the same need in `recruited` and `played`, within one need.

## The report (seeds 152 to 163, 24 needs, GPU, 2026-12-28): the bar is passed

| Condition | Lives that end with the order | From need | Acts a need, last six | Last six met | Places named right | Named right at the end | Seconds a need | Of which asking |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `recruited` | **11 of 12** | 14.8 ± 0.6 (11 lives) | 4.07 ± 0.04 | 0.99 ± 0.01 | 0.96 ± 0.01 | 0.93 ± 0.03 | 17.2 ± 0.4 | 5.2 ± 0.1 |
| `played` | 12 of 12 | 13.6 ± 0.5 | 4.00 ± 0.00 | 1.00 ± 0.00 | 0.96 ± 0.01 (asked, not used) | 0.94 ± 0.03 | 17.0 ± 0.4 | 5.0 ± 0.0 |
| `unpaid` | 0 of 12 | | 15.3 ± 1.1 | 0.81 ± 0.05 | 0.95 ± 0.01 | 0.99 ± 0.01 | 45.6 ± 2.7 | 14.9 ± 1.3 |
| `by chance` | 0 of 12 | | | 0.00 ± 0.00 | 0.12 ± 0.02 | 0.11 ± 0.03 | | |

Mean and standard error over the 12 lives. After the showing 0.96 ± 0.02 of the six places are named right (0.12 ± 0.03 `by chance`). The right want is the first tried in 1.00 ± 0.00 of the situations at the end in `recruited` (0.33 ± 0.02 `unpaid`).

**Against what was written.** The bar is passed (11 of 12 for 9; 0 and 0). `recruited` 11 and `played` 12 are as expected, and the places named right (0.96) too. Two things are not: **three lives, not one or two, have an unsteady fact** (seeds 154, 157, 159: two needs each lost to the other key, 6 wrong places of 982 questions, all six "key 7 for key 6"), and **the order comes a need later than with the answer played** (14.8 ± 0.6 against 13.6 ± 0.5; "within one need" was written). The life that does not end with the order (157) loses two of its last needs to a wrong key.

**What a question costs, counted.** Of 982 questions, 30 name nothing: each costs an act and is asked again; one need of 288 is withdrawn after three in a row. 6 name a wrong place, each a need. 20 needs are given up at the start of a life as in `played` (19), before the order is learned.

## Innate share (`python -m proto.lif.lang innate`)

| Circuit | Synapses | Innate | `bind` | `balance` | `reward` |
|---|---:|---:|---:|---:|---:|
| S09.1, the bench with the recruited store | 5,288,180 | **30.9 %** | 3,550,000 | 64,000 | 41,600 |
| S08.1, the bench, where to go played | 669,800 | 88.1 % | 38,400 | | 41,600 |
| S08.3, the agent, wired store | 9,186,200 | 86.7 % | 1,180,800 | | 41,600 |
| L128, the wired agent | 8,728,400 | 86.9 % | 1,142,400 | | |

The part S09 adds to S08's bench (the store and what asks it) is 23.8 % innate. Read with care: the share is low because a pool can bind any cell to any other, so it follows the size of the pools (four of 800 cells, S03's, which hold 18 things and 18 facts; the errand uses 8 and 6), not what was learned. And the bench is not the agent: the question's pacing, which the protocol plays here, is wired in the agents and counted there. What the number does say: the knowledge of the world no longer sits in synapses the designer set.

## What the first runs found in the assembly

- **A pool that recruits needs its wiring drawn by lot.** The agent's circuits give each neuron the same number of synapses from a population (`WIRING = "even"`, from L83 on). With that, the store names 0.17 of the places after the showing; with S03's wiring, 0.92 and more. What makes a cell the one a new thing takes is what the lot gave it. The language got `WIRING_BY_LOT` (a pattern of populations left drawn by lot, `docs/netlang.md`); the extra condition `recruited even store` shows the loss.
- **Two steady signals.** The compiler builds every NOT on the population `tonic`. The store's is at 120 Hz and the agent's at 47: with the store's, one need in ten ended on an effector that never fired. The agent keeps its own, and the store's floor has an input of its own (`floor_on`); the store's three NOTs run on the agent's, which changes nothing measurable (0.98 after the showing).
- **A key lying where the body stands.** After a lost need the body can stand by a key it did not come to; S08's bench took any key. Here a key is taken only where the body arrived in this need, and a store used with the wrong key withdraws the need.

## Step 2 (`2_paced`): the question asked by the circuit, as in the agent

In S08.3's agent the errand's question is followed by the network itself (a kept chain, replayed when a need rises). Its store, its links and that question are what the recruited store replaces; the rest of that agent (suppositions, beliefs let go, looks, the eye's kinds) hangs latches on a module per token, which a recruited token does not have, and S08's errand does not use them. So step 2 is the errand's agent with this memory: step 1's circuit, and the steps of a question moved from the protocol into it.

**The circuit.** When a want to be somewhere opens (`aims`), a clock of 38 beats of about 125 ms (L33's ring, `beat`) starts: the store is emptied, the need felt lights its token, `kept in` is named, the tokens are emptied so that the fact's lights the store, and for a key `opened by` is named the same way; a last beat sets `answered`, which stops the clock and lets the act's wait run. The world reads the token then lit. What the store hears at a question are the cells it heard at the showing: the need and the relations reach it through relays (20 neurons each, where the protocol's inputs had 81 and 40; their links weigh four and two times more), driven by the protocol at the showing and by the clock after. The showing itself stays paced by the protocol, as the facts shown are the world's.

**Predictions, written before any life is run** (the store alone, asked by the clock, was seen first: 48 places of 48 named right on tuning seeds 0 to 3).

1. A life ends with the order as often as in step 1: 6 lives of 8 or more on the tuning seeds, from the same need within two.
2. A question lasts what the clock makes it last, about 2.9 s for a store and 4.6 s for a key, where the protocol took 2.3 and 3.5: the questions of a need take about 7.5 s (5.2 in step 1), and a need about 20 s.
3. `unpaid`: no life learns. `by chance`: no need is met.
4. A failure step 1 cannot have: a question the clock does not end, or starts twice when a pause clears its answer. Expected in fewer than one question in 50; counted.
5. The innate share rises over step 1's 30.9 % (smaller relays, the clock's wiring): about 37 %, against 86.7 % for S08.3 whole.

**Tuning seeds 0 to 7, 24 needs a life** (`results/s09b_tune8a.txt`, `8b`; `recruited` again after the fix below, `8c`).

| condition | lives with the order | from need | places named right | needs met, last 8 | acts, last 8 | a need, s | its questions, s |
|---|---:|---:|---:|---:|---:|---:|---:|
| `recruited` | 8 of 8 | 14.3 ± 0.9 | 598 of 598 | 1.00 ± 0.00 | 4.02 ± 0.02 | 19.1 ± 0.4 | 7.36 ± 0.05 |
| `played` | 7 of 8 (before the fix) | 14.7 ± 0.9 | 620 of 620 | 0.98 ± 0.02 | 4.00 ± 0.00 | 19.0 ± 0.4 | 7.29 ± 0.01 |
| `unpaid` | 0 of 8 | | 972 of 972 | 0.81 ± 0.04 | 14.5 ± 0.9 | 47.8 ± 2.3 | 18.9 ± 1.2 |
| `by chance` | 0 of 8 | | 0 of 567 | 0.00 ± 0.00 | | | |

Against the predictions: 1 holds (8 of 8, where step 1 had 7; from need 14.3, step 1's 14.8 on its report). 2 holds (7.36 s of questions a need for 7.5, 19.1 s a need for 20). 3 holds. 4: no question was left unended or started twice in 2,190; the failure met was elsewhere, an act's pause lit in part of its cells, which the world waited for in vain (3 needs of 192, and seed 4's life): the world now takes the stage after the pause as its end too, as S08.3's does, and those are gone. 5 holds: 37 % (`docs/design/innate_share.md`), against 86.7 % for S08.3 whole and 88.1 % for S08.3 cut down to what this circuit does. The 13 needs given up of 192 are all from before the order is learned, as in step 1.

**The report's bar, written before it is run** (seeds 164 to 175, never used): `recruited` ends with the order in 9 lives of 12 or more; `unpaid` and `by chance` in none; places named right over 0.95.

## What stays given

Step 2's circuit holds no token, no link and no place of a fact that a designer assigned. What a designer still set, in full:

- **The clock's schedule**: which beat empties, cues, names a relation and ends (`circuit.consts`), and that a key's question names two relations where a store's names one. S08.3 learns that chain from being told; here it is wired.
- **The showing's pace**: the protocol shows a need, a relation and a thing in turn, with the write signals. The facts are the world's; their timing could be the circuit's (L99's own pace), not tried.
- **The relays** from the need felt and from the relations to the store, and their weights; the store's own pools, brakes and write gates (S03's).
- **The errand's choice** (S08's channels, situations, value) and **the world's going**: where to is read by the world from the token lit.

What S08.3 has and this agent lacks: a supposition where a link is missing, a belief let go when it fails, a look at what is not known, kinds by the eye. Each hangs a latch on a token's module (`supposed`, `believer`, `visited`), which a recruited token does not have: they would have to become marks on assemblies, bound as links are.
## Open

- **The marks on a token** (above), for the agent's suppositions and looks to move onto recruited tokens.
- **Places and plans (S05)** have no use in the errand's world, where going is the world's: they need a world with a map.
- **A link written on another's cells** still happens in one life of 12 after the fix (seed 171). The pool's exclusion of used cells would have to hold whatever the timing: a brake on a used cell that outlasts the relation's onset, in `lib/emergent/recruited_tokens`; not tried, it changes S03's and S05's circuits too.
- **No report on new seeds after the fix**: 176 to 179 were the last four of the list.