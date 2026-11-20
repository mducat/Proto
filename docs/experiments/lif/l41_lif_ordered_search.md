# Experiment L41: the path search ordered by a wave over the facts (`l41_lif_ordered_search.py`)

L39 found paths of two steps by trying the four programs of two relations in a fixed order: 2.30 tries for the
paths it found. What had been learned played no part in that order. Here the facts, as they are stored, also teach
L26's planner. Objects are its places and relations its moves: a fact "x r y" is a transition from x to y. Asked
"A ... C?", the goal C starts a wave backward through what was learned. Each object the wave reaches holds a
pointer to the relation that leads one step closer to C. The first try follows the pointers:
1. the relation of the pointer at A;
2. the answer B carried into the agent's role;
3. the relation of the pointer at B.

If that try doesn't reach C, the search goes on through L39's four programs. The order of the tries comes from
the facts: the program the network tries first is the one the wave set.

## The circuit (L39's, and)

- **L26's learning wave** (`motifs.learning_wave`, `w`):
  - a place latch per object, set by the goal register's item;
  - a comparator per pair (object, relation), 14 in all. Each is taught by L30's conjunction for the pair
    (`pcj_r_x`, which fires while x is held as agent and r as relation), and excited through plastic synapses by
    every place (L26's triplet rule, `a_plus` 0.5).
- **Learning by exploring.** The patient's item is seen by its place through a gate that `explore` opens (`seen`).
  `explore` is on while facts are stored and inhibits the places (60 mV), so that seeing a place sets nothing.
  When "x r y" is stored, y's place binds to the comparator (x, r): the backward image of the fact.
- **The pointers** (`motifs.pointers`, `wk`): a latch per pair, set by its comparator. `explore` inhibits them too,
  so nothing is pointed while facts are stored, when the teacher fires the comparators.
- **The guide**: a gate per pair, the pointer through the agent's item (depressing synapses, as L30's
  conjunctions read the roles), onto `lead_r`. `lead_r` reaches the relation's input through gates opened by the
  try pointer's first place (`go_r`) and by T_rel1 or T_rel2.
- **The try pointer** (`pp`): L39's, with six places: the guided try, the four programs, the end; its places hold
  a little more (0.7).
- **The clear**: `clear_prog` also inhibits the wave's places, comparators and pointers (40 mV).

A question is L39's, with three changes:
- `explore` on through the clear and the origin, which holds the wave off until the goal is given;
- 600 ms for the wave after the goal is written;
- six tries.

The facts and questions are L39's, drawn the same.

## Conditions

| Condition | What changes |
|---|---|
| ordered | as above |
| no teacher | the lesion of the conjunctions onto the comparators: the wave learns nothing, no pointer is set, the guided try writes no relation, and L39's search follows |
| no own-place inhibition | the lesion of each place onto its comparators: a comparator fires whenever the place its move leads to is on, so every learned pair sets its pointer, toward the goal or not |

## Measures

L39's (linked, wrong, unlinked, tries), the program found read in the window where `found` first fires, and:
- **first:** share of the linked questions found by the guided try;
- **map:** share of the 12 stored pairs whose comparator's strongest learned weight comes from the patient's place,
  above 1 mV (L26's);
- **crossed:** share of the stored pairs whose comparator also learned another place, above a fifth of the
  patient's weight.

## Results

20 seeds on the GPU (`L41_GPU=30`, the 60 runs as two networks of 30, 24 minutes), with standard errors over
seeds.

| Condition | Linked | Wrong | Unlinked | Tries | First | Map | Crossed |
|---|---:|---:|---:|---:|---:|---:|---:|
| ordered | 0.99 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.08 ± 0.03 | 0.96 ± 0.01 | 1.00 ± 0.00 | 0.00 ± 0.00 |
| no teacher | 0.93 ± 0.02 | 0.00 ± 0.00 | 1.00 ± 0.00 | 3.29 ± 0.07 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| no own-place inhibition | 0.75 ± 0.03 | 0.14 ± 0.02 | 1.00 ± 0.00 | 2.49 ± 0.13 | 0.24 ± 0.03 | 1.00 ± 0.00 | 0.00 ± 0.00 |

"no teacher" is L39's search on the same trials, with one try more (the guided one, which writes no relation):
3.29 tries against L39's 2.30, and 0.93 found against 0.86 (with the try pointer held a little more, below).

Over the 20 seeds, of the 292 linked questions of "ordered": 279 found by the guided try, 10 by the programs after
it, 3 missed (on three seeds, one each). 55 have two programs that reach C, A then holding two pointers on a
shortest way; the guided try found 53 of them.

Brian2 stays the reference. Seed 0 of "ordered" on Brian2 (Cython, 45 minutes): linked 1.00, wrong 0.00,
unlinked 1.00, 1.00 try, first 1.00, map 1.00, crossed 0.00; the same seed on the GPU gives the same answer to each of
its 18 questions.

## What it shows

- **The network tries first what it knows leads to the goal.** Storing the facts teaches L26's wave as well:
  every stored pair's comparator learns its patient's place, and only it (map 1.00, crossed 0.00). A goal then
  starts a wave backward through the facts, and the pointers it leaves say, at each object, which relation leads
  one step closer. Following them, the first try reaches the goal 0.96 of the time: 1.08 tries for a path found,
  against 3.29 when the wave learns nothing and the four programs come in their fixed order.
- **The search is still checked by its outcome.** The guided try passes through the same hit as the programs: when
  it doesn't reach C, the programs follow and find 10 of the 13 the guided try missed. No program not reaching C
  is kept (wrong 0.00), and the unlinked questions end on nothing (1.00): whatever pointers the wave leaves,
  two steps from A don't reach C.
- **The order is the wave's, not the facts' alone.** Without each place's inhibition of its own comparators, a
  comparator fires whenever its pair's patient is reached, so every pair learned sets its pointer, toward the goal
  or away. At each object both relations are pointed at, both are written, and the first try is guided by nothing:
  0.24 found by it. The questions then hold two relations at once, and the goal can be among the answers of a
  try whose strongest relations make a program that doesn't reach C (wrong 0.14, 40 of 41 on the guided try).
- **What the wave learned is what was stored.** Without the teacher, the comparators learn nothing (map 0.00), no
  pointer is set, and the search is L39's.

## How the settings were found

Each setting was found in a probe against a failure, on 4 seeds:
- **The patient seen only while exploring.** After a fact, the patient stays held in the role register. Seen by
  its place outside exploration, it started a wave of its own with no goal, and every pointer was set.
- **The wave held off while loading.** A place or a pointer left at a few hertz by the question before (the learned
  weights reach 24 mV) started the wave again before the goal was given, even after `clear_prog`. `explore`, on
  through the clear and the origin, silences them, as L26 starts its wave only after the goal.
- **No pointer while exploring.** Pointers set while facts were stored, when the teacher fires the comparators,
  held into the first question.
- **Pointers read through depressing synapses.** Pointers fire between 50 and 300 Hz. Through plain gates, the
  strongest leaked through the agent's gates whatever the agent.
- **The explore inhibition at 60 mV, not L26's 30.** At 30 the place seen latched at 400 Hz, and the comparators
  of facts already stored that lead to it fired and drove their own places. The teacher of the fact being stored
  then bound those places too: 0.27 of the comparators learned a second place, and pointers were set on pairs not
  leading closer. Over the 4 seeds of the probe, at 30: crossed 0.27, first 0.67, 1.57 tries; at 60: crossed
  0.00, first 0.94, 1.00 try. L37's rate-selective learning (`a_plus` 0.1) changed nothing.
- **The try pointer held a little more** (self-excitation 0.7, not L32's 0.65). On 20 seeds, one seed missed 13
  of its 17 linked questions: its pointer's first place faded within the guided try (from 83 to 0 Hz), so the
  second step wrote no relation and the pointer never moved on. At 0.7, linked 0.99 against 0.96 on the same 20
  seeds of "ordered" (in one network of 20). "no teacher", L39's search on the same pointer, has it too.
- **The program read when the goal is reached.** The pointer's place is read in the window where `found` first
  fires, not at the end of the question as in L39: after a guided try found, five tries of silence follow, in
  which `found` and the pointer fade.

## Limits

- **Planning on what was stored, one way.** The wave runs backward from the goal over patient-of links; the
  agent-of question, longer paths and a mix of questions aren't planned, and the guided try is a walk of two steps
  given by the clock.
- **On L30's conjunctions.** The teacher of a pair is its conjunction, a unit wired for the pair. On L36's
  recruited units no unit is known in advance for a pair; how a recruited unit would teach the wave is open.
- **The wave and the pointers take more than the facts:**
  - a comparator and a pointer for every pair (object, relation) exist in advance, as in L26;
  - `explore` is an input from outside, on while facts are stored and while a question is loaded;
  - 600 ms for the wave, set by the clock.
- **Ties at A are broken by the relation register's competition**, not by the wave: when both relations lead
  one step closer, both are written and one wins.
- **Settings by hand**, found on 4 seeds, then 20 (below); L26's wave but for the explore inhibition, L39's search
  but for the try pointer.
