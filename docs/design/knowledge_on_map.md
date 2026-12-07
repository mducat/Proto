# Knowledge placed on the map (L68, roadmap item 9): a design for review

Status: approved (2026-12-06). Decided with it: L68 is built on the per-token gates as they are; the shared binding
circuit and a way to replace a library's line (which a link store held in synapses would need too) are left for
later, so step 2 of the order is not done now. Nothing here was run on the GPU. What
depended on L67's run on the new `lib/map` is marked **[L67]**; that run is in (abb552f), see Questions and measures.

**Update, same day:** the way to replace a library's lines was decided after all (`use "lib" without name, ...`,
`docs/netlang.md`), and L68.1 runs on the shared binding (`lib/map_plan_shared`, 293k neurons); its results are in
`docs/experiments/lif/08_tokens/l68_lif_placed_knowledge.md`. What follows is the design as approved. The
experiments after L68 were numbered one higher since (L69 is now types and individuals,
`docs/design/types_and_individuals.md`): and again when L71 (a question told in order) and L72 (a conclusion stored) were added: the current numbers are
in `docs/roadmap.md`, which this file's L69 to L73 no longer match.

## The two benches, done (2026-12-06)

Steps 1 and 2 of the order were run on the 12 search seeds (`experiments/bench/README.md`,
`results/bench_map_eight_keys.txt`, `results/bench_map_shared_binding.txt`); step 3 (the facts written and decoded)
is covered by the first.

- **Eight keys read as four did.** On `lib/map` with the appendix's constants, L67's tour and L68's facts written by
  the tour's own write: every link read alone at 1.00 ± 0.00 (moves from stores of three links, `holds`, `at`,
  `opened by`), two links through a look-alike key 1.00 ± 0.00, a relation leading nowhere answered none at
  0.94 ± 0.03, wrong 0.01; with one key 0.00 to 0.08. So the writes of the design need no new line, and the two keys
  that look alike get a token each.
- **The shared binding works on the bench.** In L67's regime (four keys): links on, back and the junction's three
  1.00 ± 0.00, as the per-token gates; a wall answered none 0.92 ± 0.03 against 0.97 ± 0.02. With eight keys and the
  things: single links 1.00, through a key 0.96 ± 0.04, none 0.90 ± 0.04 (per token: 1.00 and 0.94 ± 0.03). One
  fix of leaks, no value searched. Its links cost 167k neurons where the per-token gates cost about 830k.
- **Measured cost of the per-token way**: 80 s a job for a copy of a million neurons over 37 s of simulated time, so
  about 3 min a job for L68.1's 75 s.
- **Still open**: the shared way is not in the libraries (it needs a line of a library replaced, or a switch, which
  the user put off), was not run under a walk or a wave, and answers none a little less often. L68 is built on the
  per-token gates as decided; the shared way can replace them later under the same questions.

## What it should show

L65 to L67 built a map: places as tokens, the four moves as bound links, a walk, a wave that plans. A map of places
joined by moves and a set of facts joined by relations are the same structure, a labelled graph (roadmap item 9). L68
is the first experiment that uses the map circuit for knowledge: things stand at places and are related to each other,
and questions need links of both kinds.

Three claims, each with its lesion:

1. **One substrate for space and facts.** A fact ("the key is at P", "the key opens the door") is written by the
   same lines that write a move of the tour, with a new key and nothing else. A question follows relational links and
   moves in one chain, by the same step. Lesion: one key for every relation.
2. **Instances, not types (the problem of two).** Two keys look alike. Each stands at its own place and opens its own
   door. "What does the thing at P open?" has an answer only if each key is its own token: one node per object holds
   two places and two doors under the same relations. This is L55's case (the same object leading elsewhere), now in
   facts rather than in a path, and the second of Jackendoff's four challenges to neural accounts of language (2002:
   the massiveness of binding, the problem of two, variables, binding in working memory against long-term memory).
   Lesion: types (the second key found again by content, so one token).
3. **A goal derived, then planned to.** "Go to the place of the thing that opens door D": two relational links give a
   token, L67's wave starts from that token, and the walk is carried out in the world. The goal is never named from
   outside. This is the first half of the key world's task (e15: the key before the door), which the rate model could
   not do. Lesion: no wave (L65's search) **[L67]**.

Step 2 runs the same circuit, no value changed, on things whose patterns no tuning run showed and on more things
(systematic binding on fillers never met, as L46 did for the search).

Names (`docs/design/experiment_naming.md`): `experiments/lif/08_tokens/l68_placed_knowledge/`, steps `1_things/` (L68.1)
and `2_held_out/` (L68.2); doc `docs/experiments/lif/08_tokens/l68_lif_placed_knowledge.md`; two benches under
`experiments/bench/` (below).

## The world

L67's world, unchanged: 3 by 3 places, the border a ring of eight, the centre a dead end joined to one border place
(the junction), turned and mirrored per seed, each place showing its own object.

Added, drawn per seed:

- **Four things**: two doors (D1, D2), each its own object, and two keys that show the same object. Key 1 opens D1,
  key 2 opens D2.
- **A place holds one thing at most**, and the junction holds none: its token already has three links, the most a
  store was shown to read (L67). So the four things stand on four of the eight other places.
- **Eight relations**: the four moves, `holds` (place to thing) and `at` (thing to place), `opens` and `opened by`.
  They pair up as the moves do: `INV = [S, W, N, E, at, holds, opened by, opens]`.
- Each (entity, relation) has one target at most (one-to-many is L71).

Link stores then hold: a ring place with a thing, two moves and `holds` (three links, the junction's case); the centre,
one move and perhaps `holds`; the junction, three moves; a thing, `at` and one of `opens`, `opened by` (two links).

Twelve objects (nine places, the key, two doors): the eleven codes of `lib/bound_links` (3 units of 8) and one more.
The code stays 3 of 8, where L61 to L67 were tuned; two codes may share two units, as now.

## Writing the facts: no new circuit

The claim is that the tour's write is enough. Three sequences, all made of `lib/map`'s `show(object, relation, again)`:

1. **The tour**, as L67.1: the centre, round the ring, the junction again with `back`. Ten shows, nine tokens.
2. **A thing at a place.** The place is looked at again (`show(place, None, True)`: its token is found by content and
   becomes the last written, no link is stored, as L67's `stand` does before each question). Then the thing is shown
   with `holds` and no `back`: a token is recruited; the place's token stores the thing's identity under `holds`, and
   the thing's token stores the place's under `at` (the link back every write makes). A key is always written this
   way, never with `back`, so the second key gets its own token although the first matches its object (`lib/map`
   finds a token again only when asked).
3. **A link between two things that both have a token.** For a key, right after it is written (it is the last
   written): its door is shown with `back` and `opens`. The door's token is found by content; the key's token stores
   the door's identity under `opens`, the door's stores the key's under `opened by`. This is the write that closes
   L67's ring (the junction found again with a move), with another key.

So a seed writes: the tour; door 1 at its place; door 2 at its place; key 1 at its place, then `opens` door 1; key 2
at its place, then `opens` door 2. Thirteen tokens, 20 shows, about 12 s.

The `types` condition shows the second key with `back` (as L65's `types` shows the look-alike place): one key token,
which then holds two `at` and two `opens`.

## Asking: the relations a question names, one step each

`lib/tour_walk`'s loop already does a step: ask the move picked, wait for the token reached, clear the agent, copy the
token reached in as the current one, clear the token reached. Its search asks the first move available. L68 adds what
a question says about which relation to follow.

- **`via[r]`, the relations a question allows** (an input per relation, held by the protocol). A relation not
  allowed is not available: `barred[r] = !via[r]`, `avail[r] until barred[r]`. A walk or a wave holds the four moves
  on, so a survey never asks `holds` and the wave stays on places. A relational step holds one relation on.
- **One step per relation named.** The loop would ask the same relation again from the token reached. A relation
  taken is spent until the protocol lets it go: `state spent : RELATIONS`, set when the step's copy is done while
  an input `infer` is on (held through a relational chain, off in a walk, where a move is taken again and again),
  held off the search (`avail[r] until spent[r]`), cleared when `via[r]` goes off. With nothing
  available the loop ends by itself (`exhausted`, then `dead`), the token reached held as the current one.
- **The entity a question starts from is shown**, and its token found again by content (`stand`: `back`, then `mark`
  and `here`). This is `lib/map`'s strict match (every feature shown must be in the token). L62's match from `origin`
  is not used to start a question: it stalled among tokens sharing two units. A key cannot start a question (two
  tokens hold its object); questions reach a key through a place or a door.
- **The protocol gives the relations in order and reads the network between them**, as L66.2's world does for moves:
  `on via[r1]`, `start`, `wait until act[r1], dead`; then `off via[r1]`, `on via[r2]`, and so on. `act[r]` is
  `lib/map_plan`'s register of the move taken. `dead` before `act[r]` is the network's answer "none".
  The order of the relations is given from outside, as the programs of L27 to L31 were; L64's slots would hold it in
  the network (not in L68, see Limits).
- **A step ends on the token reached, not on the clean-up.** `ans_on += answer_unit`: an answer is there once the
  token reached is read back as a pattern, whether or not the clean-up memory has a unit for it. Needed for step 2,
  where a token reached may hold a pattern the clean-up never had; written in step 1 so that the circuit is the same.
  To check on the tuning seeds, paired by seed: L67.1's walk unchanged by this line.
- **The walk stops on a token, not on an object.** `state target` per token, set where the wave is seeded
  (`target <- seeded`); `hit += any(reached & target)`. The `goal[o]` inputs are not used. With look-alike keys an
  object does not name a goal; a token does.
- **The wave is seeded on the current token.** `lib/map_plan` seeds on `chosen[k]`, and `match` fires on
  `current[k]` alone, so `seed_goal` pulsed while the chain's last token is the current one seeds the wave there,
  with no object given. The protocol then resets the loop with `again` only (not `clear_x`), puts the agent back on
  its place (`stand`), and runs L67's generations and walk with `via` on the four moves.

About fifteen lines of `circuit.net`, all added after `use "lib/map_plan"`; no line of a library is replaced. The
lines above are a sketch: each is tried on a bench before the experiment (Order).

## Questions and measures

Per seed, in a drawn order (about 65 s of simulated time, the two plans most of it **[L67]**):

| Kind | Asked | Links | Scored on |
|---|---|---|---|
| `fact` (3) | what P holds; where D is; what opens D | 1 relational | the object answered; for "what opens D", the token reached |
| `none` (3) | what an empty place holds; what a door opens; `at` asked of a place | 0 | no answer (`dead`, no `act`) |
| `mixed` (2) | what stands one move m from D's place; what is held one move m from P | 1 relational, 1 move | the object answered |
| `through key` (2) | what the thing at P opens; where what opens D is | 2 relational, through a look-alike | the object answered |
| `three` (1) | what stands one move m from the place of what opens D | 2 relational, 1 move | the object answered |
| `fetch near`, `fetch far` (1 each) | go to the place of what opens D | 2 relational, the wave, 1 to 5 moves | the place the agent ends on in the world; by a shortest path |

Also: `wrong` (an answer given and not the right one, apart from none), `goal token` (the wave seeded on the right
token), `planned`, `lost`, the times. Every measure with its standard error over the seeds; the triage (`question`,
`cause`, `lib/map`'s `stored_map` and `walk_causes`, extended to the new keys) puts each failure down to the map, a
relational step, the wave or the walk.

Conditions of the report, with what each is expected to do:

| Condition | What it cuts | Expected |
|---|---|---|
| `bound` | nothing | the result |
| `one key` | every relation stored and read with the first key | facts answered wrong or none, `none` questions answered; moves fail too (L65a) |
| `types` | the second key shown with `back` | `through key`, `three` and `fetch` fail; `fact` and `mixed` on doors as `bound` |
| `any relation` | `barred` (the lesion of what L68 adds) | a step follows the first link available, whatever was named |
| `no wave` (extra) | L67's `search` | `fetch` as L67's search, 0.6 and seldom by a shortest path |

`contrast` lines stop the lesions that fail outright after the first seeds.

**[L67], settled (abb552f, 40 report seeds).** On the map as rewritten the wave reaches 0.96 ± 0.02 of near goals and
0.84 ± 0.04 of far ones, all by a shortest path, against 0.62 and 0.64 for the search alone (0.45 and 0.47 by a
shortest path); the seal on the pointers no longer matters (0.80 without). So the wave still gains in goals reached:
`no wave` stays an `extra`, contrasted on `fetch`, and L68 claims nothing new about it. A plan takes 15 s as before.
Expected for `fetch`, two relational links at about 0.9 before the walk: 0.86 near, 0.76 far.

## Step 2: things never shown, and more of them (L68.2)

The circuit of step 1, to the fingerprint. Three pairs instead of two (15 tokens): one pair with step 1's objects, two
with objects no tuning run and no run of step 1 showed, their two keys alike. The new objects have inputs
(`input novel`, encoded onto the same features) and no unit in the clean-up memory.

- An answer that is a new object is read as a pattern: the units of `answer_unit` against the codes. The language
  may need a read of a bus decoded against a list of codes (`score` with the rates may be enough: to check).
- Scores are split in the same run: questions on the pair seen, questions on the pairs never shown.
- For one fingerprint in both steps, step 1's circuit is built with 15 modules and the `novel` inputs, unused there.
  If the size forbids it (below), step 2 changes `MODULES` and says so.

Expected: no difference beyond the errors, since nothing in a token or a store is per object. The place where it
could fail is known: the clean-up and the loop's `ans_on` (handled above), and `stand`'s match on a pattern sharing
two units with a known one.

## What it costs: keys and size (checked on the CPU, 2026-12-06)

**Keys.** The constraint is `lib/map`'s: an identity stored with one key and read with another shares one unit at
most with any identity, so that a store of three links puts three false units at most on any identity. Stored
patterns are then R × K sets of 5 units, any two sharing one unit at most; each uses 10 pairs of units, so
R × K × 10 ≤ U (U − 1) / 2. With 8 keys, 48 units hold 14 identities at the very most (a perfect packing, not found by
annealing); `lib/map`'s 4 keys and 12 identities fill 43 % of that bound. Found by annealing in under a minute: 8 keys
and 13 identities in 56 units, 8 keys and 16 identities in 64 (the appendix; 6 keys and 16 identities fit in 56).
**L68 takes identities of 5 units in 64.** The decode's regime is L67's (three links at most, five true units against
three false), so its veto is expected to hold; checked on the first bench.

**Size.** The links cost a gate per token, relation and identity unit, three times (the link on, the link back, the
read). Compiled on `lib/map_plan` with these constants:

| Tokens | Relations | Identity units | Neurons a copy |
|---:|---:|---:|---:|
| 12 | 4 | 48 | 374k (L67) |
| 12 | 4 | 64 | 479k |
| 13 | 4 | 64 | 518k |
| 13 | 8 | 64 | 934k |
| 15 | 8 | 64 | 1,076k |

A token costs about 72k neurons, 64k of them in the gates of its eight relations. A copy is 2.5 to 2.9 times L67's,
alone in its batch and past the cache (`docs/tools.md`): a job is expected to take about five times L67.1's, a try on
four tuning seeds 15 to 25 minutes, a report of four conditions a night. Feasible, slow to debug, and worse at each
relation added after L68 (L72 adds a key, L73 tokens).

**A shared binding circuit** would remove the product. The permutation does not depend on the token, so it can be
done once on a bus: the identity to store is permuted by the relation shown onto a bus all tokens write from
(R × U gates, then K × U); the store of the token chosen is put on a bus and read through the relation asked (K × U,
then R × U). The cost becomes 3 × (K + R) × U gates instead of 3 × K × R × U: about 160k neurons of links instead of
830k at 13 tokens, a copy of about 260k, smaller than L67's, and nearly flat in the number of relations. It is also
the form of the reference models (a binding network shared by all items, Eliasmith's SPA). The price: every link
passes two gates in a row (rates and leaks to tune again), and the libraries change. It would be a switch in the
libraries (a constant, off by default, the circuits already written keeping their shape), not a second stack.

**Proposed, and put off (see Status):** try the shared binding on a bench, with a limit of one day (Order, step 2). Kept if it reads L65a's
links and writes L65's tour within the errors of the per-token gates, paired by seed; otherwise dropped for now and
L68 pays the size. This is the one decision asked of the user: bench first (recommended), or L68 at once on the
circuit as it is.

## What the language and the tools need

- Nothing for step 1's circuit: `via`, `spent`, `target` and the lesions are ordinary lines.
- `wait until act[4], ..., dead`: waits on the new relations' `act` (the syntax exists).
- The wave's, the walk's and `stand`'s protocol functions are in L67.1's and L67.2's protocols; L68 is their third
  user, so they move to `lib/map_plan/circuit.protocol` (with `via` an argument of the walk), once the L67 rerun's
  files are committed.
- `stored_map` (the triage) reads every key already; `walk_causes` gets causes for a relational step.
- Step 2: a read of a bus as a pattern, if `score` cannot do it.
- If the shared binding is kept: the switch in `lib/bound_links` and `lib/tour_walk`, their users pinned again.

## Risks, and what would be done about them

- **A relational step compounds like a move.** On the old map a bound link read at 0.74 to 0.88 a step (L62) and two
  superposed at 0.85 (L65a); on the map that stores whole units, L66.2's walks of several moves reach 0.91 to 0.94.
  Expected before any tuning: `fact` about 0.95, two links about 0.9, `three` 0.85, `fetch` as L67's walk times
  0.9 (0.86 near, 0.76 far). If `fetch far` lands well under that, the relational steps are the cause to trace first.
- **Eight keys in one store** were never read (four at most). The first bench says so in an hour, before anything else.
- **A token found again twice in a row** (the place looked at, then the thing; the key, then its door with `back`):
  `last` and `prev` were fragile there (`lib/map`'s comments). Step 3 of the order writes the 20 shows and decodes
  the stored map per seed (`stored_map`) before any question is asked: L67's lesson.
- **`via` swapped late**: the protocol hears `act[r]` on a 50 ms tick, the copy takes about 300 ms. `spent` covers a
  late swap.
- **The key's token with `types`** holds four links: the lesion fails for two reasons (the store's capacity, two
  targets under one key). Either is what one node per object costs; the doc of the experiment says both.
- **Size**, above.

## Limits (to be written into the experiment's doc)

- The order of a question's relations comes from the protocol, and so do the wave's phases (L70). The steps
  themselves, the answer none and the goal's token are the network's.
- The facts are shown in a fixed grammar (place, thing, door), by the protocol; nothing is perceived.
- One world, nine places, four things; a store reads three links at most; one target per relation.
- The clean-up memory is localist; step 2 reads patterns from outside for the new objects.
- Functional markers only (§9.3, §9.4): "looks at", "knows" and "fetch" name states of the network, not experience.

## Order

1. **Bench: eight keys** (`experiments/bench/eight_keys/`, L65a's protocol on `lib/map` with the appendix's keys):
   one link, two and three superposed, a wrong relation answered none. An hour; needs the GPU free.
2. *(Put off.)* **Bench: shared binding** (`experiments/bench/shared_binding/`), one day at most, on the same protocol and on
   L65's tour. Kept or dropped by the rule above.
3. **The facts written and decoded**: the 20 shows, the stored map against the world, on the tuning seeds. No
   question yet.
4. **L68.1**: questions without a plan first (`fact`, `none`, `mixed`, `through key`, `three`), then `fetch`. Values
   that trade one thing against another searched with `tune` on the search seeds; report on the 40 report seeds.
5. **L68.2**, no value changed.
6. Brian2: with the checks already owed for L66 and L67, at the project's summing up (`docs/tech_debt.md`).

Not in L68: the full errand (the key, then the door: two goals in a row, L72's task in space); the relation between two
entities found by the wave (L69); the program of relations held in the network.

## Appendix: eight keys and sixteen identities in 64 units

Identities of 5 units; stored with one key and read with another (or the same, for another identity), any two share
one unit at most (checked with the compiler's convention: `permute` sends unit u to `key[u]`, `unpermute` reads unit u
from `key[u]`). The keys in the order N, E, S, W, `holds`, `at`, `opens`, `opened by`. Found by simulated annealing
(a unit of an identity changed, or two entries of a key swapped; the cost is the number of shared units beyond one).

```
ID_UNITS = 64
IDS = [(16, 21, 34, 51, 60), (34, 36, 39, 43, 52), (13, 36, 42, 48, 51), (2, 5, 8, 31, 42), (4, 12, 21, 30, 31),
       (25, 39, 42, 50, 63), (0, 5, 7, 23, 59), (1, 20, 21, 36, 53), (8, 19, 21, 29, 48), (12, 26, 34, 42, 55),
       (3, 6, 16, 48, 56), (24, 31, 33, 48, 63), (9, 20, 30, 40, 55), (0, 13, 14, 15, 54), (3, 8, 35, 57, 61),
       (2, 11, 23, 40, 56)]
PERM = [list(range(64)),
        [17, 41, 46, 15, 62, 19, 9, 54, 5, 18, 28, 60, 3, 39, 35, 55, 33, 23, 61, 49, 45, 29, 48, 4, 51, 14, 25, 8, 37,
         12, 0, 24, 11, 57, 47, 21, 26, 7, 34, 2, 42, 36, 20, 10, 13, 31, 30, 32, 6, 50, 59, 38, 1, 44, 16, 58, 43, 63,
         22, 52, 56, 40, 53, 27],
        [49, 30, 22, 34, 62, 43, 7, 0, 40, 27, 36, 55, 46, 38, 11, 8, 13, 41, 57, 33, 37, 16, 52, 19, 14, 39, 3, 21, 56,
         59, 26, 50, 42, 17, 28, 44, 63, 29, 18, 45, 60, 53, 54, 23, 58, 10, 1, 51, 61, 5, 12, 2, 20, 47, 15, 9, 6, 4,
         25, 31, 32, 48, 35, 24],
        [58, 42, 21, 47, 30, 2, 41, 35, 46, 4, 16, 7, 39, 32, 60, 63, 31, 52, 24, 29, 14, 23, 3, 62, 45, 54, 33, 5, 20,
         34, 51, 49, 0, 53, 13, 17, 38, 43, 50, 37, 56, 1, 44, 59, 11, 8, 36, 40, 57, 28, 6, 25, 19, 22, 12, 18, 9, 27,
         61, 15, 26, 48, 55, 10],
        [1, 26, 36, 47, 51, 0, 4, 17, 22, 61, 2, 31, 5, 58, 13, 29, 8, 14, 24, 39, 49, 28, 38, 40, 42, 12, 3, 57, 56,
         62, 37, 35, 54, 19, 41, 44, 33, 16, 30, 10, 18, 23, 11, 20, 32, 45, 46, 43, 53, 25, 48, 50, 52, 7, 27, 55, 6,
         15, 63, 60, 34, 59, 21, 9],
        [24, 16, 18, 28, 53, 11, 44, 42, 57, 21, 61, 50, 38, 36, 15, 23, 1, 2, 25, 58, 45, 52, 26, 32, 33, 5, 41, 6, 39,
         7, 3, 60, 4, 35, 51, 55, 8, 29, 56, 10, 27, 31, 62, 46, 49, 17, 20, 22, 14, 12, 13, 63, 40, 9, 37, 43, 19, 48,
         34, 47, 59, 0, 54, 30],
        [12, 36, 50, 31, 6, 2, 46, 33, 37, 43, 58, 15, 21, 62, 19, 23, 7, 10, 34, 40, 59, 41, 13, 57, 9, 28, 26, 60, 55,
         39, 25, 0, 3, 51, 35, 29, 49, 44, 38, 27, 56, 45, 52, 4, 17, 30, 53, 8, 32, 16, 42, 48, 63, 54, 47, 24, 1, 11,
         5, 22, 18, 14, 20, 61],
        [34, 4, 8, 50, 25, 37, 51, 62, 20, 26, 9, 23, 29, 30, 32, 3, 31, 28, 46, 12, 5, 16, 52, 1, 11, 22, 59, 2, 35, 0,
         53, 7, 47, 43, 10, 49, 36, 40, 24, 56, 54, 45, 17, 61, 39, 48, 6, 27, 44, 21, 41, 58, 19, 57, 15, 18, 55, 13,
         14, 33, 38, 60, 42, 63]]
```
