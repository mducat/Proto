# L97: a tie written by contrast

`experiments/lif/08_tokens/l97_tie_by_contrast/` (text form, on `lib/kind_rules`; L96's parts copied).

**State (2026-12-14): a short report on the first twelve report seeds (GPU, `results/l97_tie_by_contrast_gpu.txt`,
rows in `results/l97_tie_by_contrast_gpu.json`); not checked on Brian2.** Before it, eight tuning seeds.

L96's tie (*the key must share a trait with the gate*) was written at the first opening where a thing in hand
shared a trait with the gate: one coincidence. That is enough where the colours matter, and it says nothing of
whether the network would hold the same belief where they do not. Here the tie is written by a contrast, and the
same network is put in two worlds: L96's, where a gate opens to the key of its own colour only, and one where any
key opens any gate.

## The world

L96's: a ring of eight places round a centre, two gates and two keys shown at the start, each with its kind's
traits and a colour; after the second episode a third gate and a third key of a colour no thing had. Three
episodes, each with one gate as its goal, the keys back at their places between them. In the second world
(`where any key opens`) a gate opens to who holds any key; the things and their colours are the same.

## What the network does

L96's parts, with one more condition on the tie. `lib/kind_rules` already keeps, on a thing, that it was in hand
when the way stayed shut (`refused`). At an opening the gate and what is in hand are brought to mind together
(`compare`), as in L96; a thing in hand that was turned away and shares no trait with the gate is `unlike`. The tie
is written on the gate's kind when one thing in hand agrees with the gate *and* one is unlike (`contrast`): what
opened shares a trait with the gate, what was turned away does not. Reading the tie and calling under it are
L96's.

## Controls

- `by contrast`: as written, where a gate opens to the key of its colour.
- `by contrast where any key opens`: the same network in the second world.
- `at once where any key opens`: L96's tie in the second world, written at the first opening where a thing in
  hand shares a trait with the gate (the lesion of what this experiment adds). L96 itself is `at once` where the
  colours matter.

## Short report (report seeds 100 to 111, GPU)

| condition | episodes solved, 1 to 3 | tries, episodes 1 to 3 | key of the gate's colour fetched first, 1 to 3 | tie held after episode 1, 2, 3 | questions failed |
|---|---|---|---|---|---|
| by contrast | 1.00 ± 0.00 each | 3.67 ± 0.28, 4.33 ± 0.28, 3.67 ± 0.45 | 0.67 ± 0.14, 0.33 ± 0.14, 0.83 ± 0.11 | 0.33 ± 0.14, 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 211 |
| by contrast where any key opens | 1.00 ± 0.00 each | 3.00 ± 0.00, 3.00 ± 0.00, 3.08 ± 0.08 | 0.67 ± 0.14, 0.33 ± 0.14, 0.00 ± 0.00 | 0.00 ± 0.00 each | 0 of 180 |
| at once where any key opens | 1.00 ± 0.00, 1.00 ± 0.00, 0.92 ± 0.08 | 3.00 ± 0.00 each | 0.67 ± 0.14, 1.00 ± 0.00, 1.00 ± 0.00 | 0.67 ± 0.14, 1.00 ± 0.00, 1.00 ± 0.00 | 1 of 178 |

(Mean ± standard error over the twelve seeds; tries, keys and ties of the third episode over the episodes solved.)
The predictions, on these seeds:

- *No tie where the colours are idle*: no tie on twelve seeds of twelve, after any episode; the key fetched first
  at the third gate is never the one of its colour (the first key shown is).
- *A tie written at once is a superstition there*: L96's tie is held on eight seeds after the first episode and on
  twelve after the second, and the key of the gate's colour is then fetched first at every gate (twelve of twelve
  at the second, eleven of eleven at the third), though any key would open it.
- *Where the colours matter, the tie waits for the first key turned away*: written in the first episode on four
  seeds, in the second on the eight others. At the third gate the key of the colour never seen is first on ten
  seeds of twelve.

The losses, all at the third gate:
- seed 108, `by contrast` (seven tries) and `at once where any key opens` (unsolved): the third gate is not sorted
  as a GATE when it is shown, as in L96's report on this seed (its kind's traits come back late in the look,
  `docs/tech_debt.md`): no rule and no tie apply to it.
- seed 107, `by contrast`: seven tries at the third gate with the tie held; not traced.
- seed 106, `by contrast where any key opens`: four tries for three (one walk more); not traced.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | episodes solved | tries, episodes 1 to 3 | key of the gate's colour fetched first, 1 to 3 | tie held after episode 1, 2, 3 | questions failed |
|---|---|---|---|---|---|---|
| by contrast | 0 to 7 | 1.00 ± 0.00 each | 4.25 ± 0.37, 3.75 ± 0.37, 3.00 ± 0.00 | 0.38 ± 0.18, 0.63 ± 0.18, 1.00 ± 0.00 | 0.63 ± 0.18, 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 136 |
| by contrast where any key opens | 0 to 7 | 1.00 ± 0.00 each | 3.00 ± 0.00 each | 0.38 ± 0.18, 0.63 ± 0.18, 0.00 ± 0.00 | 0.00 ± 0.00 each | 0 of 120 |
| at once where any key opens | 0 to 3 | 1.00 ± 0.00 each | 3.00 ± 0.00 each | 0.50 ± 0.29, 1.00 ± 0.00, 1.00 ± 0.00 | 0.50 ± 0.29, 1.00 ± 0.00, 1.00 ± 0.00 | 0 of 60 |

(Mean ± standard error over the seeds.)

## Predictions

- *No tie where the colours are idle.* Where any key opens no key is ever turned away, and no tie is written on any
  seed: at each gate the first key shown is fetched (it has the gate's colour at the first gate or at the second,
  by the order shown, and never at the third).
- *A tie written at once is a superstition there.* The first key shown has the colour of the first gate or of the
  second; at that gate L96's tie is written, and from then on the key of the gate's colour is fetched first: at
  the third gate on every seed, though any key would open it. Nothing the network then does can show it wrong: it
  only tries keys that agree. It costs no try here (any key opens); it is read in which key is fetched.
- *Where the colours matter, the tie waits for the first key turned away.* It is written in the first episode on
  the seeds where the first key shown is of the other gate's colour (five of eight), in the second on the others:
  one of the two first gates always turns the first key away. The episode where it is written takes five tries,
  the other three; at the third gate the key of the colour never seen is first on every seed, in three tries.
  Against L96 the cost is the second gate on the seeds where the first key happened to fit the first (the right
  key first on 0.63 of the seeds against 1.00).

## Limits

- Twelve report seeds, a short report; no Brian2.
- *The contrast is one thing turned away and one that opened, in hand together at the opening.* A thing turned
  away at an earlier visit and put down, or a gate that turned things away for another reason (a second thing
  needed, L85), is not told apart.
- *A tie once written is not unwritten.* In these worlds nothing contradicts a tie written by contrast; a world
  that changed its rule would.
- *The world where any key opens is the protocol's* (it reads the condition's name); the circuit is the same in
  both worlds.
- L96's parts are copied here (`docs/tech_debt.md`: to go under a constant of `lib/kind_rules`).
