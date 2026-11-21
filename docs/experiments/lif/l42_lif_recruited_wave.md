# Experiment L42: the ordered search on recruited units, the wave learned per unit (`l42_lif_recruited_wave.py`)

L41 ordered L39's search with L26's wave over the facts. Each pair (object, relation) had a comparator wired in
advance, taught by the pair's conjunction (a unit wired for the pair). L40 ran L39's search on L36's units
recruited by use, where no unit belongs to a pair in advance. Here the wave runs on those recruited units:
- each unit has a comparator, an inhibition and a pointer of its own, wired to that unit alone;
- every link that depends on the unit's pair is learned while the pair is bound.

Asked "A ... C?", the goal C starts a wave backward through what was learned. Each unit whose fact leads one step
closer to C is left pointed at. The first try then lets fire only the units that are pointed at and whose agent is
held, and writes their relation. If that try doesn't reach C, the search goes on through L39's four programs.

## The circuit (L41's, on L36's pools, and)

- **L40's binding:** L36's pools of 12 units each, `pu` for the agents and `au` for the patients, in place of
  L30's conjunctions.
- **The wave** (`motifs.recruited_wave`, `w`):
  - per object, a place latch, set by the goal's item, and a climb that excites the place: the wave reaches a
    place through its climb;
  - per recruited unit j, a comparator `wx{j}`. It is excited through plastic synapses by every place, and it
    excites every climb through plastic synapses;
  - per unit, an inhibition `wh{j}`, excited through plastic synapses by every place, which inhibits the unit's
    comparator (60 mV, not L41's 30);
  - per unit, a pointer `wk{j}_0`, set by the comparator.
- **The three times of binding.** L36's binding phase (`bind`, learning on) is split in three. In each, the agent,
  the relation and the patient are held, the recruited unit fires, and `explore` inhibits the places and the climbs.
  The teacher is the unit's fresh latch (`pu_fresh{j}`), on only for the unit recruited for the pair being bound.
  1. `teach`, `see_patient` (300 ms): the unit fires its comparator, and the patient's place is seen, so it binds
     to the comparator.
  2. `teach`, `see_agent` (200 ms): the agent is seen by its climb, so the comparator binds onto the climb. The
     places are shut (80 mV).
  3. `teach_self`, `see_self` (200 ms): the unit fires its inhibition, and the agent's place is seen, so it binds to
     the inhibition. The comparator is silent.

  Each link binds only in its own time, when its two ends fire together. Between the first and second times, the
  agent is shown again for 100 ms, with learning off and the pair still bound (below).
- **The hush:** while a pair is bound, `bind` inhibits every comparator (60 mV). The comparators of the units whose
  patient is seen would otherwise fire and bind to the climbs. The teacher (120 mV, not L41's 10) passes the hush.
- **The guide:**
  - `pointed_j` is the unit's pointer passed through the try pointer's first place (`pp_0`), with depressing
    synapses as L41's;
  - `guide_j` is the unit `pu_j` passed through `pointed_j`, and it excites `pu_j` (30 mV). A unit is a little
    active when its agent is held, so only a unit both pointed at and of the agent held fires;
  - the try pointer's later places shut `pointed_j` (`unguide`, 40 mV): the gate holds itself.
- **The relation written:**
  - `lead_r` is an association learned from the units while the relation r is bound (`w_max` 8 mV);
  - in the guided try, `lead_r` sets a latch `go_r`, which L41's gates write as the relation. T_clear_agent empties
    `go_r`, and nothing sets it while T_clear_agent and T_copy are on.
- **The pointers set by a comparator held** (`w_point` 8 mV, not 20), and the wave's descent onto the comparators
  at 60 mV (`w_down`).

A fact takes, after its second object:
- rest, 100 ms;
- recruit (`store`), 300 ms;
- the three times, 300, 200 and 200 ms, with the agent shown again between the first two (100 ms);
- rest, 200 ms.

The questions are L41's. The facts and questions are L39's, drawn the same.

## Conditions

| Condition | What changes |
|---|---|
| recruited wave | as above |
| no teacher | the lesion of the units onto the comparators: the comparators learn nothing, no pointer is set, the guided try writes no relation, and L40's search follows |
| no climb | the lesion of the agent seen by its climb: the comparators never learn where their wave climbs |
| no inhibition | the lesion of the units onto their inhibitions: no comparator is stopped by its agent's place, so every unit whose patient the wave reaches is pointed at |

## Measures

L41's measures are kept: linked, wrong, unlinked, tries, first.

- **map** is the share of the stored facts whose unit has its three links right. The unit is the one learned most
  strongly from the fact's agent and relation. Its three links, each above 1 mV, are:
  - the comparator's strongest input, from the patient's place;
  - the comparator's strongest output, onto the agent's climb;
  - the inhibition's strongest input, from the agent's place.
- **crossed** is the share of those facts with a second place or climb above a fifth of the right one's weight,
  in any of the three links.
- **extra** is the number of pointers per question, set at the end of the wave, on units whose pair doesn't lead
  one step closer to the goal.

## Results

20 seeds on the GPU (`L42_GPU=20`: the 80 runs as four networks of 20, 68 minutes), with standard errors over
seeds.

| Condition | Linked | Wrong | Unlinked | Tries | First | Map | Crossed | Extra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| recruited wave | 0.79 ± 0.03 | 0.07 ± 0.02 | 0.96 ± 0.02 | 1.46 ± 0.07 | 0.63 ± 0.04 | 0.99 ± 0.01 | 0.08 ± 0.02 | 0.08 ± 0.05 |
| no teacher | 0.70 ± 0.03 | 0.02 ± 0.02 | 1.00 ± 0.00 | 3.24 ± 0.07 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.05 ± 0.02 | 0.00 ± 0.00 |
| no climb | 0.70 ± 0.04 | 0.03 ± 0.02 | 0.99 ± 0.01 | 3.25 ± 0.06 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.01 ± 0.01 | 0.01 ± 0.01 |
| no inhibition | 0.65 ± 0.03 | 0.05 ± 0.02 | 0.89 ± 0.04 | 2.53 ± 0.12 | 0.25 ± 0.03 | 0.00 ± 0.00 | 0.08 ± 0.02 | 6.01 ± 0.16 |

"no teacher" is L40's search on the same trials, with one try more (the guided one, which writes no relation):
0.70 found, against L40's 0.75 and L41's 0.93 on the conjunctions. Its crossed (0.05) comes from the
comparators' untrained weights.

Over the 20 seeds, of the 292 linked questions of "recruited wave":
- 183 were found by the guided try and 48 by the programs after it;
- 39 ended on nothing;
- 22 ended on a wrong program: 19 on the guided try, 3 in the programs.

Against "no teacher" on the same questions:
- the wave found 55 paths that L40's search missed;
- L40's search found 28 that the wave missed.

Brian2 stays the reference. Seed 0 of "recruited wave" on Brian2 (Cython, 79 minutes) gives linked 0.92, wrong 0.00, unlinked 0.67, 1.18
tries, first 0.83, map 1.00, crossed 0.00 and extra 0.00. The same seed on the GPU gives the same answer to 14 of
its 18 questions. The 4 others are each decided by the guided try, on one platform and not the other:
- 0 ... 4: Brian2 ends on nothing, while the GPU's guided try finds it;
- 2 ... 1: Brian2 finds it by the second program, the GPU by the guided try;
- 3 ... 0 and 1 ... 5, unlinked: Brian2's guided try ends on a program, while the GPU ends on nothing.

All four turn on the guided try. Why it is decided differently on the two platforms hasn't been traced.

## What it shows

- **A recruited unit can teach the wave its pair.** No unit is wired for a pair in advance. Yet while a pair is
  bound, the unit recruited for it learns in three times the three links of L26's comparator: from the patient's
  place, onto the agent's climb, and the inhibition from the agent's place. Of the stored facts, 0.99 have all
  three right (map), and 0.08 also learned a second place or climb (crossed). Each link is learned in its own time
  because its two ends fire together only then.
- **The order comes from the facts on recruited units too.** A goal starts the wave backward, and the units it
  leaves pointed at are those whose fact leads one step closer: 0.08 extra pointers per question, against 6.01
  without the inhibition. The guided try lets fire only the unit pointed at and of the agent held. It finds 0.63
  of the linked questions, and a path takes 1.46 tries against 3.24 in L39's fixed order. Paths found rise from
  0.70 to 0.79.
- **Less sure than on the conjunctions.** L41 found 0.96 by the guided try, never a wrong program. Here the guided
  try writes a wrong program 19 times in 292 (wrong 0.07), and the unlinked questions end on nothing at 0.96, not
  1.00. A step on a recruited unit is a little less sure (L40), and the guided try is two such steps.
- **The guided try's second step leans on the relation of its first.** All 22 wrong programs of the guided try
  write one relation twice (r0 r0 or r1 r1). The trace of seed 4, "4 ... 5?" (r0 then r1), shows why:
  - when B is copied into the agent's role, the first step's relation is still held;
  - B's unit for that relation then has its whole pair and fires (72 Hz), though no pointer is set on it;
  - it drowns the unit pointed at (9 Hz) and keeps `go_0` on, which T_clear_agent doesn't empty;
  - r0 is written again, and a weak answer reaching C can count the try as found.

  The same leak finds the programs that repeat their relation. Without it, the unit pointed at for the second
  step rises when B is copied (96 Hz on seed 0, "3 ... 2?") and fades at T_clear_rel, before `go` is set: the
  guide alone holds the second step badly.
- **Each link is needed.**
  - Without the teacher, the comparators learn nothing (map 0.00) and the search is L40's.
  - Without the climb, a comparator never lights the place of its agent, so the wave stops at the goal: only the
    units whose patient is C are pointed at, none at A on a path of two steps. First 0.00, the search again L40's.
  - Without the inhibition, every unit whose patient the wave reaches is pointed at, toward the goal or away
    (6.01 extra pointers per question). The guided try writes both relations of A and finds 0.25. Paths found
    drop to 0.65, below "no teacher".

## How the settings were found

Each setting was found in a probe against a failure, on 4 seeds, the last on 20:
- **Three times, not one.**
  - In one time, the patient's place, the agent's climb and the agent's place were all lit together with the
    comparator.
  - The comparator then learned its agent's place as well as its patient's, and its inhibition the patient's place.
  - In the first probe: linked 0.12, wrong 0.25.
- **The places shut while the agent is seen by its climb, the climbs shut while a place is seen** (80 mV).
  Without these, a comparator of a fact already stored, fired by the place being seen, bound to the climb being
  taught.
- **The hush (60 mV) and a stronger teacher (120 mV).** The comparators of the units whose patient is seen fired
  and bound to the active climbs.
- **The inhibition onto its comparator at 60 mV, not 30.** When the patient's place and the agent's were lit
  together, the comparator fired before its inhibition held it.
- **The agent shown again before the second time.** The agent register faded before the third time, from 49 to
  14 Hz, and the inhibition learned the agent's place weakly. Two ways were tried:
  - the agent refreshed within the times: crossed rose from 0.23 to 0.71, because its place was seen while the
    comparator fired;
  - a phase of its own with learning off, still bound: crossed 0.06, extra pointers from 0.51 to 0.32 per question.

  A more sensitive seen gate made things worse.
- **The pointer set by a comparator held, the descent at 60 mV.** A comparator not leading closer fired a few
  spikes before its inhibition held it, and at 20 mV those spikes set its pointer. The two fixes, extra pointers
  per question:
  - at 20 mV, 0.32;
  - `w_point` 12, 0.24;
  - `w_point` 8 alone, 0.04, but 1.67 tries;
  - `w_down` 60 alone, 0.22;
  - both, 0.01, with first 0.63;
  - `w_down` 120 instead, 0.01 too, but linked 0.76.
- **The guide at 30 mV, not 20.** The unit pointed at faded before `go` was set: first 0.59 against 0.47.
- **`lead` at 8 mV, not L28's 16.** At 16 the units of the agent held, firing a little for half their pair, set both
  relations; at 5, nothing was set.
- **The guide shut by the try pointer's later places** (`unguide`, 40 mV).
  - The gate `pointed_j` holds itself, and stayed open through most of the first program's try.
  - With the guide at 30, a unit pointed at fired with its relation alone (half its pair) and wrote its patient.
    When that patient was the goal, the program was counted as found.
  - On 20 seeds, before and after:
    - "no climb": wrong 0.24 → 0.03, unlinked 0.58 → 0.99;
    - "no inhibition": linked 0.82 → 0.65;
    - "recruited wave": linked 0.78 → 0.79, first 0.61 → 0.63.

## Limits

- **Less sure than on the conjunctions:**
  - paths found 0.79 against L41's 0.99;
  - wrong programs 0.07, nearly all on the guided try: its second step writes the first step's relation again;
  - 39 of the 292 linked questions end on nothing.
- **Two fixes of the second step were tried, on seeds 0 to 3, and dropped.** Seeds 0 to 3 had only one wrong
  guided try to begin with, so the probes show what each fix costs, not whether it removes the wrong programs.
  Without a fix, the guided try found 34 paths.
  - The relation emptied at T_clear_agent and T_copy in the guided try (80 mV): 32 found by the guided try. With
    the `go` latches emptied too: 24.
  - The `go` latch set more easily (`w_set` 20, not 10): the halves of pairs set it as well, and the guided try
    wrote a wrong program 7 times, against 1.
- **The guided try differs between the platforms** on 4 of seed 0's 18 questions, two of them unlinked questions
  that Brian2's guided try answers.
- **The three times are cued from outside**, as L36's binding is. The order of the times is wired: `teach`,
  `teach_self` and the three `see_` inputs. A unit's comparator, inhibition and pointer exist in advance, one each
  per unit of the pool.
- **What L41 takes, L42 takes too:**
  - `explore` from outside;
  - 600 ms for the wave, set by the clock;
  - one question form;
  - the guided try a walk of two steps given by the clock;
  - ties at A broken by the relation register.
- **Settings by hand**, found on 4 seeds, then 20: L41's wave and search but for the settings above.
