# Experiment L65a: four relations on bound links (`experiments/lif/08_tokens/l65a_four_relations/`)

The first step of roadmap item 8, the agent back in a world (`docs/design/agent_in_world.md`). An agent on a grid has
four moves, so its tokens need four relations, each a permutation key (L62). A token in the middle of a tour holds two
links superposed, the move on and the move back (L63). L62 and L63 had two relations, eight tokens and identities
of 3 units in 12. This bench asks whether four keys still keep a bound read right, alone and superposed, with the
twelve tokens the world needs.

## The keys

A key is good if every identity, permuted by one key and read back through another, overlaps every identity by one
unit at most. The decode's veto then rejects it. An annealing search over the keys, with identities picked greedily
(3 units each, two identities sharing one unit at most), found:

| Identity units | Identities | Four keys | Overlaps of two or more (of all key pairs) |
|---:|---:|---|---:|
| 12 | 12 | none | 118 to 144 of 1728 |
| 16 | 14 | none | 66 or more |
| 20 | 14 | none | 10 or more |
| 22 | 14 | none | 2 or more |
| 24 | 14 | found | 0 |

The keys and identities are in `circuit.consts`; one key is the identity permutation. The first 12 identities are used.

## The circuit

L63's circuit as it is (`use "../l63"`, its shape pinned), with the constants changed: four relations, twelve token
modules, identities of 3 units in 24. Nothing is added. A copy has 146,640 neurons (L63 has about 44,000).

## Conditions

| Condition | What changes |
|---|---|
| soft | the four keys in 24 units, L63's soft veto at the decode (5 mV) |
| strict | L62's strict veto (30 mV) |
| one key | every relation stored and read with the same key: the lesion of the keys |
| twelve units | the best four keys found in 12 units (L62's size), with their overlaps |

## Questions and measures

These are L63's paths, with relations drawn among four. A seed has three paths: X r1 A r2 B, then A again with
`back`, then D with r3 (another relation than r2). A's store then holds two links. Five questions are asked from X:

- **one** (r1: A): a store with one link.
- **first** (r1 r2: B) and **second** (r1 r3: D): through the superposed store.
- **none** (a relation other than r1): one link, read with a wrong key; answered none if right.
- **none2** (r1, then a relation that is neither r2 nor r3): two links, read with a wrong key.
- **wrong**: the share of reads that gave an answer, not the one expected.

Nothing was tuned: the values are L63's. They were checked first on eight tuning seeds (soft: one 1.00, first 0.92,
second 0.88, none 1.00, none2 0.96).

## Results

These were run on 40 report seeds on the GPU (`results/l65a_lif_four_relations_gpu.txt`, about 80 min), with standard
errors over seeds:

| Condition | One | First | Second | None | None2 | Wrong |
|---|---:|---:|---:|---:|---:|---:|
| soft | 0.98 ± 0.01 | 0.85 ± 0.03 | 0.82 ± 0.03 | 0.97 ± 0.01 | 1.00 ± 0.00 | 0.02 ± 0.01 |
| strict | 0.93 ± 0.02 | 0.02 ± 0.01 | 0.00 ± 0.00 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 |
| one key | 0.98 ± 0.01 | 0.33 ± 0.05 | 0.41 ± 0.06 | 0.00 ± 0.00 | 0.17 ± 0.04 | 0.55 ± 0.01 |
| twelve units | 0.98 ± 0.01 | 0.89 ± 0.03 | 0.84 ± 0.04 | 0.73 ± 0.04 | 0.73 ± 0.04 | 0.14 ± 0.01 |

- **Four keys work.** With the keys in 24 units and the soft veto, a store with one link is read at 0.98. The two
  superposed links are read at 0.85 and 0.82, against L63's 0.90 and 0.93 with two relations. A wrong relation is
  answered none at 0.97 on one link and 1.00 on two, with 0.02 wrong.
- **The keys are what makes a wrong relation fail.** With one key, every wrong relation passes (none 0.00, wrong 0.55).
- **The size is needed.** With the best keys in 12 units, the superposed reads are as good (0.89, 0.84), but a wrong
  relation passes a quarter of the time (none 0.73, wrong 0.14). The overlaps the search could not remove are read as
  identities.
- **The soft veto is still needed.** With the strict veto, the superposed reads fail (0.02, 0.00), as in L63.

## Limits

- **The search is by hand, once.** The keys are wired and chosen, not learned. They are valid for 14 identities in
  24 units; a larger world needs a new search, or more units.
- **Superposed reads lose a little** with four relations (0.85 and 0.82, against 0.90 and 0.93 in L63). The soft
  veto (5 mV) was not tuned again.
- **Two links a store only.** A place in the middle of a tour holds two (on and back). A crossing would hold three or
  four, which is not measured.
- **Not checked against Brian2.** The GPU's last check was on L64. The next check is due within this family's next
  experiments.
- **Functional markers only** (§9.3, §9.4).

## Then

L65: the tour of a grid written as tokens with links both ways, and a planner that searches the move at each token
(`docs/design/agent_in_world.md`).
