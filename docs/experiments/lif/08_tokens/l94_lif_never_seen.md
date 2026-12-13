# Experiment L94: a rule applied to what was never seen (`experiments/lif/08_tokens/l94_never_seen/`)

**State (2026-12-13): a short report on the first twelve report seeds (GPU,
`results/l94_never_seen_gpu.txt`, rows in `results/l94_never_seen_gpu.json`); not checked on Brian2.** Before it,
seven tuning seeds.

In L83 the rule written from one success serves a second door and a second key, but they are look-alikes of the
first: the same traits, shown the same way. Here what the rule is applied to was never seen when the rule was
written and does not look like what it was written from: a thing with a key's traits and others no thing had, beside
a thing that shares those new traits and all but one of a key's; then a second gate, with a gate's traits and
others. The network sorts each when it first looks at it, and the rule reaches it at once.

On `lib/kinds` (L81), itself on `lib/puzzle_synaptic` (L80): L93's circuit, with one change (what a door keeps is
lost for good). L85's to L93's parts are copied in (`docs/tech_debt.md`).

## The world

L85's ring of eight places round a centre. A gate opens to who holds a key and keeps the key in its lock. Two
kinds are shown once with their traits (KEY, GATE: three traits each); then the map, a gate, a key and a coin at
their places (the two things in an order drawn). Nothing is told of what opens what. Three episodes:

1. The gate, with nothing known: it is opened by trying (L79), and GATE `opened by` KEY is written (L83).
2. Two things never seen are shown first, each at its place, in an order drawn. One has a key's three traits and
   two traits that no thing had before. The other, the look-alike, has those two new traits and only two of a key's:
   it shares four traits of five with the new key, more than the first key does (three), and it does not open the
   gate. The goal is the same gate, shut again; the first key is in its lock.
3. A second gate is shown first (a gate's three traits and two new ones), and a third key (a key's traits and two
   others). The goal is the second gate.

## What the network does (`circuit.net`)

Nothing is added to L93's circuit but that a thing a door keeps stays lost over the episodes (`spent`). What the
experiment tests is what L81's sorting and L83's rule give together on things met afterwards:

- **A thing is sorted when it is first looked at**, by the traits its kind was shown with: it lacks none of them,
  and may have others (`lib/kinds`). The look-alike lacks one and is of no kind.
- **The rule is on the kind**, so it holds nothing about the key it was written from. When the gate is found shut,
  the question climbs from the gate to GATE (from the second gate too, by the `is a` link the network wrote when it
  looked at it), reads `opened by`, and calls KEY: the things sorted as keys answer, the one in a lock is no longer
  a candidate, and the key never used is picked.

## Controls

- `rule`: as written.
- `no rule`: nothing is written on the kind (L83's control): each episode is a search by trying, in the order the
  things were shown.

## Short report (report seeds 100 to 111, GPU)

| condition | episodes solved, 1 to 3 | tries, episodes 1 to 3 | new key fetched first, 2 and 3 | things fetched that are no key, 1 to 3 | rule read back | questions failed |
|---|---|---|---|---|---|---|
| rule | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 4.17 ± 0.30, 3.00 ± 0.00, 3.33 ± 0.33 | 1.00 ± 0.00, 0.92 ± 0.08 | 0.58 ± 0.15, 0.00 ± 0.00, 0.17 ± 0.17 | 1.00 ± 0.00 | 1 of 198 |
| no rule | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 4.17 ± 0.30, 5.67 ± 0.28, 7.00 ± 0.00 | 0.00 ± 0.00, 0.00 ± 0.00 | 0.58 ± 0.15, 1.33 ± 0.14, 2.00 ± 0.00 | none | 36 of 250 |

(Mean ± standard error over the twelve seeds. In `no rule` the questions counted as failed are the ones the rule
would pass.) The 36 episodes are solved, and the rule is read back right on every seed. The predictions, on these
seeds:

- *What was never seen costs nothing more*: the key never seen is the first thing fetched in 23 episodes of 24;
  the second episode takes 3.00 ± 0.00 tries, the third, at a gate never seen, 3.33 ± 0.33.
- *A search grows with what there is to try; the rule does not*: without the rule 5.67 ± 0.28 tries, then
  7.00 ± 0.00.
- *A kind is all or none*: the look-alike is never fetched in the second episode (0.00 ± 0.00 things that are no
  key), where it lies beside the new key.

The one loss (seed 108, third episode: two things that are no key fetched before the key, the gate then opened in
7 tries) is not traced.

## First runs (tuning seeds, GPU; `results/scratch`, not a report)

| condition | seeds | episodes solved, 1 to 3 | tries, episodes 1 to 3 | new key fetched first, 2 and 3 | things fetched that are no key, 1 to 3 | rule read back | questions failed |
|---|---|---|---|---|---|---|---|
| rule | 0 | 1.00, 1.00, 1.00 | 3.00, 3.00, 3.00 | 1.00, 1.00 | 0.00, 0.00, 0.00 | 1.00 | 0 of 15 |
| rule | 1 to 6 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 3.33 ± 0.33, 3.00 ± 0.00, 3.00 ± 0.00 | 1.00 ± 0.00, 1.00 ± 0.00 | 0.17 ± 0.17, 0.00 ± 0.00, 0.00 ± 0.00 | 1.00 ± 0.00 | 0 of 92 |
| no rule | 0 to 2 | 1.00 ± 0.00, 1.00 ± 0.00, 1.00 ± 0.00 | 3.00 ± 0.00, 5.00 ± 0.00, 7.00 ± 0.00 | 0.00 ± 0.00, 0.00 ± 0.00 | 0.00 ± 0.00, 1.00 ± 0.00, 2.00 ± 0.00 | none | 9 of 57 |

(Mean ± standard error over the seeds. A try is the gate tried or a thing fetched. In `no rule` the questions
counted as failed are the ones the rule would pass: the new key first, the rule read back.) Seed 0 was the first
run of the circuit. Over the seven tuning seeds the 21 episodes are solved; in the 14 that follow the rule, the
key never seen is the first thing fetched and neither the coin nor the look-alike is touched.

The predictions, as first written:
- *What was never seen costs nothing more.* A key met after the rule, and a gate met after it, are dealt with in
  the three tries of a key and a gate known from the start.
- *A search grows with what there is to try; the rule does not.* Without the rule the second episode takes five
  tries and the third seven, two more for each thing shown before the key; with it, three.
- *A kind is all or none.* The look-alike, which shares four traits of five with the new key, is never fetched:
  it lacks one trait of a key. Resemblance does not count, only the traits the kind was shown with. A graded
  generalisation would need something else than `lib/kinds`'s match.

## Limits

- Twelve report seeds, a short report; no Brian2.
- The traits are given by the world as inputs, one line each (L82 reads them from pixels, with losses).
- A thing that lacked a trait and did open the gate would be found only by a search, and what to make of it is
  L87's alternative, not tried here.
- The new things are shown by the protocol between episodes, not found by walking (L90).
- Eighteen tokens: one never-seen key in the second episode, one gate and one key in the third.
