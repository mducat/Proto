# Experiment L57: modules freed and reused (`l57_lif_freed_tokens.py`)

In L53 to L56 the modules fill in a fixed order: the first free one wins. So a structure's links always join
neighbouring modules, and a wired handover from one module to the next would have done as well. Here a structure no
longer needed is freed, and the next one is written into the modules it leaves, wherever they are. Its links then
jump over modules that another structure still holds.

## The circuit

L55's token step on L50's clock, with two additions:

- **Tags.** A context input is given with each structure's objects (`ctx_e`, two contexts). Each module written
  while a context is on is tagged with it (`tag_e_k`, a holding latch, set by the context relayed while `rec_k`).
- **Freeing.** A forget input (`forget_e`, given, 400 ms) is relayed while `tag_e_k` holds and wipes module k: its
  items, `taken_k`, `last_k`, and every link into or out of it.
  - *The tag is left on.* Wiped with the rest, it closed its own gate within 100 ms. `taken` then came back from its
    slow recurrence, and the module was skipped (on tuning seed 1, the path's last object found no module).
  - *The tag is not needed afterwards.* A module written again in the same context is simply tagged again.

## A trial

1. S1, a path of three tokens in context 0, fills modules 0 to 2.
2. S2, three tokens in context 1, fills modules 3 to 5.
3. S1 is freed.
4. S3, L55's path X r1 A r2 B r3 A r2 C, is written in context 0 into the free modules: 0, 1, 2, then 6 and 7. Its
   link from the third token to the fourth jumps over S2's modules.
5. Questions are asked with the token step: from X with S3's relations (one to four steps, as in L55), and from S2's
   origin (one and two steps).

X and S2's origin are each held once in S2 and S3, so the first step, found by content, is not ambiguous.

## Conditions

| Condition | What changes |
|---|---|
| freed | as above |
| no free | `forget_0` wipes nothing: S3 finds two free modules (6 and 7) |
| no wipe | freeing resets `taken`, `last` and the links, but not the items: the modules still hold S1's objects, so `taken` is set again as soon as the input ends and S3 again finds only modules 6 and 7 |

## Measures

- **one**, **two**, **three**, **four**: the share of S3's questions answered right, as in L55;
- **s2**: the share of S2's questions answered right;
- **wrong**: a question answered with the wrong object.

Settings were tuned on 8 tuning seeds, in two rounds (the wipe and the tag), and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L57_GPU=8`, 8 min 4 s for the three conditions on an RTX 4070), with
standard errors over seeds (`results/l57_lif_freed_tokens_gpu.txt`):

| Condition | One | Two | Three | Four | S2 | Wrong |
|---|---:|---:|---:|---:|---:|---:|
| freed | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.96 ± 0.02 | 0.01 ± 0.01 |
| no free | 0.95 ± 0.02 | 0.01 ± 0.01 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.86 ± 0.03 | 0.04 ± 0.01 |
| no wipe | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.95 ± 0.02 | 0.01 ± 0.01 |

**Freed.** S3, written into the modules S1 left and the two after S2, is walked as surely as L55's path written in
order: 0.99 at three steps and 0.99 at four, against L55's 0.99 and 0.97. Its link from the third token to the fourth
joins module 2 to module 6. S2, written between them and kept, answers 0.96.

**No free and no wipe.** Without the freeing, or with the items left, S3 finds only two modules. It answers its first
step and almost nothing beyond (0.00 to 0.01). These are from the run with L54's cuts carried
over (L55's note) and with the tags set at 20 (L59's fix; at 60, S2 answered 0.94); before both, four steps
0.96.

The links no longer follow the order in which the modules fill, and the walk does not depend on that order.


**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l57_lif_freed_tokens_brian2_check.txt`, 34 min on
Brian2 for 16 runs): the gain of freed over no free, paired by seed, at four steps +1.000 on both, S2 −0.021 ± 0.021 against 0.000.

## Limits

- **The step runs on L50's clock**, not on L56's loop.
- **Freeing is commanded from outside**, by context: what decides that a structure is no longer needed is not
  modelled.
- **The contexts are given inputs**, two of them, and a module carries one tag per context.
- **The questions do not test what follows a wiped link.** No question asks past the end of S1, or from S1's
  objects after freeing. That the wipe of the links leaves nothing behind is shown only by S3 answering right in
  modules S1 used.
- **"No wipe" fails like "no free".** Its modules are taken again, and nothing is written over S1's objects. So it
  tests the need to wipe the items, not what an unwiped item would do to a new token.
- **Not checked on Brian2.**
- **Functional markers only** (§9.3, §9.4).

## Then

Freeing chosen by the network, for instance a structure freed once its question is answered. Then the relation asked
chosen on L56's loop, and patterns inside the modules (roadmap item 7).
