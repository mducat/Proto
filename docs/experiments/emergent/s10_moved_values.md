# S10: each value moved by ±20 % (steps 1 to 3)

**State (2026-12-30): steps 1 and 2 read, no move loses anything measurable; step 3 running.**

The table owed by [S10](s10_recruited_marks.md): the values the mark and the things of a kind added to S03's store, each
at x0.8 and x1.2 with the others unchanged, `marked` alone, tuning seeds 0 to 11, two kinds or two stores a seed, GPU
(a rented RTX 3090, `python -m proto.lif.lang sensitivity FOLDER --condition marked`). The store's own values were moved
in S03 (its section 4). No value is changed after this.

## Expected (written on 2026-12-30, before any of it is read)

1. Steps 1 and 2 (the protocol paces): `covered` and `found` stay at 0.85 or above at every move of the mark's own
   values (`RULED`, `HEARD`, `SET`): a mark holds a token out of a competition, and needs only to be strong enough.
2. What loses first is what lights a kind's things (`TO_THING`, `LISTING`, `OF_KIND`), weaker rather than stronger: a
   thing that does not come.
3. Step 3 (the network paces) loses more: its clocks' beat (`BEAT`) and the store's floor under a link (`LINK_FLOOR`)
   are where, at one side at least, `found` falls by more than 2 standard errors.

## Steps 1 and 2, read (2026-12-30)

Six values (`TO_THING`, `LISTING`, `OF_KIND`: what lights a kind's things; `HEARD`, `SET`, `RULED`: the mark), 12 moves
a step. As written: step 1 `covered` 0.96 ± 0.04 (23 kinds of 24), step 2 `found` 24 stores of 24.

| | as written | the 12 moves | lowest |
|---|---:|---|---|
| step 1, `covered` | 0.96 ± 0.04 | 0.92 to 1.00 | 0.92 ± 0.06, at `SET` x0.8 and `RULED` x1.2 |
| step 2, `found` | 1.00 ± 0.00 | 0.96 to 1.00 | 0.96 ± 0.04, at `OF_KIND` x1.2 and `HEARD` x0.8 |
| step 2, keys tried again a store | 0.00 | 0.00 at every move | |

- **No move loses anything measurable:** the lowest is one kind, or one store, of 24 below the values as written, at both
  steps. (1) holds, with room.
- (2) is not seen: `TO_THING` and `LISTING` can go down by 20 % with nothing lost, so what loses first is outside this range.
- **A refused key is never proposed again**, at any of the 12 moves (24 stores each): the mark is far from its edge.
