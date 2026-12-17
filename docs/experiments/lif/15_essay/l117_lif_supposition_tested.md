# Experiment L117: a supposition tested against what is seen (`experiments/lif/15_essay/l117_supposition_tested/`)

**State (2026-12-16): reported on twelve report seeds (GPU). The network gives up by itself every supposition whose
consequence is not what it then sees (41 of 41) and keeps those that fit (23 of 24); keys supposed in turn are so
eliminated, and "what opens door 3", which no fact says, is answered by the key whose owner was seen on 35 of 36
episodes (by "a key" when neither fits, 12 of 12); what is believed is as it was (60 questions of 60). With the test
cut nothing is given up and the answer is right on 15 of 36; with one store on 12 of 36. Checked on Brian2 (report seeds 100 to 107, `whole` and
`no test`): no measure and no gain differs from the GPU's by two standard errors; `whole` answers all 148 questions
there.**

L116 writes a supposed link apart, derives what follows and drops it when told. Here the drop is the network's own,
and it makes a supposition a way to find something out: a link nobody showed is arrived at from a consequence that
was seen. "Door 3 is opened by the keeper's key" is seen; which key is it? Suppose key A: its owner would be the
person; not what is seen; given up. Suppose key B: the keeper; it stands. This is L111's rule (a prediction that
fails wipes what made it) applied to a link that was never believed, so that nothing believed is at stake in the
test. A functional marker (essay §9.3).

## What is added (`circuit.net`, L116's lines copied and one part; 191,390 neurons)

- **What the question ended on, read back as a thing.** While a thing is shown as what is the case (`outcome`), the
  token the question ended on is read back as its object's pattern and decoded (L115's naming).
- **Compared.** `agreed` when the object decoded is the object shown.
- **Judged**, when `check` is told 200 ms later: `refuted` if not agreed, and `refuted` is L116's `drop` (the supposed
  synapses back to 0, `supposing` cleared); `stands` latched if agreed.

A dozen lines. The network does not choose what to suppose: the keys are proposed to it in turn, and it stops the
series by signalling that one stands.

## The trials (`circuit.protocol`)

L116's world. Three episodes a seed, in an order dealt: the owner seen is the person (key A's), the keeper (key
B's), or the house (which owns no key). In an episode the keys are supposed in turn (order dealt): told `suppose`,
the key shown and door 3 as the door it opens; "who owns what opens door 3" asked; the owner seen shown, and `check`.
The episode ends when `stands` holds or both keys were supposed; then "what opens door 3" is asked. The supposition
is then told to be dropped before the next episode. Five questions on what is believed before, and after.

Controls: `no test` (`refuted` does not drop) and `one store` (L116's: nothing is marked as supposed).

## Report (twelve report seeds 100 to 111, GPU; `results/l117_supposition_tested_gpu.txt`)

Means over seeds ± standard error. Circuits `whole` ec76cf15a4d9, `no test` e4cc56dae75f, `one store` b498e1ff839b.

| | `whole` | `no test` | `one store` |
|---|---|---|---|
| before (believed facts) | 0.98 ± 0.02 (59 of 60) | 0.98 ± 0.02 | 0.98 ± 0.02 |
| the question under a supposition | 0.96 ± 0.04 (62 of 65) | 0.71 ± 0.08 (45 of 65) | 0.48 ± 0.06 (29 of 60) |
| given up, the consequence not what is seen | 1.00 (41 of 41) | 0.00 (0 of 41) | nothing to give up |
| kept, the consequence what is seen | 0.96 ± 0.04 (23 of 24) | 1.00 (24 of 24) | nothing supposed |
| "what opens door 3" at the end | 0.97 ± 0.03 (35 of 36) | 0.42 ± 0.06 (15) | 0.33 ± 0.04 (12) |
| ... the key that fits supposed first | 7 of 8 | 8 of 8 | 6 of 8 |
| ... supposed second | 16 of 16 | 7 of 16 | 6 of 16 |
| ... neither fits (a key, by its kind) | 12 of 12 | 0 of 12 | 0 of 12 |
| after (believed facts) | 1.00 (60 of 60) | 1.00 | 0.83 ± 0.05 (50) |
| s, the key that fits first | 9.9 ± 3.1 | | |
| s, second | 15.4 ± 1.0 | | |
| s, neither | 15.8 ± 0.9 | | |

Eight tuning seeds before the report: 144 questions of 144 in `whole`, every test right, episodes of 6.88 ± 0.02 s
(the key that fits first), 14.50 ± 0.16 (second), 15.05 ± 0.10 (neither); `no test` 0.50 ± 0.06 and `one store`
0.46 ± 0.06 at the end.

In `no test` a refuted supposition stays while the next is made: door 3 then holds two keys, read together, and the
answer is right only when the first supposed fits. `one store` adds that each episode's links stay as facts.

The losses of `whole` are on one seed (110): the supposed link of one key is not read there (the question goes by
the kind and ends on "a key"), as in L116 on the same seed; the supposition that fits is then refuted, rightly for
what the network concluded, and the episode's answer is lost. Located, not traced. One question of `before` has no
answer (the library's own).

## Checked on Brian2 (report seeds 100 to 107, 2026-12-17)

`run L117 --full --only "whole,no test"` without `--gpu`, `L117_N=8`, four processes at once (`PROTO_WORKERS=4`;
12 h 41 min, about 3 h a job of about 100 s simulated; `results/l117_supposition_tested_brian2.txt`, rows in
`.json`), compared seed by seed with the GPU report's rows (`experiments/lif/08_tokens/crosscheck_rows.py`,
`results/l117_supposition_tested_crosscheck.txt`). No measure and no gain over `no test` differs by two standard
errors. In `whole` Brian2 answers every question of the eight seeds (148 of 148; the GPU lost one believed fact
before the suppositions on these seeds): every supposition refuted is given up and every one that fits is kept, and
"what opens door 3" is right on 24 episodes of 24. In `no test` nothing is given up on either (0.00), and the answer
at the end is right on 0.42 ± 0.05 of the episodes on Brian2 and 0.42 ± 0.08 on the GPU, so the gain of the test
is the same, +0.58 on both (difference 0.00 ± 0.06). The time to the answer agrees too: 6.86 ± 0.03 s when the
first key fits, 14.40 ± 0.09 when the second does (GPU 6.87 and 14.32). `one store` was not run on Brian2.

## Predictions

- **Elimination is serial, and its time is the place of what fits.** An episode takes one supposition's time when
  the first fits and two when the second does (6.9 s and 14.5 s on the tuning seeds, where no question is lost; 7.6 s
  a supposition, shown, asked and judged); finding that none fits takes as long as
  finding the last.
- **A test costs nothing believed.** The 60 questions on believed facts are right after five suppositions a seed,
  three of them refuted: what is tested was never in the store a failure could damage. L111 has to wipe a belief to
  correct it.
- **A wrong consequence refutes a right supposition.** The test is on what the network concluded, not on the link:
  when the question under a supposition that fits ends elsewhere (seed 110), the supposition is given up. Errors of
  reading become errors of rejection, never of acceptance here (no supposition that did not fit was kept, 0 of 41).
- **Without the drop, suppositions add up.** `no test` is right when the first supposed fits (8 of 8) and at chance
  or under when a refuted one came before (7 of 16, 0 of 12).

## Limits

- The suppositions are proposed by the protocol, key by key; the network does not list the keys it knows (a kind
  holds no link to its individuals) nor choose which to try first. The outcome and the moment to judge are told too.
- A supposition that stands is still a supposition: nothing writes it as a belief. Told to drop it, the network
  loses what it found.
- One consequence is tested, of two relations; a supposition that needs several tests, or whose consequences are
  only likely, is not here.
- Two keys, one door: the series is two long.
- L116's limits hold (one supposition at a time, none against a believed link of the same token and relation).
- L116's lines are copied in (`docs/tech_debt.md`).
