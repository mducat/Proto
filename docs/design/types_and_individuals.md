# Types and individuals (L69): a design

Status: agreed in outline with Mathias (2026-12-06: type and instances, inheritance, exception, an individual never
seen); the details below are mine and not reviewed. Follows L68.1 (`docs/experiments/lif/08_tokens/l68_lif_placed_knowledge.md`)
and replaces the step 2 planned for L68 (objects never used). Positioning: `docs/positioning.md`.

## What it should show

1. **A fact stored once on a type is read for an individual that does not hold it.** "A key opens a door" is one
   link, on the type's token; asked of a key, the answer is found by going up `is a`.
2. **An individual's own fact wins.** A key that has its own `opens` link answers with it; the type's is not read.
3. **The network decides to go up.** The protocol names the relation asked, once. That the individual's link leads
   nowhere, that `is a` is to be followed, and that the relation is to be asked again from the type, is the
   network's doing. This is the first piece of control taken from the protocol (the gap named in the positioning).
4. **An individual shown once, during the test, inherits at once.** A third key, never seen, shown at a place and
   declared `is a` key: what it opens is answered from the type. Knowledge acquired online, in one showing.
5. **A prediction.** The time to answer grows with the number of levels climbed (Collins and Quillian's sentence
   verification times, 1969, are the human data to set it against): measured per level, with its standard error.

## The world

L68.1's (the map, two doors, two keys that look alike), plus:

- **Type tokens.** `KEY` and `DOOR`, each shown as an object of its own (a label), and `THING` above both, for a
  second level. Each individual is declared by showing it, then its type with `back` and the relation `is a`.
- **Facts on types.** `KEY opens DOOR` (so "what does the thing at this place open?" is answered `DOOR` for a key
  with no link of its own); `THING at <a place>` for the second level (where things are kept), read for a door or a
  key through two `is a` links.
- **Exceptions.** Key 1 has its own `opens` link to door 1 (as in L68.1); key 2 has none.
- **The new individual.** Key 3, shown after the first questions, with `is a` only.

Tokens: 9 places, 2 doors, 3 keys, 3 types: 17 (16 identities exist in 64 units; one more to find, or `THING` and
the second level dropped). Relations: the 8 of L68.1 and `is a`, whose inverse is not written (a type would hold a
link to each of its individuals, superposed: several targets for one relation, which a store does not hold): the
link back is cut for that relation in every condition. Nine keys to find in 64 units (the counting bound allows
ten). Size on `lib/map_plan_shared`: about 350k neurons (to be counted).

## The circuit, added to L68.1's

- `state up`: set when the relation asked reaches nothing from the current token (the walk's own timer, `tried[r]`
  for the relation allowed), cleared when a step by `is a` is taken.
- While `up`: only `is a` is allowed (`barred` for the others); the step taken, the tries are cleared (`again`'s
  effect on `tried`, from inside) and the relation asked is allowed again, now from the type.
- If `is a` reaches nothing either: the loop ends as it does today (`dead`): the answer is none.
- Nothing else: the question's first relation, the read of the answer and the wave are L68.1's.

## Questions and measures

From a place (things that look alike cannot be the origin of a question): `holds`, then the relation asked.

- `own`: key 1, `opens`: door 1.            - `inherited`: key 2, `opens`: `DOOR` (one level).
- `second`: a key or a door asked a relation only `THING` holds (two levels).
- `none`: a relation no level holds.        - `new`: key 3, `opens`: `DOOR`.
- `levels_ms`: the time from the question's start to the answer, by levels climbed (0, 1, 2).

Controls: `no types` (the `is a` step lesioned: inherited, second and new fall to none, own stays); `types` (keys 1
and 2 one token: own and inherited cannot both be right); `protocol` (the protocol names every step, as L68.1 did:
the comparison for what the network's own control costs in accuracy and time). Extra: `one key`.

## Risks

- The "nowhere" signal is the timer of a move asked in vain, and L68.1's main loss is a wall read as a weak link
  (three stored links covering three of an identity's five units). A false link here is a false "own" answer. The
  decode's threshold is being searched on L68.1 first.
- A type's token holds more links as facts are added (three at most here).
- Three link steps and one or two climbs: about five steps a question; L68.1 reads two links at 0.89 on report seeds.

## Order

1. L68.1's decode threshold (running). 2. Keys and identity for the tenth relation and the seventeenth token (CPU).
3. The circuit, on tuning seeds: `own`, `inherited`, `none`. 4. The second level and the new individual. 5. Controls,
report on the report seeds, doc with the time by level.
