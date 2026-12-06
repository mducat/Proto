# Experiment L68: knowledge placed on the map (`experiments/lif/08_tokens/l68_placed_knowledge/`)

The first step of roadmap item 9 (`docs/design/knowledge_on_map.md`): the map circuit of L67, pointed at knowledge
other than places. Things stand at places and are related to each other, and a question combines links of both kinds.
Built on `lib/map_plan_shared`: `lib/map_plan` with its links written and read through a shared binding (below).

## Step 1: things at places, related to each other (`1_things/`)

The world is L67's (3 by 3 places, the border a ring, the centre a dead end joined to the junction; turned and
mirrored per seed), each place showing its own object. Four things stand on four places, none on the junction: two
doors, each its own object, and two keys that show the same object. Key 1 opens door 1, key 2 door 2. Thirteen tokens
(nine places, two doors, two keys), eight relations: the four moves, `holds` (place to thing), `at` (thing to place),
`opens` (key to door), `opened by` (door to key), each the inverse of another, so one showing writes a link both ways.

- **Written by lib/map's showing only.** L67's tour; then each door at its place (the place looked at again with
  `back`, the door shown with `holds`); each key at its place the same way, then its door shown with `back` and
  `opens`. No new write.
- **A question starts from an object and names relations one at a time.** The object's token is found by its content
  (L62's match of the origin); the protocol turns on `via[r]` for the relation of each step, and the step is the
  walk's own (ask, the token reached copied as the current one). A relation not allowed is barred from the walk's
  search (`avail[r] until barred[r]`, `barred[r] = tonic & !via[r]`); one that has just been used is not asked again.
- **Going to a thing.** "Go to the place of what opens this door": the two links (`opened by`, `at`) end on a token,
  L67's wave is seeded on that token (`target`, set where the wave is seeded: with keys that look alike, an object
  does not name a goal), and the guided walk is carried out in the world and stops on it. The stop waits for the move
  to be given to the world (`hit += on_target & taken`).
- **The protocol paces the question** (which relation is allowed at each step) as it paces the wave in L67.

Questions, eleven per seed in random order, then two fetches: `fact` (one relational link: what a place holds, where a
door is, what opens a door), `none` (a relation that leads nowhere), `mixed` (a relational link and a move), `through
key` (two relational links through a key: what the thing at a place opens; where what opens a door is), `three` (what
stands one move from the place of what opens a door), fetch near (one or two moves) and far (three or more).

Conditions: `bound` (the circuit); `one key` (every relation the same permutation: the lesion of binding by
relation); `types` (the second key shown with `back`: one token for the two keys that look alike); `any relation`
(the relations of a question not barred: every relation asked). Extra: `no wave` (L67's control).

### Results (40 report seeds, GPU, `results/l68_1_things_gpu.txt`; mean ± standard error over seeds)

| condition | fact | none | mixed | through key | three | fetch near | fetch far | goal token | planned |
|---|---|---|---|---|---|---|---|---|---|
| bound | 0.97 ± 0.02 | 1.00 ± 0.00 | 0.99 ± 0.01 | 0.89 ± 0.04 | 0.93 ± 0.04 | 0.88 ± 0.05 | 0.75 ± 0.07 | 0.90 ± 0.03 | 0.97 ± 0.02 |
| one key | 0.28 ± 0.04 | 0.15 ± 0.04 | 0.11 ± 0.03 | 0.06 ± 0.03 | 0.10 ± 0.05 | 0.03 ± 0.02 | 0.00 ± 0.00 | 0.20 ± 0.04 | 0.96 ± 0.02 |
| types | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.97 ± 0.02 | 0.44 ± 0.06 | 0.55 ± 0.08 | 0.47 ± 0.08 | 0.30 ± 0.07 | 0.36 ± 0.04 | 0.88 ± 0.05 |
| any relation | 0.22 ± 0.03 | 0.10 ± 0.02 | 0.33 ± 0.05 | 0.00 ± 0.00 | 0.05 ± 0.03 | 0.05 ± 0.03 | 0.07 ± 0.04 | 0.04 ± 0.02 | 0.80 ± 0.05 |

Every fetch that ended on the key's place got there by a shortest path (the two `short` columns equal near and far).
`goal token`: the two links ended on the token of the key's place; `planned`: the wave lit the agent's token. Wrong
answers among the relational questions: 0.00 (bound), 0.68, 0.11, 0.73.

- Questions across links of both kinds are answered: one link 0.97, two links through a key 0.89, three links 0.93.
- Binding by relation is needed (`one key`: 0.06 through a key), and so is the choice of the relation at each step
  (`any relation`: 0.00).
- Tokens, not types: with one token for the two keys, the questions that go through a key fall to 0.44 and the
  fetches to 0.47 and 0.30, while the questions that do not touch a key stay at 1.00. A token per thing is what tells
  two things that look alike apart.
- Where it loses: the two links that give the goal's token miss one time in ten (0.90), which bounds the fetches;
  far fetches lose more (0.75), as L67's far walks did (0.84 there). Not traced yet, and no value was searched:
  the shared binding's values are the bench's, L67's plan and walk are as in `lib/map_plan`.

Tuning seeds were used to make it run (2 to 4 seeds, the first values that worked); the report seeds once. A first
pass on the report seeds stopped by itself at 12 seeds (every contrast established); the table is the full run.
Not checked on Brian2.

### The shared binding (`lib/map_plan_shared`)

The first version was built on `lib/map_plan` as it is: a gate per token, relation and identity unit, three times (the
link on, the link back, the read), 937k neurons at 13 tokens and 8 relations, one copy per GPU batch, a report in
four to five hours. On two tuning seeds it gave 1.00 on every measure; its report was stopped half way and is not
reported. The permutation does not depend on the token, so `lib/map_plan_shared` does it once on a bus
(`experiments/bench/map_shared_binding`): 293k neurons, the same 1.00 on the same two tuning seeds, a report in an
hour and a half. The library takes the three gates out of the libraries below it with `use ... without writing,
coming, asked` (`docs/netlang.md`), added to the language for this. **The per-token gates were not run on the report
seeds**, so the table above cannot say whether the shared binding costs accuracy here; on the bench (12 search
seeds) it read single links at 1.00 and through a key at 0.96 ± 0.04 against 1.00.

## Limits

- The protocol names the relation of each step; the network does not choose which relations a question needs (L69).
- Objects were all seen in tuning; step 2 (things never used, more things than tuned) is not built.
- A question starts from the object's token found by content: asked from a key's object, it would match both keys.
  No question starts from a key.
- Each (entity, relation) has one target at most.
