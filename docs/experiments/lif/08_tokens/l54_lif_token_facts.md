# Experiment L54: facts held as tokens, links labelled by relation (`l54_lif_token_facts.py`)

The step after L53 in `docs/design/replicated_modules.md`. In L53 the links between modules carried only an order.
Here they carry a relation, and the modules hold facts.

"A r B" is written as two tokens: A into a free module, B into the next, joined by a latch of relation r. An object
met in several facts has a token in each. A step from an object therefore has to find that object's tokens by their
content, and keep the one whose link carries the relation asked. That step is L50's (ask, clear the agent, copy the
answer in as agent), run on L50's clock.

## The circuit

**Writing (L53's).** An object shown recruits the first free of 8 modules (`rec_k`) and is written through its gates.
`last_k` marks the module written last. The second object of a fact is shown with its relation's cue (`rel_r`, two
relations). The link `link_r_j_k` (a holding latch) is set by `rel_r` relayed while L53's setter `set_j_k` fires
(`rec_k` while `last_j`). The first object of a fact is shown with no cue, so no link joins two facts.

**The agent.** `x` is a register of the objects, written from the origin (`orig_i`, given) and by the copy.

**The match.** `match_k` fires while module k holds the agent's object: a gate per object relays `m_k_i` while
`x_i`.

**The ask.** `ask_r` is given from outside, on L50's clock:
- `ar_r_k` relays `ask_r` while `match_k`;
- `via_r_k_j` relays `ar_r_k` while `link_r_k_j`, onto `res_j`, a register over the modules (the token reached).

**The answer.** `ans` is a register of the objects, read from the token reached (`m_j_i` while `res_j`).

**The step, on L50's clock:**
1. ask (300 ms);
2. clear the agent (250 ms);
3. copy the answer in as agent (200 ms);
4. clear the token reached and the answer (250 ms).

The last step's answer is read over the last 100 ms of its ask: the object above 20 Hz, or none.

**Leaks found while tuning, and their fixes:**
- *Gates relaying a register's item.* A gate on a module's item, or on the answer, leaked the item's onset burst
  (150 to 250 Hz) through a hold of 30. Those gates (`mx`, `read`, `via`) now have a hold of 60.
- *The copy.* The copy relays its tick while the answer holds, rather than the answer while the tick is on: the
  answer as the source (300 Hz) leaked through even a hold of 60 and wrote the agent during the ask.
- *The clears.* At 100 ms the registers came back after a clear (their slow recurrence outlasts it), so the clears
  last 250 ms.

## Conditions

| Condition | What changes |
|---|---|
| tokens | as above |
| no labels | each ask follows the links of every relation (`via` also through `link_r'_k_j`, r' not asked): the lesion of the labels |
| types | the reference: L53's chain of types with labels, a latch `link_r_a_b` between the objects themselves (set by `rel_r` relayed while `obj_b` and `last_a`); the ask relayed while `x_a` and `link_r_a_b` straight onto `ans_b` |

## Facts and questions

**The facts.** Three trials a seed, each of four facts on five of the six objects, shown in a shuffled order:
- a path O0 r1 O1 r2 O2 r3 O3, the relations drawn;
- a branch O1 r' D, r' the other relation than r2, so that at O1 both relations lead somewhere.

The 8 modules hold the four facts. O1 and O2 each have two tokens.

**The questions.** Five per trial, after its facts:
- **one**: O1 asked r2 (answer O2), and O1 asked r' (answer D);
- **two**: O0 asked r1 then r2 (answer O2, through the branch);
- **three**: O0 asked r1, r2, r3 (answer O3);
- **none**: O3 asked either relation (there is no such fact);
- **wrong**: the share of questions with an answer that got the wrong object.

Settings were tuned on 8 tuning seeds, in about five rounds of probes, and are reported on `REPORT_SEEDS`.

## Results

These were run on 40 report seeds on the GPU (`L54_GPU=8`, 4 min 41 s for the three conditions on an RTX 4070; run
again with a setter driving its `leave` at 2.0, tuned in L55; at L53's 1.0 the table differed only in "none", 0.94 and
0.93), with
standard errors over seeds (`results/l54_lif_token_facts_gpu.txt`):

| Condition | One | Two | Three | None | Wrong |
|---|---:|---:|---:|---:|---:|
| tokens | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.97 ± 0.01 | 0.96 ± 0.02 | 0.01 ± 0.01 |
| no labels | 0.49 ± 0.02 | 0.51 ± 0.05 | 0.45 ± 0.05 | 0.95 ± 0.02 | 0.38 ± 0.01 |
| types | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.99 ± 0.01 | 0.01 ± 0.00 |

**Tokens.** Facts held as tokens answer as well as the chain of types, up to three steps: 0.97 against 0.98 on three
steps. The step finds an object's tokens by content, and keeps the one whose link carries the relation asked.

**No labels.** Without the labels the step takes either relation, so it answers at chance at the branch and at every
step whose object has two out-links. The questions of one step answer 0.49. The wrong answers rise to 0.38.

**None.** The tokens answer something to 4 % of the questions with no fact, against 1 % for types. This was not
traced.

**Checked against Brian2** on report seeds 100 to 107 (`crosscheck.py`, `results/l54_lif_token_facts_brian2_check.txt`,
18 min on Brian2 for 16 runs). The tokens answer every question of one, two and three steps on both. The lesion of
the labels answers 0.52, 0.46 and 0.46 on Brian2 against 0.46, 0.50 and 0.50 on the GPU. The gains differ by
−0.063 ± 0.030, +0.042 ± 0.042 and +0.042 ± 0.042: the first is just over two errors, from the lesion at chance
on one step.

## Limits

- **Tokens bring nothing here that types lack** (L55 tests the case where they do). The facts are consistent (one answer per object and relation), so a
  chain of types with labels does as well. L54 shows that a token store with content-addressed steps can run L50's
  step. Tokens would be needed when the same object and relation lead to different places in different facts,
  structures or episodes. That case is not tested yet.
- **The tokens cost far more neurons.** 34,160 neurons for 8 modules (about 220 gates of `via` alone), against 13,880
  for the types. The links grow as modules² × relations.
- **The times are given from outside.** The step runs on L50's clock, not on L51's loop. The relations asked, the
  presentations and the clears are timed from outside.
- **Each module has its own item populations**, wired to the inputs.
- **Functional markers only** (§9.3, §9.4).

## Then

A case only tokens can hold: facts whose object and relation are the same but whose targets differ by episode or by
place in a structure, asked from a token rather than from an object. Then modules freed and reused, and the step on
L51's loop.
