# Experiment L59: freeing decided by the network (`l59_lif_answered_freed.py`)

L57 freed a structure with a forget input given from outside. Here the network frees a structure itself, once its
question is answered.

A question is asked in the context of the structure it is about (`ctx_e`, given with the origin and the goal). When
L56's walk stops on the goal (`found`), the context, relayed while `found` holds (`answered_e`), drives that context's
forget. The modules tagged with the context are wiped (L57's wipe) and are free for the next structure.

## The circuit

- **The walk.** L56's walk to a goal on L55's tokens, driven by the loop of selection.
- **The contexts.** L57's tags and wipe, now one function (`l57.add_contexts`).
- **The freeing.** `answered_e`, the context relayed while `found`, drives `forget_e` at 4 mV.

**Fixes found while tuning:**
- *The forget's drive.* At 20 mV the forget input fired at 250 Hz (it fires at 45 Hz when given from outside). It
  leaked through every module's freeing gate and wiped the kept structure S2.
- *The tags.* A context's leak through a closed setter, held by the latch's recurrence, tagged another structure's
  modules at 45 Hz. The tags are now set at 20 instead of 60, and the freeing gates have a hold of 60. The same change
  is in L57, which was run again with it (below).
- *The loop after a question.* `found` held into the next writing, and since that writing used the same context, it
  wiped the structure as it was written. The loop is now reset (`again`) after each question as well as before.

## A trial

1. S1 (three tokens, context 0) fills modules 0 to 2.
2. S2 (three tokens, context 1) fills modules 3 to 5.
3. A question on S1, from its origin to its last object (two steps). Once answered, it frees S1.
4. S3, L55's path X r1 A r2 B r3 A r2 C, is written in context 0 into the modules left free: 0, 1, 2, then 6 and 7.
5. A question on S3, to C (four steps, through both A). Once answered, it frees S3.
6. A question on S2, to its last object (two steps).

Each origin is held once in the structures present. Three trials a seed.

## Conditions

| Condition | What changes |
|---|---|
| answered freed | as above |
| no freeing | `answered_e` cut: S1 is never freed, so S3 finds only two modules |

## Measures

- **s1**, **s3**, **s2**: the share of questions on each structure that end on `found` held, with the answer the goal;
- **followed**: of S3's questions found right, the share whose answers followed its tokens in order;
- **time**: the ms to `found` on S3's questions found right.

Settings were tuned on 8 tuning seeds and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L59_GPU=8`, about 12 min for the two conditions on an RTX 4070), with
standard errors over seeds (`results/l59_lif_answered_freed_gpu.txt`):

| Condition | S1 | S3 | Followed | S2 | Time (ms) |
|---|---:|---:|---:|---:|---:|
| answered freed | 0.99 ± 0.01 | 0.95 ± 0.03 | 0.94 ± 0.03 | 0.99 ± 0.01 | 1992 ± 29 |
| no freeing | 0.98 ± 0.01 | 0.42 ± 0.04 | 0.00 ± 0.00 | 0.97 ± 0.01 | 1349 ± 122 |

**Answered freed.** Answering S1's question frees its modules with nothing given from outside. S3, written into them
and past S2's modules, is walked to C at 0.95, 0.94 of the time along its tokens in order. S2, kept, answers 0.99.

**No freeing.** S3 finds two modules. Its goal is still reached 0.42 of the time, but never along S3 (followed 0.00):
the walk reaches C by another structure that holds it (S2 draws two of its objects from S3's).


**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l59_lif_answered_freed_brian2_check.txt`, 69 min on
Brian2 for 16 runs): the gain of answered freed over no freeing, paired by seed, on S3 +0.333 ± 0.227 on Brian2 against +0.458 ± 0.235 (difference −0.125 ± 0.061, two errors: the freeing gains less on Brian2), S2 0.000 against +0.042.

## Limits

- **The context of a question is given with it.** The network frees the structure it was asked about, but which
  structure a question is about is given from outside (`ctx_e`).
- **Freeing once answered is one policy.** A structure could also be freed when no module is left, or when it is
  oldest; that is not tested.
- **Each structure is asked once.** It is freed at its first answer.
- **The walk is L56's walk to a goal**, not L58's walk by relations.
- **Not checked on Brian2.**
- **Functional markers only** (§9.3, §9.4).

## Then

L60: pointers instead of wires (roadmap item 7), so that the cost of the links no longer grows as K² × R.
