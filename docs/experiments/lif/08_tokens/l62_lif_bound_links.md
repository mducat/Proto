# Experiment L62: relations and pointers as bound patterns (`l62_lif_bound_links.py`)

L61 held the objects as patterns inside the modules, but kept L60's pointers: each module has a pointer of log₂K
bits per relation, so its link latches grow with the number of relations. Here a module's identity is a pattern
too, of 3 units out of 12. Each module has one link store of 12 latches, shared by every relation.

The link of relation r to module k is stored as k's identity permuted by r's permutation. This is binding by
permutation, as in holographic and vector-symbolic codes. Asking r applies r's inverse permutation to the current
module's store, onto the address units. The address is decoded by each module's identity, with a veto by any unit
outside it. A store read with the wrong relation gives a scrambled pattern, which overlaps every identity by one unit
at most, so it reaches nothing.

## The circuit

- **Identity.** Module k's code is 3 of 12 units, the 8 codes overlapping by one unit at most. While the module is
  recruited, its code is on a write bus.
- **The store.** `st_j_u`, 12 holding latches per module. They are set by `set_j_r` (the relation's cue while
  `last_j`), relayed while `wbus_u`, onto `st_j_{PERM[r][u]}`.
- **The read.** `ar_r_j` is relayed while `st_j_{PERM[r][u]}`, onto the address unit `abus_u`: the inverse
  permutation.
- **The decode.** `res_in_k` is excited by its identity's units on the address and vetoed by any other unit.
- **The rest.** L61's patterns for the objects, clean-up and first step; L55's token step on L50's clock.
- **The permutations.** Relation 0 is stored unpermuted. Relation 1 is stored by `PERM[1]`, chosen among random
  permutations so that a permuted identity, or one read back with the wrong relation, overlaps every identity by one
  unit at most.

**A fix found while tuning: a floor under the latches.** Holding latches (recurrence 1.0) that were silent grew from
their noise over the seconds of a trial. A module then took a fourth unit, or a store a fourth address unit, and the
clean-up or the decode rejected it: on 8 tuning seeds, two steps answered 0.50 and four 0.29. A small steady
inhibition from the tonic input (2 mV; at 4 every latch was held off) keeps a silent unit silent. Stronger sets or
lower recurrences did worse. L61 would gain from the same floor.

## Conditions

| Condition | What changes |
|---|---|
| bound | as above |
| one key | both relations stored and read with the same permutation: the relation is not bound to the link |
| no veto | the address decoded by excitation alone |

## Questions and measures

**The questions.** L61's path and its questions of one to four steps, plus two with a relation that leads nowhere:
r1' from X, and r1 then r2'. Their answer is none.

**The measures.** The share of each kind of question answered right (for **none**, no answer), and **wrong**, a
question answered with the wrong object. Settings were tuned on 8 tuning seeds and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L62_GPU=8`, 10 min for the three conditions on an RTX 4070), with
standard errors over seeds (`results/l62_lif_bound_links_gpu.txt`):

| Condition | One | Two | Three | Four | None | Wrong |
|---|---:|---:|---:|---:|---:|---:|
| bound | 0.88 ± 0.03 | 0.82 ± 0.04 | 0.74 ± 0.05 | 0.74 ± 0.05 | 1.00 ± 0.00 | 0.02 ± 0.01 |
| one key | 0.87 ± 0.03 | 0.81 ± 0.04 | 0.73 ± 0.04 | 0.72 ± 0.04 | 0.14 ± 0.03 | 0.31 ± 0.01 |
| no veto | 0.08 ± 0.03 | 0.01 ± 0.01 | 0.06 ± 0.03 | 0.04 ± 0.02 | 0.54 ± 0.03 | 0.16 ± 0.01 |

**The binding.** It is what tells the relations apart. A question with a relation that leads nowhere gets no answer
on every report seed (1.00). With one key for both relations, the store is read whatever the relation asked, and
such questions get a wrong answer instead (none 0.14, wrong 0.31).

**On the path's own questions,** where the asked relation is the stored one, the two do the same (0.74 to 0.88).

**The decode's veto.** Without it, the address reaches modules that share a unit with it, and almost no question is
answered right.

**Compared with L61's pointers per relation.** The path is walked less surely: 0.74 against 0.87 to 0.95 at three
and four steps. The difference is in the latches that hold the patterns over a trial with six questions; it shows less
on the tuning seeds (0.83 to 0.96).


**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l62_lif_bound_links_brian2_check.txt`, 49 min on
Brian2 for 16 runs): the gain of bound over one key, paired by seed, on the questions with no answer +0.896 ± 0.044 on Brian2 against +0.938 ± 0.044 (difference −0.042 ± 0.027), at four steps +0.042 on both; the path itself is walked less surely on Brian2 (0.83 against 0.96 at four steps on these seeds, both conditions alike).

## Limits

- **The permutations are wired and chosen.** One per relation, chosen so that the 8 identities do not collide. A new
  relation needs a new permutation, wired into every module's store gates. The store's latches no longer grow with
  the relations, but its gates do (K × R × 12 write and read gates).
- **Each module stores one link.** A module with several links out would hold their superposition. Reading one of
  them would then bring the others' scrambled units onto the address, and the veto would reject it: superposed links
  are not tested.
- **The codes are small** (12 units, 8 identities, 11 objects): collisions are avoided by choice, not by dimension
  as in high-dimensional codes.
- **The floor under the latches is a setting found by hand.**
- **The step runs on L50's clock.**
- **Not checked on Brian2.**
- **Functional markers only** (§9.3, §9.4).

## Then

- Superposed links in one store, with more units, to measure the capacity.
- The step on the loop.
- A Brian2 check of L56 to L62.
